from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_agent_forge.tools.repository import RepositoryTools, ToolError


class RepositoryToolsTests(TestCase):
    def test_read_text_is_scoped_to_root(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            tools = RepositoryTools(root)

            self.assertEqual(tools.read_text("README.md"), "# Demo\n")
            with self.assertRaises(ToolError):
                tools.read_text("../outside.txt")

    def test_search_finds_terms(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "app.py").write_text("API_TOKEN='example'\n", encoding="utf-8")
            tools = RepositoryTools(root)

            hits = tools.search(["token"])

            self.assertEqual(hits[0][0], "app.py")
