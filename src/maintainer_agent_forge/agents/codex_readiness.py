"""Codex/API credit opportunity agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext
from .base import Agent


class CodexReadinessAgent(Agent):
    name = "Codex Readiness Agent"

    def run(self, context: RunContext) -> AgentResult:
        tools = context.tools
        files = tools.list_files(max_files=400)
        docs_count = sum(1 for path in files if path.endswith((".md", ".rst")))
        tests_count = sum(1 for path in files if "test" in path.lower())
        workflow_count = sum(1 for path in files if path.startswith(".github/workflows/"))
        observations = [
            Observation("codex.docs_count", self.name, "Documentation file count", value=docs_count),
            Observation("codex.tests_count", self.name, "Test-related file count", value=tests_count),
            Observation("codex.workflow_count", self.name, "Workflow file count", value=workflow_count),
        ]
        findings: list[Finding] = [
            Finding(
                self.name,
                "info",
                "Good fit for agentic maintainer assistance",
                "The repository can be analyzed with read-only tools and turned into approval-gated maintenance proposals.",
                "Use Codex/API credits for summaries, draft patches, release prep, and issue triage while keeping writes approval-gated.",
                ("codex.docs_count", "codex.tests_count", "codex.workflow_count"),
            )
        ]
        actions = [
            ProposedAction(self.name, "summarize", "Summarize maintainer risks", "Generate a maintainer-facing summary from agent findings.", "agent-report", ("codex.docs_count",)),
            ProposedAction(self.name, "create_file", "Draft remediation patches", "Generate candidate files for missing docs/templates without applying them.", "proposed-patches", ("codex.workflow_count",)),
            ProposedAction(self.name, "evaluate", "Run maintainer-agent evals", "Score outputs against fixture expectations before trusting automation.", "examples/fixtures", ("codex.tests_count",)),
        ]
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)
