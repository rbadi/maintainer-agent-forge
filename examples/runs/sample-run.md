# Maintainer Agent Forge sample run

Mission: prepare this repo for Codex-backed maintainer automation

## What the agents do

- Planner Agent decomposes the maintainer mission.
- Onboarding Agent checks contributor-facing files.
- Triage Agent checks issue and pull request workflow signals.
- Release Agent checks release hygiene, CI, tests, and git subjects.
- Security Agent checks disclosure paths and dependency update configuration.
- Codex Readiness Agent identifies safe agentic automation opportunities.

## Safety posture

The default run is read-only. Proposed changes such as creating files, opening
issues, or publishing releases are represented as proposals and marked
`requires_approval` by policy.

## Expected use

Maintainers can paste the Markdown output into an issue, attach the JSON output
to CI artifacts, or keep the JSONL journal as an audit trail for future evals.
