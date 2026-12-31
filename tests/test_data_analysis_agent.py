
from backend.agents.data_analysis_agent import DataAnalysisAgent


def main():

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

    print("DataAnalysisAgent created successfully!")

    result = agent.execute(
        task="Analyze the sample sales dataset and identify the best-performing product.",
        required_capability="data_analysis",
        required_permission="analyze_data"
    )

    print("\nAnalysis Result:")
    print(result)


if __name__ == "__main__":
    main()
