"""Shared test plumbing for the modules.

Each module has its own solution.py / exercise.py, so they can't all be imported
by name. The `target` fixture loads the sibling file by path instead.

    uv run pytest modules/01-the-prompt-loop                    # tests solution.py
    TARGET=exercise uv run pytest modules/01-the-prompt-loop    # tests your exercise.py
"""

import importlib.util
import os
from pathlib import Path

import pytest

from runner.protocols import ChatResponse


class FakeChatClient:
    """Replays scripted replies so tests never need a model."""

    def __init__(self, outputs, total_tokens=12):
        self.outputs = list(outputs)
        self.total_tokens = total_tokens
        self.calls = []

    def chat(self, messages, *, max_tokens):
        self.calls.append(list(messages))
        return ChatResponse(content=self.outputs.pop(0), total_tokens=self.total_tokens)


@pytest.fixture
def target(request):
    folder = Path(request.module.__file__).parent
    path = folder / f"{os.getenv('TARGET', 'solution')}.py"
    spec = importlib.util.spec_from_file_location(f"{folder.name}_{path.stem}".replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def fake():
    return FakeChatClient
