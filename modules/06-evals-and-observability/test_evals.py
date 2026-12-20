import pytest

from runner.protocols import LoopResult

CASES = [
    {"prompt": "how big is this log file?", "expected": {"sample-skill"}},
    {"prompt": "lint my migration", "expected": {"sql-sanity-check"}},
    {"prompt": "tell me a joke", "expected": set()},
]


def keyword_selector(prompt):
    """A deliberately naive selector, so the eval has something to catch."""
    chosen = set()
    if "file" in prompt:
        chosen.add("sample-skill")
    if "lint" in prompt or "sql" in prompt:
        chosen.add("sql-sanity-check")
    if "joke" in prompt:
        chosen.add("sample-skill")  # wrong on purpose
    return chosen


def loop(iterations, tokens=10, known=True):
    return lambda prompt: LoopResult(status="complete", output="", iterations=iterations,
                                     total_tokens=tokens, token_usage_known=known)


def test_perfect(target):
    assert target.trigger_accuracy({"a"}, {"a"}) == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_false_positive_lowers_precision_only(target):
    r = target.trigger_accuracy({"a"}, {"a", "b"})
    assert r["precision"] == 0.5 and r["recall"] == 1.0


def test_false_negative_lowers_recall_only(target):
    r = target.trigger_accuracy({"a", "b"}, {"a"})
    assert r["precision"] == 1.0 and r["recall"] == 0.5


def test_nothing_expected_and_nothing_triggered_is_perfect(target):
    assert target.trigger_accuracy(set(), set())["f1"] == 1.0


def test_triggering_when_nothing_was_expected_scores_zero(target):
    assert target.trigger_accuracy(set(), {"a"})["f1"] == 0.0


def test_total_miss_has_zero_f1(target):
    assert target.trigger_accuracy({"a"}, {"b"})["f1"] == 0.0


def test_evaluate_finds_the_false_positive(target):
    report = target.evaluate(CASES, keyword_selector, loop(2))
    assert report["cases"] == 3 and report["mean_iterations"] == 2 and report["total_tokens"] == 30
    assert [m["prompt"] for m in report["misses"]] == ["tell me a joke"]
    assert report["misses"][0]["false_positive"] == ["sample-skill"]
    assert report["f1"] == pytest.approx(2 / 3)


def test_unknown_usage_stays_unknown(target):
    assert target.evaluate(CASES, keyword_selector, loop(1, known=False))["total_tokens"] is None
