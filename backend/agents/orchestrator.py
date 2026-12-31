
from sqlalchemy.orm import Session

from backend.agents.discovery import AgentDiscovery
from backend.agents.factory import AgentFactory
from backend.agents.communication import AgentMessage


class AgentOrchestrator:

    def __init__(self, db: Session):
        self.db = db

    # Existing independent workflow
    def execute_workflow(self, tasks: list[dict]):

        results = []

        for task in tasks:

            agent_record = AgentDiscovery.discover_agent(
                db=self.db,
                required_capability=task["required_capability"],
                required_permission=task["required_permission"]
            )

            if agent_record is None:
                results.append({
                    "task": task["task"],
                    "status": "failed",
                    "error": "No suitable agent found"
                })
                continue

            agent = AgentFactory.create_agent(agent_record)

            try:
                result = agent.execute(
                    task=task["task"],
                    required_capability=task["required_capability"],
                    required_permission=task["required_permission"]
                )

                results.append({
                    "agent_name": agent.name,
                    "status": "completed",
                    "result": result
                })

            except Exception as error:
                results.append({
                    "agent_name": agent.name,
                    "status": "failed",
                    "error": str(error)
                })

        return {
            "total_tasks": len(tasks),
            "completed_tasks": sum(
                1 for result in results
                if result["status"] == "completed"
            ),
            "failed_tasks": sum(
                1 for result in results
                if result["status"] == "failed"
            ),
            "results": results
        }

    # New collaborative workflow
    def execute_collaborative_workflow(
        self,
        research_task: str,
        analysis_task: str
    ):

        # STEP 1: Discover ResearchAgent
        research_record = AgentDiscovery.discover_agent(
            db=self.db,
            required_capability="web_research",
            required_permission="research"
        )

        if research_record is None:
            raise ValueError("ResearchAgent not found")

        research_agent = AgentFactory.create_agent(
            research_record
        )

        # STEP 2: Execute research
        research_result = research_agent.execute(
            task=research_task,
            required_capability="web_research",
            required_permission="research"
        )

        research_data = research_result["result"]

        # STEP 3: Create an inter-agent message
        message = AgentMessage(
            from_agent=research_agent.name,
            to_agent="DataAnalysisAgent",
            content_type="research_findings",
            payload={
                "findings": research_data["findings"],
                "sources": research_data["sources"],
                "research_output": research_data["research_output"]
            }
        )

        # STEP 4: Discover DataAnalysisAgent
        analysis_record = AgentDiscovery.discover_agent(
            db=self.db,
            required_capability="data_analysis",
            required_permission="analyze_data"
        )

        if analysis_record is None:
            message.status = "failed"
            raise ValueError("DataAnalysisAgent not found")

        if analysis_record.name != message.to_agent:
            message.status = "failed"
            raise ValueError(
                "Discovered agent does not match message receiver"
            )

        analysis_agent = AgentFactory.create_agent(
            analysis_record
        )

        # STEP 5: Pass message payload to DataAnalysisAgent
        try:
            analysis_result = analysis_agent.execute(
                task=analysis_task,
                required_capability="data_analysis",
                required_permission="analyze_data",
                context=message.payload
            )

            message.status = "processed"

        except Exception:
            message.status = "failed"
            raise

        # STEP 6: Return combined results
        return {
            "workflow_status": "completed",
            "total_agents": 2,
            "completed_agents": 2,

            "communication": message.model_dump(),

            "agent_results": {
                "research_agent": research_result,
                "data_analysis_agent": analysis_result
            }
        }
