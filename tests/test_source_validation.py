
import pytest

from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_invalid_source_urls_are_excluded():

    agent = DataAnalysisAgent(
        agent_id="test-source-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    research_findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "ftp://example.com/report"
        },
        {
            "metric": "EV Market Growth",
            "value": 44.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "invalid-url"
        }
    ]

    result = agent.execute(
        task="Analyze EV market growth",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": research_findings}
    )

    analysis = result["result"]

    assert result["status"] == "completed"
    assert analysis["valid_numeric_records"] == 3
    assert analysis["unique_records"] == 1
    assert analysis["invalid_source_records"] == 2
    assert analysis["invalid_records"] == 0

def test_all_invalid_source_urls_rejected():

    agent = DataAnalysisAgent(
        agent_id="test-source-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    research_findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "invalid-url"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "ftp://example.com/report"
        }
    ]

    with pytest.raises(
        ValueError,
        match="No valid research findings with valid source URLs available"
    ):
        agent.execute(
            task="Analyze EV market growth",
            required_capability="data_analysis",
            required_permission="analyze_data",
            context={"findings": research_findings}
        )


def test_missing_source_urls_rejected():

    agent = DataAnalysisAgent(
        agent_id="test-source-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    research_findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": None
        }
    ]

    with pytest.raises(
        ValueError,
        match="No valid research findings with valid source URLs available"
    ):
        agent.execute(
            task="Analyze EV market growth",
            required_capability="data_analysis",
            required_permission="analyze_data",
            context={"findings": research_findings}
        )
