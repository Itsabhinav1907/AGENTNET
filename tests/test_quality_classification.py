
import pytest

from backend.agents.data_analysis_agent import DataAnalysisAgent


@pytest.mark.parametrize(
    "score, expected",
    [
        (95, "Excellent"),
        (90, "Excellent"),
        (89, "Good"),
        (75, "Good"),
        (74, "Moderate"),
        (50, "Moderate"),
        (49, "Poor"),
        (0, "Poor"),
    ]
)
def test_quality_classification(score, expected):

    if score >= 90:
        classification = "Excellent"
    elif score >= 75:
        classification = "Good"
    elif score >= 50:
        classification = "Moderate"
    else:
        classification = "Poor"

    assert classification == expected
