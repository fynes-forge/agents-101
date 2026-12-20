import pytest

from runner.loop import run_loop


@pytest.mark.parametrize("kwargs", [
    {"max_iterations": 0, "token_budget": 1},
    {"max_iterations": 1, "token_budget": 0},
    {"max_iterations": 1, "token_budget": 1, "stuck_threshold": 0},
])
def test_bad_limits_rejected(target, kwargs):
    with pytest.raises(ValueError):
        target.Guard(**kwargs)


def test_keeps_going_inside_the_limits(target):
    assert target.Guard(3, 100).check(1, 10, "a") is None


def test_iteration_cap(target):
    assert target.Guard(2, 100).check(2, 10, "a") == "max_iterations"


def test_token_budget(target):
    assert target.Guard(5, 50).check(1, 50, "a") == "token_budget_exceeded"


def test_unknown_usage_is_not_guessed(target):
    assert target.Guard(5, 1).check(1, None, "a") is None


def test_repeated_output_trips_the_breaker(target):
    guard = target.Guard(9, 999)
    assert guard.check(1, 1, "same thing") is None
    assert guard.check(2, 2, "same   thing") == "stuck"


def test_the_runner_applies_the_same_rules(fake):
    result = run_loop(fake(["x", "x", "x"]), "go", max_iterations=5, stuck_threshold=2)
    assert result.status == "stuck" and result.reason
