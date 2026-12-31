from backend.database.connection import SessionLocal
from backend.database.models import Agent
from backend.agents.factory import AgentFactory


def main():

    db = SessionLocal()

    try:
        # Fetch the registered agent from PostgreSQL
        agent_record = (
            db.query(Agent)
            .filter(Agent.name == "ResearchAgent")
            .first()
        )

        if agent_record is None:
            print("Agent not found in database")
            return

        # Dynamically create the Python agent
        agent = AgentFactory.create_agent(agent_record)

        print("Agent created successfully!")
        print("Agent Name:", agent.name)
        print("Agent ID:", agent.agent_id)
        print("Capabilities:", agent.capabilities)
        print("Permissions:", agent.permissions)

        # Execute a task
        result = agent.execute(
            task="Research the latest developments in Agentic AI",
            required_capability="web_research",
            required_permission="research"
        )

        print("\nExecution Result:")
        print(result)

    finally:
        db.close()


if __name__ == "__main__":
    main()