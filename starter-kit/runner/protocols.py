"""The small set of types the runner shares: messages, a client protocol, results."""

from typing import Literal, Protocol

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatResponse(BaseModel):
    content: str
    # Providers sometimes omit usage. None means "unknown", never "zero".
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class ChatClient(Protocol):
    def chat(self, messages: list[Message], *, max_tokens: int) -> ChatResponse: ...


class LoopStep(BaseModel):
    iteration: int
    action_hash: str  # hash of the last message sent to the model
    output_hash: str  # hash of the whitespace-normalised reply
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    status: str


class LoopResult(BaseModel):
    status: str
    output: str
    iterations: int
    total_tokens: int = 0
    token_usage_known: bool = True
    telemetry: list[LoopStep] = Field(default_factory=list)
    reason: str | None = None
