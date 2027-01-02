
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_publisher_diversity_analysis():

    agent = DataAnalysisAgent(
        agent_id="test-publisher-agent",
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
            "source_url": "https://www.example.com/report1"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report2"
        },
        {
            "metric": "EV Market Growth",
            "value": 44.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://data.org/report"
        }
    ]

    result = agent.execute(
        task="Analyze EV market growth",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": research_findings}
    )

    analysis = result["result"]

    metric = analysis["metric_analysis"][
        "EV Market Growth | percent | 2026"
    ]

    assert metric["publisher_count"] == 2

    assert set(metric["publishers"]) == {
        "example.com",
        "data.org"
    }

    # Verify overall publisher diversity
    assert analysis["publisher_count"] == 2

    assert set(analysis["publishers"]) == {
        "example.com",
        "data.org"
    }

    # Verify evidence quality summary
    summary = analysis["evidence_quality_summary"]
    assert summary["total_assessed"] == 3
    assert summary["complete_evidence_count"] == 3
    assert summary["average_completeness_score"] == 100.0

    # Verify individual evidence assessments
    assert len(result["result"]["evidence_assessments"]) == 3

    for assessment in result["result"]["evidence_assessments"]:
        assert assessment["evidence_completeness"]["complete"] is True
        assert assessment["provenance"]["provenance_complete"] is True