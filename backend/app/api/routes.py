from fastapi import APIRouter

from app.agents.contracts import WorkflowRequest, WorkflowRun
from app.agents.registry import list_agents
from app.agents.workflow import Orchestrator

router = APIRouter()
orchestrator = Orchestrator()


@router.get("/agents", tags=["agents"])
def get_agents() -> list[dict[str, str]]:
    """Return the agents registered in this application."""
    return list_agents()


@router.post("/workflows/run", response_model=WorkflowRun, tags=["workflows"])
def run_workflow(request: WorkflowRequest) -> WorkflowRun:
    """Run the deterministic specialist-agent workflow for a task."""
    return orchestrator.run(request)
