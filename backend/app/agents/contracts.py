from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


AgentId = Literal["analyst", "architect", "developer", "technical_writer", "qa"]


class WorkflowRequest(BaseModel):
    task: str = Field(min_length=5, max_length=4000)

    @field_validator("task", mode="before")
    @classmethod
    def task_not_blank(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("task must not be blank")
        return v


class QAFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    severity: Literal["critical", "major", "minor", "warning"]
    description: str = Field(min_length=1)
    evidence: list[str] = Field(default_factory=list)


class QAVerdict(BaseModel):
    """Validated, machine-readable result of the QA review."""

    model_config = ConfigDict(extra="forbid")

    verdict: Literal["PASS", "NEEDS_WORK"]
    findings: list[QAFinding]
    evidence: list[str]

    @model_validator(mode="after")
    def validate_pass(self):
        if self.verdict == "PASS":
            if not self.evidence:
                raise ValueError("PASS requires at least one evidence item")
            if any(item.severity == "critical" for item in self.findings):
                raise ValueError("PASS cannot contain critical findings")
        return self


class AgentResult(BaseModel):
    agent_id: AgentId
    status: Literal["completed", "failed"]
    summary: str
    artifacts: dict[str, str] = Field(default_factory=dict)
    qa_verdict: QAVerdict | None = None


class WorkflowRun(BaseModel):
    workflow_id: str
    status: Literal["completed", "failed"]
    task: str
    results: list[AgentResult]
    final_report: str
