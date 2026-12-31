
from pydantic import BaseModel, Field
from typing import Any
from uuid import uuid4


class AgentMessage(BaseModel):

    message_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    from_agent: str

    to_agent: str

    content_type: str

    payload: dict[str, Any]

    status: str = "pending"
