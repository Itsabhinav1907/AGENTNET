
import pytest

from backend.agents.data_analysis_agent import DataAnalysisAgent


@pytest.fixture
def agent():
    return DataAnalysisAgent(
        agent_id="quality-validation-test",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )


def test_zero_observations_rejected(agent):
    with pytest.raises(ValueError, match="Observation count"):
        agent.calculate_data_quality(0, 0, 0, 0)


@pytest.mark.parametrize(
    "source_count",
    [-1, 6]
)
def test_invalid_source_count_rejected(agent, source_count):
    with pytest.raises(ValueError, match="Source count"):
        agent.calculate_data_quality(5, source_count, 0, 0)


@pytest.mark.parametrize(
    "conflict_count",
    [-1, 6]
)
def test_invalid_conflict_count_rejected(agent, conflict_count):
    with pytest.raises(ValueError, match="Conflicting observation count"):
        agent.calculate_data_quality(5, 3, conflict_count, 0)


@pytest.mark.parametrize(
    "outlier_count",
    [-1, 6]
)
def test_invalid_outlier_count_rejected(agent, outlier_count):
    with pytest.raises(ValueError, match="Outlier count"):
        agent.calculate_data_quality(5, 3, 0, outlier_count)


def test_valid_quality_inputs_accepted(agent):
    result = agent.calculate_data_quality(
        observation_count=5,
        source_count=4,
        conflicting_observation_count=2,
        outlier_count=1
    )

    assert result["score"] == 81.0
    assert result["classification"] == "Good"
