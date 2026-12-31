
from backend.database.connection import SessionLocal
from backend.agents.discovery import AgentDiscovery


def test_discovery():

    db = SessionLocal()

    try:
        # Test 1: Discover ResearchAgent
        research_agent = AgentDiscovery.discover_agent(
            db=db,
            required_capability="web_research",
            required_permission="research"
        )

        print("\nResearch Discovery:")
        if research_agent:
            print("Agent:", research_agent.name)
        else:
            print("No suitable agent found")

        # Test 2: Discover DataAnalysisAgent
        data_agent = AgentDiscovery.discover_agent(
            db=db,
            required_capability="statistical_analysis",
            required_permission="analyze_data"
        )

        print("\nData Analysis Discovery:")
        if data_agent:
            print("Agent:", data_agent.name)
        else:
            print("No suitable agent found")

    finally:
        db.close()


if __name__ == "__main__":
    test_discovery()
