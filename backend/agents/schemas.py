
from pydantic import BaseModel, Field, ConfigDict


class AgentCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    description: str = Field(min_length=5, max_length=500)

    capabilities: list[str] = Field(min_length=1)

    owner: str = Field(min_length=2, max_length=100)

    permissions: list[str] = Field(default_factory=list)


class AgentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    agent_id: str
    name: str
    description: str
    capabilities: list[str]
    owner: str
    permissions: list[str]
    status: str
