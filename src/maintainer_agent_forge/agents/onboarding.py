"""Contributor onboarding agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext
from .base import Agent


class OnboardingAgent(Agent):
    name = "Onboarding Agent"

    def run(self, context: RunContext) -> AgentResult:
        tools = context.tools
        checks = {
            "readme": tools.exists_any(["README.md", "README.rst", "README.txt"]),
            "license": tools.exists_any(["LICENSE", "LICENSE.md", "COPYING"]),
            "contributing": tools.exists_any(["CONTRIBUTING.md", ".github/CONTRIBUTING.md"]),
            "code_of_conduct": tools.exists_any(["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"]),
        }
        observations = [
            Observation(f"onboarding.{key}", self.name, f"{key} {'present' if path else 'missing'}", path=path)
            for key, path in checks.items()
        ]
        findings: list[Finding] = []
        actions: list[ProposedAction] = []
        for key, path in checks.items():
            if path:
                continue
            title = f"Add {key.replace('_', ' ')}"
            findings.append(
                Finding(
                    agent=self.name,
                    severity="high" if key in {"readme", "license"} else "medium",
                    title=title,
                    detail=f"The repository does not have a discoverable {key.replace('_', ' ')} file.",
                    recommendation=f"Create a concise {key.replace('_', ' ')} document for contributors and users.",
                    evidence=(f"onboarding.{key}",),
                )
            )
            actions.append(
                ProposedAction(
                    agent=self.name,
                    action_type="create_file",
                    title=title,
                    detail=f"Draft a {key.replace('_', ' ')} file.",
                    target=target_for(key),
                    evidence=(f"onboarding.{key}",),
                )
            )
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)


def target_for(key: str) -> str:
    return {
        "readme": "README.md",
        "license": "LICENSE",
        "contributing": "CONTRIBUTING.md",
        "code_of_conduct": "CODE_OF_CONDUCT.md",
    }[key]
