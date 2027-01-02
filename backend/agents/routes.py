from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Agent

from backend.agents.schemas import AgentCreate, AgentResponse
from backend.agents.execution_schemas import AgentExecutionRequest
from backend.agents.factory import AgentFactory
from backend.agents.discovery import AgentDiscovery
from backend.agents.execution_schemas import AgentDiscoveryExecutionRequest


router = APIRouter(
    prefix="/agents",
    tags=["Agents"]
)


@router.post("/register", response_model=AgentResponse, status_code=201)
def register_agent(
    agent_data: AgentCreate,
    db: Session = Depends(get_db)
):

    new_agent = Agent(
        name=agent_data.name,
        description=agent_data.description,
        capabilities=agent_data.capabilities,
        owner=agent_data.owner,
        permissions=agent_data.permissions
    )

    try:
        db.add(new_agent)
        db.commit()
        db.refresh(new_agent)

        return new_agent

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Agent registration failed"
        )


@router.get("/", response_model=list[AgentResponse])
def get_agents(db: Session = Depends(get_db)):

    agents = db.query(Agent).all()

    return agents

@router.post("/execute")
def execute_agent(
    request: AgentExecutionRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Find registered agent
    agent_record = (
        db.query(Agent)
        .filter(Agent.agent_id == request.agent_id)
        .first()
    )

    if agent_record is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    # Step 2: Create executable agent
    try:
        agent = AgentFactory.create_agent(agent_record)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 3: Execute task
    try:
        result = agent.execute(
            task=request.task,
            required_capability=request.required_capability,
            required_permission=request.required_permission,
            context=request.context
        )

        return result

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except Exception as error:
        import traceback

        print("\n========== AGENT EXECUTION ERROR ==========")
        traceback.print_exc()
        print("===========================================\n")

        raise HTTPException(
            status_code=500,
            detail="Agent execution failed. Check backend terminal."
        )


@router.post("/discover-and-execute")
def discover_and_execute(
    request: AgentDiscoveryExecutionRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Discover a suitable agent
    agent_record = AgentDiscovery.discover_agent(
        db=db,
        required_capability=request.required_capability,
        required_permission=request.required_permission
    )

    # Step 2: Handle the case where no agent is found
    if agent_record is None:
        raise HTTPException(
            status_code=404,
            detail="No suitable agent found"
        )

    # Step 3: Create the agent instance
    try:
        agent = AgentFactory.create_agent(agent_record)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 4: Execute the task
    try:
        result = agent.execute(
            task=request.task,
            required_capability=request.required_capability,
            required_permission=request.required_permission
        )
        return result

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail="Agent execution failed. Check backend terminal."
        )
