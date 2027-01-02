from pydantic import BaseModel, Field


class AgentExecutionRequest(BaseModel):
    agent_id: str
    task: str = Field(min_length=5, max_length=2000)
    required_capability: str
    required_permission: str
    context: dict = Field(default_factory=dict)


class AgentDiscoveryExecutionRequest(BaseModel):
    task: str = Field(min_length=5, max_length=2000)
    required_capability: str
    required_permission: str
