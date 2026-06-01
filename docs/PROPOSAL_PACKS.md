# Proposal Packs

Proposal packs turn approval-gated agent actions into reviewable draft files.

The command:

```bash
maintainer-agent-forge propose . \
  --mission "prepare this repo for safer maintainer automation" \
  --output-dir proposal-pack
```

creates:

- `PLAN.md`: a human-readable review guide
- `actions.json`: a structured manifest of proposed files
- `files/`: draft files arranged in their target paths
- `patches/`: new-file diffs for maintainers who prefer patch review
- `files/workload/`: draft comments and label plans when workload data is provided

The command does not modify the target repository. It only writes to the
explicit output directory.

## Why This Matters

Agentic maintenance should be useful without being reckless. Proposal packs make
the workflow concrete:

1. Agents inspect the repository.
2. Policy marks write-like actions as `requires_approval`.
3. Proposal pack generation drafts files outside the repo.
4. A maintainer reviews, edits, and applies only what they trust.

This is the foundation for future Codex-backed patch generation while keeping
the default behavior auditable.
