"""The OpenAI-style connector (Qwen, DeepSeek, OpenAI, Gemini), with a fake HTTPS opener: no network, no key."""
import io
import json
import socket
import urllib.error
from datetime import datetime
from decimal import Decimal

import pytest
import yaml

from core.clock import ET
from core.config import ConfigError
from core.decision import agent, contract, profile
from test_decision import CTX, ENTER

NOW = datetime(2026, 11, 2, 10, 15, tzinfo=ET)
QWEN = {
    "provider": "openai_compatible", "model": "qwen-flash", "prompt_file": "prompt.md", "max_tokens": 800,
    "effort": "omit", "bar_seconds": 60, "bars_lookback": 30,
    "endpoint": {"base_url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/", "api_key_env": "DASHSCOPE_API_KEY"},
    "price_per_mtok": {"input": 0.05, "output": 0.4, "cache_read": 0.01, "cache_write": 0},
}


def load(tmp_path, **changes):
    (tmp_path / "prompt.md").write_text("Decide. Answer in JSON.")
    data = {**QWEN, **changes}
    path = tmp_path / "p.yaml"
    path.write_text(yaml.safe_dump(data))
    return profile.load(path, tmp_path)


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Opener:
    def __init__(self, outcome):
        self.outcome = outcome
        self.request = self.timeout = None

    def __call__(self, request, timeout):
        self.request, self.timeout = request, timeout
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return Response(json.dumps(self.outcome).encode())


def reply(content, finish="stop", usage=None):
    return {"choices": [{"message": {"role": "assistant", "content": content}, "finish_reason": finish}],
            "usage": usage or {"prompt_tokens": 2100, "completion_tokens": 140,
                               "prompt_tokens_details": {"cached_tokens": 1200}}}


def test_a_qwen_profile_loads_with_its_endpoint(tmp_path):
    p = load(tmp_path)
    assert p.provider == "openai_compatible" and p.base_url == "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    assert p.api_key_env == "DASHSCOPE_API_KEY"


@pytest.mark.parametrize("changes, problem", [
    ({"endpoint": {"base_url": "http://plain.example/v1", "api_key_env": "K"}}, "https:// address"),
    ({"endpoint": {"base_url": "https://api.groq.com/openai/v1", "api_key_env": "none"}}, "only for a model on this"),
    ({"endpoint": {"base_url": "https://x.example/v1", "api_key_env": "my key"}}, "environment variable name"),
    ({"endpoint": None}, "endpoint: missing"),
    ({"effort": "max"}, "effort: must be one of: low, medium, high, omit"),
])
def test_the_endpoint_is_checked(tmp_path, changes, problem):
    with pytest.raises(ConfigError, match=problem):
        load(tmp_path, **changes)


def test_a_claude_profile_takes_no_endpoint(tmp_path):
    with pytest.raises(ConfigError, match="endpoint: unknown key"):
        load(tmp_path, provider="anthropic")


def test_a_missing_key_stops_before_any_call(tmp_path):
    with pytest.raises(agent.BackendError, match="DASHSCOPE_API_KEY is not set"):
        agent.OpenAICompatibleBackend(load(tmp_path), environ={})


def test_the_request_asks_for_json_with_the_schema_and_the_deadline(tmp_path):
    opener = Opener(reply(json.dumps(ENTER)))
    backend = agent.OpenAICompatibleBackend(load(tmp_path), environ={"DASHSCOPE_API_KEY": "sk-test"}, opener=opener)
    got = backend.ask(["Decide.", "box", backend.extra_system], '{"now": 1}', 13, NOW)
    req = opener.request
    assert req.full_url == "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions"
    assert req.get_header("Authorization") == "Bearer sk-test" and opener.timeout == 13
    body = json.loads(req.data)
    assert body["model"] == "qwen-flash" and body["max_tokens"] == 800
    assert body["response_format"] == {"type": "json_object"} and "reasoning_effort" not in body
    assert body["messages"][1] == {"role": "user", "content": '{"now": 1}'}
    assert json.dumps(contract.SCHEMA, sort_keys=True) in body["messages"][0]["content"]
    assert got == agent.Reply(json.dumps(ENTER), 900, 140, 1200, 0, False, "stop")  # cached tokens priced apart


def test_effort_is_sent_when_the_profile_sets_it(tmp_path):
    opener = Opener(reply("{}"))
    backend = agent.OpenAICompatibleBackend(load(tmp_path, effort="low"), environ={"DASHSCOPE_API_KEY": "k"},
                                            opener=opener)
    backend.ask(["s"], "u", 13, NOW)
    assert json.loads(opener.request.data)["reasoning_effort"] == "low"


@pytest.mark.parametrize("outcome, raised, text", [
    (socket.timeout("timed out"), agent.BackendTimeout, "within 13 s"),
    (urllib.error.URLError(socket.timeout("timed out")), agent.BackendTimeout, "within 13 s"),
    (urllib.error.URLError("Name or service not known"), agent.BackendError, "connection"),
    (urllib.error.HTTPError("u", 429, "Too Many Requests", {}, io.BytesIO(b'{"error":"rate limit"}')),
     agent.BackendError, "HTTP 429: .*rate limit"),
    ({"unexpected": True}, agent.BackendError, "unexpected reply shape"),
])
def test_failures_become_backend_errors(tmp_path, outcome, raised, text):
    backend = agent.OpenAICompatibleBackend(load(tmp_path), environ={"DASHSCOPE_API_KEY": "k"}, opener=Opener(outcome))
    with pytest.raises(raised, match=text):
        backend.ask(["s"], "u", 13, NOW)


def test_a_filtered_answer_is_a_refusal(tmp_path):
    backend = agent.OpenAICompatibleBackend(load(tmp_path), environ={"DASHSCOPE_API_KEY": "k"},
                                            opener=Opener(reply("", finish="content_filter")))
    assert backend.ask(["s"], "u", 13, NOW).refused


def test_through_the_agent_the_schema_text_is_sent_and_logged_and_the_cost_counted(tmp_path):
    from core import eventlog
    from core.clock import ManualClock
    prof = load(tmp_path)
    opener = Opener(reply(json.dumps(ENTER)))
    backend = agent.OpenAICompatibleBackend(prof, environ={"DASHSCOPE_API_KEY": "k"}, opener=opener)
    conn = eventlog.open_log(tmp_path / "log.db")
    a = agent.Agent(backend, prof, 13, Decimal("1"), agent.Stamp(conn, NOW.date(), "preview", True), ManualClock(NOW))
    out = a.decide(NOW, ["Decide.", "box"], '{"now": 1}', CTX)
    assert out.usable and out.decision.action == "enter"
    logged, cost, model = conn.execute("SELECT prompt, cost_usd, model FROM agent_calls").fetchone()
    assert "## Answer format" in logged and model == "qwen-flash"
    assert float(cost) == pytest.approx((900 * 0.05 + 140 * 0.4 + 1200 * 0.01) / 1e6)


def test_the_factory_picks_the_backend_by_provider(tmp_path, monkeypatch):
    monkeypatch.setenv("DASHSCOPE_API_KEY", "k")
    assert isinstance(agent.backend_for(load(tmp_path)), agent.OpenAICompatibleBackend)


def test_a_local_model_server_needs_no_key_and_gets_none(tmp_path):
    prof = load(tmp_path, model="qwen3:8b", endpoint={"base_url": "http://localhost:11434/v1", "api_key_env": "none"})
    opener = Opener(reply(json.dumps(ENTER)))
    backend = agent.OpenAICompatibleBackend(prof, environ={}, opener=opener)
    backend.ask(["s"], "u", 13, NOW)
    assert opener.request.full_url == "http://localhost:11434/v1/chat/completions"
    assert opener.request.get_header("Authorization") is None


def test_lm_studio_gets_the_contract_as_a_json_schema(tmp_path):
    """LM Studio refuses response_format json_object ("must be 'json_schema' or 'text'"); answer_format: schema sends
    the decision contract, which the server then holds the answer to (owner's laptop, 2 November)."""
    prof = load(tmp_path, model="qwen3.5:9b", endpoint={"base_url": "http://localhost:1235/v1", "api_key_env": "none",
                                                        "answer_format": "schema"})
    assert prof.answer_format == "schema"
    opener = Opener(reply(json.dumps(ENTER)))
    agent.OpenAICompatibleBackend(prof, environ={}, opener=opener).ask(["s"], "u", 13, NOW)
    fmt = json.loads(opener.request.data)["response_format"]
    assert fmt == {"type": "json_schema", "json_schema": {"name": "decision", "strict": True, "schema": contract.SCHEMA}}


def test_answer_format_left_out_keeps_json_and_a_wrong_one_is_refused(tmp_path):
    assert load(tmp_path).answer_format == "json"
    with pytest.raises(ConfigError, match="endpoint.answer_format"):
        load(tmp_path, endpoint={**QWEN["endpoint"], "answer_format": "text"})


def test_a_model_that_only_thought_says_so_and_is_not_used(tmp_path):
    """A thinking model can spend all of max_tokens thinking: the answer is empty and the thoughts are elsewhere."""
    out = reply("", finish="length")
    out["choices"][0]["message"]["reasoning_content"] = "Okay, the user wants a decision..."
    backend = agent.OpenAICompatibleBackend(load(tmp_path), environ={"DASHSCOPE_API_KEY": "k"}, opener=Opener(out))
    with pytest.raises(agent.BackendError, match="gave no answer .finish: length.: switch its thinking off"):
        backend.ask(["s"], "u", 13, NOW)


def test_the_lm_studio_profile_in_the_repo_loads():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    prof = profile.load(root / "agent" / "profile.lmstudio.yaml", root)
    assert (prof.provider, prof.answer_format, prof.api_key_env, prof.effort) == ("openai_compatible", "schema", "none",
                                                                                  "omit")


def test_calls_are_spaced_to_the_providers_limit(tmp_path):
    prof = load(tmp_path, endpoint={**QWEN["endpoint"], "min_seconds_between_calls": 4})
    backend = agent.OpenAICompatibleBackend(prof, environ={"DASHSCOPE_API_KEY": "k"}, opener=Opener(reply("{}")))
    waits = []
    backend._sleep = waits.append
    backend.ask(["s"], "u", 13, NOW)
    backend.ask(["s"], "u", 13, NOW)
    assert waits and 3.9 < waits[0] <= 4  # the second call waits out the rest of the 4 s
    with pytest.raises(ConfigError, match="min_seconds_between_calls: must be a number of seconds above 0"):
        load(tmp_path, endpoint={**QWEN["endpoint"], "min_seconds_between_calls": 0})


def test_thinking_off_is_sent_to_alibaba(tmp_path):
    prof = load(tmp_path, endpoint={**QWEN["endpoint"], "thinking": "off"})
    opener = Opener(reply("{}"))
    agent.OpenAICompatibleBackend(prof, environ={"DASHSCOPE_API_KEY": "k"}, opener=opener).ask(["s"], "u", 13, NOW)
    assert json.loads(opener.request.data)["enable_thinking"] is False
    plain = Opener(reply("{}"))
    agent.OpenAICompatibleBackend(load(tmp_path), environ={"DASHSCOPE_API_KEY": "k"}, opener=plain).ask(["s"], "u", 13, NOW)
    assert "enable_thinking" not in json.loads(plain.request.data)  # left out: nothing sent


def test_the_qwen_profile_in_the_repo_loads():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    prof = profile.load(root / "agent" / "profile.qwen.yaml", root)
    assert prof.thinking_off and prof.api_key_env == "DASHSCOPE_API_KEY"
