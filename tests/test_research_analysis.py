
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_research_findings_analysis():

    agent = DataAnalysisAgent(
        agent_id="test-data-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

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

    result = agent.execute(
        task="Analyze Indian EV market findings",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": research_findings}
    )

    analysis = result["result"]

    assert result["status"] == "completed"
    assert analysis["data_source"] == "ResearchAgent context"
    assert analysis["total_records"] == 4
    assert analysis["valid_numeric_records"] == 4
    assert analysis["invalid_records"] == 0
    assert analysis["duplicate_records"] == 0
    assert analysis["unique_records"] == 4
    assert analysis["conflicting_observations"] == 0

    assert len(analysis["metric_analysis"]) == 4
    assert len(analysis["sources"]) == 4

    for details in analysis["metric_analysis"].values():
        assert details["count"] == 1
        assert details["average"] == details["minimum"]
        assert details["average"] == details["maximum"]
