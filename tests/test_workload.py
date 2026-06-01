from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_agent_forge.orchestrator import MaintainerAgentForge
from maintainer_agent_forge.proposals import ProposalPackBuilder
from maintainer_agent_forge.workload import load_workload_json


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "examples" / "fixtures"
WORKLOAD = ROOT / "examples" / "workloads" / "oss-queue.json"


class WorkloadTests(TestCase):
    def test_loads_github_style_workload(self):
        snapshot = load_workload_json(WORKLOAD)

        self.assertEqual(len(snapshot.items), 3)
        self.assertEqual(snapshot.issue_count, 2)
        self.assertEqual(snapshot.pull_request_count, 1)
        self.assertEqual(snapshot.items[2].kind, "pull_request")

    def test_workload_agent_creates_findings_and_actions(self):
        run = MaintainerAgentForge().run(
            FIXTURES / "healthy-repo",
            mission="triage maintainer queue",
            workload=load_workload_json(WORKLOAD),
        )
        titles = {finding.title for finding in run.findings}
        action_types = {governed.action.action_type for governed in run.governed_actions}

        self.assertIn("Security or release-sensitive workload needs review", titles)
        self.assertIn("Active unassigned threads need triage", titles)
        self.assertIn("Pull request review queue is building", titles)
        self.assertIn("comment", action_types)
        self.assertIn("label", action_types)

    def test_proposal_pack_includes_workload_drafts(self):
        run = MaintainerAgentForge().run(
            FIXTURES / "healthy-repo",
            mission="triage maintainer queue",
            workload=load_workload_json(WORKLOAD),
        )
        pack = ProposalPackBuilder().build(run)
        paths = {item.path for item in pack.files}

        self.assertTrue(any(path.startswith("workload/comments/") for path in paths))
        self.assertTrue(any(path.startswith("workload/labels/") for path in paths))

    def test_cli_can_use_workload_json_for_proposals(self):
        from maintainer_agent_forge.cli import main

        with TemporaryDirectory() as temp:
            exit_code = main([
                "propose",
                str(FIXTURES / "healthy-repo"),
                "--mission",
                "triage maintainer queue",
                "--workload-json",
                str(WORKLOAD),
                "--output-dir",
                temp,
            ])

            self.assertEqual(exit_code, 0)
            self.assertTrue((Path(temp) / "files" / "workload").exists())
