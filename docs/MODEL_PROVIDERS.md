# Model Providers

Maintainer Agent Forge does not require a model key for its default workflow.
The core agents are deterministic so reports, tests, and evaluations are
reproducible.

The project includes a small provider interface for future model-backed agents:

- `DeterministicProvider`: offline provider for tests and demos
- `OpenAICompatibleProvider`: stdlib-only chat-completions client

Example:

```python
from maintainer_agent_forge.providers import DraftRequest, OpenAICompatibleProvider

provider = OpenAICompatibleProvider.from_env()
response = provider.draft(
    DraftRequest(
        system="You draft concise maintainer patches.",
        prompt="Draft a SECURITY.md for a small Python CLI.",
    )
)
print(response.text)
```

Environment variables:

- `OPENAI_API_KEY`
- `OPENAI_MODEL` defaults to `gpt-4.1-mini`
- `OPENAI_BASE_URL` defaults to `https://api.openai.com/v1`

Model-backed behavior should still emit evidence, proposed actions, and policy
decisions. The provider is intentionally separate from the default agents so
maintainers can run the tool without network access.
