from dataclasses import dataclass, field  # noqa: F401


@dataclass
class Guard:
    max_iterations: int
    token_budget: int
    stuck_threshold: int = 2
    # TODO: add a private dict field (default_factory=dict) to count repeated outputs

    def __post_init__(self):
        # TODO: reject any limit below 1
        pass

    def check(self, iteration: int, tokens: int | None, output: str) -> str | None:
        """Return a stop reason, or None to keep going.

        Reasons: "stuck", "token_budget_exceeded", "max_iterations".
        `tokens` is the running total, or None when the provider reported nothing.
        """
        # TODO: stuck: the same (whitespace-normalised) output seen stuck_threshold times
        # TODO: token_budget_exceeded: only when tokens is known; never guess
        # TODO: max_iterations: iteration >= max_iterations
        raise NotImplementedError
