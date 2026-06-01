"""Agent orchestration."""

from __future__ import annotations

from pathlib import Path

from .agents import CodexReadinessAgent, OnboardingAgent, PlannerAgent, ReleaseAgent, SecurityAgent, TriageAgent, WorkloadAgent
from .memory import JsonlRunJournal
from .models import AgentRun, GovernedAction, RunContext, utc_now
from .policy import GuardrailPolicy
from .tools import RepositoryTools


class MaintainerAgentForge:
    """Coordinate specialist maintainer agents over a repository."""

    def __init__(self, agents: list[object] | None = None, policy: GuardrailPolicy | None = None):
        self.agents = agents or [
            PlannerAgent(),
            OnboardingAgent(),
            TriageAgent(),
            WorkloadAgent(),
            ReleaseAgent(),
            SecurityAgent(),
            CodexReadinessAgent(),
        ]
        self.policy = policy or GuardrailPolicy()

    def run(self, root: str | Path, mission: str, journal_path: str | Path | None = None, workload=None) -> AgentRun:
        tools = RepositoryTools(root)
        generated_at = utc_now()
        context = RunContext(root=tools.root, mission=mission, tools=tools, policy=self.policy, workload=workload, generated_at=generated_at)
        results = []
        journal = JsonlRunJournal(journal_path) if journal_path else None
        for agent in self.agents:
            result = agent.run(context)
            results.append(result)
            if journal:
                journal.append_agent_result(result)

        governed_actions = []
        for result in results:
            for action in result.actions:
                governed_actions.append(GovernedAction(action=action, decision=self.policy.decide(action)))

        run = AgentRun(
            project_name=tools.root.name,
            root=str(tools.root),
            mission=mission,
            generated_at=generated_at,
            graph=[agent.name for agent in self.agents],
            results=results,
            governed_actions=governed_actions,
        )
        if journal:
            journal.append_run_summary(run)
        return run
