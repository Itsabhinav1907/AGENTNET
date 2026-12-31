
from backend.database.connection import SessionLocal
from backend.agents.orchestrator import AgentOrchestrator


def main():

    db = SessionLocal()

    try:

        orchestrator = AgentOrchestrator(db)

        result = orchestrator.execute_collaborative_workflow(
            research_task=(
                "Research the latest developments "
                "in the Indian EV market."
            ),
            analysis_task=(
                "Analyze the structured Indian EV "
                "market findings received from ResearchAgent."
            )
        )

        print("\n========== COLLABORATIVE WORKFLOW ==========")

        print("\nWorkflow Status:")
        print(result["workflow_status"])

        print("\nCommunication Details:")
        print(result["communication"])

        print("\nResearchAgent Result:")
        print(
            result["agent_results"]["research_agent"]
            ["result"]["research_output"]
        )

        print("\nDataAnalysisAgent Result:")
        print(
            result["agent_results"]["data_analysis_agent"]
            ["result"]
        )

        print("\n============================================")

    finally:
        db.close()


if __name__ == "__main__":
    main()
