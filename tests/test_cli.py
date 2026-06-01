from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_agent_forge.cli import main


FIXTURES = Path(__file__).resolve().parents[1] / "examples" / "fixtures"


class CliTests(TestCase):
    def test_propose_command_writes_pack(self):
        with TemporaryDirectory() as temp:
            exit_code = main([
                "propose",
                str(FIXTURES / "messy-repo"),
                "--mission",
                "prepare safer maintainer automation",
                "--output-dir",
                temp,
            ])

            self.assertEqual(exit_code, 0)
            self.assertTrue((Path(temp) / "PLAN.md").exists())
