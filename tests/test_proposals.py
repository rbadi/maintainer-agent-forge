from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_agent_forge.orchestrator import MaintainerAgentForge
from maintainer_agent_forge.proposals import ProposalPackBuilder, safe_join


FIXTURES = Path(__file__).resolve().parents[1] / "examples" / "fixtures"


class ProposalPackTests(TestCase):
    def test_messy_repo_generates_reviewable_pack(self):
        run = MaintainerAgentForge().run(FIXTURES / "messy-repo", mission="prepare safer maintainer automation")
        pack = ProposalPackBuilder().build(run)

        paths = {item.path for item in pack.files}

        self.assertIn("SECURITY.md", paths)
        self.assertIn(".github/workflows/tests.yml", paths)
        self.assertIn(".github/ISSUE_TEMPLATE/bug_report.md", paths)
        self.assertGreaterEqual(pack.governed_action_count, len(pack.files))

    def test_write_pack_creates_plan_files_and_diffs(self):
        run = MaintainerAgentForge().run(FIXTURES / "messy-repo", mission="prepare safer maintainer automation")
        builder = ProposalPackBuilder()
        pack = builder.build(run)
        with TemporaryDirectory() as temp:
            builder.write(pack, temp)
            root = Path(temp)

            self.assertTrue((root / "PLAN.md").exists())
            self.assertTrue((root / "actions.json").exists())
            self.assertTrue((root / "files" / "SECURITY.md").exists())
            self.assertTrue((root / "patches" / "SECURITY.md.diff").exists())

    def test_safe_join_rejects_path_escape(self):
        with TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                safe_join(Path(temp), "../escape.md")
