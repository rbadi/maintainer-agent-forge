"""Run renderers."""

from __future__ import annotations

import json
from dataclasses import asdict

from .models import AgentRun

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def render_markdown(run: AgentRun) -> str:
    lines = [
        "# Maintainer Agent Forge run",
        "",
        f"Project: `{run.project_name}`",
        f"Mission: {run.mission}",
        f"Generated: {run.generated_at.isoformat()}",
        f"Repository path: `{run.root}`",
        "",
        "## Agent Graph",
        "",
    ]
    for index, agent in enumerate(run.graph, start=1):
        lines.append(f"{index}. {agent}")

    findings = sorted(run.findings, key=lambda item: (SEVERITY_ORDER[item.severity], item.agent, item.title))
    lines.extend(["", "## Findings", ""])
    if findings:
        for finding in findings:
            lines.append(f"- {finding.severity.title()}: {finding.title}")
            lines.append(f"  - Agent: {finding.agent}")
            lines.append(f"  - Why: {finding.detail}")
            lines.append(f"  - Recommendation: {finding.recommendation}")
            lines.append(f"  - Evidence: {', '.join(finding.evidence) if finding.evidence else 'none'}")
    else:
        lines.append("No findings.")

    lines.extend(["", "## Proposed Actions", ""])
    for governed in run.governed_actions:
        action = governed.action
        lines.append(f"- {governed.decision.status}: {action.title}")
        lines.append(f"  - Agent: {action.agent}")
        lines.append(f"  - Type: {action.action_type}")
        lines.append(f"  - Target: `{action.target}`")
        lines.append(f"  - Detail: {action.detail}")
        lines.append(f"  - Policy: {governed.decision.reason}")

    lines.extend(["", "## Observations", ""])
    for observation in run.observations:
        location = f" (`{observation.path}`)" if observation.path else ""
        value = f" value={observation.value}" if observation.value is not None else ""
        lines.append(f"- {observation.key}: {observation.summary}{location}{value}")
        if observation.detail:
            lines.append(f"  - {one_line(observation.detail)}")
    return "\n".join(lines).rstrip() + "\n"


def render_json(run: AgentRun) -> str:
    return json.dumps(asdict(run), default=str, indent=2) + "\n"


def one_line(value: str) -> str:
    return " / ".join(line.strip() for line in value.splitlines() if line.strip())[:300]
