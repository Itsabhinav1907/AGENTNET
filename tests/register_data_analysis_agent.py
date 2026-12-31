
from backend.database.connection import SessionLocal
from backend.database.models import Agent


def main():
    db = SessionLocal()

    try:
        # Check whether the agent is already registered
        existing_agent = (
            db.query(Agent)
            .filter(Agent.name == "DataAnalysisAgent")
            .first()
        )

        if existing_agent:
            print("DataAnalysisAgent is already registered!")
            print("Agent ID:", existing_agent.agent_id)
            return

        # Create a new agent record
        new_agent = Agent(
            name="DataAnalysisAgent",
            description="Performs data analysis and identifies patterns",
            capabilities=[
                "data_analysis",
                "statistical_analysis",
                "data_visualization"
            ],
            owner="Abhinav",
            permissions=[
                "read_data",
                "analyze_data"
            ],
            status="registered"
        )

        # Save agent to PostgreSQL
        db.add(new_agent)
        db.commit()
        db.refresh(new_agent)

        print("\nDataAnalysisAgent registered successfully!")
        print("Agent ID:", new_agent.agent_id)
        print("Agent Name:", new_agent.name)
        print("Capabilities:", new_agent.capabilities)
        print("Permissions:", new_agent.permissions)

    except Exception as error:
        db.rollback()
        print("Registration failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    main()
