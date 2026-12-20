import json


def make_tools():
    return {"add": lambda a, b: a + b, "boom": lambda: 1 / 0}


def use(name, **args):
    return json.dumps({"tool": name, "args": args})


FINAL = json.dumps({"final": "5"})


def test_instructions_name_every_tool(target):
    text = target.instructions(make_tools())
    assert "add" in text and "boom" in text and "final" in text


def test_tool_result_reaches_the_model_then_it_finishes(target, fake):
    client = fake([use("add", a=2, b=3), FINAL])
    result = target.run_agent(client, make_tools(), "what is 2+3?")
    assert result == {"status": "final", "answer": "5", "steps": 2}
    assert "5" in client.calls[1][-1].content  # the tool's output was fed back


def test_can_finish_without_any_tool(target, fake):
    assert target.run_agent(fake([FINAL]), make_tools(), "x")["steps"] == 1


def test_unknown_tool_is_reported_not_raised(target, fake):
    client = fake([use("nope"), FINAL])
    assert target.run_agent(client, make_tools(), "x")["status"] == "final"
    assert "Unknown tool" in client.calls[1][-1].content


def test_a_tool_that_raises_does_not_crash_the_run(target, fake):
    client = fake([use("boom"), FINAL])
    assert target.run_agent(client, make_tools(), "x")["status"] == "final"
    assert "Tool error" in client.calls[1][-1].content


def test_bad_json_is_reported_back(target, fake):
    client = fake(["not json", FINAL])
    assert target.run_agent(client, make_tools(), "x")["status"] == "final"
    assert "not valid JSON" in client.calls[1][-1].content


def test_wrong_arguments_are_reported_back(target, fake):
    client = fake([use("add", a=1), FINAL])  # missing b
    assert target.run_agent(client, make_tools(), "x")["status"] == "final"
    assert "Tool error" in client.calls[1][-1].content


def test_non_object_reply_is_reported_back(target, fake):
    client = fake(["[1, 2]", FINAL])
    assert target.run_agent(client, make_tools(), "x")["status"] == "final"


def test_it_stops_at_max_steps(target, fake):
    client = fake([use("add", a=1, b=1)] * 3)
    result = target.run_agent(client, make_tools(), "x", max_steps=3)
    assert result == {"status": "max_steps", "answer": None, "steps": 3}
