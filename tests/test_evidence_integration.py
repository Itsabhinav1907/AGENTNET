from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_incomplete_evidence_assessment():

    agent = DataAnalysisAgent(
        agent_id="test-evidence-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    findings = [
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
            "year": None,
            "source_url": "https://data.org/report"
        }
    ]

    result = agent.execute(
        task="Analyze EV market growth",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    summary = analysis["evidence_quality_summary"]

    assert summary["total_assessed"] == 2
    assert summary["complete_evidence_count"] == 1
    assert summary["incomplete_evidence_count"] == 1
    assert summary["average_completeness_score"] == 90.0

    assessments = analysis["evidence_assessments"]

    # Verify finding traceability
    assert assessments[0]["finding_index"] == 0
    assert assessments[1]["finding_index"] == 1

    assert assessments[0]["metric"] == "EV Market Growth"
    assert assessments[1]["metric"] == "EV Market Growth"

    assert assessments[0]["evidence_completeness"]["complete"] is True

    assert assessments[1]["evidence_completeness"]["complete"] is False

    assert assessments[1]["evidence_completeness"]["missing_fields"] == ["year"]


def test_invalid_source_retained_in_evidence_assessment():

    agent = DataAnalysisAgent(
        agent_id="test-provenance-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    findings = [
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
        }
    ]

    result = agent.execute(
        task="Analyze EV market growth",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]

    # Both findings should be assessed
    assert analysis["evidence_quality_summary"]["total_assessed"] == 2

    # Invalid URL should be excluded from numerical analysis
    assert analysis["invalid_source_records"] == 1
    assert analysis["unique_records"] == 1

    # Both findings should remain in evidence assessments
    assessments = analysis["evidence_assessments"]

    # Verify original finding identity is preserved
    assert assessments[0]["finding_index"] == 0
    assert assessments[1]["finding_index"] == 1

    assert len(assessments) == 2

    # First source has valid provenance
    assert assessments[0]["provenance"]["provenance_complete"] is True

    # Second source has invalid provenance
    assert assessments[1]["provenance"]["url_valid"] is False
    assert assessments[1]["provenance"]["provenance_complete"] is False

    # Aggregate provenance summary
    assert analysis["evidence_quality_summary"]["complete_provenance_count"] == 1
    assert analysis["evidence_quality_summary"]["missing_provenance_count"] == 0

    assert analysis["evidence_quality_summary"]["invalid_provenance_count"] == 1

def test_missing_source_provenance_integration():

    agent = DataAnalysisAgent(
        agent_id="test-missing-source-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    findings = [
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
            "source_url": None
        }
    ]

    result = agent.execute(
        task="Analyze EV market growth",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )

    analysis = result["result"]
    summary = analysis["evidence_quality_summary"]

    assert summary["total_assessed"] == 2
    assert summary["complete_provenance_count"] == 1
    assert summary["missing_provenance_count"] == 1
    assert summary["invalid_provenance_count"] == 0

    assert analysis["invalid_source_records"] == 1

    assessments = analysis["evidence_assessments"]

    assert assessments[0]["provenance"]["provenance_status"] == "complete"
    assert assessments[1]["provenance"]["provenance_status"] == "missing"
    assert summary["incomplete_provenance_count"] == 1