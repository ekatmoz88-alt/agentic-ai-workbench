from typing import TypedDict


class AgentInfo(TypedDict):
    id: str
    name: str
    role: str
    status: str


AGENTS: tuple[AgentInfo, ...] = (
    {
        "id": "analyst",
        "name": "Analyst Agent",
        "role": "Turns user requests into requirements and acceptance criteria.",
        "status": "mock",
    },
    {
        "id": "architect",
        "name": "Architect Agent",
        "role": "Proposes components, boundaries, and interfaces.",
        "status": "mock",
    },
    {
        "id": "developer",
        "name": "Developer Agent",
        "role": "Produces implementation proposals and code changes.",
        "status": "mock",
    },
    {
        "id": "technical_writer",
        "name": "Technical Writer Agent",
        "role": "Creates technical and API documentation.",
        "status": "mock",
    },
    {
        "id": "qa",
        "name": "QA Agent",
        "role": "Checks acceptance criteria and reports defects.",
        "status": "mock",
    },
)


def list_agents() -> list[AgentInfo]:
    return [dict(agent) for agent in AGENTS]
