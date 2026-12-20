import json

from runner.protocols import Message


def instructions(tools: dict) -> str:
    return (
        "You can use these tools: " + ", ".join(sorted(tools)) + ".\n"
        'To use a tool, reply with JSON only: {"tool": "<name>", "args": {...}}\n'
        'When you have the answer, reply with JSON only: {"final": "<answer>"}'
    )


def _observe(tools: dict, action) -> str:
    """Run one requested action and describe what happened. Never raises."""
    if not isinstance(action, dict):
        return 'Reply must be a JSON object with "tool" or "final".'
    name, args = action.get("tool"), action.get("args", {})
    if name not in tools:
        return f"Unknown tool {name!r}. Available: {', '.join(sorted(tools))}."
    if not isinstance(args, dict):
        return '"args" must be a JSON object.'
    try:
        return str(tools[name](**args))
    except Exception as exc:  # the model gets to see the failure and try again
        return f"Tool error: {exc}"


def run_agent(client, tools: dict, task: str, max_steps: int = 5) -> dict:
    messages = [
        Message(role="system", content=instructions(tools)),
        Message(role="user", content=task),
    ]
    for step in range(1, max_steps + 1):
        raw = client.chat(messages, max_tokens=512).content
        try:
            action = json.loads(raw)
        except json.JSONDecodeError:
            action = None
            observation = "That was not valid JSON. Reply with JSON only."
        else:
            if isinstance(action, dict) and "final" in action:
                return {"status": "final", "answer": str(action["final"]), "steps": step}
            observation = _observe(tools, action)
        messages += [
            Message(role="assistant", content=raw),
            Message(role="user", content=f"Tool result: {observation}"),
        ]
    return {"status": "max_steps", "answer": None, "steps": max_steps}
