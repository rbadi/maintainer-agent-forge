from unittest import TestCase

from maintainer_agent_forge.providers import DeterministicProvider, DraftRequest, OpenAICompatibleProvider


class ProviderTests(TestCase):
    def test_deterministic_provider_returns_reproducible_text(self):
        response = DeterministicProvider().draft(DraftRequest(system="You are helpful.", prompt="Draft a SECURITY.md"))

        self.assertEqual(response.provider, "deterministic")
        self.assertIn("Draft a SECURITY.md", response.text)

    def test_openai_provider_requires_key(self):
        with self.assertRaises(ValueError):
            OpenAICompatibleProvider(api_key="")

    def test_openai_provider_records_model_and_base_url(self):
        provider = OpenAICompatibleProvider(api_key="test-key", model="test-model", base_url="https://example.test/v1/")

        self.assertEqual(provider.model, "test-model")
        self.assertEqual(provider.base_url, "https://example.test/v1")
