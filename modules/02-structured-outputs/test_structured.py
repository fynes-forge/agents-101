import pytest
from pydantic import ValidationError

GOOD = '{"status": "complete", "summary": "ok", "verified": true}'


def test_valid_result_parses(target):
    assert target.parse_result(GOOD).verified is True


@pytest.mark.parametrize("raw", [
    '{"status": "done", "summary": "x", "verified": true}',  # bad enum
    '{"status": "complete", "summary": "", "verified": true}',  # empty summary
    '{"status": "complete", "summary": "x"}',  # missing field
    "not json at all",  # malformed
])
def test_invalid_results_raise_validation_error(target, raw):
    with pytest.raises(ValidationError):
        target.parse_result(raw)


def test_repair_prompt_names_the_failing_field(target):
    with pytest.raises(ValidationError) as info:
        target.parse_result('{"status": "done", "summary": "x", "verified": true}')
    assert "status" in target.repair_prompt("raw", info.value)


def test_model_repairs_itself(target, fake):
    client = fake(['{"status": "done", "summary": "x", "verified": true}', GOOD])
    assert target.get_result(client, "go").status == "complete"
    assert "status" in client.calls[1][-1].content  # the error went back to the model


def test_repair_is_bounded(target, fake):
    with pytest.raises(ValueError):
        target.get_result(fake(["nope", "nope", "nope"]), "go", max_attempts=3)
