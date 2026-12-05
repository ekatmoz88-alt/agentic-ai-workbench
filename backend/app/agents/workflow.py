from uuid import uuid4

from app.agents.contracts import AgentResult, WorkflowRun, WorkflowRequest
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
        requirements = _complete(
            self.provider, self.agent_id,
            f"Analyze this task and produce requirements:\n\n{cleaned}",
            fallback,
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
        architecture = _complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nAnalyst requirements:\n{requirements}",
            fallback,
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
        plan = _complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nArchitecture:\n{architecture}",
            fallback,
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
        document = _complete(
            self.provider, self.agent_id,
            f"Task:\n{task}\n\nRequirements:\n{requirements}\n\nArchitecture:\n{architecture}",
            fallback,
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
            "Verdict: NEEDS_WORK\n\n"
            "Checks:\n- All specialist handoffs are present.\n"
            "- Implementation has not been executed or independently verified.\n\n"
            "Findings:\n- This run produced plans and documentation, not a deployed product.\n"
            "Required fixes:\n- Implement and test the proposed solution before claiming completion."
        )
        report = _complete(
            self.provider, self.agent_id,
            f"Original task:\n{task}\n\nReview all agent outputs:\n{upstream}",
            fallback,
        )
        passed = "VERDICT: PASS" in report.upper()
        return AgentResult(
            agent_id="qa",
            status="completed",
            summary=(
                "QA review completed: PASS."
                if passed
                else "QA review completed: NEEDS_WORK."
            ),
            artifacts={"qa_report": report},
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

        architecture = self.architect.run(task, analysis.artifacts["requirements"])
        results.append(architecture)

        development = self.developer.run(task, architecture.artifacts["architecture"])
        results.append(development)

        documentation = self.writer.run(
            task,
            analysis.artifacts["requirements"],
            architecture.artifacts["architecture"],
        )
        results.append(documentation)

        quality = self.qa.run(task, results)
        results.append(quality)

        status = "completed" if quality.status == "completed" else "failed"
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
