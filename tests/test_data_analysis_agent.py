
from backend.agents.data_analysis_agent import DataAnalysisAgent


def test_data_analysis_agent():

    agent = DataAnalysisAgent(
        agent_id="test-data-agent",
        name="DataAnalysisAgent",
        capabilities=[
            "data_analysis",
            "statistical_analysis",
            "data_visualization"
        ],
        permissions=[
            "read_data",
            "analyze_data"
        ]
    )

    assert agent.name == "DataAnalysisAgent"

    result = agent.execute(
        task="Analyze the sample sales dataset and identify the best-performing product.",
        required_capability="data_analysis",
        required_permission="analyze_data"
    )

    analysis = result["result"]

    assert result["status"] == "completed"
    assert analysis["data_source"] == "Sample sales dataset"
    assert analysis["total_records"] == 5
    assert "sales" in analysis["numerical_analysis"]
    assert "quantity" in analysis["numerical_analysis"]

    assert analysis["numerical_analysis"]["sales"]["total"] == 195000.0
    assert analysis["numerical_analysis"]["sales"]["maximum"] == 60000.0
