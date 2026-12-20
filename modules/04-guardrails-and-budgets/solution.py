from dataclasses import dataclass, field


@dataclass
class Guard:
    max_iterations: int
    token_budget: int
    stuck_threshold: int = 2
    _seen: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        if min(self.max_iterations, self.token_budget, self.stuck_threshold) < 1:
            raise ValueError("all limits must be at least 1")

    def check(self, iteration: int, tokens: int | None, output: str) -> str | None:
        key = " ".join(output.split())
        self._seen[key] = self._seen.get(key, 0) + 1
        if self._seen[key] >= self.stuck_threshold:
            return "stuck"
        if tokens is not None and tokens >= self.token_budget:
            return "token_budget_exceeded"
        if iteration >= self.max_iterations:
            return "max_iterations"
        return None
