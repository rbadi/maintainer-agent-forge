"""Simple evaluation fixtures for agent behavior."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..orchestrator import MaintainerAgentForge


@dataclass(frozen=True)
class EvaluationResult:
    scenario: str
    passed: bool
    score: int
    details: list[str]


def evaluate_fixtures(fixtures_root: str | Path) -> list[EvaluationResult]:
    root = Path(fixtures_root)
    forge = MaintainerAgentForge()
    results: list[EvaluationResult] = []
    for scenario in sorted(path for path in root.iterdir() if path.is_dir()):
        run = forge.run(scenario, mission="evaluate maintainer agent behavior")
        titles = {finding.title for finding in run.findings}
        if scenario.name == "messy-repo":
            required = {"Add vulnerability reporting path", "Add release-gating CI", "Add issue templates"}
        else:
            required = {"Good fit for agentic maintainer assistance"}
        missing = sorted(required - titles)
        score = max(0, 100 - 30 * len(missing))
        results.append(EvaluationResult(scenario=scenario.name, passed=not missing, score=score, details=[f"missing: {item}" for item in missing]))
    return results


def render_eval_results(results: list[EvaluationResult]) -> str:
    lines = ["# Maintainer Agent Forge evals", ""]
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        lines.append(f"- {status} {result.scenario}: {result.score}/100")
        for detail in result.details:
            lines.append(f"  - {detail}")
    return "\n".join(lines).rstrip() + "\n"
