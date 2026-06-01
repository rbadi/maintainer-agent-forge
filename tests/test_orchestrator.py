from pathlib import Path
from unittest import TestCase

from maintainer_agent_forge.orchestrator import MaintainerAgentForge


FIXTURES = Path(__file__).resolve().parents[1] / "examples" / "fixtures"


class OrchestratorTests(TestCase):
    def test_messy_repo_produces_agentic_findings_and_policy(self):
        run = MaintainerAgentForge().run(FIXTURES / "messy-repo", mission="prepare release with Codex help")

        titles = {finding.title for finding in run.findings}
        decisions = {item.decision.status for item in run.governed_actions}

        self.assertIn("Add vulnerability reporting path", titles)
        self.assertIn("Add release-gating CI", titles)
        self.assertIn("Good fit for agentic maintainer assistance", titles)
        self.assertIn("requires_approval", decisions)
        self.assertIn("allowed", decisions)
        self.assertEqual(run.graph[0], "Planner Agent")

    def test_healthy_repo_has_fewer_high_findings(self):
        run = MaintainerAgentForge().run(FIXTURES / "healthy-repo", mission="review maintainer readiness")

        high_findings = [finding for finding in run.findings if finding.severity == "high"]

        self.assertEqual(high_findings, [])
