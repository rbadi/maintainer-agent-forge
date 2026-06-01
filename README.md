# Maintainer Agent Forge

Maintainer Agent Forge is a local, read-only multi-agent workbench for
open-source maintainers.

It orchestrates specialist agents over a repository and produces an auditable
maintenance plan with evidence, proposed actions, policy decisions, and a run
journal. It is designed for maintainers who want agentic help without giving a
tool silent write access to their project.

## Why It Exists

Open-source maintainers do a lot of invisible work:

- triaging issues and pull requests
- preparing releases
- reviewing security posture
- improving contributor onboarding
- deciding which tasks are safe to automate
- documenting why maintenance decisions were made

Maintainer Agent Forge turns that work into an agent run that can be inspected,
saved, evaluated, and repeated.

## Agents

The default run uses deterministic local agents:

- Planner Agent: decomposes the maintainer mission into a task graph
- Onboarding Agent: checks contributor-facing docs and project norms
- Triage Agent: looks for templates and triage workflow signals
- Workload Agent: analyzes issue and pull request queues from JSON or GitHub
- Release Agent: checks release hygiene and recent git history
- Security Agent: checks reporting paths, dependency update config, and risky files
- Codex Readiness Agent: identifies safe places where Codex or API credits could help

No model key is required for the core workflow. The architecture is intentionally
ready for optional LLM-backed agents later, but the default behavior stays
evidence-first and reproducible.

## Install

```bash
python -m pip install .
```

## Quick Start

Run a maintainer agent review:

```bash
maintainer-agent-forge run . --mission "prepare this repo for more contributors"
```

Save Markdown and JSON:

```bash
maintainer-agent-forge run . \
  --mission "prepare a release and identify safe Codex automation" \
  --output RUN.md \
  --json-output run.json
```

Run the built-in evaluation fixtures:

```bash
maintainer-agent-forge eval examples/fixtures
```

Analyze a maintainer workload from a GitHub-style JSON export:

```bash
maintainer-agent-forge run . \
  --mission "triage maintainer queue" \
  --workload-json examples/workloads/oss-queue.json
```

Fetch open issues and pull requests directly:

```bash
maintainer-agent-forge run . \
  --mission "triage maintainer queue" \
  --github-repo owner/repo
```

Generate an approval-gated proposal pack:

```bash
maintainer-agent-forge propose . \
  --mission "prepare this repo for safer maintainer automation" \
  --output-dir proposal-pack
```

The proposal pack writes reviewable draft files, new-file diffs, and an action
manifest outside the target repository. It does not apply changes.

Proposal packs can also include draft maintainer comments and label plans for
issue/PR workload items.

## Example Output

```markdown
# Maintainer Agent Forge run

Mission: prepare a release and identify safe Codex automation

## Agent Graph

1. Planner Agent
2. Onboarding Agent
3. Triage Agent
4. Release Agent
5. Workload Agent
6. Security Agent
7. Codex Readiness Agent

## Proposed Actions

- requires_approval: create SECURITY.md
- allowed: inspect release notes
- requires_approval: draft issue templates

## Codex/API Credit Opportunities

- summarize stale issue threads
- generate release checklist drafts from merged PRs
- draft remediation plans for missing maintenance files
```

## Safety Model

Maintainer Agent Forge is read-only by default:

- agents can inspect files and git metadata
- write-like actions are represented as proposals
- every proposed action receives a policy decision
- generated reports include evidence for each finding
- run journals can be saved as JSONL for later review
- proposal packs write outside the target repository for human review

This makes it useful for agent experiments without handing the agent a blank
checkbook.

## Advanced Workflows

- [Proposal packs](docs/PROPOSAL_PACKS.md): turn approval-gated actions into draft files and diffs.
- [GitHub workloads](docs/GITHUB_WORKLOADS.md): analyze issue and pull request queues.
- [Model providers](docs/MODEL_PROVIDERS.md): optional OpenAI-compatible provider interface for future model-backed agents.
- [Agent protocol](docs/AGENT_PROTOCOL.md): the contract specialist agents implement.
- [Architecture](docs/ARCHITECTURE.md): tool, agent, policy, and reporting layers.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Project Status

This is an early-stage OSS project. The goal is to provide a serious,
auditable foundation for maintainer-focused agents rather than a one-off prompt
wrapper.

Planned next steps:

- GitHub issue and pull request ingestion
- approval-gated patch application after human review
- richer workload prioritization and draft response generation
- richer eval suite for maintainer workflows
- SARIF and GitHub Checks output

## License

MIT
