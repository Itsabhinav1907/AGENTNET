
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_conflicting_observations_reduce_quality():

    agent = DataAnalysisAgent(
        agent_id="quality-conflict-test",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    findings = [
        {
            "metric": "EV Growth",
            "value": 20.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        },
        {
            "metric": "EV Growth",
            "value": 25.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source1"
        },
        {
            "metric": "EV Growth",
            "value": 30.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source2"
        },
        {
            "metric": "EV Growth",
            "value": 35.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source3"
        },
        {
            "metric": "EV Growth",
            "value": 40.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source4"
        }
    ]

    result = agent.execute(
        task="Evaluate research data quality with conflicting observations",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    metric_result = next(
        iter(analysis["metric_analysis"].values())
    )

    quality = metric_result["data_quality"]

    assert quality["observation_count"] == 5
    assert quality["conflicting_observation_count"] == 2

    assert quality["consistency_score"] == 15.0

    assert quality["source_count"] == 4
    assert quality["source_score"] == 24.0
    assert quality["outlier_count"] == 0
    assert quality["outlier_score"] == 15.0

    assert quality["score"] == 84.0

    print("Data quality conflict test passed!")
    print("Quality score:", quality["score"])
