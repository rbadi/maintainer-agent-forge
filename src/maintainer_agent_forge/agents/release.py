"""Release readiness agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext
from .base import Agent


class ReleaseAgent(Agent):
    name = "Release Agent"

    def run(self, context: RunContext) -> AgentResult:
        tools = context.tools
        changelog = tools.exists_any(["CHANGELOG.md", "RELEASES.md", "HISTORY.md", "docs/CHANGELOG.md"])
        ci_count = tools.count_any([".github/workflows"], [".github/workflows/*.yml", ".github/workflows/*.yaml"])
        test_count = tools.count_any(["tests", "test"], ["test_*.py", "*_test.py", "*.spec.ts", "*.test.js"])
        subjects = tools.git_subjects(limit=20)
        observations = [
            Observation("release.changelog", self.name, "Changelog", path=changelog),
            Observation("release.ci_count", self.name, "CI workflow count", value=ci_count),
            Observation("release.test_count", self.name, "Test signal count", value=test_count),
            Observation("release.git_subjects", self.name, "Recent git subjects", detail="\n".join(subjects[:10]), value=len(subjects)),
        ]
        findings: list[Finding] = []
        actions: list[ProposedAction] = []
        if not changelog:
            findings.append(Finding(self.name, "medium", "Add release notes", "No changelog or release history file was found.", "Add CHANGELOG.md and update it during releases.", ("release.changelog",)))
            actions.append(ProposedAction(self.name, "create_file", "Draft CHANGELOG.md", "Create an initial changelog with release sections.", "CHANGELOG.md", ("release.changelog",)))
        if ci_count == 0:
            findings.append(Finding(self.name, "high", "Add release-gating CI", "No GitHub Actions workflows were found.", "Add CI that runs tests before merge and release.", ("release.ci_count",)))
            actions.append(ProposedAction(self.name, "create_file", "Draft CI workflow", "Create a basic test workflow.", ".github/workflows/tests.yml", ("release.ci_count",)))
        if test_count == 0:
            findings.append(Finding(self.name, "high", "Add test coverage", "No obvious test files or directories were found.", "Add tests and document the release verification command.", ("release.test_count",)))
        actions.append(ProposedAction(self.name, "summarize", "Summarize recent commits", "Use recent git subjects to draft release notes.", "release-notes", ("release.git_subjects",)))
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)
