"""Issue and pull request triage agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext
from .base import Agent


class TriageAgent(Agent):
    name = "Triage Agent"

    def run(self, context: RunContext) -> AgentResult:
        tools = context.tools
        issue_templates = tools.count_any([".github/ISSUE_TEMPLATE.md"], [".github/ISSUE_TEMPLATE/*.md", ".github/ISSUE_TEMPLATE/*.yml"])
        pr_template = tools.count_any([".github/PULL_REQUEST_TEMPLATE.md"], [".github/PULL_REQUEST_TEMPLATE/*.md"])
        labels_doc = tools.exists_any([".github/labels.yml", ".github/labels.yaml", "docs/labels.md"])
        observations = [
            Observation("triage.issue_templates", self.name, "Issue template count", value=issue_templates),
            Observation("triage.pr_template", self.name, "Pull request template count", value=pr_template),
            Observation("triage.labels_doc", self.name, "Labels documentation", path=labels_doc),
        ]
        findings: list[Finding] = []
        actions: list[ProposedAction] = []
        if issue_templates == 0:
            findings.append(
                Finding(
                    self.name,
                    "medium",
                    "Add issue templates",
                    "Issue templates reduce back-and-forth by collecting reproduction details up front.",
                    "Add bug and feature request templates under .github/ISSUE_TEMPLATE.",
                    ("triage.issue_templates",),
                )
            )
            actions.append(ProposedAction(self.name, "create_file", "Draft issue templates", "Create bug and feature templates.", ".github/ISSUE_TEMPLATE", ("triage.issue_templates",)))
        if pr_template == 0:
            findings.append(
                Finding(
                    self.name,
                    "medium",
                    "Add a pull request template",
                    "PR templates make review expectations explicit.",
                    "Add a short PR template with tests, docs, and release-note prompts.",
                    ("triage.pr_template",),
                )
            )
            actions.append(ProposedAction(self.name, "create_file", "Draft PR template", "Create .github/PULL_REQUEST_TEMPLATE.md.", ".github/PULL_REQUEST_TEMPLATE.md", ("triage.pr_template",)))
        if not labels_doc:
            actions.append(ProposedAction(self.name, "create_file", "Document triage labels", "Draft a small label taxonomy for maintainer review.", "docs/labels.md", ("triage.labels_doc",)))
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)
