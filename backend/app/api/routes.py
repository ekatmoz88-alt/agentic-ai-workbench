from fastapi import APIRouter

from app.agents.registry import list_agents

router = APIRouter()


@router.get("/agents", tags=["agents"])
def get_agents() -> list[dict[str, str]]:
    """Return the agents registered in this application."""
    return list_agents()
