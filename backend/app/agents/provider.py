"""Provider adapter for OpenAI-compatible chat-completions APIs.

The adapter deliberately uses httpx instead of a vendor SDK so the backend can
also work with compatible gateways and local model servers.
"""
from typing import Protocol
from urllib.parse import urlparse

import httpx

from app.core.config import settings


class LLMProvider(Protocol):
    def complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Return one assistant response as plain text."""


class OpenAICompatibleProvider:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def complete(self, *, system_prompt: str, user_prompt: str) -> str:
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.2,
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("LLM provider returned an empty response")
        return content.strip()


def build_llm_provider() -> LLMProvider | None:
    """Build a provider for a configured API or a local Ollama server.

    Ollama's local OpenAI-compatible endpoint does not require authentication.
    The placeholder token is sent because the compatible API expects a key field;
    local Ollama ignores it. Remote providers still require a real secret key.
    """
    api_key = settings.llm_api_key
    if not api_key:
        parsed = urlparse(settings.llm_base_url)
        is_local_ollama = (
            parsed.scheme == "http"
            and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
            and parsed.port == 11434
        )
        if not is_local_ollama:
            return None
        api_key = "ollama"

    return OpenAICompatibleProvider(
        api_key=api_key,
        base_url=settings.llm_base_url,
        model=settings.llm_model,
        timeout_seconds=settings.llm_timeout_seconds,
    )
