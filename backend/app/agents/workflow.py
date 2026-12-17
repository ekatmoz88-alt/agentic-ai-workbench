from uuid import uuid4

from app.agents.contracts import AgentResult, QAVerdict, WorkflowRun, WorkflowRequest
from app.agents.prompts import AGENT_SYSTEM_PROMPTS
from app.agents.provider import LLMProvider, build_llm_provider


def _complete(
    provider: LLMProvider | None,
    agent_id: str,
    user_prompt: str,
    fallback: str,
) -> str:
    if provider is None:
        return fallback
    return provider.complete(
        system_prompt=AGENT_SYSTEM_PROMPTS[agent_id],
        user_prompt=user_prompt,
    )


def _safe_complete(
    provider: LLMProvider | None,
    agent_id: str,
    user_prompt: str,
    fallback: str,
) -> str | None:
    """Безопасная обёртка над _complete: не выбрасывает исключений наружу.

    Возвращает текст ответа провайдера или ``None`` при любом сбое
    (сеть, таймаут, пустой или нетекстовый ответ). Позволяет агенту
    вернуть AgentResult(status="failed") вместо необработанного исключения.
    """
    if provider is None:
        return fallback
    try:
        result = provider.complete(
            system_prompt=AGENT_SYSTEM_PROMPTS[agent_id],
            user_prompt=user_prompt,
        )
    except Exception:  # noqa: BLE001 — изоляция сбоев агентов
        return None
    if not isinstance(result, str) or not result.strip():
        return None
    return result


def _failed_run(task: str, results: list[AgentResult], reason: str) -> WorkflowRun:
    """Формирует WorkflowRun со статусом failed при прерывании пайплайна."""
    report = (
        f"Workflow failed. {len(results)} agents returned results. "
        f"Stopped early because an upstream agent failed: {reason}"
    )
    return WorkflowRun(
        workflow_id=str(uuid4()),
        status="failed",
        task=task,
        results=results,
        final_report=report,
    )


class AnalystAgent:
    agent_id = "analyst"

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider

    def run(self, task: str) -> AgentResult:
        cleaned = " ".join(task.split())
        fallback = (
            f"# Goal\n{cleaned}\n\n"
            "## Requirements\n- Define inputs, outputs, and constraints.\n"
            "- Make the result testable with explicit acceptance criteria."
        )
        requirements = _safe_complete(
            self.provider, self.agent_id,
            f"Analyze this task and produce requirements:\n\n{cleaned}",
            fallback,
        )
        if requirements is None:
            return AgentResult(
                agent_id="analyst",
                status="failed",
                summary="Analyst failed: LLM provider call failed (network, timeout, or empty response).",
                artifacts={},
            )
        return AgentResult(
            agent_id="analyst",
            status="completed",
            summary="Requirements prepared by the configured agent mode.",
            artifacts={"requirements": requirements},
        )


class ArchitectAgent:
    agent_id = "architect"

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider

    def run(self, task: str, requirements: str) -> AgentResult:
        fallback = (
            "Proposed solution\n1. Validate the incoming request.\n"
            "2. Separate responsibilities into small components.\n"
            "3. Pass typed results between components.\n"
            "4. Verify the final output against acceptance criteria.\n\n"
            f"Task: {task}\n\nRequirements:\n{requirements}"
        )
        architecture = _safe_complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nAnalyst requirements:\n{requirements}",
            fallback,
        )
        if architecture is None:
            return AgentResult(
                agent_id="architect",
                status="failed",
                summary="Architect failed: LLM provider call failed (network, timeout, or empty response).",
                artifacts={},
            )
        return AgentResult(
            agent_id="architect",
            status="completed",
            summary="Architecture proposal prepared from Analyst output.",
            artifacts={"architecture": architecture},
        )


class DeveloperAgent:
    agent_id = "developer"

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider

    def run(self, task: str, architecture: str) -> AgentResult:
        fallback = (
            "Implementation plan\n- Create independently testable components.\n"
            "- Validate inputs at API boundaries.\n"
            "- Keep side effects behind explicit interfaces.\n"
            "- Add automated tests for success and failure paths.\n\n"
            f"Task: {task}\n\nArchitecture input:\n{architecture}"
        )
        plan = _safe_complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nArchitecture:\n{architecture}",
            fallback,
        )
        if plan is None:
            return AgentResult(
                agent_id="developer",
                status="failed",
                summary="Developer failed: LLM provider call failed (network, timeout, or empty response).",
                artifacts={},
            )
        return AgentResult(
            agent_id="developer",
            status="completed",
            summary="Implementation plan prepared; this agent does not execute generated code.",
            artifacts={"implementation_plan": plan},
        )


class TechnicalWriterAgent:
    agent_id = "technical_writer"

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider

    def run(self, task: str, requirements: str, architecture: str) -> AgentResult:
        fallback = (
            "# Work item\n\n"
            f"## Goal\n{task}\n\n"
            f"## Requirements\n{requirements}\n\n"
            f"## Proposed architecture\n{architecture}"
        )
        document = _safe_complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nRequirements:\n{requirements}\n\nArchitecture:\n{architecture}",
            fallback,
        )
        if document is None:
            return AgentResult(
                agent_id="technical_writer",
                status="failed",
                summary="Technical writer failed: LLM provider call failed (network, timeout, or empty response).",
                artifacts={},
            )
        return AgentResult(
            agent_id="technical_writer",
            status="completed",
            summary="Documentation prepared from upstream artifacts.",
            artifacts={"documentation": document},
        )



class QAAgent:
    agent_id = "qa"

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider

    def run(self, task: str, results: list[AgentResult]) -> AgentResult:
        upstream = "\n\n".join(
            f"## {item.agent_id}\n" + "\n".join(
                f"### {key}\n{value}" for key, value in item.artifacts.items()
            )
            for item in results
        )

        fallback = (
            '{"verdict":"NEEDS_WORK","findings":['
            '{"severity":"critical",'
            '"description":"No independent implementation verification was performed.",'
            '"evidence":[]}],"evidence":[]}'
        )

        execution_status = "completed"
        try:
            report = _complete(
                self.provider,
                self.agent_id,
                f"Original task:\n{task}\n\nReview all agent outputs:\n{upstream}",
                fallback,
            )
            verdict = QAVerdict.model_validate_json(report)
        except Exception as exc:
            # Invalid, empty, unavailable, or malformed QA output must fail closed.
            # Never leak raw exception text (internal URLs, HTTP headers, etc.).
            report = (
                f"QA validation failure ({type(exc).__name__}): "
                "QA output could not be validated; workflow rejected."
            )
            verdict = QAVerdict(
                verdict="NEEDS_WORK",
                findings=[{
                    "severity": "critical",
                    "description": "QA verdict could not be validated; workflow rejected.",
                    "evidence": [],
                }],
                evidence=[],
            )
            execution_status = "failed"

        return AgentResult(
            agent_id="qa",
            status=execution_status,
            summary=(
                "QA failed: provider or verdict validation error (NEEDS_WORK)."
                if execution_status == "failed"
                else f"QA verdict: {verdict.verdict}."
            ),
            artifacts={"qa_report": report},
            qa_verdict=verdict,
        )


class Orchestrator:
    """Runs specialist agents in a deterministic order using an optional LLM provider."""

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider if provider is not None else build_llm_provider()
        self.analyst = AnalystAgent(self.provider)
        self.architect = ArchitectAgent(self.provider)
        self.developer = DeveloperAgent(self.provider)
        self.writer = TechnicalWriterAgent(self.provider)
        self.qa = QAAgent(self.provider)

    def run(self, request: WorkflowRequest) -> WorkflowRun:
        task = request.task.strip()
        results: list[AgentResult] = []

        analysis = self.analyst.run(task)
        results.append(analysis)
        if analysis.status == "failed":
            return _failed_run(task, results, analysis.summary)

        architecture = self.architect.run(task, analysis.artifacts["requirements"])
        results.append(architecture)
        if architecture.status == "failed":
            return _failed_run(task, results, architecture.summary)

        development = self.developer.run(task, architecture.artifacts["architecture"])
        results.append(development)
        if development.status == "failed":
            return _failed_run(task, results, development.summary)

        documentation = self.writer.run(
            task,
            analysis.artifacts["requirements"],
            architecture.artifacts["architecture"],
        )
        results.append(documentation)
        if documentation.status == "failed":
            return _failed_run(task, results, documentation.summary)

        quality = self.qa.run(task, results)
        results.append(quality)

        # Agent execution status and QA quality verdict are separate concepts.
        # Missing or invalid verdicts are rejected (fail-closed).
        status = (
            "completed"
            if quality.status == "completed"
            and quality.qa_verdict is not None
            and quality.qa_verdict.verdict == "PASS"
            else "failed"
        )
        report = (
            f"Workflow {status}. {len(results)} agents returned results. "
            f"QA: {quality.summary}"
        )
        return WorkflowRun(
            workflow_id=str(uuid4()),
            status=status,
            task=task,
            results=results,
            final_report=report,
        )
