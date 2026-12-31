
from backend.agents.communication import AgentMessage


def test_agent_message():

    message = AgentMessage(
        from_agent="ResearchAgent",
        to_agent="DataAnalysisAgent",
        content_type="research_findings",
        payload={
            "market": "Indian EV",
            "findings": [
                {
                    "metric": "EV sales",
                    "value": 100000,
                    "year": 2026
                }
            ]
        }
    )

    print(message.model_dump())


if __name__ == "__main__":
    test_agent_message()
