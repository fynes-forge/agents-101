def trigger_accuracy(expected: set[str], actual: set[str]) -> dict[str, float]:
    """Precision, recall and F1 for which skills triggered vs which should have."""
    # TODO: precision = hits / triggered, recall = hits / expected, f1 = harmonic mean
    # TODO: define the empty cases (nothing expected and nothing triggered is a perfect score)
    raise NotImplementedError


def evaluate(cases: list[dict], select_skill, run_case) -> dict:
    """Run every case and aggregate.

    cases: [{"prompt": str, "expected": set[str]}]
    select_skill(prompt) -> set[str]        which skills triggered
    run_case(prompt) -> LoopResult          the loop result for that prompt
    """
    # TODO: average precision/recall/f1 across cases
    # TODO: report mean iterations and total tokens; if ANY case has unknown usage, report tokens as None
    # TODO: list the prompts that had a false positive or false negative
    raise NotImplementedError
