from uuid import uuid4

from app.agents.contracts import AgentResult, WorkflowRun, WorkflowRequest


class AnalystAgent:
    agent_id = "analyst"

    def run(self, task: str) -> AgentResult:
        cleaned = " ".join(task.split())
        requirements = [
            f"Understand the requested outcome: {cleaned}",
            "Define inputs, expected outputs, and constraints.",
            "Make the result testable with explicit acceptance criteria.",
        ]
        return AgentResult(
            agent_id="analyst",
            status="completed",
            summary="The request has been converted into an initial requirement set.",
            artifacts={"requirements": "\n".join(f"- {item}" for item in requirements)},
        )


class ArchitectAgent:
    agent_id = "architect"

    def run(self, task: str, requirements: str) -> AgentResult:
        design = (
            "Proposed solution\n"
            "1. Validate the incoming request.\n"
            "2. Separate responsibilities into small components.\n"
            "3. Pass typed results between components.\n"
            "4. Verify the final output against acceptance criteria.\n\n"
            f"Task: {task}\n\nBased on requirements:\n{requirements}"
        )
        return AgentResult(
            agent_id="architect",
            status="completed",
            summary="A high-level solution structure has been prepared.",
            artifacts={"architecture": design},
        )


class DeveloperAgent:
    agent_id = "developer"

    def run(self, task: str, architecture: str) -> AgentResult:
        plan = (
            "Implementation plan\n"
            "- Create the smallest independently testable components.\n"
            "- Validate inputs at the API boundary.\n"
            "- Keep side effects behind explicit interfaces.\n"
            "- Add automated tests for success and failure paths.\n\n"
            f"Task: {task}\n\nArchitecture input:\n{architecture}"
        )
        return AgentResult(
            agent_id="developer",
            status="completed",
            summary="An implementation plan has been produced; no code was executed.",
            artifacts={"implementation_plan": plan},
        )


class TechnicalWriterAgent:
    agent_id = "technical_writer"

    def run(self, task: str, requirements: str, architecture: str) -> AgentResult:
        document = (
            "# Work item\n\n"
            f"## Goal\n{task}\n\n"
            f"## Requirements\n{requirements}\n\n"
            f"## Proposed architecture\n{architecture}"
        )
        return AgentResult(
            agent_id="technical_writer",
            status="completed",
            summary="A Markdown handoff document has been generated from upstream results.",
            artifacts={"documentation": document},
        )


class QAAgent:
    agent_id = "qa"

    def run(self, task: str, results: list[AgentResult]) -> AgentResult:
        required = {"analyst", "architect", "developer", "technical_writer"}
        completed = {item.agent_id for item in results if item.status == "completed"}
        missing = sorted(required - completed)
        checks = [
            f"Original task is present: {'PASS' if bool(task.strip()) else 'FAIL'}",
            f"All upstream agents completed: {'PASS' if not missing else 'FAIL'}",
        ]
        passed = bool(task.strip()) and not missing
        checks.append(f"Overall workflow validation: {'PASS' if passed else 'FAIL'}")
        return AgentResult(
            agent_id="qa",
            status="completed" if passed else "failed",
            summary="All workflow handoffs are present." if passed else f"Missing agent results: {missing}",
            artifacts={"qa_report": "\n".join(checks)},
        )


class Orchestrator:
    """Runs specialist agents in a deterministic, explicitly ordered workflow."""

    def __init__(self) -> None:
        self.analyst = AnalystAgent()
        self.architect = ArchitectAgent()
        self.developer = DeveloperAgent()
        self.writer = TechnicalWriterAgent()
        self.qa = QAAgent()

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
            f"Workflow {status}. "
            f"{len(results)} agents returned results. "
            f"QA: {quality.summary}"
        )
        return WorkflowRun(
            workflow_id=str(uuid4()),
            status=status,
            task=task,
            results=results,
            final_report=report,
        )
