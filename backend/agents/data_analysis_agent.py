
import pandas as pd

from backend.agents.base_agent import BaseAgent


class DataAnalysisAgent(BaseAgent):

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

            # Identify invalid records
            invalid_values = (
                df["value"].isna()
                | ~df["value"].map(
                    lambda value: (
                        pd.isna(value)
                        or pd.Series([value]).map(
                            lambda x: abs(x) != float("inf")
                        ).iloc[0]
                    )
                )
            )

            invalid_mask = invalid_labels | invalid_values

            invalid_records = int(invalid_mask.sum())

            numeric_df = df.loc[~invalid_mask].copy()

            if numeric_df.empty:
                raise ValueError(
                    "No valid numerical research findings available"
                )

            # Normalize optional year values
            numeric_df["year"] = numeric_df["year"].fillna(
                "Unknown"
            )

            # Group by metric, unit and year
            metric_analysis = {}

            grouping_columns = ["metric", "unit", "year"]

            for group_key, group in numeric_df.groupby(
                grouping_columns,
                dropna=False
            ):

                metric, unit, year = group_key

                key = f"{metric} | {unit} | {year}"

                metric_analysis[key] = {
                    "metric": str(metric),
                    "unit": str(unit),
                    "year": str(year),
                    "count": int(len(group)),
                    "average": float(group["value"].mean()),
                    "minimum": float(group["value"].min()),
                    "maximum": float(group["value"].max())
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
                "valid_numeric_records": int(len(numeric_df)),
                "invalid_records": invalid_records,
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
