"""Shared data models for Maintainer Agent Forge."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

Severity = Literal["critical", "high", "medium", "low", "info"]
PolicyStatus = Literal["allowed", "requires_approval", "blocked"]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Observation:
    key: str
    source: str
    summary: str
    detail: str = ""
    path: str | None = None
    value: int | str | None = None


@dataclass(frozen=True)
class Finding:
    agent: str
    severity: Severity
    title: str
    detail: str
    recommendation: str
    evidence: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProposedAction:
    agent: str
    action_type: str
    title: str
    detail: str
    target: str
    evidence: tuple[str, ...] = ()


@dataclass(frozen=True)
class PolicyDecision:
    status: PolicyStatus
    reason: str


@dataclass(frozen=True)
class GovernedAction:
    action: ProposedAction
    decision: PolicyDecision


@dataclass(frozen=True)
class WorkItem:
    number: int
    title: str
    url: str
    kind: Literal["issue", "pull_request"]
    author: str = "unknown"
    labels: tuple[str, ...] = ()
    updated_at: str = ""
    comments: int = 0
    assignee_count: int = 0
    draft: bool = False


@dataclass(frozen=True)
class WorkloadSnapshot:
    source: str
    items: tuple[WorkItem, ...] = ()

    @property
    def issue_count(self) -> int:
        return sum(1 for item in self.items if item.kind == "issue")

    @property
    def pull_request_count(self) -> int:
        return sum(1 for item in self.items if item.kind == "pull_request")


@dataclass
class AgentResult:
    agent_name: str
    findings: list[Finding] = field(default_factory=list)
    actions: list[ProposedAction] = field(default_factory=list)
    observations: list[Observation] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class RunContext:
    root: Path
    mission: str
    tools: object
    policy: object
    workload: WorkloadSnapshot | None = None
    generated_at: datetime = field(default_factory=utc_now)


@dataclass
class AgentRun:
    project_name: str
    root: str
    mission: str
    generated_at: datetime
    graph: list[str]
    results: list[AgentResult]
    governed_actions: list[GovernedAction]

    @property
    def findings(self) -> list[Finding]:
        all_findings: list[Finding] = []
        for result in self.results:
            all_findings.extend(result.findings)
        return all_findings

    @property
    def observations(self) -> list[Observation]:
        all_observations: list[Observation] = []
        for result in self.results:
            all_observations.extend(result.observations)
        return all_observations
