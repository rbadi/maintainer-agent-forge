"""Base contract for specialist agents."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import AgentResult, RunContext


class Agent(ABC):
    name = "Agent"

    @abstractmethod
    def run(self, context: RunContext) -> AgentResult:
        """Run the agent against the repository context."""
