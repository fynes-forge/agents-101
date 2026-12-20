from pathlib import Path

TEMPLATE = Path(__file__).with_name("loop_prompt.md")


def build_prompt(goal: str, state: str, verification: list[str]) -> str:
    """Fill loop_prompt.md. Reject empty fields: a contract with a blank is not a contract."""
    # TODO: raise ValueError if goal or state is blank, or verification is empty
    # TODO: render verification as a "- item" bullet per line
    # TODO: replace {{goal}}, {{state}}, {{verification}} in the template
    raise NotImplementedError


def next_state(state: str, reply: str) -> str:
    """Carry state forward: append what the model reported rather than rewriting it."""
    # TODO: return state plus a new "Step N:" line containing the reply (first line only)
    raise NotImplementedError


def run(client, goal: str, verification: list[str], checker, max_iterations: int = 4) -> dict:
    """Run the loop. `checker(reply) -> bool` is application code, not the model."""
    # TODO: build the prompt, call client.chat, stop on COMPLETE only when checker passes
    # TODO: otherwise carry state forward with next_state and go again
    # TODO: return {"status": "complete" | "max_iterations", "iterations": n, "state": state}
    raise NotImplementedError
