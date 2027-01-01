
import pandas as pd

from backend.agents.base_agent import BaseAgent
from urllib.parse import urlsplit

class DataAnalysisAgent(BaseAgent):

    def classify_quality(self, score: float) -> str:
        """Classify data quality based on its numerical score."""

        if score >= 90:
            return "Excellent"
        elif score >= 75:
            return "Good"
        elif score >= 50:
            return "Moderate"
        else:
            return "Poor"

    def extract_publisher(self, source_url: str) -> str | None:
        """Extract a normalized publisher hostname from a source URL."""

        if not isinstance(source_url, str) or not source_url.strip():
            return None

        try:
            parsed_url = urlsplit(source_url.strip())

            if parsed_url.scheme not in ("http", "https"):
                return None

            hostname = parsed_url.hostname

            if not hostname:
                return None

            return hostname.lower().removeprefix("www.")

        except ValueError:
            return None
        
    def calculate_data_quality(
        self,
        observation_count: int,
        source_count: int,
        conflicting_observation_count: int,
        outlier_count: int
    ) -> dict:
        
        """Calculate data quality score and component scores."""
        if observation_count <= 0:
            raise ValueError("Observation count must be greater than zero")

        # Validate source count
        if not 0 <= source_count <= observation_count:
            raise ValueError(
                "Source count must be between 0 and observation count"
            )

        # Validate conflicting observations
        if not 0 <= conflicting_observation_count <= observation_count:
            raise ValueError(
                "Conflicting observation count must be between 0 and observation count"
            )

        # Validate outlier count
        if not 0 <= outlier_count <= observation_count:
            raise ValueError(
                "Outlier count must be between 0 and observation count"
            )

        observation_score = min(observation_count / 5, 1) * 30

        source_score = min(source_count / 5, 1) * 30

        consistency_score = (
            25 * (
                1 - conflicting_observation_count / observation_count
            )
        )

        outlier_score = (
            15 * (
                1 - outlier_count / observation_count
            )
        )

        data_quality_score = (
            observation_score
            + source_score
            + consistency_score
            + outlier_score
        )

        quality_classification = self.classify_quality(
            data_quality_score
        )

        return {
            "score": round(data_quality_score, 2),
            "classification": quality_classification,
            "observation_score": round(observation_score, 2),
            "source_score": round(source_score, 2),
            "consistency_score": round(consistency_score, 2),
            "outlier_score": round(outlier_score, 2)
        }
    
    def run(self, task: str, context: dict):

        # MODE 1: Collaborative analysis using ResearchAgent findings
        if "findings" in context:

            findings = context["findings"]

            if not findings:
                raise ValueError("No research findings received")

            df = pd.DataFrame(findings)
            data_source = "ResearchAgent context"

            if df.empty:
                raise ValueError("Dataset is empty")

            required_columns = [
                "metric",
                "value",
                "unit",
                "year",
                "source_url"
            ]

            missing_columns = [
                column for column in required_columns
                if column not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"Missing columns: {missing_columns}"
                )

            # Validate metric and unit labels
            df["metric"] = df["metric"].astype("string").str.strip()
            df["unit"] = df["unit"].astype("string").str.strip()

            invalid_labels = (
                df["metric"].isna()
                | df["metric"].eq("")
                | df["unit"].isna()
                | df["unit"].eq("")
            )

            # Convert values into numeric format
            df["value"] = pd.to_numeric(
                df["value"],
                errors="coerce"
            )

            # Identify missing, non-numeric and infinite values
            invalid_values = (
                df["value"].isna()
                | ~df["value"].map(
                    lambda value: pd.notna(value) and abs(value) != float("inf")
                )
            )

            invalid_mask = invalid_labels | invalid_values

            invalid_records = int(invalid_mask.sum())

            numeric_df = df.loc[~invalid_mask].copy()
            valid_numeric_records = len(numeric_df)

            if numeric_df.empty:
                raise ValueError(
                    "No valid numerical research findings available"
                )

            # Normalize optional year values
            numeric_df["year"] = numeric_df["year"].fillna(
                "Unknown"
            )

            # Normalize source URLs
            numeric_df["source_url"] = (
                numeric_df["source_url"]
                .astype("string")
                .str.strip()
            )

            # Identify exact duplicate findings
            duplicate_columns = [
                "metric",
                "value",
                "unit",
                "year",
                "source_url"
            ]

            duplicate_records = int(
                numeric_df.duplicated(
                    subset=duplicate_columns
                ).sum()
            )

            # Remove exact duplicates
            numeric_df = numeric_df.drop_duplicates(
                subset=duplicate_columns,
                keep="first"
            ).copy()

            # Identify conflicting values from the same source
            conflict_columns = [
                "metric",
                "unit",
                "year",
                "source_url"
            ]

            conflict_groups = (
                numeric_df.groupby(
                    conflict_columns,
                    dropna=False
                )["value"]
                .nunique()
            )

            conflicting_observations = int(
                (conflict_groups > 1).sum()
            )

            unique_records = len(numeric_df)

            # Group by metric, unit and year
            metric_analysis = {}

            grouping_columns = ["metric", "unit", "year"]

            for group_key, group in numeric_df.groupby(
                grouping_columns,
                dropna=False
            ):

                metric, unit, year = group_key

                key = f"{metric} | {unit} | {year}"

                # Calculate IQR-based outlier boundaries
                q1 = float(group["value"].quantile(0.25))
                q3 = float(group["value"].quantile(0.75))

                iqr = q3 - q1

                lower_bound = q1 - (1.5 * iqr)
                upper_bound = q3 + (1.5 * iqr)

                outlier_mask = (
                    (group["value"] < lower_bound)
                    | (group["value"] > upper_bound)
                )

                outlier_values = (
                    group.loc[outlier_mask, "value"]
                    .astype(float)
                    .tolist()
                )

                # Calculate data quality score for this metric group

                observation_count = len(group)

                source_count = group["source_url"].dropna().nunique()

                # Identify observations involved in source-level conflicts
                source_value_counts = (
                    group.groupby("source_url", dropna=False)["value"]
                    .transform("nunique")
                )

                conflicting_observation_count = int(
                    (source_value_counts > 1).sum()
                )

                outlier_count = int(outlier_mask.sum())

                # Calculate data quality using reusable method
                quality_result = self.calculate_data_quality(
                    observation_count=observation_count,
                    source_count=source_count,
                    conflicting_observation_count=conflicting_observation_count,
                    outlier_count=outlier_count
                )
                                                        
                metric_analysis[key] = {
                    "metric": str(metric),
                    "unit": str(unit),
                    "year": str(year),
                    "count": int(len(group)),
                    "average": float(group["value"].mean()),
                    "median": float(group["value"].median()),
                    "minimum": float(group["value"].min()),
                    "maximum": float(group["value"].max()),
                    "q1": q1,
                    "q3": q3,
                    "iqr": float(iqr),
                    "lower_bound": float(lower_bound),
                    "upper_bound": float(upper_bound),
                    "outlier_count": int(outlier_mask.sum()),
                    "outlier_values": outlier_values,
                    "data_quality": {
                        **quality_result,
                        "observation_count": int(observation_count),
                        "source_count": int(source_count),
                        "conflicting_observation_count": int(
                            conflicting_observation_count
                        ),
                        "outlier_count": int(outlier_count)
                    },
                    "range": float(
                        group["value"].max() - group["value"].min()
                    ),
                    "standard_deviation": float(
                        group["value"].std(ddof=1)
                    ) if len(group) > 1 else 0.0
                }

            # Collect unique source URLs
            sources = (
                numeric_df["source_url"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            return {
                "agent": self.name,
                "task": task,
                "data_source": data_source,
                "total_records": int(len(df)),
                "valid_numeric_records": int(valid_numeric_records),
                "invalid_records": invalid_records,
                "duplicate_records": duplicate_records,
                "unique_records": int(unique_records),
                "conflicting_observations": conflicting_observations,
                "metric_analysis": metric_analysis,
                "sources": sources
            }

        # MODE 2: Standalone sample sales analysis
        data = {
            "product": [
                "Laptop", "Mobile", "Tablet",
                "Laptop", "Mobile"
            ],
            "sales": [
                50000, 30000, 20000,
                60000, 35000
            ],
            "quantity": [2, 3, 1, 2, 4]
        }

        df = pd.DataFrame(data)

        if df.empty:
            raise ValueError("Dataset is empty")

        numerical_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        analysis = {}

        for column in numerical_columns:

            analysis[column] = {
                "total": float(df[column].sum()),
                "average": float(df[column].mean()),
                "maximum": float(df[column].max()),
                "minimum": float(df[column].min())
            }

        return {
            "agent": self.name,
            "task": task,
            "data_source": "Sample sales dataset",
            "total_records": int(len(df)),
            "numerical_analysis": analysis
        }
