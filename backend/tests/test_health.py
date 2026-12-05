from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_agent_registry_endpoint() -> None:
    response = client.get("/api/v1/agents")
    assert response.status_code == 200
    agent_ids = {agent["id"] for agent in response.json()}
    assert {"analyst", "architect", "developer", "technical_writer", "qa"} <= agent_ids
