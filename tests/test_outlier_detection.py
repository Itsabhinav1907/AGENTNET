
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_iqr_outlier_detection():

    agent = DataAnalysisAgent(
        agent_id="outlier-test-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    values = [20, 25, 30, 35, 100]

    findings = [
        {
            "metric": "EV Growth",
            "value": value,
            "unit": "percent",
            "year": 2026,
            "source_url": f"https://example.com/source{i}"
        }
        for i, value in enumerate(values)
    ]

    result = agent.execute(
        task="Detect unusual observations using IQR",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    metric_result = next(
        iter(analysis["metric_analysis"].values())
    )

    assert metric_result["count"] == 5
    assert metric_result["outlier_count"] == 1
    assert metric_result["outlier_values"] == [100.0]
    assert metric_result["q1"] == 25.0
    assert metric_result["q3"] == 35.0
    assert metric_result["iqr"] == 10.0
    assert metric_result["lower_bound"] == 10.0
    assert metric_result["upper_bound"] == 50.0

    # Outlier must remain in the original statistical analysis.
    assert metric_result["maximum"] == 100.0
    # Verify data quality scoring
    quality = metric_result["data_quality"]

    assert quality["observation_count"] == 5
    assert quality["source_count"] == 5
    assert quality["conflicting_observation_count"] == 0
    assert quality["outlier_count"] == 1

    assert quality["observation_score"] == 30.0
    assert quality["source_score"] == 30.0
    assert quality["consistency_score"] == 25.0
    assert quality["outlier_score"] == 12.0

    assert quality["score"] == 97.0

    print("IQR outlier detection passed!")
    print("Detected outliers:", metric_result["outlier_values"])
