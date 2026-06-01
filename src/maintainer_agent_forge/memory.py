"""JSONL run journal."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import AgentResult, AgentRun


class JsonlRunJournal:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append_agent_result(self, result: AgentResult) -> None:
        self._append({"type": "agent_result", "agent": result.agent_name, "result": asdict(result)})

    def append_run_summary(self, run: AgentRun) -> None:
        self._append(
            {
                "type": "run_summary",
                "project_name": run.project_name,
                "mission": run.mission,
                "finding_count": len(run.findings),
                "action_count": len(run.governed_actions),
            }
        )

    def _append(self, payload: dict) -> None:
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, default=str, sort_keys=True) + "\n")
