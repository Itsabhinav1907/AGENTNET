
import pytest

from backend.agents.data_analysis_agent import DataAnalysisAgent


def create_agent():
    return DataAnalysisAgent(
        agent_id="edge-case-test",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )


def execute_analysis(findings):
    agent = create_agent()

    return agent.execute(
        task="Test research data validation",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )


def test_invalid_numerical_value():
    findings = [
        {
            "metric": "EV Growth",
            "value": "invalid",
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/1"
        },
        {
            "metric": "EV Growth",
            "value": 25,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/2"
        }
    ]

    result = execute_analysis(findings)["result"]

    assert result["total_records"] == 2
    assert result["valid_numeric_records"] == 1
    assert result["invalid_records"] == 1


def test_missing_metric_name():
    findings = [
        {
            "metric": "",
            "value": 25,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/3"
        }
    ]

    with pytest.raises(
        ValueError,
        match="No valid numerical research findings available"
    ):
        execute_analysis(findings)


def test_different_years_remain_separate():
    findings = [
        {
            "metric": "EV Growth",
            "value": 20,
            "unit": "percent",
            "year": 2025,
            "source_url": "https://example.com/4"
        },
        {
            "metric": "EV Growth",
            "value": 30,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/5"
        }
    ]

    result = execute_analysis(findings)["result"]

    assert len(result["metric_analysis"]) == 2

    years = {
        details["year"]
        for details in result["metric_analysis"].values()
    }

    assert years == {"2025", "2026"}
