from fastapi.testclient import TestClient

from app.agents.contracts import WorkflowRequest
from app.agents.workflow import Orchestrator
from app.main import app

client = TestClient(app)


def test_orchestrator_passes_outputs_between_agents() -> None:
    result = Orchestrator().run(
        WorkflowRequest(task="Create a small service for managing projects")
    )

    assert result.status == "completed"
    assert [item.agent_id for item in result.results] == [
        "analyst", "architect", "developer", "technical_writer", "qa"
    ]
    assert "requirements" in result.results[0].artifacts
    assert "architecture" in result.results[1].artifacts
    assert "implementation_plan" in result.results[2].artifacts
    assert "documentation" in result.results[3].artifacts
    assert "qa_report" in result.results[4].artifacts


def test_workflow_api_returns_all_agent_results() -> None:
    response = client.post(
        "/api/v1/workflows/run",
        json={"task": "Design a documentation generation workflow"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert len(payload["results"]) == 5
    assert payload["results"][-1]["agent_id"] == "qa"


def test_workflow_api_rejects_short_task() -> None:
    response = client.post("/api/v1/workflows/run", json={"task": "abc"})
    assert response.status_code == 422
