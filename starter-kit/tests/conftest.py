import pytest

from runner.protocols import ChatResponse


class FakeChatClient:
    """Replays scripted replies. Every call reports 12 tokens unless told otherwise."""

    def __init__(self, outputs, total_tokens=12):
        self.outputs = list(outputs)
        self.total_tokens = total_tokens
        self.calls = []

    def chat(self, messages, *, max_tokens):
        self.calls.append(list(messages))
        reply = self.outputs.pop(0)
        if self.total_tokens is None:
            return ChatResponse(content=reply)
        return ChatResponse(
            content=reply, prompt_tokens=8, completion_tokens=4, total_tokens=self.total_tokens
        )


@pytest.fixture
def fake():
    return FakeChatClient
