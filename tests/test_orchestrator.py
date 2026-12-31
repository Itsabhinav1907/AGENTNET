
from backend.database.connection import SessionLocal
from backend.agents.orchestrator import AgentOrchestrator


def main():

    db = SessionLocal()

    try:
        # Create orchestrator
        orchestrator = AgentOrchestrator(db)

        # Define two tasks for two specialized agents
        tasks = [
            {
                "task": "Research the latest developments in the Indian EV market.",
                "required_capability": "web_research",
                "required_permission": "research"
            },
            {
                "task": "Analyze the sample sales dataset and identify the best-performing product.",
                "required_capability": "statistical_analysis",
                "required_permission": "analyze_data"
            }
        ]

        # Execute the complete workflow
        result = orchestrator.execute_workflow(tasks)

        print("\n========== ORCHESTRATION RESULT ==========")
        print("Total Tasks:", result["total_tasks"])
        print("Completed Tasks:", result["completed_tasks"])
        print("Failed Tasks:", result["failed_tasks"])

        print("\nAgent Execution Summary:")

        for item in result["results"]:
            print("\nAgent:", item.get("agent_name", "Not assigned"))
            print("Status:", item["status"])

            if item["status"] == "failed":
                print("Error:", item["error"])

        print("\n==========================================")

    finally:
        db.close()


if __name__ == "__main__":
    main()
