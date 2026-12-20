import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.agents.contracts import AgentResult, WorkflowRequest
from app.agents.workflow import Orchestrator
from app.main import app

client = TestClient(app)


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


def test_qa_exception_does_not_leak_raw_details() -> None:
    """Исключение QA-агента не должно попадать в qa_report в сыром виде."""
    result = run(ConnectionError("https://internal-api.example.com/v1/chat"))
    qa = result.results[-1]

    assert qa.status == "failed"
    assert qa.qa_verdict.verdict == "NEEDS_WORK"
    # Сырая строка исключения (в т.ч. внутренние URL) не попала в отчёт.
    assert "https://internal-api.example.com" not in qa.artifacts["qa_report"]
    # Сообщение исключения не утекло — только тип.
    assert "https://internal-api.example.com/v1/chat" not in qa.artifacts["qa_report"]
    # Тип исключения присутствует в безопасном описании.
    assert "QA validation failure (ConnectionError)" in qa.artifacts["qa_report"]
    # summary отражает сбой валидации/провайдера QA.
    assert qa.summary == "QA failed: provider or verdict validation error (NEEDS_WORK)."
    # final_report отражает сбой валидации QA.
    assert "QA failed" in result.final_report


def test_qa_provider_runtime_error_safe_summary() -> None:
    result = run(RuntimeError("QA provider unavailable"))
    qa = result.results[-1]

    assert result.status == "failed"
    assert qa.status == "failed"
    assert qa.qa_verdict.verdict == "NEEDS_WORK"
    assert qa.summary == "QA failed: provider or verdict validation error (NEEDS_WORK)."
    # Сырой текст исключения не утекает.
    assert "QA provider unavailable" not in qa.artifacts["qa_report"]
    assert "RuntimeError" in qa.artifacts["qa_report"]


def test_blank_task_rejected_by_contract() -> None:
    """WorkflowRequest с task, состоящим только из пробелов, вызывает ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        WorkflowRequest(task="   ")
    assert "task must not be blank" in str(exc_info.value)


def test_blank_task_rejected_by_api() -> None:
    """POST /workflows/run с task, состоящим только из пробелов, возвращает 422."""
    response = client.post("/api/v1/workflows/run", json={"task": "   "})
    assert response.status_code == 422
