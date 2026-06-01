"""Planner agent."""

from __future__ import annotations

from ..models import AgentResult, Observation, ProposedAction, RunContext
from .base import Agent


class PlannerAgent(Agent):
    name = "Planner Agent"

    def run(self, context: RunContext) -> AgentResult:
        terms = [word.strip(".,").lower() for word in context.mission.split() if len(word) > 3]
        focus = sorted(set(terms) & {"release", "security", "contributors", "triage", "codex", "automation", "issues"})
        notes = [
            "Build a read-only evidence pass before proposing maintenance changes.",
            "Route findings through specialist agents and policy decisions.",
        ]
        observations = [
            Observation(
                key="planner.mission",
                source=self.name,
                summary="Mission captured",
                detail=context.mission,
                value=", ".join(focus) if focus else "general-maintenance",
            )
        ]
        actions = [
            ProposedAction(
                agent=self.name,
                action_type="evaluate",
                title="Run specialist maintainer agents",
                detail="Execute onboarding, triage, release, security, and Codex-readiness agents.",
                target=str(context.root),
                evidence=("planner.mission",),
            )
        ]
        return AgentResult(agent_name=self.name, observations=observations, actions=actions, notes=notes)
