import httpx
import pytest

from runner.adapters.ollama import OllamaChatClient
from runner.adapters.openai_compat import OpenAICompatChatClient
from runner.loop import exit_status, render_prompt, run_loop
from runner.protocols import Message

COMPLETE = "<exit_status>COMPLETE</exit_status>"
CONTINUE = "<exit_status>CONTINUE</exit_status>"


def test_verified_completion(fake):
    client = fake(["working " + CONTINUE, "done " + COMPLETE])
    result = run_loop(client, "do it", max_iterations=3, verify=lambda out: "done" in out)
    assert (result.status, result.iterations, result.total_tokens) == ("complete", 2, 24)


def test_unverified_claim_does_not_complete(fake):
    client = fake([COMPLETE, "still working " + CONTINUE])
    result = run_loop(client, "do it", max_iterations=2, verify=lambda _: False)
    assert result.status == "max_iterations"
    assert result.telemetry[0].status == "verification_failed"


def test_complete_without_verifier_is_not_success(fake):
    result = run_loop(fake([COMPLETE]), "do it", max_iterations=1)
    assert result.status == "max_iterations"


def test_echoed_instructions_do_not_end_the_run():
    quoted = f"I must not say {COMPLETE} yet. {CONTINUE}"
    assert exit_status(quoted) == "CONTINUE"
    assert exit_status("no tag here") is None


def test_stuck_loop_stops(fake):
    result = run_loop(fake(["same", "same  "]), "do it", stuck_threshold=2)
    assert result.status == "stuck" and result.iterations == 2


def test_token_budget_stops_the_run(fake):
    result = run_loop(fake(["a", "b", "c"]), "do it", max_iterations=5, token_budget=20)
    assert result.status == "token_budget_exceeded" and result.iterations == 2


def test_unknown_usage_is_not_invented(fake):
    client = fake(["a", "b"], total_tokens=None)
    result = run_loop(client, "do it", max_iterations=2, token_budget=1)
    assert result.token_usage_known is False and result.total_tokens == 0
    assert result.status == "max_iterations"  # budget can't be enforced without usage


def test_failed_verification_feeds_back(fake):
    client = fake([COMPLETE, "ok " + COMPLETE])
    run_loop(client, "do it", max_iterations=2, verify=lambda out: out.startswith("ok"))
    assert "did not pass verification" in client.calls[1][-1].content


@pytest.mark.parametrize("kwargs", [{"max_iterations": 0}, {"max_tokens": 0}, {"stuck_threshold": 0}, {"token_budget": 0}])
def test_bad_limits_rejected(fake, kwargs):
    with pytest.raises(ValueError):
        run_loop(fake([]), "x", **kwargs)


def test_render_prompt_is_single_pass():
    out = render_prompt("{{goal}} | {{state_summary}}", goal="{{state_summary}}", state_summary="ready")
    assert out == "{{state_summary}} | ready"


def test_ollama_adapter_parses_usage_and_missing_usage():
    def handler(request):
        assert request.url.path == "/api/chat"
        return httpx.Response(200, json={"message": {"content": "hi"}, "prompt_eval_count": 5, "eval_count": 3})

    client = OllamaChatClient(model="m", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    reply = client.chat([Message(role="user", content="x")], max_tokens=10)
    assert reply.content == "hi" and reply.total_tokens == 8

    cached = OllamaChatClient(model="m", http_client=httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"message": {"content": "hi"}, "eval_count": 3}))))
    assert cached.chat([Message(role="user", content="x")], max_tokens=10).total_tokens is None


def test_openai_adapter_sends_bearer_and_reads_usage():
    seen = {}

    def handler(request):
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"choices": [{"message": {"content": "hi"}}], "usage": {"total_tokens": 9}})

    client = OpenAICompatChatClient("http://x/v1", "m", api_key="k", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    reply = client.chat([Message(role="user", content="x")], max_tokens=10)
    assert seen["auth"] == "Bearer k" and reply.total_tokens == 9
