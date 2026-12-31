
from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):

    def __init__(
        self,
        agent_id: str,
        name: str,
        capabilities: list[str],
        permissions: list[str]
    ):

        self.agent_id = agent_id
        self.name = name
        self.capabilities = capabilities
        self.permissions = permissions
        self.status = "idle"

    def execute(
        self,
        task: str,
        required_capability: str,
        required_permission: str,
        context: dict[str, Any] | None = None
    ):

        if required_capability not in self.capabilities:
            raise PermissionError(
                f"{self.name} does not have the required capability"
            )

        if required_permission not in self.permissions:
            raise PermissionError(
                f"{self.name} is not authorized to perform this task"
            )

        self.status = "running"

        try:

            result = self.run(task, context or {})

            self.status = "completed"

            return {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "task": task,
                "status": self.status,
                "result": result
            }

        except Exception:
            self.status = "failed"
            raise

    @abstractmethod
    def run(
        self,
        task: str,
        context: dict[str, Any]
    ):
        pass
