"""A bounded loop. The model proposes; this code decides when to stop."""

import hashlib
import re

from .protocols import ChatClient, LoopResult, LoopStep, Message

# Matches any exit tag. We act on the LAST one, so a model that quotes the
# instructions back at us doesn't end the run by accident.
EXIT_TAG = re.compile(r"<exit_status>\s*(COMPLETE|CONTINUE)\s*</exit_status>")
PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


def _hash(text: str) -> str:
    normalised = " ".join(text.split())
    return hashlib.sha256(normalised.encode()).hexdigest()[:16]


def render_prompt(
    template: str,
    *,
    goal: str,
    available_skills: str = "None",
    state_summary: str = "No actions taken.",
    verification_rules: str = "Verify the requested outcome.",
) -> str:
    """Fill {{placeholders}} in a single pass, so values are never re-expanded."""
    values = {
        "goal": goal,
        "available_skills": available_skills,
        "state_summary": state_summary,
        "verification_rules": verification_rules,
    }
    return PLACEHOLDER.sub(lambda m: values.get(m.group(1), m.group(0)), template)


def exit_status(output: str) -> str | None:
    tags = EXIT_TAG.findall(output)
    return tags[-1] if tags else None


def run_loop(
    client: ChatClient,
    prompt: str,
    *,
    max_iterations: int = 5,
    max_tokens: int = 2048,
    token_budget: int | None = None,
    verify=None,
    stuck_threshold: int = 2,
) -> LoopResult:
    """Run until verified, stuck, or out of budget.

    max_tokens   per-call cap passed to the client
    token_budget cumulative ceiling across the run (checked only when the
                 provider reports usage; unknown usage is never estimated)
    verify       callable(output) -> bool. COMPLETE without a passing verifier
                 is treated as an unverified claim, not as success.
    """
    if min(max_iterations, max_tokens, stuck_threshold) < 1:
        raise ValueError("max_iterations, max_tokens and stuck_threshold must be positive")
    if token_budget is not None and token_budget < 1:
        raise ValueError("token_budget must be positive")

    messages = [Message(role="user", content=prompt)]
    telemetry: list[LoopStep] = []
    seen: dict[str, int] = {}
    total, usage_known, output = 0, True, ""

    def result(status: str, reason: str | None = None) -> LoopResult:
        return LoopResult(
            status=status, output=output, iterations=len(telemetry),
            total_tokens=total, token_usage_known=usage_known,
            telemetry=telemetry, reason=reason,
        )

    for i in range(1, max_iterations + 1):
        response = client.chat(messages, max_tokens=max_tokens)
        output = response.content
        action, digest = _hash(messages[-1].content), _hash(output)
        seen[digest] = seen.get(digest, 0) + 1  # same reply again = no progress

        if response.total_tokens is None:
            usage_known = False
        else:
            total += response.total_tokens

        claimed = exit_status(output) == "COMPLETE"
        if claimed and verify is not None and verify(output):
            status = "complete"
        elif claimed:
            status = "verification_failed"
        elif seen[digest] >= stuck_threshold:
            status = "stuck"
        elif token_budget is not None and total >= token_budget:
            status = "token_budget_exceeded"
        else:
            status = "continue"

        telemetry.append(LoopStep(
            iteration=i, action_hash=action, output_hash=digest,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            total_tokens=response.total_tokens, status=status,
        ))

        if status == "complete":
            return result("complete")
        if status in {"stuck", "token_budget_exceeded"}:
            return result(status, "Stopped by a safety bound; the work is not done.")

        feedback = (
            "Your completion claim did not pass verification. Continue and show evidence."
            if status == "verification_failed"
            else "Continue from the current state. Do not repeat an unchanged action."
        )
        messages += [
            Message(role="assistant", content=output),
            Message(role="user", content=feedback),
        ]

    return result("max_iterations", "Iteration limit reached; the work is not done.")
