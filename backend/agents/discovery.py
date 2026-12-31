
from sqlalchemy.orm import Session
from backend.database.models import Agent


class AgentDiscovery:

    @staticmethod
    def discover_agent(
        db: Session,
        required_capability: str,
        required_permission: str
    ):
        # Retrieve all registered agents
        agents = db.query(Agent).filter(
            Agent.status == "registered"
        ).all()

        # Find an agent with matching capability and permission
        for agent in agents:

            if required_capability not in agent.capabilities:
                continue

            if required_permission not in agent.permissions:
                continue

            return agent

        # No suitable agent found
        return None
