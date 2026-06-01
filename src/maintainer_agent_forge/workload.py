"""GitHub issue and pull request workload ingestion."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .models import WorkItem, WorkloadSnapshot


class WorkloadError(RuntimeError):
    """Raised when workload data cannot be loaded."""


def load_workload_json(path: str | Path) -> WorkloadSnapshot:
    source = str(path)
    with Path(path).open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return parse_workload_payload(payload, source=source)


def fetch_github_workload(repository: str, token: str | None = None, limit: int = 100) -> WorkloadSnapshot:
    if "/" not in repository:
        raise WorkloadError("repository must look like owner/name")
    token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    per_page = max(1, min(limit, 100))
    query = urllib.parse.urlencode({"state": "open", "sort": "updated", "direction": "desc", "per_page": per_page})
    url = f"https://api.github.com/repos/{repository}/issues?{query}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "maintainer-agent-forge",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise WorkloadError(f"GitHub API returned {error.code}: {detail}") from error
    except urllib.error.URLError as error:
        raise WorkloadError(f"Could not reach GitHub: {error.reason}") from error
    return parse_workload_payload(payload, source=f"github:{repository}")


def parse_workload_payload(payload: Any, source: str) -> WorkloadSnapshot:
    if isinstance(payload, dict):
        payload = payload.get("items", payload.get("data", payload))
    if not isinstance(payload, list):
        raise WorkloadError("workload JSON must be a list or an object with an 'items' list")
    items = tuple(parse_item(item) for item in payload if isinstance(item, dict))
    return WorkloadSnapshot(source=source, items=items)


def parse_item(payload: dict[str, Any]) -> WorkItem:
    labels = tuple(label_name(label) for label in payload.get("labels", []) if label_name(label))
    kind = "pull_request" if payload.get("pull_request") or payload.get("kind") == "pull_request" else "issue"
    assignees = payload.get("assignees", [])
    return WorkItem(
        number=int(payload.get("number", 0)),
        title=str(payload.get("title", "")).strip(),
        url=str(payload.get("html_url") or payload.get("url") or ""),
        kind=kind,
        author=str((payload.get("user") or {}).get("login") or payload.get("author") or "unknown"),
        labels=labels,
        updated_at=str(payload.get("updated_at", "")),
        comments=int(payload.get("comments", 0) or 0),
        assignee_count=len(assignees or []),
        draft=bool(payload.get("draft", False)),
    )


def label_name(label: Any) -> str:
    if isinstance(label, str):
        return label
    if isinstance(label, dict):
        return str(label.get("name", ""))
    return ""
