"""Регрессионные тесты изоляции сбоев агентов в рабочем процессе.

Проверяют, что сбой провайдера на любом из первых четырёх агентов не роняет
процесс необработанным исключением, а приводит к AgentResult(status="failed"),
и что Orchestrator.run останавливает пайплайн (fail-closed), не вызывая
последующих агентов на пустых артефактах.
"""

from __future__ import annotations

import unittest

from app.agents.contracts import WorkflowRequest
from app.agents.workflow import (
    AnalystAgent,
    ArchitectAgent,
    DeveloperAgent,
    Orchestrator,
    TechnicalWriterAgent,
)


class _FailingProvider:
    """Провайдер, который выбрасывает исключение на каждый вызов complete."""

    def __init__(self) -> None:
        self.call_count = 0

    def complete(self, *, system_prompt: str, user_prompt: str) -> str:
        self.call_count += 1
        raise RuntimeError("LLM provider is unavailable")


class _SelectiveFailingProvider:
    """Провайдер, который выбрасывает исключение на N-ом вызове complete."""

    def __init__(self, fail_on_call: int) -> None:
        self.fail_on_call = fail_on_call
        self.call_count = 0

    def complete(self, *, system_prompt: str, user_prompt: str) -> str:
        self.call_count += 1
        if self.call_count == self.fail_on_call:
            raise RuntimeError("LLM provider is unavailable")
        return "stub response"


class AgentFailureIsolationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.task = "Разработать REST API для управления заказами."

    def test_analyst_failure_returns_failed_run(self) -> None:
        provider = _FailingProvider()
        orchestrator = Orchestrator(provider=provider)
        run = orchestrator.run(WorkflowRequest(task=self.task))

        self.assertEqual(run.status, "failed")
        self.assertEqual(len(run.results), 1)
        result = run.results[0]
        self.assertEqual(result.agent_id, "analyst")
        self.assertEqual(result.status, "failed")
        self.assertEqual(result.artifacts, {})
        self.assertIn("failed", result.summary)
        # Вызван только Analyst, остальные 4 агента не тронуты.
        self.assertEqual(provider.call_count, 1)

    def test_developer_failure_returns_failed_run(self) -> None:
        # Analyst и Architect проходят, Developer падает на третьем вызове.
        provider = _SelectiveFailingProvider(fail_on_call=3)
        orchestrator = Orchestrator(provider=provider)
        run = orchestrator.run(WorkflowRequest(task=self.task))

        self.assertEqual(run.status, "failed")
        self.assertEqual(len(run.results), 3)

        statuses = {result.agent_id: result.status for result in run.results}
        self.assertEqual(statuses["analyst"], "completed")
        self.assertEqual(statuses["architect"], "completed")
        self.assertEqual(statuses["developer"], "failed")

        developer = next(r for r in run.results if r.agent_id == "developer")
        self.assertEqual(developer.status, "failed")
        self.assertEqual(developer.artifacts, {})

        # TechnicalWriter и QA не вызывались (вызовы не дошли до 4 и 5).
        self.assertEqual(provider.call_count, 3)


if __name__ == "__main__":
    unittest.main()
