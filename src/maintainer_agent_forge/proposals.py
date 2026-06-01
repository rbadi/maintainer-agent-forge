"""Approval-gated proposal pack generation."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from .models import AgentRun, GovernedAction


@dataclass(frozen=True)
class ProposedFile:
    path: str
    content: str
    source_action: str
    reason: str


@dataclass(frozen=True)
class ProposalPack:
    project_name: str
    mission: str
    files: list[ProposedFile]
    governed_action_count: int


class ProposalPackBuilder:
    """Turn policy-gated actions into files maintainers can review."""

    def build(self, run: AgentRun) -> ProposalPack:
        files: list[ProposedFile] = []
        for governed in run.governed_actions:
            if governed.decision.status != "requires_approval":
                continue
            files.extend(files_for_action(governed))

        if not files:
            files.append(
                ProposedFile(
                    path="NEXT_STEPS.md",
                    content=next_steps(run),
                    source_action="No required file proposals",
                    reason="The agent run did not find missing files that need approval-gated drafts.",
                )
            )
        return ProposalPack(run.project_name, run.mission, dedupe(files), len(run.governed_actions))

    def write(self, pack: ProposalPack, output_dir: str | Path) -> None:
        root = Path(output_dir)
        files_root = root / "files"
        patches_root = root / "patches"
        root.mkdir(parents=True, exist_ok=True)
        files_root.mkdir(parents=True, exist_ok=True)
        patches_root.mkdir(parents=True, exist_ok=True)

        (root / "PLAN.md").write_text(render_plan(pack), encoding="utf-8")
        (root / "actions.json").write_text(json.dumps(asdict(pack), indent=2), encoding="utf-8")
        for proposed in pack.files:
            destination = safe_join(files_root, proposed.path)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(proposed.content, encoding="utf-8")
            patch_path = patches_root / f"{slugify(proposed.path)}.diff"
            patch_path.write_text(render_new_file_diff(proposed), encoding="utf-8")


def files_for_action(governed: GovernedAction) -> list[ProposedFile]:
    action = governed.action
    target = normalize_target(action.target)
    if action.action_type == "comment":
        return [file(f"workload/comments/{slugify(target)}.md", comment_template(action.title, action.detail, action.target), action.title, action.detail)]
    if action.action_type == "label":
        return [file(f"workload/labels/{slugify(target)}.md", label_template(action.title, action.detail, action.target), action.title, action.detail)]
    if action.action_type != "create_file":
        return [file(f"actions/{slugify(action.title)}.md", generic_template(action.title, action.detail), action.title, action.detail)]
    if target == "SECURITY.md":
        return [file("SECURITY.md", security_template(), action.title, action.detail)]
    if target == "CONTRIBUTING.md":
        return [file("CONTRIBUTING.md", contributing_template(), action.title, action.detail)]
    if target == "CODE_OF_CONDUCT.md":
        return [file("CODE_OF_CONDUCT.md", conduct_template(), action.title, action.detail)]
    if target == "README.md":
        return [file("README.md", readme_template(), action.title, action.detail)]
    if target == "CHANGELOG.md":
        return [file("CHANGELOG.md", changelog_template(), action.title, action.detail)]
    if target == ".github/PULL_REQUEST_TEMPLATE.md":
        return [file(target, pr_template(), action.title, action.detail)]
    if target == ".github/workflows/tests.yml":
        return [file(target, workflow_template(), action.title, action.detail)]
    if target in {".github/ISSUE_TEMPLATE", ".github/ISSUE_TEMPLATE/"}:
        return [
            file(".github/ISSUE_TEMPLATE/bug_report.md", bug_template(), action.title, action.detail),
            file(".github/ISSUE_TEMPLATE/feature_request.md", feature_template(), action.title, action.detail),
        ]
    if target == "docs/labels.md":
        return [file(target, labels_template(), action.title, action.detail)]
    if target == ".github/dependabot.yml":
        return [file(target, dependabot_template(), action.title, action.detail)]
    if target == "proposed-patches":
        return [file("NEXT_STEPS.md", next_steps_for_action(action.title), action.title, action.detail)]
    return [file(target or "NEXT_STEPS.md", generic_template(action.title, action.detail), action.title, action.detail)]


def file(path: str, content: str, source_action: str, reason: str) -> ProposedFile:
    return ProposedFile(path=path, content=content.rstrip() + "\n", source_action=source_action, reason=reason)


def dedupe(files: list[ProposedFile]) -> list[ProposedFile]:
    seen: set[str] = set()
    unique: list[ProposedFile] = []
    for item in files:
        if item.path in seen:
            continue
        unique.append(item)
        seen.add(item.path)
    return unique


def normalize_target(target: str) -> str:
    return target.strip().replace("\\", "/").strip("/")


def safe_join(root: Path, relative: str) -> Path:
    destination = (root / normalize_target(relative)).resolve()
    root_resolved = root.resolve()
    if root_resolved != destination and root_resolved not in destination.parents:
        raise ValueError(f"proposal path escapes output directory: {relative}")
    return destination


def render_plan(pack: ProposalPack) -> str:
    lines = [
        f"# Proposal pack for {pack.project_name}",
        "",
        f"Mission: {pack.mission}",
        "",
        "These files are drafts. Review them before copying anything into the target repository.",
        "",
        "## Proposed Files",
        "",
    ]
    for proposed in pack.files:
        lines.append(f"- `{proposed.path}`")
        lines.append(f"  - Source action: {proposed.source_action}")
        lines.append(f"  - Reason: {proposed.reason}")
    return "\n".join(lines).rstrip() + "\n"


def render_new_file_diff(proposed: ProposedFile) -> str:
    lines = [
        f"diff --git a/{proposed.path} b/{proposed.path}",
        "new file mode 100644",
        "index 0000000..0000000",
        "--- /dev/null",
        f"+++ b/{proposed.path}",
    ]
    lines.extend(f"+{line}" for line in proposed.content.splitlines())
    return "\n".join(lines).rstrip() + "\n"


def slugify(path: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", path).strip("-") or "proposal"


def security_template() -> str:
    return """# Security Policy

## Reporting a Vulnerability

Please do not open public issues for security reports.

Send a private report to the maintainer with:

- affected version or commit
- reproduction steps
- expected impact
- any suggested mitigation

The maintainer should acknowledge reports within 7 days.

## Supported Versions

The latest release and the default branch receive security fixes.
"""


def contributing_template() -> str:
    return """# Contributing

Thanks for helping improve this project.

## Local Setup

Document setup commands here.

## Tests

Document the command maintainers expect contributors to run before opening a PR.

## Pull Requests

Please keep changes focused, include tests when practical, and describe user-visible behavior changes.
"""


def conduct_template() -> str:
    return """# Code of Conduct

Project spaces should be respectful, constructive, and useful to maintainers and contributors.

Harassment, personal attacks, and intentionally disruptive behavior are not welcome.
Reports can be sent to the project maintainer.
"""


def readme_template() -> str:
    return """# Project Name

Briefly explain what the project does and who it is for.

## Install

```bash
# add install command
```

## Usage

```bash
# add usage command
```

## Development

Document local setup and test commands.

## License

Add license information.
"""


def changelog_template() -> str:
    return """# Changelog

## Unreleased

- Initial release notes go here.
"""


def pr_template() -> str:
    return """## Summary

What changed and why?

## Tests

- [ ] Tests were added or updated when practical
- [ ] Documentation was updated if behavior changed
- [ ] Maintainer-facing risks are noted
"""


def workflow_template() -> str:
    return """name: Tests

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m unittest discover -s tests
"""


def bug_template() -> str:
    return """---
name: Bug report
about: Report a reproducible problem
title: "[Bug]: "
labels: bug
---

## What happened?

## Expected behavior

## Reproduction steps

## Environment
"""


def feature_template() -> str:
    return """---
name: Feature request
about: Suggest an improvement
title: "[Feature]: "
labels: enhancement
---

## Maintainer or user problem

## Proposed behavior

## Alternatives considered
"""


def labels_template() -> str:
    return """# Label Taxonomy

- `bug`: confirmed defect
- `enhancement`: requested improvement
- `documentation`: docs-only work
- `good first issue`: small, well-scoped contribution
- `needs-triage`: needs maintainer review
- `security`: security-sensitive work
"""


def dependabot_template() -> str:
    return """version: 2
updates:
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
"""


def generic_template(title: str, detail: str) -> str:
    return f"""# {title}

{detail}

Review this draft before applying it to the repository.
"""


def next_steps_for_action(title: str) -> str:
    return f"""# Proposal Next Steps

The agent proposed: {title}

Review the run report, choose the drafts worth applying, and copy them into a branch manually.
"""


def next_steps(run: AgentRun) -> str:
    return f"""# Next Steps

Project: {run.project_name}
Mission: {run.mission}

No approval-gated file drafts were generated. Review the run report for read-only recommendations and future automation opportunities.
"""


def comment_template(title: str, detail: str, target: str) -> str:
    return f"""# Draft Maintainer Comment

Target: {target}
Action: {title}

## Intent

{detail}

## Draft

Thanks for the report. I am reviewing this as part of the maintainer queue.

Next steps:

- confirm the current behavior and expected behavior
- check whether this affects a released version
- identify an owner or label for follow-up
- share an update when there is a clear path forward

Please adjust this draft before posting it.
"""


def label_template(title: str, detail: str, target: str) -> str:
    return f"""# Draft Label Plan

Target: {target}
Action: {title}

{detail}

Review the issue or pull request before applying labels.
"""
