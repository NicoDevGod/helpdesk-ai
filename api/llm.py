"""The language model behind a small interface, so it can be swapped (ADR-001)."""

import json
from collections.abc import Iterator
from typing import Protocol

import httpx

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


class LLM(Protocol):
    def stream(self, messages: list[dict]) -> Iterator[str]: ...


class GroqLLM:
    """Streams a chat completion from Groq's OpenAI-compatible endpoint."""

    def __init__(
        self,
        api_key: str,
        model: str,
        client: httpx.Client | None = None,
        timeout: float = 30.0,
    ):
        self._api_key = api_key
        self._model = model
        self._client = client or httpx.Client(timeout=timeout)

    def stream(self, messages: list[dict]) -> Iterator[str]:
        payload = {"model": self._model, "messages": messages, "temperature": 0.2, "stream": True}
        headers = {"Authorization": f"Bearer {self._api_key}"}
        with self._client.stream("POST", GROQ_URL, json=payload, headers=headers) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line.startswith("data: "):
                    continue
                data = line[len("data: ") :]
                if data == "[DONE]":
                    return
                choices = json.loads(data).get("choices") or [{}]
                token = choices[0].get("delta", {}).get("content")
                if token:
                    yield token
