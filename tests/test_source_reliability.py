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
    assert result["publisher"] == "example.com"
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


def test_publisher_evidence_quality_score():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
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
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert "example.com" in result
    assert result["example.com"]["quality_score"] == 80.0
    assert result["example.com"]["average_completeness"] == 100.0
    assert result["example.com"]["provenance_rate"] == 100.0
    assert result["example.com"]["finding_count"] == 2


def test_publisher_quality_with_incomplete_evidence():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report1"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": None,
            "source_url": "https://example.com/report2"
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert result["example.com"]["average_completeness"] == 90.0
    assert result["example.com"]["provenance_rate"] == 100.0
    assert result["example.com"]["quality_score"] == 95.0

def test_invalid_sources_included_in_publisher_scoring():

    analyzer = SourceReliabilityAnalyzer()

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

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert list(result.keys()) == ["example.com"]
    assert result["example.com"]["finding_count"] == 2
    assert result["example.com"]["provenance_rate"] == 50.0
    assert result["example.com"]["quality_score"] == 65.0


def test_publisher_quality_score_with_missing_year():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 47.0,
            "unit": "percent",
            "year": None,
            "source_url": "https://www.reuters.com/technology"
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert result["reuters.com"]["average_completeness"] == 80.0
    assert result["reuters.com"]["provenance_rate"] == 100.0
    assert result["reuters.com"]["quality_score"] == 90.0


def test_rejects_url_without_hostname():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url("https:///report") is False


def test_rejects_url_with_invalid_port():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url(
        "https://example.com:invalid/report"
    ) is False


def test_rejects_url_with_whitespace_in_hostname():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url(
        "https://exam ple.com/report"
    ) is False


def test_accepts_valid_https_url_with_port():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url(
        "https://example.com:8443/report"
    ) is True


def test_rejects_hostname_starting_with_hyphen():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url(
        "https://-example.com/report"
    ) is False


def test_rejects_hostname_ending_with_hyphen():

    analyzer = SourceReliabilityAnalyzer()

    assert analyzer.is_valid_source_url(
        "https://example-.com/report"
    ) is False

def test_invalid_provenance_included_in_publisher_scoring():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report1"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "ftp://example.com/report2"
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert result["example.com"]["finding_count"] == 2
    assert result["example.com"]["provenance_rate"] == 50.0


def test_publisher_consistency_detects_conflicting_values():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report1"
        },
        {
            "metric": "EV Market Growth",
            "value": 45.0,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/report2"
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert result["example.com"]["consistency_score"] == 0.0
    assert result["example.com"]["conflicting_groups"] == 1


def test_unknown_publisher_is_tracked_separately():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": 2026,
            "source_url": None
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert "unknown_publisher" in result
    assert result["unknown_publisher"]["finding_count"] == 1
    assert result["unknown_publisher"]["provenance_rate"] == 0.0


def test_no_comparable_findings_get_neutral_consistency_score():

    analyzer = SourceReliabilityAnalyzer()

    findings = [
        {
            "metric": "EV Market Growth",
            "value": 43.0,
            "unit": "percent",
            "year": None,
            "source_url": "https://example.com/report"
        }
    ]

    result = analyzer.assess_publisher_evidence_quality(findings)

    assert result["example.com"]["consistency_score"] == 100.0
    assert result["example.com"]["comparable_groups"] == 0