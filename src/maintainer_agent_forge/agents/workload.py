"""GitHub issue and pull request workload agent."""

from __future__ import annotations

from ..models import AgentResult, Finding, Observation, ProposedAction, RunContext, WorkItem
from .base import Agent

URGENT_LABELS = {"security", "regression", "release-blocker", "critical"}
BUG_LABELS = {"bug", "defect"}
REVIEW_LABELS = {"ready for review", "ready-to-review", "needs review"}


class WorkloadAgent(Agent):
    name = "Workload Agent"

    def run(self, context: RunContext) -> AgentResult:
        workload = context.workload
        if not workload:
            return AgentResult(
                self.name,
                observations=[Observation("workload.source", self.name, "No workload snapshot provided", value=0)],
                notes=["Pass --workload-json or --github-repo to analyze issues and pull requests."],
            )

        items = list(workload.items)
        urgent = [item for item in items if label_set(item) & URGENT_LABELS]
        unassigned_active = [item for item in items if item.assignee_count == 0 and item.comments >= 2]
        review_queue = [item for item in items if item.kind == "pull_request" and not item.draft and (label_set(item) & REVIEW_LABELS or item.comments == 0)]
        observations = [
            Observation("workload.source", self.name, "Workload source", value=workload.source),
            Observation("workload.items", self.name, "Open issue and PR count", value=len(items)),
            Observation("workload.issues", self.name, "Open issue count", value=workload.issue_count),
            Observation("workload.pull_requests", self.name, "Open pull request count", value=workload.pull_request_count),
            Observation("workload.urgent", self.name, "Urgent labeled items", detail=format_items(urgent), value=len(urgent)),
            Observation("workload.unassigned_active", self.name, "Active unassigned threads", detail=format_items(unassigned_active), value=len(unassigned_active)),
            Observation("workload.review_queue", self.name, "Pull requests likely needing review", detail=format_items(review_queue), value=len(review_queue)),
        ]
        observations.extend(
            Observation(f"workload.item.{item.number}", self.name, f"{item.kind} #{item.number}", detail=item.title, path=item.url or None, value=", ".join(item.labels))
            for item in items[:25]
        )
        findings: list[Finding] = []
        actions: list[ProposedAction] = []
        if urgent:
            findings.append(
                Finding(
                    self.name,
                    "high",
                    "Security or release-sensitive workload needs review",
                    f"{len(urgent)} open item(s) carry security, regression, critical, or release-blocker labels.",
                    "Review urgent items first and document owner, next step, and expected response time.",
                    ("workload.urgent",),
                )
            )
            actions.append(comment_action(self.name, urgent[0], "Draft maintainer response for urgent workload", "Acknowledge impact, ask for reproduction details, and assign an owner."))
        if unassigned_active:
            findings.append(
                Finding(
                    self.name,
                    "medium",
                    "Active unassigned threads need triage",
                    f"{len(unassigned_active)} active open item(s) have comments but no assignee.",
                    "Assign owners or add triage labels so contributors know the maintainer path.",
                    ("workload.unassigned_active",),
                )
            )
            actions.append(label_action(self.name, unassigned_active[0], "needs-triage"))
        if review_queue:
            findings.append(
                Finding(
                    self.name,
                    "medium",
                    "Pull request review queue is building",
                    f"{len(review_queue)} pull request(s) appear ready for maintainer review.",
                    "Review small PRs first, request changes where needed, and summarize blockers.",
                    ("workload.review_queue",),
                )
            )
            actions.append(comment_action(self.name, review_queue[0], "Draft PR review queue response", "Thank the contributor and describe the review checklist."))
        if items:
            actions.append(ProposedAction(self.name, "summarize", "Summarize workload queue", "Create a maintainer-facing issue/PR queue summary.", "workload-summary", ("workload.items",)))
        return AgentResult(self.name, findings=findings, actions=actions, observations=observations)


def label_set(item: WorkItem) -> set[str]:
    return {label.lower() for label in item.labels}


def format_items(items: list[WorkItem]) -> str:
    return "\n".join(f"#{item.number} {item.kind}: {item.title}" for item in items[:10])


def comment_action(agent: str, item: WorkItem, title: str, detail: str) -> ProposedAction:
    return ProposedAction(agent, "comment", title, detail, item_ref(item), (f"workload.item.{item.number}",))


def label_action(agent: str, item: WorkItem, label: str) -> ProposedAction:
    return ProposedAction(agent, "label", f"Suggest `{label}` label", f"Apply `{label}` after maintainer review.", item_ref(item), (f"workload.item.{item.number}",))


def item_ref(item: WorkItem) -> str:
    return item.url or f"#{item.number}"
