"""Security posture agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext
from .base import Agent


class SecurityAgent(Agent):
    name = "Security Agent"

    def run(self, context: RunContext) -> AgentResult:
        tools = context.tools
        security = tools.exists_any(["SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md"])
        dependabot = tools.exists_any([".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json"])
        raw_secret_hits = tools.search(["api_key=", "api_key =", "password=", "password =", "token=", "token =", "BEGIN PRIVATE KEY"], max_hits=20)
        secret_hits = [hit for hit in raw_secret_hits if not likely_fixture_or_scanner_hit(hit)]
        observations = [
            Observation("security.policy", self.name, "Security policy", path=security),
            Observation("security.dependency_updates", self.name, "Dependency update config", path=dependabot),
            Observation("security.secret_terms", self.name, "Potential secret-like terms", detail=format_hits(secret_hits), value=len(secret_hits)),
        ]
        findings: list[Finding] = []
        actions: list[ProposedAction] = []
        if not security:
            findings.append(Finding(self.name, "high", "Add vulnerability reporting path", "No SECURITY.md was found.", "Add SECURITY.md with private disclosure instructions.", ("security.policy",)))
            actions.append(ProposedAction(self.name, "create_file", "Draft SECURITY.md", "Create a security policy for maintainer review.", "SECURITY.md", ("security.policy",)))
        if not dependabot:
            findings.append(Finding(self.name, "medium", "Add dependency update automation", "No Dependabot or Renovate configuration was found.", "Add dependency update automation for supported ecosystems.", ("security.dependency_updates",)))
            actions.append(ProposedAction(self.name, "create_file", "Draft Dependabot config", "Create .github/dependabot.yml.", ".github/dependabot.yml", ("security.dependency_updates",)))
        if secret_hits:
            findings.append(Finding(self.name, "medium", "Review secret-like terms", "Secret-related terms were found in repository text.", "Review hits manually; do not paste secrets into agent prompts.", ("security.secret_terms",)))
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)


def format_hits(hits: list[tuple[str, str]]) -> str:
    return "\n".join(f"{path}: {line}" for path, line in hits[:10])


def likely_fixture_or_scanner_hit(hit: tuple[str, str]) -> bool:
    path, line = hit
    if path.startswith(("tests/", "examples/")):
        return True
    if path.endswith("agents/security.py"):
        return True
    if path.endswith("providers.py") and ("self.api_key = api_key" in line or "OPENAI_API_KEY" in line):
        return True
    if path.endswith("workload.py") and ("GITHUB_TOKEN" in line or "GH_TOKEN" in line):
        return True
    return False
