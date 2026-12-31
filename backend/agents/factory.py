from backend.agents.research_agent import ResearchAgent
from backend.database.models import Agent
from backend.agents.data_analysis_agent import DataAnalysisAgent


class AgentFactory:


    AGENT_TYPES = {
        "ResearchAgent": ResearchAgent,
        "DataAnalysisAgent": DataAnalysisAgent
    }

    @staticmethod
    def create_agent(agent_record: Agent):

        agent_class = AgentFactory.AGENT_TYPES.get(agent_record.name)

        if agent_class is None:
            raise ValueError(
                f"Unsupported agent type: {agent_record.name}"
            )

        return agent_class(
            agent_id=agent_record.agent_id,
            name=agent_record.name,
            capabilities=agent_record.capabilities,
            permissions=agent_record.permissions
        )