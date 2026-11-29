"""The agent profile: which model answers, with which prompt, from which input bundle (CLAUDE.md: a release pins
code, model, prompt version and input bundle version).

`agent/profile.yaml` is committed with the code, so changing any of it is a new release. Like the owner's config,
it is loaded strictly: every key must be filled, nothing has a default, and a null or unknown key is an error.
The prompt's version is the SHA-256 of the prompt file, so an edited prompt can never pass as the old one.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

from core.config import ConfigError, _choice, _Invalid, _StrictLoader, _text, _usd, _walk, _whole

# anthropic: Claude through the Anthropic API. openai_compatible: any provider that takes OpenAI-style chat requests,
# which covers Qwen (Alibaba Model Studio), DeepSeek, OpenAI and Gemini; its `endpoint` section names the address and
# the environment variable that holds the key.
# ollama: a model run by Ollama on this same computer (Qwen, for one), through Ollama's own interface, which can switch
# the model's thinking off and hold the answer to the decision format.
PROVIDERS = ("anthropic", "openai_compatible", "ollama")
DECIDES = ("free", "menu")  # free: the agent designs the trade; menu: it picks one of code's setups (core/decision/menu.py)
EFFORTS = ("low", "medium", "high", "xhigh", "max", "omit")  # omit: send no effort (models without the setting)
OPENAI_EFFORTS = ("low", "medium", "high", "omit")  # sent as reasoning_effort; omit for Qwen and DeepSeek
OLLAMA_THINKING = ("none", "on")  # none: the model answers without thinking first (fast); on: it thinks first
ANSWER_FORMATS = ("schema", "json")  # schema: the server holds the answer to the contract; json: any JSON object


@dataclass(frozen=True)
class Prices:
    """USD per million tokens, as the provider bills them."""
    input: Decimal
    output: Decimal
    cache_read: Decimal
    cache_write: Decimal


@dataclass(frozen=True)
class Profile:
    provider: str
    model: str
    prompt: str  # the prompt file's text
    prompt_version: str
    max_tokens: int
    effort: str
    bar_seconds: int
    bars_lookback: int
    prices: Prices
    base_url: str | None = None  # openai_compatible and ollama
    api_key_env: str | None = None  # openai_compatible only: the environment variable holding the key
    answer_format: str | None = None  # openai_compatible and ollama: "schema" or "json"
    context_tokens: int | None = None  # ollama only: how much the model reads at once (Ollama's num_ctx)
    min_seconds_between_calls: float | None = None  # openai_compatible: pace the calls (a provider's rate limit)
    thinking_off: bool = False  # openai_compatible: send enable_thinking false (Alibaba's Qwen 3)
    decides: str = "free"  # the optional `decides` key: free (left out) or menu (owner, 3 November 2026)

    def cost(self, input_tokens: int | None, output_tokens: int | None, cache_read: int | None,
             cache_write: int | None) -> Decimal:
        p, million = self.prices, Decimal(1_000_000)
        return (Decimal(input_tokens or 0) * p.input + Decimal(output_tokens or 0) * p.output
                + Decimal(cache_read or 0) * p.cache_read + Decimal(cache_write or 0) * p.cache_write) / million


def _relative_file(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute() or ".." in Path(value).parts:
        raise _Invalid("must be a file path inside the repository")
    return value


_SCHEMA = {
    "provider": _choice(PROVIDERS),
    "model": _text,
    "prompt_file": _relative_file,
    "max_tokens": _whole(1),
    "effort": _choice(EFFORTS),
    "bar_seconds": _whole(1),
    "bars_lookback": _whole(1),
    "decides": _choice(DECIDES),
    "price_per_mtok": {
        "input": _usd(zero_allowed=True),
        "output": _usd(zero_allowed=True),
        "cache_read": _usd(zero_allowed=True),
        "cache_write": _usd(zero_allowed=True),
    },
}


LOCAL = ("http://localhost:", "http://127.0.0.1:", "http://localhost/", "http://127.0.0.1/")


def is_local(url: str) -> bool:
    """A model server on this same computer (Ollama, LM Studio): plain http, never leaving the machine."""
    return url.startswith(LOCAL)


def _address(value: Any) -> str:
    if not isinstance(value, str) or " " in value or not (value.startswith("https://") or is_local(value)):
        raise _Invalid("must be an https:// address, or http://localhost:<port> for a model on this computer")
    return value.rstrip("/")


def _env_name(value: Any) -> str:
    if value == "none":
        return value  # a local model server needs no key; checked against the address below
    if not isinstance(value, str) or not value or not all(c.isupper() or c.isdigit() or c == "_" for c in value):
        raise _Invalid("must be an environment variable name, like DASHSCOPE_API_KEY, or none for a local model")
    return value


# answer_format, optional for openai_compatible: json (left out: as before) asks for any JSON object; schema sends the
# decision contract's JSON schema, which the server then holds the answer to (LM Studio refuses json and needs it).
def _seconds(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 600:
        raise _Invalid("must be a number of seconds above 0, up to 600")
    return float(value)


# min_seconds_between_calls, optional: the least time between two calls, so a provider's per-minute limit (Gemini's
# free tier: 15 a minute) is never hit and a refused call never stands in for a decision on the bench
def _thinking(value: Any) -> str:
    if value is False or value == "off":  # YAML reads a bare off as false
        return "off"
    raise _Invalid("must be off")


# thinking: off, optional: send enable_thinking false (Alibaba Model Studio's Qwen 3 models think first otherwise,
# past any deadline); left out, nothing is sent
_ENDPOINT = {"base_url": _address, "api_key_env": _env_name, "answer_format": _choice(ANSWER_FORMATS),
             "min_seconds_between_calls": _seconds, "thinking": _thinking}


def _local(value: Any) -> str:
    if not isinstance(value, str) or " " in value or not is_local(value):
        raise _Invalid("must be http://localhost:<port>: Ollama on this computer")
    return value.rstrip("/")


_OLLAMA_ENDPOINT = {"base_url": _local, "answer_format": _choice(ANSWER_FORMATS), "context_tokens": _whole(1)}


@dataclass(frozen=True)
class BundleSettings:
    bar_seconds: int
    bars_lookback: int


def load_bundle(path: Path) -> BundleSettings:
    """Only the input-bundle settings: what a rule-only run needs, with no model chosen yet."""
    path = Path(path)
    try:
        data = yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None
    errors: list[str] = []
    if isinstance(data, dict):
        data = {key: data.get(key) for key in ("bar_seconds", "bars_lookback")}
    values = _walk({"bar_seconds": _SCHEMA["bar_seconds"], "bars_lookback": _SCHEMA["bars_lookback"]}, data, "",
                   errors)
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    return BundleSettings(**values)


def load(path: Path, repo: Path) -> Profile:
    path = Path(path)
    try:
        data = yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None
    return from_data(data, repo, str(path))


def from_data(data: Any, repo: Path, where: str) -> Profile:
    """A profile from already-read values (the research bench's candidates), as strictly as `load`."""
    errors: list[str] = []
    schema = dict(_SCHEMA)
    openai = isinstance(data, dict) and data.get("provider") == "openai_compatible"
    ollama = isinstance(data, dict) and data.get("provider") == "ollama"
    if openai:
        schema["endpoint"] = _ENDPOINT
        schema["effort"] = _choice(OPENAI_EFFORTS)
    if ollama:
        schema["endpoint"] = _OLLAMA_ENDPOINT
        schema["effort"] = _choice(OLLAMA_THINKING)
    values = _walk(schema, data, "", errors,
                   frozenset({"decides", "endpoint.answer_format", "endpoint.min_seconds_between_calls",
                              "endpoint.thinking"}) if openai else frozenset({"decides"}))
    if openai and not errors and values["endpoint"]["api_key_env"] == "none" \
            and not is_local(values["endpoint"]["base_url"]):
        errors.append("endpoint.api_key_env: none is only for a model on this computer (http://localhost)")
    prompt = ""
    if not errors:
        prompt_path = Path(repo) / values["prompt_file"]
        try:
            prompt = prompt_path.read_text("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"prompt_file: cannot read {prompt_path}: {exc}")
        else:
            if not prompt.strip():
                errors.append(f"prompt_file: {prompt_path} is empty")
    if errors:
        raise ConfigError(f"{where}:\n  " + "\n  ".join(errors))
    return Profile(
        provider=values["provider"],
        model=values["model"],
        prompt=prompt,
        prompt_version=hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12],
        max_tokens=values["max_tokens"],
        effort=values["effort"],
        bar_seconds=values["bar_seconds"],
        bars_lookback=values["bars_lookback"],
        prices=Prices(**values["price_per_mtok"]),
        base_url=values["endpoint"]["base_url"] if openai or ollama else None,
        api_key_env=values["endpoint"]["api_key_env"] if openai else None,
        answer_format=(values["endpoint"]["answer_format"] or "json") if openai or ollama else None,
        context_tokens=values["endpoint"]["context_tokens"] if ollama else None,
        min_seconds_between_calls=values["endpoint"]["min_seconds_between_calls"] if openai else None,
        thinking_off=bool(openai and values["endpoint"]["thinking"] == "off"),
        decides=values["decides"] or "free",
    )
