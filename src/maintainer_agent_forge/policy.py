"""Policy decisions for proposed agent actions."""

from __future__ import annotations

from .models import PolicyDecision, ProposedAction

READ_ONLY_ACTIONS = {"inspect", "summarize", "report", "evaluate", "classify"}
WRITE_LIKE_ACTIONS = {"create_file", "update_file", "open_issue", "comment", "label", "push", "release"}
BLOCKED_ACTIONS = {"delete_file", "force_push", "read_secret", "exfiltrate"}


class GuardrailPolicy:
    """Conservative policy: analyze freely, require approval for mutations."""

    def decide(self, action: ProposedAction) -> PolicyDecision:
        if action.action_type in BLOCKED_ACTIONS:
            return PolicyDecision("blocked", "This action is outside the safe maintainer-agent policy.")
        if action.action_type in WRITE_LIKE_ACTIONS:
            return PolicyDecision("requires_approval", "This action would mutate project or GitHub state.")
        if action.action_type in READ_ONLY_ACTIONS:
            return PolicyDecision("allowed", "Read-only action.")
        return PolicyDecision("requires_approval", "Unknown action type; require explicit maintainer approval.")
