def trigger_accuracy(expected: set[str], actual: set[str]) -> dict[str, float]:
    hits = len(expected & actual)
    if not expected and not actual:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    precision = hits / len(actual) if actual else 0.0
    recall = hits / len(expected) if expected else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def evaluate(cases: list[dict], select_skill, run_case) -> dict:
    scores, iterations, tokens, misses = [], [], 0, []
    usage_known = True
    for case in cases:
        actual = select_skill(case["prompt"])
        scores.append(trigger_accuracy(case["expected"], actual))
        if actual != case["expected"]:
            misses.append({"prompt": case["prompt"], "false_positive": sorted(actual - case["expected"]),
                           "false_negative": sorted(case["expected"] - actual)})
        result = run_case(case["prompt"])
        iterations.append(result.iterations)
        usage_known = usage_known and result.token_usage_known
        tokens += result.total_tokens

    n = len(cases)
    mean = lambda key: sum(s[key] for s in scores) / n
    return {
        "cases": n,
        "precision": mean("precision"),
        "recall": mean("recall"),
        "f1": mean("f1"),
        "mean_iterations": sum(iterations) / n,
        "total_tokens": tokens if usage_known else None,
        "misses": misses,
    }
