"""Optional model provider interfaces.

The default project does not require a model key. This module provides a small
OpenAI-compatible adapter for future model-backed agents while keeping tests and
core workflows deterministic.
"""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class DraftRequest:
    system: str
    prompt: str
    temperature: float = 0.2


@dataclass(frozen=True)
class DraftResponse:
    text: str
    provider: str


class ModelProvider(Protocol):
    def draft(self, request: DraftRequest) -> DraftResponse:
        """Generate a maintainer-facing draft."""


class DeterministicProvider:
    """Offline provider used for reproducible tests and demos."""

    def draft(self, request: DraftRequest) -> DraftResponse:
        return DraftResponse(text=f"{request.system.strip()}\n\n{request.prompt.strip()}", provider="deterministic")


class OpenAICompatibleProvider:
    """Minimal OpenAI-compatible chat completions client using only stdlib."""

    def __init__(self, api_key: str, model: str = "gpt-4.1-mini", base_url: str = "https://api.openai.com/v1"):
        if not api_key:
            raise ValueError("api_key is required")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    @classmethod
    def from_env(cls) -> "OpenAICompatibleProvider":
        return cls(
            api_key=os.environ.get("OPENAI_API_KEY", ""),
            model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
            base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        )

    def draft(self, request: DraftRequest) -> DraftResponse:
        payload = {
            "model": self.model,
            "temperature": request.temperature,
            "messages": [
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.prompt},
            ],
        }
        http_request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(http_request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
        text = body["choices"][0]["message"]["content"]
        return DraftResponse(text=text, provider=f"openai-compatible:{self.model}")
