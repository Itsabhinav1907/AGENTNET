import math

from backend.agents.source_reliability import SourceReliabilityAnalyzer

def test_complete_evidence():

    analyzer = SourceReliabilityAnalyzer()

    finding = {
        "metric": "EV Market Growth",
        "value": 43.0,
        "unit": "percent",
        "year": 2026,
        "source_url": "https://example.com/report"
    }

    result = analyzer.assess_evidence_completeness(finding)

    assert result["score"] == 100.0
    assert result["available_fields"] == 5
    assert result["missing_fields"] == []
    assert result["complete"] is True


def test_missing_year():

    analyzer = SourceReliabilityAnalyzer()

    finding = {
        "metric": "EV Market Growth",
        "value": 43.0,
        "unit": "percent",
        "year": None,
        "source_url": "https://example.com/report"
    }

    result = analyzer.assess_evidence_completeness(finding)

    assert result["score"] == 80.0
    assert result["missing_fields"] == ["year"]
    assert result["complete"] is False


def test_multiple_missing_fields():

    analyzer = SourceReliabilityAnalyzer()

    finding = {
        "metric": "EV Market Growth",
        "value": None,
        "unit": "",
        "year": 2026,
        "source_url": "https://example.com/report"
    }

    result = analyzer.assess_evidence_completeness(finding)

    assert result["score"] == 60.0
    assert set(result["missing_fields"]) == {"value", "unit"}
    assert result["complete"] is False


def test_missing_source_url():

    analyzer = SourceReliabilityAnalyzer()

    finding = {
        "metric": "EV Market Growth",
        "value": 43.0,
        "unit": "percent",
        "year": 2026,
        "source_url": None
    }

    result = analyzer.assess_evidence_completeness(finding)

    assert result["score"] == 80.0
    assert result["missing_fields"] == ["source_url"]
    assert result["complete"] is False

    
def test_valid_source_provenance():
    analyzer = SourceReliabilityAnalyzer()

    result = analyzer.assess_provenance({
        "source_url": "https://www.example.com/report"
    })

    assert result["url_present"] is True
    assert result["url_valid"] is True
    assert result["publisher"] == "example.com"
    assert result["provenance_status"] == "complete"


def test_missing_source_provenance():
    analyzer = SourceReliabilityAnalyzer()

    result = analyzer.assess_provenance({
        "source_url": None
    })

    assert result["url_present"] is False
    assert result["url_valid"] is False
    assert result["publisher"] is None
    assert result["provenance_status"] == "missing"


def test_invalid_source_provenance():
    analyzer = SourceReliabilityAnalyzer()

    result = analyzer.assess_provenance({
        "source_url": "ftp://example.com/report"
    })

    assert result["url_present"] is True
    assert result["url_valid"] is False
    assert result["publisher"] is None
    assert result["provenance_status"] == "invalid"


def test_empty_source_provenance():
    analyzer = SourceReliabilityAnalyzer()

    result = analyzer.assess_provenance({
        "source_url": "   "
    })

    assert result["url_present"] is False
    assert result["url_valid"] is False
    assert result["publisher"] is None
    assert result["provenance_status"] == "missing"

def test_nan_value_is_detected_as_missing():

    analyzer = SourceReliabilityAnalyzer()

    finding = {
        "metric": "EV Market Growth",
        "value": math.nan,
        "unit": "percent",
        "year": 2026,
        "source_url": "https://example.com/report"
    }

    result = analyzer.assess_evidence_completeness(finding)

    assert result["score"] == 80.0
    assert result["missing_fields"] == ["value"]
    assert result["complete"] is False