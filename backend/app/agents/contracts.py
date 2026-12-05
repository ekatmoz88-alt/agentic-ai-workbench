from typing import Literal

from pydantic import BaseModel, Field


AgentId = Literal["analyst", "architect", "developer", "technical_writer", "qa"]


class WorkflowRequest(BaseModel):
    task: str = Field(min_length=5, max_length=4000)


class AgentResult(BaseModel):
    agent_id: AgentId
    status: Literal["completed", "failed"]
    summary: str
    artifacts: dict[str, str] = Field(default_factory=dict)


class WorkflowRun(BaseModel):
    workflow_id: str
    status: Literal["completed", "failed"]
    task: str
    results: list[AgentResult]
    final_report: str
