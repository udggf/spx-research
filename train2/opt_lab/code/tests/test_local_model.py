"""A model run by Ollama on this computer, and the model check, with fakes: no Ollama, no network."""
import io
import json
import sys
import urllib.error
from datetime import datetime
from pathlib import Path

import pytest
import yaml

from core.clock import ET
from core.config import ConfigError
from core.decision import agent, contract, profile
from test_decision import ENTER

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import model_check  # noqa: E402

NOW = datetime(2026, 11, 2, 10, 15, tzinfo=ET)
LOCAL = {"provider": "ollama", "model": "qwen3.5:9b", "prompt_file": "agent/prompts/v1.md", "max_tokens": 600,
         "effort": "none", "bar_seconds": 60, "bars_lookback": 20,
         "endpoint": {"base_url": "http://localhost:11434", "answer_format": "schema", "context_tokens": 8192},
         "price_per_mtok": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}}


def write(tmp_path, **changes):
    path = tmp_path / "profile.yaml"
    path.write_text(yaml.safe_dump({**LOCAL, **changes}))
    return path


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Opener:
    def __init__(self, outcome):
        self.outcome, self.request, self.timeout = outcome, None, None

    def __call__(self, request, timeout):
        self.request, self.timeout = request, timeout
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return Response(json.dumps(self.outcome).encode())


def ollama_reply(content):
    return {"model": "qwen3.5:9b", "message": {"role": "assistant", "content": content}, "done": True,
            "done_reason": "stop", "prompt_eval_count": 2050, "eval_count": 131}


def test_an_ollama_profile_loads(tmp_path):
    p = profile.load(write(tmp_path), ROOT)
    assert (p.provider, p.base_url, p.answer_format, p.effort) == ("ollama", "http://localhost:11434", "schema", "none")


@pytest.mark.parametrize("changes, problem", [
    ({"endpoint": {"base_url": "https://ollama.example.com", "answer_format": "schema", "context_tokens": 8192}},
     "Ollama on this computer"),
    ({"endpoint": {"base_url": "http://localhost:11434", "answer_format": "yaml", "context_tokens": 8192}},
     "answer_format: must be one of"),
    ({"endpoint": {"base_url": "http://localhost:11434", "answer_format": "schema"}}, "context_tokens: missing"),
    ({"effort": "low"}, "effort: must be one of: none, on"),
    ({"endpoint": {"base_url": "http://localhost:11434", "answer_format": "schema", "context_tokens": 8192,
                   "api_key_env": "K"}}, "api_key_env: unknown key"),
])
def test_an_ollama_profile_is_checked(tmp_path, changes, problem):
    with pytest.raises(ConfigError, match=problem):
        profile.load(write(tmp_path, **changes), ROOT)


def test_the_request_switches_thinking_off_and_holds_the_answer_to_the_schema(tmp_path):
    opener = Opener(ollama_reply(json.dumps(ENTER)))
    backend = agent.OllamaBackend(profile.load(write(tmp_path), ROOT), opener=opener)
    got = backend.ask(["Decide.", "box"], "snap", 45, NOW)
    assert opener.request.full_url == "http://localhost:11434/api/chat" and opener.timeout == 45
    body = json.loads(opener.request.data)
    assert body["think"] is False and body["stream"] is False and body["format"] == contract.SCHEMA
    assert body["options"] == {"num_predict": 600, "num_ctx": 8192} and body["model"] == "qwen3.5:9b"
    assert "## Answer format" in backend.extra_system and len(backend.extra_system) < 300  # the schema is enforced
    assert got == agent.Reply(json.dumps(ENTER), 2050, 131, 0, 0, False, "stop")


def test_thinking_on_and_plain_json_when_chosen(tmp_path):
    opener = Opener(ollama_reply("{}"))
    prof = profile.load(write(tmp_path, effort="on", endpoint={"base_url": "http://localhost:11434",
                                                                "answer_format": "json", "context_tokens": 8192}), ROOT)
    backend = agent.OllamaBackend(prof, opener=opener)
    backend.ask(["s"], "u", 45, NOW)
    body = json.loads(opener.request.data)
    assert body["think"] is True and body["format"] == "json"
    assert json.dumps(contract.SCHEMA, sort_keys=True) in backend.extra_system  # spelled out when not enforced


def test_ollama_not_running_says_so(tmp_path):
    backend = agent.OllamaBackend(profile.load(write(tmp_path), ROOT),
                                  opener=Opener(urllib.error.URLError(ConnectionRefusedError(61, "refused"))))
    with pytest.raises(agent.BackendError, match="is it running"):
        backend.ask(["s"], "u", 45, NOW)


def test_the_factory_builds_the_ollama_backend(tmp_path):
    assert isinstance(agent.backend_for(profile.load(write(tmp_path), ROOT)), agent.OllamaBackend)


def test_the_model_check_times_and_checks_each_answer(tmp_path, capsys):
    path = write(tmp_path)
    hold = json.dumps({**ENTER, "action": "stand_aside", "enter": None})
    backend = agent.ScriptedBackend([agent.Reply(hold, 2000, 120), agent.Reply(hold, 2000, 120), "not json"])
    code = model_check.main(["--calls", "3", "--deadline", "30", "--profile", str(path)],
                            backend_factory=lambda prof: backend)
    out = capsys.readouterr().out
    assert code == 2  # one answer was not usable
    assert "ollama · qwen3.5:9b · 3 made-up decisions, deadline 30 s" in out
    assert "stand_aside" in out and "NOT USABLE (malformed)" in out and "Answers usable: 2 of 3." in out
    system, user = backend.requests[0]
    assert system[0].startswith("You make the trading decisions") and json.loads(user)["underlying"]["mid"]
    assert json.loads(user)["underlying"]["age_seconds"] >= 0 and len(json.loads(user)["bars"]) == 20


def test_the_model_check_will_not_spend_money_unasked(tmp_path, capsys):
    paid = write(tmp_path, provider="openai_compatible", effort="omit",
                 endpoint={"base_url": "https://api.groq.com/openai/v1", "api_key_env": "GROQ_API_KEY"},
                 price_per_mtok={"input": 0.1, "output": 0.4, "cache_read": 0, "cache_write": 0})
    assert model_check.main(["--calls", "5", "--deadline", "30", "--profile", str(paid)]) == 1
    assert "charges per token" in capsys.readouterr().err


def test_a_prompt_that_may_not_fit_the_context_is_refused_not_cut(tmp_path):
    prof = profile.load(write(tmp_path, endpoint={"base_url": "http://localhost:11434", "answer_format": "schema",
                                                  "context_tokens": 4096}), ROOT)
    opener = Opener(ollama_reply("{}"))
    backend = agent.OllamaBackend(prof, opener=opener)
    with pytest.raises(agent.BackendError, match="may not fit the model's context of 4096 tokens"):
        backend.ask(["x" * 12_000], "snap" * 500, 45, NOW)  # about 4,700 tokens of prompt plus 600 of answer
    assert opener.request is None  # never sent, so never silently cut
    backend.ask(["x" * 6_000], "snap", 45, NOW)  # 2,000 + 600 fits


def test_the_test_profile_for_this_computer_loads_and_fits_its_context():
    import tempfile
    from datetime import timedelta
    from decimal import Decimal
    from core.clock import at_et
    from core.decision import bundle
    prof = profile.load(ROOT / "agent" / "profile.local.yaml", ROOT)
    assert (prof.provider, prof.model, prof.effort, prof.answer_format) == ("ollama", "qwen3.5:9b", "none", "schema")
    assert prof.prices.input == prof.prices.output == 0
    cfg = model_check.sample_config(Path(tempfile.mkdtemp()))
    night = model_check.MadeUpNight(cfg, prof)
    now = night.start + timedelta(seconds=prof.bar_seconds * prof.bars_lookback)
    night.run_until(now)
    backend = agent.OllamaBackend(prof, opener=Opener(ollama_reply("{}")))
    system = [prof.prompt, bundle.box(cfg, "SPY", 100, at_et(model_check.DAY, cfg.session.flatten)),
              backend.extra_system]
    user = bundle.render(bundle.snapshot(now, cfg, night.market, prof.bars_lookback, [], None,
                                         bundle.SessionView("trading", 0, Decimal(0), Decimal(0))))
    assert backend.prompt_tokens_at_most(system, user) + prof.max_tokens <= prof.context_tokens
    backend.ask(system, user, 60, now)  # not refused


def test_the_model_check_can_try_another_model(tmp_path, capsys):
    hold = json.dumps({**ENTER, "action": "stand_aside", "enter": None})
    seen = []
    model_check.main(["--calls", "1", "--deadline", "30", "--profile", str(ROOT / "agent" / "profile.local.yaml"),
                      "--model", "qwen3.5:4b"],
                     backend_factory=lambda prof: seen.append(prof.model) or agent.ScriptedBackend([hold]))
    assert seen == ["qwen3.5:4b"] and "qwen3.5:4b" in capsys.readouterr().out


def test_the_setup_script_is_plain_ascii_for_windows_powershell():
    data = (ROOT / "tools" / "setup_local_model.ps1").read_bytes()
    assert all(b < 128 for b in data)
    assert b"--profile agent\\profile.local.yaml" in data
