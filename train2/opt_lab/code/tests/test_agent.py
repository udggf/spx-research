import copy
import json
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import anthropic
import httpx2
import pytest
import yaml

from core import eventlog
from core.clock import ET, ManualClock
from core.config import ConfigError
from core.decision import agent, contract, profile
from core.decision.rule import StandAside
from test_decision import CTX, ENTER

DAY = date(2026, 11, 2)
NOW = datetime(2026, 11, 2, 10, 15, tzinfo=ET)

PROFILE_VALUES = {
    "provider": "anthropic", "model": "claude-test", "prompt_file": "prompt.md", "max_tokens": 1777,
    "effort": "low", "bar_seconds": 60, "bars_lookback": 30,
    "price_per_mtok": {"input": 1.25, "output": 6.5, "cache_read": 0.125, "cache_write": 1.5},
}


@pytest.fixture
def prof(tmp_path):
    (tmp_path / "prompt.md").write_text("Decide.")
    path = tmp_path / "profile.yaml"
    path.write_text(yaml.safe_dump(PROFILE_VALUES))
    return profile.load(path, tmp_path)


def write_profile(tmp_path, data):
    (tmp_path / "prompt.md").write_text("Decide.")
    path = tmp_path / "profile.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def test_profile_loads_and_versions_its_prompt(prof, tmp_path):
    assert prof.model == "claude-test" and prof.prompt == "Decide." and prof.prices.input == D("1.25")
    (tmp_path / "prompt.md").write_text("Decide differently.")
    assert profile.load(tmp_path / "profile.yaml", tmp_path).prompt_version != prof.prompt_version


def test_the_committed_profile_has_no_model_yet():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    with pytest.raises(ConfigError) as err:
        profile.load(root / "agent" / "profile.yaml", root)
    assert "model: missing" in str(err.value) and "price_per_mtok.input: missing" in str(err.value)
    assert "prompt_file" not in str(err.value)  # the prompt itself is in place


@pytest.mark.parametrize("key, value, problem", [
    ("provider", "openai", "provider: must be one of: anthropic"),
    ("effort", "huge", "effort: must be one of"),
    ("prompt_file", "/etc/passwd", "inside the repository"),
    ("prompt_file", "../x.md", "inside the repository"),
    ("prompt_file", "missing.md", "cannot read"),
    ("max_tokens", 0, "max_tokens: must be at least 1"),
])
def test_profile_problems_are_reported(tmp_path, key, value, problem):
    data = copy.deepcopy(PROFILE_VALUES)
    data[key] = value
    with pytest.raises(ConfigError, match=problem):
        profile.load(write_profile(tmp_path, data), tmp_path)


def test_cost_counts_every_kind_of_token(prof):
    assert prof.cost(1000, 200, 4000, 0) == D("0.003050")  # 1.25e-3 + 1.3e-3 + 0.5e-3
    assert prof.cost(None, None, None, None) == 0


@pytest.fixture
def stamp(tmp_path):
    return agent.Stamp(eventlog.open_log(tmp_path / "log.db"), DAY, "preview", shadow=True)


def make_agent(prof, stamp, answers, latency=0.0, max_spend=D("1"), deadline=13):
    clock = ManualClock(NOW)
    backend = agent.ScriptedBackend(answers, clock, latency)
    return agent.Agent(backend, prof, deadline, max_spend, stamp, clock), backend


def calls(stamp):
    return stamp.conn.execute("SELECT source, status, response, decision, detail, prompt, cost_usd, requested_at,"
                              " answered_at, model, shadow FROM agent_calls ORDER BY id").fetchall()


def test_a_good_answer_is_used_and_logged_in_full(prof, stamp):
    reply = agent.Reply(json.dumps(ENTER), input_tokens=1000, output_tokens=200, cache_read_tokens=4000,
                        cache_write_tokens=0)
    a, backend = make_agent(prof, stamp, [reply], latency=2.5)
    out = a.decide(NOW, ["Decide.", "box"], '{"now":1}', CTX)
    assert out.usable and out.decision.action == "enter" and a.failures == 0
    [row] = calls(stamp)
    assert row[:3] == ("agent", "ok", json.dumps(ENTER))
    assert json.loads(row[3])["enter"]["max_entry_price"] == "0.32"
    assert row[5] == 'Decide.\n\nbox\n\n## Snapshot\n\n{"now":1}'  # the whole prompt
    assert D(row[6]) == D("0.00305") and a.spent == D("0.00305")
    assert row[7] == NOW.isoformat() and row[8] == datetime(2026, 11, 2, 10, 15, 2, 500000, tzinfo=ET).isoformat()
    assert row[9] == "scripted" and row[10] == 1


@pytest.mark.parametrize("answer, status", [
    (agent.Reply("not json"), agent.MALFORMED),
    (agent.Reply(json.dumps({**ENTER, "underlying": "QQQ"})), agent.INCONSISTENT),
    (agent.Reply(json.dumps(ENTER), refused=True, stop_reason="refusal"), agent.REFUSED),
    (agent.BackendTimeout("no answer within 13 s"), agent.LATE),
    (agent.BackendError("HTTP 529: overloaded"), agent.ERROR),
    (RuntimeError("boom"), agent.ERROR),
])
def test_unusable_answers_count_as_failures(prof, stamp, answer, status):
    a, _ = make_agent(prof, stamp, [answer, answer])
    out = a.decide(NOW, ["s"], "u", CTX)
    assert out.status == status and not out.usable and out.decision is None
    a.decide(NOW, ["s"], "u", CTX)
    assert a.failures == 2
    assert calls(stamp)[0][4]  # the reason is logged


def test_an_answer_past_the_deadline_is_late_even_if_good(prof, stamp):
    a, _ = make_agent(prof, stamp, [json.dumps(ENTER)], latency=13.5, deadline=13)
    out = a.decide(NOW, ["s"], "u", CTX)
    assert out.status == agent.LATE and "deadline is 13 s" in out.problems[0]


def test_a_good_answer_resets_the_failure_count(prof, stamp):
    a, _ = make_agent(prof, stamp, ["bad", "bad", json.dumps(ENTER)])
    for _ in range(3):
        a.decide(NOW, ["s"], "u", CTX)
    assert a.failures == 0


def test_the_spend_cap_stops_calls(prof, stamp):
    reply = agent.Reply(json.dumps(ENTER), input_tokens=400_000)  # $0.50 a call
    a, backend = make_agent(prof, stamp, [reply, reply, reply], max_spend=D("1.00"))
    assert a.decide(NOW, ["s"], "u", CTX).usable
    assert a.decide(NOW, ["s"], "u", CTX).usable
    out = a.decide(NOW, ["s"], "u", CTX)
    assert out.status == agent.CAPPED and len(backend.requests) == 2 and a.capped
    assert agent.spent_tonight(stamp.conn, DAY, "preview") == D("1.00")


def test_a_size_field_is_logged_as_a_violation(prof, stamp):
    obj = copy.deepcopy(ENTER)
    obj["enter"]["contracts"] = 4
    a, _ = make_agent(prof, stamp, [json.dumps(obj)])
    out = a.decide(NOW, ["s"], "u", CTX)
    assert out.usable and "contracts" in out.decision.keys
    assert "size field 'contracts' ignored" in calls(stamp)[0][4]


def test_the_rule_answers_through_the_same_validator(stamp):
    clock = ManualClock(NOW)
    rule = agent.RuleDecider(StandAside(), stamp, clock, "SPY")
    out = rule.decide(NOW, {"positions": []}, "u", CTX, shadow=True)
    assert out.usable and out.decision.action == "stand_aside"
    assert rule.decide(NOW, {"positions": [{"position_id": "p1"}]}, "u", CTX, shadow=True).decision.action == "hold"
    row = calls(stamp)[0]
    assert row[0] == "rule_shadow" and row[9] == "rule:stand_aside" and row[6] == "0"
    assert rule.decide(NOW, {"positions": []}, "u", CTX, shadow=False).source == "rule"


def test_a_broken_rule_decides_nothing(stamp):
    class Broken:
        name, version = "broken", "0"

        def decide(self, snapshot, underlying):
            raise KeyError("bars")
    out = agent.RuleDecider(Broken(), stamp, ManualClock(NOW), "SPY").decide(NOW, {}, "u", CTX, shadow=False)
    assert out.status == agent.ERROR and not out.usable


def test_replay_reuses_logged_answers(prof, stamp):
    a, _ = make_agent(prof, stamp, [json.dumps(ENTER), "garbled", agent.BackendError("down")])
    later = [NOW, NOW.replace(minute=16), NOW.replace(minute=17)]
    for at in later:
        a.decide(at, ["s"], "u", CTX)
    replay = agent.ReplayBackend(stamp.conn, DAY, "preview")
    assert replay.ask(["s"], "u", 13, later[0]).text == json.dumps(ENTER)
    assert replay.ask(["s"], "u", 13, later[1]).text == "garbled"
    with pytest.raises(agent.BackendError, match="was error"):
        replay.ask(["s"], "u", 13, later[2])
    with pytest.raises(agent.BackendError, match="no logged answer"):
        replay.ask(["s"], "u", 13, NOW.replace(minute=30))


class FakeMessages:
    def __init__(self, outcome):
        self.outcome = outcome
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return self.outcome


class FakeClient:
    def __init__(self, outcome):
        self.messages = FakeMessages(outcome)
        self.options = None

    def with_options(self, **options):
        self.options = options
        return self


def response(text, stop_reason="end_turn"):
    usage = SimpleNamespace(input_tokens=900, output_tokens=150, cache_read_input_tokens=3000,
                            cache_creation_input_tokens=0)
    content = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)]
    return SimpleNamespace(content=content, usage=usage, stop_reason=stop_reason)


def test_anthropic_request_caches_the_system_text_and_never_retries(prof):
    client = FakeClient(response('{"action": "hold"}'))
    reply = agent.AnthropicBackend(prof, client).ask(["Decide.", "box"], "snap", 13, NOW)
    assert client.options == {"timeout": 13, "max_retries": 0}
    kw = client.messages.kwargs
    assert kw["model"] == "claude-test" and kw["max_tokens"] == 1777
    assert kw["system"] == [{"type": "text", "text": "Decide."},
                            {"type": "text", "text": "box", "cache_control": {"type": "ephemeral"}}]
    assert kw["messages"] == [{"role": "user", "content": "snap"}]
    assert kw["output_config"] == {"format": {"type": "json_schema", "schema": contract.SCHEMA}, "effort": "low"}
    assert "fallbacks" not in kw  # the release pins the model
    assert reply == agent.Reply('{"action": "hold"}', 900, 150, 3000, 0, False, "end_turn")


def test_anthropic_effort_can_be_omitted_and_refusals_are_flagged(prof):
    from dataclasses import replace
    client = FakeClient(response("", stop_reason="refusal"))
    reply = agent.AnthropicBackend(replace(prof, effort="omit"), client).ask(["s"], "u", 13, NOW)
    assert "effort" not in client.messages.kwargs["output_config"] and reply.refused


REQUEST = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")


@pytest.mark.parametrize("error, raised, text", [
    (anthropic.APITimeoutError(request=REQUEST), agent.BackendTimeout, "within 13 s"),
    (anthropic.APIConnectionError(request=REQUEST), agent.BackendError, "connection"),
    (anthropic.APIStatusError("overloaded", response=httpx2.Response(529, request=REQUEST), body=None),
     agent.BackendError, "HTTP 529"),
])
def test_anthropic_errors_become_backend_errors(prof, error, raised, text):
    with pytest.raises(raised, match=text):
        agent.AnthropicBackend(prof, FakeClient(error)).ask(["s"], "u", 13, NOW)


def test_replay_uses_each_logged_answer_once_and_never_early(prof, stamp):
    a, _ = make_agent(prof, stamp, [json.dumps(ENTER), "second"])
    t0, t1 = NOW.replace(microsecond=734000), NOW.replace(second=37, microsecond=900000)
    a.decide(t0, ["s"], "u", CTX)
    a.decide(t1, ["s"], "u", CTX)
    replay = agent.ReplayBackend(stamp.conn, DAY, "preview", tolerance_seconds=2)
    assert replay.answers == 2 and replay.decision_times == [t0, t1]
    with pytest.raises(agent.BackendError, match="no logged answer"):
        replay.ask(["s"], "u", 13, NOW)  # 09:15:00.734 was asked for 0.734 s later: lookahead (review R18)
    assert replay.ask(["s"], "u", 13, NOW.replace(second=1)).text == json.dumps(ENTER)  # 0.266 s after it
    with pytest.raises(agent.BackendError, match="no logged answer"):
        replay.ask(["s"], "u", 13, NOW.replace(second=2))  # already used
    with pytest.raises(agent.BackendError, match="no logged answer"):
        replay.ask(["s"], "u", 13, NOW.replace(second=40))  # 2.1 s after 09:15:37.9: past the tolerance
    assert replay.ask(["s"], "u", 13, NOW.replace(second=38)).text == "second"


def test_replay_reports_how_long_each_answer_took_live(prof, stamp):
    clock = ManualClock(NOW)

    class Slow:
        model, prompt_version = "m", "v"

        def ask(self, system, user, deadline_seconds, decided_at):
            clock.set(clock.now() + timedelta(seconds=4.5))
            return agent.Reply(text=json.dumps(ENTER))
    live = agent.Agent(Slow(), prof, 13, D("1"), stamp, clock)
    live.decide(NOW, ["s"], "u", CTX)
    replay = agent.ReplayBackend(stamp.conn, DAY, "preview")
    assert replay.last_latency == timedelta(0)
    replay.ask(["s"], "u", 13, NOW)
    assert replay.last_latency == timedelta(seconds=4.5)


def test_a_missing_anthropic_package_is_a_clear_backend_error(monkeypatch):
    import sys
    from core.decision import agent as agent_module
    monkeypatch.setitem(sys.modules, "anthropic", None)  # as if it were not installed
    with pytest.raises(agent_module.BackendError, match="anthropic package is not installed"):
        agent_module.AnthropicBackend(SimpleNamespace(model="m", max_tokens=10, effort="omit"))
