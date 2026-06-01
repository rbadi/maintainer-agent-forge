# GitHub Workloads

Maintainer Agent Forge can analyze repository shape and an issue/PR workload in
the same run.

Use an offline JSON export:

```bash
maintainer-agent-forge run . \
  --mission "triage maintainer queue" \
  --workload-json examples/workloads/oss-queue.json
```

Or fetch open issues and pull requests from GitHub:

```bash
maintainer-agent-forge run . \
  --mission "triage maintainer queue" \
  --github-repo owner/repo
```

The GitHub fetch uses the issues API, which includes pull requests. Set
`GITHUB_TOKEN` or `GH_TOKEN` for private repositories or higher rate limits.

## Proposal Packs

Workload findings can generate approval-gated draft comments and label plans:

```bash
maintainer-agent-forge propose . \
  --mission "triage maintainer queue" \
  --workload-json examples/workloads/oss-queue.json \
  --output-dir proposal-pack
```

The output goes into the proposal directory, not the target repository.
