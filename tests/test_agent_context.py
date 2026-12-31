
from backend.agents.data_analysis_agent import DataAnalysisAgent
from backend.agents.communication import AgentMessage


def main():

    # Step 1: Create DataAnalysisAgent
    agent = DataAnalysisAgent(
        agent_id="test-data-agent",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )

    # Step 2: Simulate a message from ResearchAgent
    message = AgentMessage(
        from_agent="ResearchAgent",
        to_agent="DataAnalysisAgent",
        content_type="research_findings",
        payload={
            "findings": [
                {"year": 2024, "ev_sales": 80000},
                {"year": 2025, "ev_sales": 100000},
                {"year": 2026, "ev_sales": 125000}
            ]
        }
    )

    # Step 3: Execute using received context
    result = agent.execute(
        task="Analyze Indian EV sales trends",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context=message.payload
    )

    # Step 4: Display results
    print("\n========== AGENT COMMUNICATION TEST ==========")
    print("Sender:", message.from_agent)
    print("Receiver:", message.to_agent)
    print("Message ID:", message.message_id)
    print("\nAnalysis Result:")
    print(result)
    print("\n===============================================")


if __name__ == "__main__":
    main()
