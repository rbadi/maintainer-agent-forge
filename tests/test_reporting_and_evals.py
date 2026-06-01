from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_agent_forge.evals.scenarios import evaluate_fixtures
from maintainer_agent_forge.orchestrator import MaintainerAgentForge
from maintainer_agent_forge.reporting import render_json, render_markdown

FIXTURES = Path(__file__).resolve().parents[1] / "examples" / "fixtures"


class ReportingAndEvalTests(TestCase):
    def test_markdown_and_json_render(self):
        run = MaintainerAgentForge().run(FIXTURES / "messy-repo", mission="review")

        markdown = render_markdown(run)
        payload = render_json(run)

        self.assertIn("# Maintainer Agent Forge run", markdown)
        self.assertIn("## Agent Graph", markdown)
        self.assertIn('"mission": "review"', payload)

    def test_journal_is_written(self):
        with TemporaryDirectory() as temp:
            journal = Path(temp) / "run.jsonl"
            MaintainerAgentForge().run(FIXTURES / "messy-repo", mission="review", journal_path=journal)

            lines = journal.read_text(encoding="utf-8").splitlines()

        self.assertGreaterEqual(len(lines), 2)
        self.assertIn("run_summary", lines[-1])

    def test_fixture_evals_pass(self):
        results = evaluate_fixtures(FIXTURES)

        self.assertTrue(results)
        self.assertTrue(all(result.passed for result in results))
