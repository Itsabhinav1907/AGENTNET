
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_multiple_observations_statistics():

    agent = DataAnalysisAgent(
        agent_id="multi-observation-test",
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
            "source_url": "https://example.com/source2"
        },
        {
            "metric": "EV Growth",
            "value": 30.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source3"
        },
        {
            "metric": "EV Growth",
            "value": 35.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source4"
        },
        {
            "metric": "EV Growth",
            "value": 40.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/source5"
        }
    ]

    result = agent.execute(
        task="Calculate statistics from multiple EV growth observations",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    metric_result = next(
        iter(analysis["metric_analysis"].values())
    )

    assert metric_result["count"] == 5
    assert metric_result["average"] == 30.0
    assert metric_result["median"] == 30.0
    assert metric_result["minimum"] == 20.0
    assert metric_result["maximum"] == 40.0
    assert metric_result["range"] == 20.0

    assert round(
        metric_result["standard_deviation"], 2
    ) == 7.91
