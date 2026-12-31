
import pandas as pd

from backend.agents.base_agent import BaseAgent


class DataAnalysisAgent(BaseAgent):

    def run(self, task: str, context: dict):

        # Step 1: Receive findings from another agent
        if "findings" in context:

            findings = context["findings"]

            if not findings:
                raise ValueError(
                    "No research findings received"
                )

            df = pd.DataFrame(findings)

            data_source = "ResearchAgent context"

        else:

            # Standalone sample dataset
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

            data_source = "Sample sales dataset"

        # Step 2: Validate required columns
        if df.empty:
            raise ValueError("Dataset is empty")

        # Step 3: Handle research findings
        if data_source == "ResearchAgent context":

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

            # Keep only numerical findings
            df["value"] = pd.to_numeric(
                df["value"],
                errors="coerce"
            )

            numeric_df = df.dropna(
                subset=["value"]
            ).copy()

            # Group findings by unit
            grouped_analysis = {}

            for unit, group in numeric_df.groupby("unit"):

                grouped_analysis[unit] = {
                    "count": int(len(group)),
                    "maximum": float(group["value"].max()),
                    "minimum": float(group["value"].min()),
                    "average": float(group["value"].mean())
                }

            # Identify highest and lowest individual findings
            highest = numeric_df.loc[
                numeric_df["value"].idxmax()
            ]

            lowest = numeric_df.loc[
                numeric_df["value"].idxmin()
            ]

            return {
                "agent": self.name,
                "task": task,
                "data_source": data_source,
                "total_records": len(df),
                "valid_numeric_records": len(numeric_df),
                "grouped_analysis": grouped_analysis,
                "highest_finding": {
                    "metric": highest["metric"],
                    "value": float(highest["value"]),
                    "unit": highest["unit"],
                    "source_url": str(highest["source_url"])
                },
                "lowest_finding": {
                    "metric": lowest["metric"],
                    "value": float(lowest["value"]),
                    "unit": lowest["unit"],
                    "source_url": str(lowest["source_url"])
                },
                "sources": df["source_url"].dropna().unique().tolist()
            }

        # Step 4: Standalone sales analysis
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
            "data_source": data_source,
            "total_records": len(df),
            "numerical_analysis": analysis
        }
