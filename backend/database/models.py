
import uuid

from sqlalchemy import Column, String, DateTime, JSON, func

from backend.database.connection import Base


class Agent(Base):

    __tablename__ = "agents"

    agent_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    name = Column(String(100), nullable=False)

    description = Column(String(500), nullable=False)

    capabilities = Column(JSON, nullable=False)

    owner = Column(String(100), nullable=False)

    permissions = Column(JSON, nullable=False)

    status = Column(
        String(30),
        default="registered",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
