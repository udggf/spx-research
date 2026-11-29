"""Asking for a decision (SPEC §6): the agent, through a provider backend, and the rule plugin, through the same
validator, both logged in full to `agent_calls`.

The agent's answer must arrive within the owner's deadline; the request itself is cut off then and never retried
(an answer that would arrive later is stale). A timeout, an API error, a refusal, a malformed or inconsistent
answer each count as a failure; after the owner's number of failures in a row the engine applies the owner's
`on_repeated_failure`. Once tonight's spend reaches the owner's cap, no more calls are made.

No server-side model fallback is used: the release pins the model, so a refused request means no decision
(stand aside, open positions keep their plans), never a different model's answer.

Replay re-uses logged answers through `ReplayBackend`; the agent's output is not repeatable, so a replayed night
must never call the model again unless the bench asks for a fresh run.
"""
from __future__ import annotations

import json
import os
import socket
import time
import sqlite3
import urllib.error
import urllib.request
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Callable, Mapping, Protocol, Sequence

from core import eventlog
from core.clock import Clock
from core.decision import contract, menu, validate
from core.decision.bundle import BUNDLE_VERSION, MENU_BUNDLE_VERSION
from core.decision.profile import Profile
from core.decision.rule import Rule

OK, MALFORMED, INCONSISTENT = validate.OK, validate.MALFORMED, validate.INCONSISTENT


def answer_schema(profile: Profile) -> dict:
    """The answer's JSON schema: the decision contract, or the menu's pick when the profile says `decides: menu`."""
    return menu.SCHEMA if profile.decides == "menu" else contract.SCHEMA


def bundle_version(profile: Profile) -> str:
    """What the agent saw, logged with each call: a menu agent's snapshot also lists the setups."""
    return MENU_BUNDLE_VERSION if profile.decides == "menu" else BUNDLE_VERSION
LATE, ERROR, REFUSED, CAPPED = "late", "error", "refused", "capped"


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cache_read_tokens: int | None = None
    cache_write_tokens: int | None = None
    refused: bool = False
    stop_reason: str | None = None


class BackendError(RuntimeError):
    """The request failed: no answer."""


class BackendTimeout(BackendError):
    """No answer within the deadline."""


class Backend(Protocol):
    model: str

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply: ...


class AnthropicBackend:
    """Claude through the Anthropic API. The static system text is cached; the answer is constrained to the decision
    contract's JSON schema."""

    def __init__(self, profile: Profile, client=None):
        try:
            import anthropic  # imported here so tests and rule-only runs need no API package or key
        except ImportError:
            raise BackendError("the anthropic package is not installed: run  pip install -e .  in the bot's "
                               "folder") from None

        self._anthropic = anthropic
        self._client = client if client is not None else anthropic.Anthropic()
        self.model = profile.model
        self._max_tokens = profile.max_tokens
        self._output_config: dict = {"format": {"type": "json_schema", "schema": answer_schema(profile)}}
        if profile.effort != "omit":
            self._output_config["effort"] = profile.effort

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply:
        blocks = [{"type": "text", "text": text} for text in system]
        blocks[-1]["cache_control"] = {"type": "ephemeral"}  # the system text is the same all night
        try:
            response = self._client.with_options(timeout=deadline_seconds, max_retries=0).messages.create(
                model=self.model,
                max_tokens=self._max_tokens,
                system=blocks,
                messages=[{"role": "user", "content": user}],
                output_config=self._output_config,
            )
        except self._anthropic.APITimeoutError as exc:
            raise BackendTimeout(f"no answer within {deadline_seconds} s") from exc
        except self._anthropic.APIConnectionError as exc:
            raise BackendError(f"connection: {exc}") from exc
        except self._anthropic.APIStatusError as exc:
            raise BackendError(f"HTTP {exc.status_code}: {exc.message}") from exc
        usage = response.usage
        text = "".join(block.text for block in response.content if block.type == "text")
        return Reply(
            text=text,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=usage.cache_read_input_tokens,
            cache_write_tokens=usage.cache_creation_input_tokens,
            refused=response.stop_reason == "refusal",
            stop_reason=response.stop_reason,
        )


class OpenAICompatibleBackend:
    """Any provider that takes OpenAI-style chat requests: Qwen (Alibaba Model Studio), DeepSeek, OpenAI, Gemini. Plain
    HTTPS from the standard library, so no extra package. The answer is asked for as a JSON object and the decision
    contract's schema is written into the system text (`extra_system`, logged with the prompt), because these
    providers do not all enforce a schema; `validate.py` checks the answer as it checks every answer. The request is
    cut off at the deadline and never retried. The key is read from the environment variable the profile names, so it
    lives in the env file outside the repository."""

    def __init__(self, profile: Profile, environ: Mapping[str, str] | None = None, opener=None):
        environ = os.environ if environ is None else environ
        key = None if profile.api_key_env == "none" else environ.get(profile.api_key_env or "")
        if profile.api_key_env != "none" and not key:
            raise BackendError(f"{profile.api_key_env} is not set: put the {profile.model} API key in the env file")
        self._key = key  # None: a local model server, which takes no key
        self._url = f"{profile.base_url}/chat/completions"
        self._opener = opener or urllib.request.urlopen
        self.model = profile.model
        self._max_tokens = profile.max_tokens
        self._effort = profile.effort
        self._gap = profile.min_seconds_between_calls
        self._thinking_off = profile.thinking_off
        self._last_call: float | None = None
        self._sleep = time.sleep
        schema = answer_schema(profile)
        self.extra_system = ("## Answer format\n\nAnswer with one JSON object, and nothing else, that matches this JSON "
                             "schema exactly:\n\n" + json.dumps(schema, sort_keys=True))
        # schema: the server holds the answer to the contract (LM Studio refuses json_object and takes only this)
        self._format = ({"type": "json_schema", "json_schema": {"name": "decision", "strict": True,
                                                                "schema": schema}}
                        if profile.answer_format == "schema" else {"type": "json_object"})

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply:
        if self._gap:  # the provider's per-minute limit: wait rather than be refused
            if self._last_call is not None:
                wait = self._gap - (time.monotonic() - self._last_call)
                if wait > 0:
                    self._sleep(wait)
            self._last_call = time.monotonic()
        body: dict = {
            "model": self.model,
            "max_tokens": self._max_tokens,
            "messages": [{"role": "system", "content": "\n\n".join(system)}, {"role": "user", "content": user}],
            "response_format": self._format,
        }
        if self._effort != "omit":
            body["reasoning_effort"] = self._effort
        if self._thinking_off:
            body["enable_thinking"] = False  # Alibaba Model Studio: answer without thinking first
        headers = {"Content-Type": "application/json"}
        if self._key:
            headers["Authorization"] = f"Bearer {self._key}"
        request = urllib.request.Request(self._url, data=json.dumps(body).encode("utf-8"), method="POST",
                                         headers=headers)
        try:
            with self._opener(request, timeout=deadline_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read()[:300].decode("utf-8", "replace") if exc.fp else ""
            raise BackendError(f"HTTP {exc.code}: {detail}") from exc
        except (socket.timeout, TimeoutError) as exc:
            raise BackendTimeout(f"no answer within {deadline_seconds} s") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                raise BackendTimeout(f"no answer within {deadline_seconds} s") from exc
            raise BackendError(f"connection: {exc.reason}") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise BackendError("the provider's reply is not JSON") from exc
        try:
            choice = payload["choices"][0]
            text = choice["message"].get("content") or ""
            thought = choice["message"].get("reasoning_content") or choice["message"].get("reasoning") or ""
            finish = choice.get("finish_reason")
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise BackendError(f"unexpected reply shape: {str(payload)[:200]}") from exc
        if not text.strip() and thought and finish != "content_filter":  # a thinking model that used its whole allowance before answering
            raise BackendError(f"the model thought ({len(thought)} characters) and gave no answer (finish: {finish}): "
                               "switch its thinking off, or raise max_tokens in the profile")
        usage = payload.get("usage") or {}
        prompt_tokens = usage.get("prompt_tokens")
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        return Reply(
            text=text,
            input_tokens=None if prompt_tokens is None else prompt_tokens - cached,
            output_tokens=usage.get("completion_tokens"),
            cache_read_tokens=cached,
            cache_write_tokens=0,
            refused=finish == "content_filter",
            stop_reason=finish,
        )


CHARS_PER_TOKEN_FLOOR = 3  # English and JSON run about 4 characters a token; 3 errs on the side of too long


class OllamaBackend:
    """A model run by Ollama on this computer, through Ollama's own chat interface: thinking can be switched off there
    (its OpenAI-style address ignores that for Qwen), and with `answer_format: schema` Ollama holds the answer to the
    decision contract's JSON schema. Free per call; the speed is the computer's (`tools/model_check.py` measures it).
    The request is cut off at the deadline and never retried.

    Ollama silently drops the start of a prompt longer than the model's context, which would be the instructions, so
    the context is set on every request (`context_tokens`), and a prompt that might not fit with its answer is refused
    before it is sent."""

    def __init__(self, profile: Profile, opener=None):
        self._url = f"{profile.base_url}/api/chat"
        self._opener = opener or urllib.request.urlopen
        self.model = profile.model
        self._max_tokens = profile.max_tokens
        self._context = profile.context_tokens
        self._think = profile.effort == "on"
        schema = answer_schema(profile)
        if profile.answer_format == "schema":
            self._format: dict | str = schema
            self.extra_system = ("## Answer format\n\nAnswer with one JSON object in the decision format; every field "
                                 "is required, with null for the blocks the action does not use.")
        else:
            self._format = "json"
            self.extra_system = ("## Answer format\n\nAnswer with one JSON object, and nothing else, that matches this "
                                 "JSON schema exactly:\n\n" + json.dumps(schema, sort_keys=True))

    def prompt_tokens_at_most(self, system: Sequence[str], user: str) -> int:
        return -(-sum(len(t) for t in [*system, user]) // CHARS_PER_TOKEN_FLOOR)

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply:
        needed = self.prompt_tokens_at_most(system, user) + self._max_tokens
        if needed > self._context:
            raise BackendError(f"the prompt (up to about {needed - self._max_tokens} tokens) and the answer "
                               f"({self._max_tokens}) may not fit the model's context of {self._context} tokens: raise "
                               "context_tokens in the profile, or lower max_tokens")
        body = {
            "model": self.model,
            "messages": [{"role": "system", "content": "\n\n".join(system)}, {"role": "user", "content": user}],
            "stream": False,
            "think": self._think,
            "format": self._format,
            "options": {"num_predict": self._max_tokens, "num_ctx": self._context},
        }
        request = urllib.request.Request(self._url, data=json.dumps(body).encode("utf-8"), method="POST",
                                         headers={"Content-Type": "application/json"})
        try:
            with self._opener(request, timeout=deadline_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read()[:300].decode("utf-8", "replace") if exc.fp else ""
            raise BackendError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (socket.timeout, TimeoutError) as exc:
            raise BackendTimeout(f"no answer within {deadline_seconds} s") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                raise BackendTimeout(f"no answer within {deadline_seconds} s") from exc
            raise BackendError(f"cannot reach Ollama at {self._url} (is it running?): {exc.reason}") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise BackendError("Ollama's reply is not JSON") from exc
        try:
            text = payload["message"].get("content") or ""
        except (KeyError, TypeError, AttributeError) as exc:
            raise BackendError(f"unexpected reply shape: {str(payload)[:200]}") from exc
        return Reply(text=text, input_tokens=payload.get("prompt_eval_count"),
                     output_tokens=payload.get("eval_count"), cache_read_tokens=0, cache_write_tokens=0,
                     refused=False, stop_reason=payload.get("done_reason"))


def backend_for(profile: Profile) -> Backend:
    """The backend the profile's provider calls for."""
    if profile.provider == "openai_compatible":
        return OpenAICompatibleBackend(profile)
    if profile.provider == "ollama":
        return OllamaBackend(profile)
    return AnthropicBackend(profile)


class ScriptedBackend:
    """Answers from a list, for tests: each item is a Reply, an exception to raise, or a callable taking the user
    text. `latency` seconds pass on the clock during each call."""

    def __init__(self, answers: list, clock=None, latency: float = 0.0, model: str = "scripted"):
        self.answers = list(answers)
        self.clock = clock
        self.latency = latency
        self.model = model
        self.requests: list[tuple[Sequence[str], str]] = []

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply:
        self.requests.append((system, user))
        if self.clock is not None and self.latency:
            self.clock.advance(timedelta(seconds=self.latency))
        item = self.answers.pop(0) if self.answers else BackendError("the script has no more answers")
        if callable(item) and not isinstance(item, BaseException):
            item = item(user)
        if isinstance(item, BaseException):
            raise item
        return item if isinstance(item, Reply) else Reply(text=item)


class ReplayBackend:
    """The answers a night's log holds, each used once. A replay decides at the live night's own decision times
    (`decision_times`, so it never drifts from them), and an answer is used only for a decision at or after the
    moment it was asked for, up to `tolerance_seconds` later (a replay ticks on whole seconds): never one asked for
    later, which would be lookahead (review R18). `last_latency` is how long the answer took live, so the replay
    can act on it no sooner than live did."""

    def __init__(self, conn: sqlite3.Connection, session_date: date, env: str, tolerance_seconds: float = 0.0):
        rows = conn.execute(
            "SELECT decided_at, response, model, status, prompt_version, requested_at, answered_at, bundle_version"
            " FROM agent_calls"
            " WHERE session_date = ? AND env = ? AND source = 'agent' ORDER BY id",
            (session_date.isoformat(), env),
        ).fetchall()
        self.model = rows[0][2] if rows else "replay"
        self.prompt_version = rows[0][4] if rows else "replay"
        self.decides = "menu" if rows and rows[0][7] == MENU_BUNDLE_VERSION else "free"  # what the live agent did
        self._answers = [(datetime.fromisoformat(r[0]), r[1], r[3], _took(r[5], r[6])) for r in rows]
        self._used: set[int] = set()
        self._tolerance = timedelta(seconds=tolerance_seconds)
        self.last_latency = timedelta(0)

    @property
    def answers(self) -> int:
        return len(self._answers)

    @property
    def decision_times(self) -> list[datetime]:
        return sorted(at for at, _, _, _ in self._answers)

    def ask(self, system: Sequence[str], user: str, deadline_seconds: float, decided_at: datetime) -> Reply:
        usable = [(at, n) for n, (at, _, _, _) in enumerate(self._answers)
                  if n not in self._used and timedelta(0) <= decided_at - at <= self._tolerance]
        if not usable:
            raise BackendError(f"no logged answer for {decided_at.isoformat()}")
        n = min(usable)[1]
        self._used.add(n)
        _, response, status, self.last_latency = self._answers[n]
        if status in (ERROR, LATE, CAPPED):
            raise BackendError(f"the logged call was {status}")
        return Reply(text=response, refused=status == REFUSED)


def _took(requested: str | None, answered: str | None) -> timedelta:
    if not requested or not answered:
        return timedelta(0)
    return max(timedelta(0), datetime.fromisoformat(answered) - datetime.fromisoformat(requested))


class ClockFuture:
    """A call already made, whose answer counts as arrived once the replay's clock reaches `ready_at`."""

    def __init__(self, value, ready_at: datetime, clock: Clock):
        self._value, self.ready_at, self._clock = value, ready_at, clock

    def done(self) -> bool:
        return self._clock.now() >= self.ready_at

    def result(self):
        return self._value


class ClockExecutor:
    """For a replay of logged answers: the engine's asynchronous path, with each answer arriving after the latency
    it had live (`delay`), on the replay's own clock, so a replay never acts on an answer sooner than live did."""

    def __init__(self, clock: Clock, delay: Callable[[], timedelta]):
        self._clock, self._delay = clock, delay

    def submit(self, fn, *args) -> ClockFuture:
        value = fn(*args)
        delay = self._delay()
        if isinstance(value, Raw) and value.reply is not None:  # the replay's log shows the live latency too
            value = replace(value, answered=value.requested + delay)
        return ClockFuture(value, self._clock.now() + delay, self._clock)

    def shutdown(self, wait: bool = True) -> None:
        pass


@dataclass(frozen=True)
class Raw:
    """What the provider gave back, before it is judged: a reply, or why there is none."""
    requested: datetime
    answered: datetime
    reply: Reply | None
    status: str | None  # LATE or ERROR when there is no reply
    why: str


@dataclass(frozen=True)
class Outcome:
    call_id: int
    source: str  # agent or rule
    status: str
    decision: contract.TradeDecision | None  # set only when the answer is usable
    problems: tuple[str, ...]

    @property
    def usable(self) -> bool:
        return self.status == OK


@dataclass(frozen=True)
class Stamp:
    """Where a call is logged."""
    conn: sqlite3.Connection
    session_date: date
    env: str
    shadow: bool  # True when this decision cannot reach the broker


def _prompt(system: Sequence[str], user: str) -> str:
    return "\n\n".join([*system, "## Snapshot", user])


class Agent:
    source = "agent"

    def __init__(self, backend: Backend, profile: Profile, deadline_seconds: int, max_spend: Decimal,
                 stamp: Stamp, clock: Clock, spent: Decimal = Decimal(0)):
        self.backend = backend
        self.profile = profile
        self.deadline = deadline_seconds
        self.max_spend = max_spend
        self.stamp = stamp
        self.clock = clock
        self.spent = spent  # tonight's agent spend so far, from the log on a restart
        self.failures = 0  # in a row

    @property
    def capped(self) -> bool:
        return self.spent >= self.max_spend

    def decide(self, decided_at: datetime, system: Sequence[str], user: str, ctx: validate.Context) -> Outcome:
        """Ask and judge in one go (replay and tests): `call` then `conclude`."""
        if self.capped:
            return self.capped_outcome(decided_at, system, user)
        return self.conclude(decided_at, system, user, self.call(system, user, decided_at), ctx)

    def _system(self, system: Sequence[str]) -> list[str]:
        """What is sent as system text: the engine's, plus whatever the backend adds (its answer format)."""
        extra = getattr(self.backend, "extra_system", None)
        return [*system, extra] if extra else list(system)

    def capped_outcome(self, decided_at: datetime, system: Sequence[str], user: str) -> Outcome:
        return self._log(decided_at, None, None, _prompt(self._system(system), user), "", CAPPED, None,
                         (f"tonight's spend {self.spent} has reached the cap {self.max_spend}",), Reply(""))

    def call(self, system: Sequence[str], user: str, decided_at: datetime) -> Raw:
        """The request alone: safe on a worker thread, as it touches only the backend and the clock."""
        requested = self.clock.now()
        try:
            reply = self.backend.ask(self._system(system), user, self.deadline, decided_at)
        except BackendTimeout as exc:
            return Raw(requested, self.clock.now(), None, LATE, str(exc))
        except BackendError as exc:
            return Raw(requested, self.clock.now(), None, ERROR, str(exc))
        except Exception as exc:  # fail closed: anything unexpected is a failed call, never a decision
            return Raw(requested, self.clock.now(), None, ERROR, f"{type(exc).__name__}: {exc}")
        return Raw(requested, self.clock.now(), reply, None, "")

    def conclude(self, decided_at: datetime, system: Sequence[str], user: str, raw: Raw,
                 ctx: validate.Context) -> Outcome:
        """Judge and log what came back, on the engine's own thread."""
        prompt = _prompt(self._system(system), user)
        if raw.reply is None:
            self.failures += 1
            return self._log(decided_at, raw.requested, raw.answered, prompt, "", raw.status, None, (raw.why,),
                             Reply(""))
        reply, requested, answered = raw.reply, raw.requested, raw.answered
        cost = self.profile.cost(reply.input_tokens, reply.output_tokens, reply.cache_read_tokens,
                                 reply.cache_write_tokens)
        self.spent += cost
        checked = validate.check(reply.text, ctx)
        if reply.refused:
            status, problems = REFUSED, (f"the model declined (stop reason {reply.stop_reason})",)
        elif (answered - requested).total_seconds() > self.deadline:
            status = LATE
            problems = (f"answered after {(answered - requested).total_seconds():.1f} s; the deadline is "
                        f"{self.deadline} s",)
        else:
            status, problems = checked.status, checked.problems
        problems += checked.violations
        self.failures = 0 if status == OK else self.failures + 1
        return self._log(decided_at, requested, answered, prompt, reply.text, status, checked.decision, problems,
                         reply, cost)

    def _log(self, decided_at, requested, answered, prompt, response, status, decision, problems, reply: Reply,
             cost: Decimal | None = None) -> Outcome:
        call_id = eventlog.append(self.stamp.conn, eventlog.AgentCall(
            session_date=self.stamp.session_date, env=self.stamp.env, source=self.source, shadow=self.stamp.shadow,
            model=self.backend.model, prompt_version=self.profile.prompt_version,
            bundle_version=bundle_version(self.profile),
            decided_at=decided_at, requested_at=requested, answered_at=answered, prompt=prompt, response=response,
            status=status, decision=contract.to_dict(decision) if decision else None, detail="\n".join(problems),
            input_tokens=reply.input_tokens, output_tokens=reply.output_tokens,
            cache_read_tokens=reply.cache_read_tokens, cost_usd=cost, cache_write_tokens=reply.cache_write_tokens,
        ))
        return Outcome(call_id, self.source, status, decision if status == OK else None, tuple(problems))


class RuleDecider:
    """Logged as source `rule` when it decides for the night, `rule_shadow` when it decides beside the agent and is
    never acted on (`docs/PROMOTION.md` item 8)."""
    source = "rule"

    def __init__(self, rule: Rule, stamp: Stamp, clock: Clock, underlying: str):
        self.rule = rule
        self.stamp = stamp
        self.clock = clock
        self.underlying = underlying

    def decide(self, decided_at: datetime, snapshot: dict, user: str, ctx: validate.Context,
               shadow: bool) -> Outcome:
        at = self.clock.now()
        try:
            text = json.dumps(self.rule.decide(snapshot, self.underlying))
        except Exception as exc:  # a broken rule decides nothing
            text, checked = "", None
            status, decision, problems = ERROR, None, (f"{type(exc).__name__}: {exc}",)
        else:
            checked = validate.check(text, ctx)
            status, problems = checked.status, checked.problems + checked.violations
            decision = checked.decision
        source = "rule_shadow" if shadow else self.source
        call_id = eventlog.append(self.stamp.conn, eventlog.AgentCall(
            session_date=self.stamp.session_date, env=self.stamp.env, source=source,
            shadow=self.stamp.shadow or shadow, model=f"rule:{self.rule.name}", prompt_version=self.rule.version,
            bundle_version=BUNDLE_VERSION, decided_at=decided_at, requested_at=at, answered_at=at, prompt=user,
            response=text, status=status, decision=contract.to_dict(decision) if decision else None,
            detail="\n".join(problems), input_tokens=None, output_tokens=None, cache_read_tokens=None,
            cost_usd=Decimal(0), cache_write_tokens=None,
        ))
        return Outcome(call_id, source, status, decision if status == OK else None, tuple(problems))


def spent_tonight(conn: sqlite3.Connection, session_date: date, env: str) -> Decimal:
    rows = conn.execute(
        "SELECT cost_usd FROM agent_calls WHERE session_date = ? AND env = ? AND source = 'agent'"
        " AND cost_usd IS NOT NULL",
        (session_date.isoformat(), env),
    ).fetchall()
    return sum((Decimal(r[0]) for r in rows), Decimal(0))


