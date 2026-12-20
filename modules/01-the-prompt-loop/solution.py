import re
from pathlib import Path

from runner.protocols import Message

TEMPLATE = Path(__file__).with_name("loop_prompt.md")
EXIT = re.compile(r"<exit_status>\s*(COMPLETE|CONTINUE)\s*</exit_status>")


def build_prompt(goal: str, state: str, verification: list[str]) -> str:
    if not goal.strip() or not state.strip() or not [v for v in verification if v.strip()]:
        raise ValueError("goal, state and verification must all be non-empty")
    values = {
        "goal": goal,
        "state": state,
        "verification": "\n".join(f"- {item}" for item in verification),
    }
    # Single pass, so a value containing "{{goal}}" is never expanded again.
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m.group(1), m.group(0)), TEMPLATE.read_text())


def next_state(state: str, reply: str) -> str:
    step = state.count("Step ") + 1
    summary = reply.strip().splitlines()[0] if reply.strip() else "(empty reply)"
    return f"{state}\nStep {step}: {summary}"


def run(client, goal, verification, checker, max_iterations=4) -> dict:
    state = "Nothing done yet."
    for i in range(1, max_iterations + 1):
        prompt = build_prompt(goal, state, verification)
        reply = client.chat([Message(role="user", content=prompt)], max_tokens=512).content
        tags = EXIT.findall(reply)
        if tags and tags[-1] == "COMPLETE" and checker(reply):
            return {"status": "complete", "iterations": i, "state": state}
        state = next_state(state, reply)
    return {"status": "max_iterations", "iterations": max_iterations, "state": state}
