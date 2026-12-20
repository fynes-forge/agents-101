import pytest

C = "<exit_status>COMPLETE</exit_status>"
K = "<exit_status>CONTINUE</exit_status>"


def test_prompt_contains_the_whole_contract(target):
    prompt = target.build_prompt("ship notes", "draft exists", ["tests pass", "changelog updated"])
    for expected in ["ship notes", "draft exists", "- tests pass", "- changelog updated", "COMPLETE", "CONTINUE"]:
        assert expected in prompt


@pytest.mark.parametrize("args", [("", "s", ["v"]), ("g", " ", ["v"]), ("g", "s", []), ("g", "s", [" "])])
def test_blank_fields_rejected(target, args):
    with pytest.raises(ValueError):
        target.build_prompt(*args)


def test_values_are_not_re_expanded(target):
    prompt = target.build_prompt("{{state}}", "real state", ["v"])
    assert "Goal: {{state}}" in prompt


def test_state_is_carried_forward(target):
    state = target.next_state("Nothing done yet.", "Ran tests\nall green")
    state = target.next_state(state, "Updated changelog")
    assert "Nothing done yet." in state and "Step 1: Ran tests" in state and "Step 2: Updated changelog" in state


def test_complete_needs_the_checker(target, fake):
    client = fake([f"done {C}", f"fixed, done {C}"])
    result = target.run(client, "g", ["v"], checker=lambda r: "fixed" in r)
    assert result["status"] == "complete" and result["iterations"] == 2
    assert "Step 1" in client.calls[1][0].content  # state reached the second prompt


def test_gives_up_at_the_limit(target, fake):
    result = target.run(fake([f"a {K}", f"b {K}"]), "g", ["v"], checker=lambda r: True, max_iterations=2)
    assert result["status"] == "max_iterations"
