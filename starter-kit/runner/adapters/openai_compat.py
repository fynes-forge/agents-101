"""Adapter for any OpenAI-compatible /chat/completions endpoint.

base_url should include the version prefix, e.g. https://host/v1
"""

import os

import httpx

from ..protocols import ChatResponse, Message


class OpenAICompatChatClient:
    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str | None = None,
        timeout: float = 120.0,
        http_client: httpx.Client | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.http = http_client or httpx.Client(timeout=timeout)

    def chat(self, messages: list[Message], *, max_tokens: int) -> ChatResponse:
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        payload = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "max_tokens": max_tokens,
            "stream": False,
        }
        response = self.http.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise RuntimeError(f"Unexpected response: {str(data)[:200]}") from exc
        usage = data.get("usage") or {}
        return ChatResponse(
            content=content,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
        )
