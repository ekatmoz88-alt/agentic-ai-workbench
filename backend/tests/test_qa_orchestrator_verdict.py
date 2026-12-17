import pytest

from app.agents.contracts import AgentResult, WorkflowRequest
from app.agents.workflow import Orchestrator


class QAResponseProvider:
    def __init__(self, qa_response):
        self.qa_response = qa_response

    def complete(self, *, system_prompt, user_prompt):
        if "You are the QA agent" in system_prompt:
            if isinstance(self.qa_response, Exception):
                raise self.qa_response
            return self.qa_response
        return "Generated specialist artifact."


def run(response):
    return Orchestrator(provider=QAResponseProvider(response)).run(
        WorkflowRequest(task="Review a sample API workflow")
    )


def test_valid_pass_allows_workflow_completion():
    result = run(
        '{"verdict":"PASS","findings":[],'
        '"evidence":["Acceptance criteria checked against artifacts."]}'
    )
    assert result.status == "completed"
    assert result.results[-1].qa_verdict.verdict == "PASS"


def test_valid_needs_work_blocks_workflow_and_preserves_findings():
    result = run(
        '{"verdict":"NEEDS_WORK","findings":['
        '{"severity":"critical","description":"Missing implementation evidence",'
        '"evidence":["No executed implementation was supplied."]}],'
        '"evidence":[]}'
    )
    assert result.status == "failed"
    assert result.results[-1].qa_verdict.verdict == "NEEDS_WORK"
    assert "Missing implementation evidence" in (
        result.results[-1].qa_verdict.findings[0].description
    )


@pytest.mark.parametrize("response", [
    "",
    "not JSON",
    '{"findings":[],"evidence":["some evidence"]}',
    '{"verdict":"UNKNOWN","findings":[],"evidence":["some evidence"]}',
    '{"verdict":"PASS","findings":[],"evidence":[]}',
])
def test_invalid_or_incomplete_qa_response_fails_closed(response):
    result = run(response)
    qa = result.results[-1]
    assert result.status == "failed"
    assert qa.status == "failed"
    assert qa.qa_verdict.verdict == "NEEDS_WORK"


def test_provider_failure_fails_closed():
    result = run(RuntimeError("QA provider unavailable"))
    assert result.status == "failed"
    assert result.results[-1].qa_verdict.verdict == "NEEDS_WORK"


def test_warning_without_critical_finding_can_pass_with_evidence():
    result = run(
        '{"verdict":"PASS","findings":['
        '{"severity":"warning","description":"Non-blocking warning",'
        '"evidence":["Warning does not violate acceptance criteria."]}],'
        '"evidence":["All critical acceptance criteria were verified."]}'
    )
    assert result.status == "completed"
    assert result.results[-1].qa_verdict.findings[0].severity == "warning"


def test_critical_finding_cannot_be_marked_pass():
    result = run(
        '{"verdict":"PASS","findings":['
        '{"severity":"critical","description":"Critical defect",'
        '"evidence":["Observed defect."]}],'
        '"evidence":["Review performed."]}'
    )
    assert result.status == "failed"
    assert result.results[-1].qa_verdict.verdict == "NEEDS_WORK"
