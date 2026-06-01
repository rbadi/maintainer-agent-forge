# Architecture

Maintainer Agent Forge has four layers:

1. Repository tools
2. Specialist agents
3. Policy decisions
4. Reporting, proposal packs, and run journals

## Repository Tools

Tools are intentionally read-only:

- list files
- read files
- search text
- inspect git log subjects

Tool output is represented as observations. Agents cite observations when they
create findings.

## Specialist Agents

Each agent receives the same run context and returns:

- findings
- proposed actions
- notes
- observations

Agents are deterministic today. A future model-backed agent can use the same
contract and still emit auditable findings.

## Policy

The policy engine classifies actions:

- `allowed`: safe read-only or documentation-only inspection
- `requires_approval`: write, publish, open issue, or network-facing actions
- `blocked`: actions that should not happen in this tool

The default CLI never applies proposed actions.

## Run Journals

Every agent result can be persisted as JSONL. This makes agent behavior
reviewable and useful for future evaluation.

## Proposal Packs

Proposal packs consume the governed action list. Actions marked
`requires_approval` and shaped like file creation proposals can be converted into
draft files and diffs under a separate output directory.

This gives maintainers a concrete artifact to review without letting an agent
modify the repository directly.
