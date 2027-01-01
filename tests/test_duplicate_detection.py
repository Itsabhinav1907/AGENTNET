
from backend.agents.data_analysis_agent import DataAnalysisAgent


def create_agent():
    return DataAnalysisAgent(
        agent_id="duplicate-test-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )


def test_duplicate_detection():

    agent = create_agent()

    findings = [
        # Finding 1
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        },

        # Finding 2: Exact duplicate of Finding 1
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        },

        # Finding 3: Same metric, different source
        {
            "metric": "EV Market Growth",
            "value": 44.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source2"
        },

        # Finding 4: Different value from the same source as Finding 1
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        }
    ]

    result = agent.execute(
        task="Test duplicate research finding detection",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    print("\n========== DUPLICATE DETECTION TEST ==========")

    print("Total Records:", analysis["total_records"])
    print("Valid Records:", analysis["valid_numeric_records"])
    print("Duplicate Records:", analysis["duplicate_records"])
    print("Unique Records:", analysis["unique_records"])
    print(
        "Conflicting Observations:",
        analysis["conflicting_observations"]
    )

    assert analysis["total_records"] == 4
    assert analysis["valid_numeric_records"] == 4
    assert analysis["duplicate_records"] == 1
    assert analysis["unique_records"] == 3
    assert analysis["conflicting_observations"] == 1

    # Three unique observations should remain in the metric group
    metric_result = next(
        iter(analysis["metric_analysis"].values())
    )

    assert metric_result["count"] == 3
    assert metric_result["average"] == 44.0

    print("\nAll duplicate detection tests passed!")

