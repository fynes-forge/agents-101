import json  # noqa: F401

from runner.protocols import Message  # noqa: F401


def instructions(tools: dict) -> str:
    """Tell the model how to ask for a tool or finish."""
    # TODO: list the tool names and explain the two reply shapes:
    #   {"tool": "<name>", "args": {...}}   to use a tool
    #   {"final": "<answer>"}               to finish
    raise NotImplementedError


def run_agent(client, tools: dict, task: str, max_steps: int = 5) -> dict:
    """The smallest useful agent: ask the model, run the tool it picks, show it the result, repeat.

    tools: {"name": callable}. Returns {"status", "answer", "steps"}.
    """
    # TODO: start with a system message (instructions) and a user message (task)
    # TODO: each step, call the client and parse the reply as JSON
    # TODO: {"final": ...} ends the run with status "final"
    # TODO: {"tool": ..., "args": {...}} runs the tool and sends the result back as a user message
    # TODO: bad JSON, an unknown tool or a tool that raises must NOT crash the run:
    #       report the problem back to the model as the next message instead
    # TODO: stop after max_steps with status "max_steps"
    raise NotImplementedError
