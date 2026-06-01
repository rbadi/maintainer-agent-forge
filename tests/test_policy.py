from unittest import TestCase

from maintainer_agent_forge.models import ProposedAction
from maintainer_agent_forge.policy import GuardrailPolicy


class PolicyTests(TestCase):
    def test_write_action_requires_approval(self):
        action = ProposedAction("agent", "create_file", "Create SECURITY.md", "draft", "SECURITY.md")

        decision = GuardrailPolicy().decide(action)

        self.assertEqual(decision.status, "requires_approval")

    def test_read_action_is_allowed(self):
        action = ProposedAction("agent", "summarize", "Summarize", "read-only", "report")

        decision = GuardrailPolicy().decide(action)

        self.assertEqual(decision.status, "allowed")

    def test_dangerous_action_is_blocked(self):
        action = ProposedAction("agent", "force_push", "Force push", "danger", "main")

        decision = GuardrailPolicy().decide(action)

        self.assertEqual(decision.status, "blocked")
