
from backend.agents.data_analysis_agent import DataAnalysisAgent


def main():

    # Step 1: Create DataAnalysisAgent
    agent = DataAnalysisAgent(
        agent_id="test-data-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    # Step 2: Simulate validated ResearchAgent findings
    research_findings = [
        {
            "metric": "Overall EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        },
        {
            "metric": "Total EV Registrations",
            "value": 1541377.0,
            "unit": "units",
            "year": 2026,
            "source_url": "https://example.com/source2"
        },
        {
            "metric": "EV Penetration Rate",
            "value": 11.43,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source3"
        },
        {
            "metric": "Electric Car Sales Growth",
            "value": 83.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source4"
        }
    ]

    # Step 3: Pass findings to DataAnalysisAgent
    result = agent.execute(
        task="Analyze Indian EV market findings",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={
            "findings": research_findings
        }
    )

    # Step 4: Display analysis
    print("\n========== RESEARCH ANALYSIS TEST ==========")

    analysis = result["result"]

    print("Data Source:", analysis["data_source"])
    print("Total Records:", analysis["total_records"])
    print("Valid Numeric Records:", analysis["valid_numeric_records"])
    print("Invalid Records:", analysis["invalid_records"])

    print("\nMetric-Wise Analysis:")

    for metric, details in analysis["metric_analysis"].items():
        print(f"\nMetric: {metric}")
        print("Count:", details["count"])
        print("Average:", details["average"])
        print("Minimum:", details["minimum"])
        print("Maximum:", details["maximum"])

    print("\nSources:")
    for source in analysis["sources"]:
        print(source)

    print("\n============================================")


if __name__ == "__main__":
    main()
