"""Ollama /api/chat adapter."""

import os

import httpx

from ..protocols import ChatResponse, Message


class OllamaChatClient:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = 120.0,
        http_client: httpx.Client | None = None,
    ):
        self.base_url = (base_url or os.getenv("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
        self.timeout = timeout
        self.http = http_client or httpx.Client(timeout=timeout)

    def chat(self, messages: list[Message], *, max_tokens: int) -> ChatResponse:
        payload = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "stream": False,
            "options": {"num_predict": max_tokens},
        }
        response = self.http.post(f"{self.base_url}/api/chat", json=payload)
        response.raise_for_status()
        data = response.json()
        try:
            content = data["message"]["content"]
        except KeyError as exc:
            raise RuntimeError(f"Unexpected Ollama response: {str(data)[:200]}") from exc

        # Ollama can omit prompt_eval_count when it reuses a cached prompt.
        prompt, completion = data.get("prompt_eval_count"), data.get("eval_count")
        total = prompt + completion if prompt is not None and completion is not None else None
        return ChatResponse(
            content=content, prompt_tokens=prompt, completion_tokens=completion, total_tokens=total
        )
