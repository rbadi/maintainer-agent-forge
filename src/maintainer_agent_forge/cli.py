"""Command-line interface."""

from __future__ import annotations

import argparse
import sys

from .evals.scenarios import evaluate_fixtures, render_eval_results
from .orchestrator import MaintainerAgentForge
from .proposals import ProposalPackBuilder
from .reporting import render_json, render_markdown
from .workload import fetch_github_workload, load_workload_json


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run local maintainer agents over an OSS repository.")
    subcommands = parser.add_subparsers(dest="command", required=True)

    run_parser = subcommands.add_parser("run", help="Run maintainer agents.")
    run_parser.add_argument("path", nargs="?", default=".", help="Repository path.")
    run_parser.add_argument("--mission", default="improve maintainer workflow", help="Maintainer mission for this run.")
    run_parser.add_argument("--output", help="Write Markdown report to this path.")
    run_parser.add_argument("--json-output", help="Write JSON report to this path.")
    run_parser.add_argument("--journal", help="Append a JSONL run journal to this path.")
    run_parser.add_argument("--workload-json", help="Analyze issues and PRs from a GitHub-style JSON export.")
    run_parser.add_argument("--github-repo", help="Fetch open issues and PRs from owner/name using the GitHub API.")
    run_parser.add_argument("--github-limit", type=int, default=100, help="Maximum GitHub workload items to fetch.")

    propose_parser = subcommands.add_parser("propose", help="Generate an approval-gated proposal pack.")
    propose_parser.add_argument("path", nargs="?", default=".", help="Repository path.")
    propose_parser.add_argument("--mission", default="improve maintainer workflow", help="Maintainer mission for this run.")
    propose_parser.add_argument("--output-dir", default="proposal-pack", help="Directory for generated draft files and diffs.")
    propose_parser.add_argument("--journal", help="Append a JSONL run journal to this path.")
    propose_parser.add_argument("--workload-json", help="Analyze issues and PRs from a GitHub-style JSON export.")
    propose_parser.add_argument("--github-repo", help="Fetch open issues and PRs from owner/name using the GitHub API.")
    propose_parser.add_argument("--github-limit", type=int, default=100, help="Maximum GitHub workload items to fetch.")

    eval_parser = subcommands.add_parser("eval", help="Run built-in fixture evaluations.")
    eval_parser.add_argument("fixtures", nargs="?", default="examples/fixtures", help="Fixture directory.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    if args.command == "eval":
        results = evaluate_fixtures(args.fixtures)
        print(render_eval_results(results), end="")
        return 0 if all(result.passed for result in results) else 1

    forge = MaintainerAgentForge()
    workload = load_workload(args)
    if args.command == "propose":
        run = forge.run(args.path, args.mission, journal_path=args.journal, workload=workload)
        builder = ProposalPackBuilder()
        pack = builder.build(run)
        builder.write(pack, args.output_dir)
        print(f"Wrote proposal pack with {len(pack.files)} files to {args.output_dir}")
        return 0

    run = forge.run(args.path, args.mission, journal_path=args.journal, workload=workload)
    markdown = render_markdown(run)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(markdown)
    else:
        print(markdown, end="")
    if args.json_output:
        with open(args.json_output, "w", encoding="utf-8") as handle:
            handle.write(render_json(run))
    return 0


def load_workload(args: argparse.Namespace):
    if getattr(args, "workload_json", None):
        return load_workload_json(args.workload_json)
    if getattr(args, "github_repo", None):
        return fetch_github_workload(args.github_repo, limit=args.github_limit)
    return None


if __name__ == "__main__":
    raise SystemExit(main())
