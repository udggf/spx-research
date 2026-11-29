"""The night's state machine (SPEC §4).

    pre-open ── checks fail ──▶ no session ──▶ report ──▶ off
       │ checks pass, entry start
       ▼
    trading ──▶ no new entries ──▶ flatten ──▶ verify zero ──▶ report ──▶ off
       │              │              ▲  ▲            │ not zero
       └──── halt ────┴──▶ halted ───┘  └────────────┘

Pure: the caller passes the time and what happened, and persists each returned transition as an `events` row.
Only the transitions drawn above exist; anything else raises. A halt never re-arms itself: once halted, the night
cannot return to trading.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum

from core import config
from core.clock import at_et


class State(str, Enum):
    PRE_OPEN = "pre_open"
    NO_SESSION = "no_session"
    TRADING = "trading"
    NO_NEW_ENTRIES = "no_new_entries"
    HALTED = "halted"
    FLATTEN = "flatten"
    VERIFY_ZERO = "verify_zero"
    REPORT = "report"
    OFF = "off"


ALLOWED: dict[State, frozenset[State]] = {
    State.PRE_OPEN: frozenset({State.TRADING, State.NO_SESSION}),
    State.NO_SESSION: frozenset({State.REPORT}),
    State.TRADING: frozenset({State.NO_NEW_ENTRIES, State.FLATTEN, State.HALTED}),
    State.NO_NEW_ENTRIES: frozenset({State.FLATTEN, State.HALTED}),
    State.HALTED: frozenset({State.FLATTEN}),
    State.FLATTEN: frozenset({State.VERIFY_ZERO}),
    State.VERIFY_ZERO: frozenset({State.REPORT, State.FLATTEN}),
    State.REPORT: frozenset({State.OFF}),
    State.OFF: frozenset(),
}


class InvalidTransition(RuntimeError):
    pass


@dataclass(frozen=True)
class PreOpenChecks:
    """SPEC §4's pre-open checks. Any False means no session tonight."""
    armed: bool
    config_unchanged: bool
    account_matches_mode: bool
    data_real_time: bool
    expiry_loaded: bool
    flat: bool
    events_known: bool  # the event calendar covers tonight and every event type has the owner's rule
    release_matches: bool  # the code running is the clean, tagged release that was armed (tag and commit)
    fund_left: bool  # the bot's fund is not below the owner's floor and gives tonight's limits a cent (core/capital.py)

    def failures(self) -> list[str]:
        labels = {
            "armed": "tonight's session is not armed",
            "config_unchanged": "the config changed since arming",
            "account_matches_mode": "the gateway's account does not match the config's mode",
            "data_real_time": "market data is not real-time",
            "expiry_loaded": "today's expiry, strikes, last trading time or single minimum tick did not load",
            "flat": "positions or orders are already open",
            "events_known": "the event calendar does not cover tonight, or an event type has no rule",
            "release_matches": "the code running is not the release that was armed",
            "fund_left": "the bot's fund is below your floor or used up (start it again with a new amount and date)",
        }
        return [labels[name] for name in labels if getattr(self, name) is not True]


@dataclass(frozen=True)
class Transition:
    at: datetime
    from_state: State
    to_state: State
    reason: str

    def detail(self) -> str:
        return f"{self.from_state.value} → {self.to_state.value}: {self.reason}"


@dataclass
class Session:
    times: config.Session
    day: date
    state: State = State.PRE_OPEN
    ready: bool = False  # pre-open checks passed
    halt_reasons: list[str] = field(default_factory=list)

    @property
    def entries_allowed(self) -> bool:
        return self.state is State.TRADING  # a halt always leaves trading, and nothing leads back to it

    @property
    def exits_allowed(self) -> bool:
        return self.state in (State.TRADING, State.NO_NEW_ENTRIES, State.HALTED, State.FLATTEN)

    @property
    def halted(self) -> bool:
        return bool(self.halt_reasons)

    def pre_open(self, now: datetime, checks: PreOpenChecks) -> list[Transition]:
        if self.state is not State.PRE_OPEN:
            raise InvalidTransition(f"pre-open checks in state {self.state.value}")
        failures = checks.failures()
        if failures:
            return [self._go(now, State.NO_SESSION, "; ".join(failures))]
        self.ready = True
        return self.tick(now)

    def tick(self, now: datetime) -> list[Transition]:
        """Time-driven moves: start trading, stop new entries, flatten. Several can happen in one tick."""
        moves: list[Transition] = []
        entry_start = at_et(self.day, self.times.entry_start)
        no_new = at_et(self.day, self.times.no_new_entries)
        flatten = at_et(self.day, self.times.flatten)
        while True:
            if self.state is State.PRE_OPEN and now >= entry_start:
                if self.ready:
                    moves.append(self._go(now, State.TRADING, "entry start"))
                else:
                    moves.append(self._go(now, State.NO_SESSION, "pre-open checks had not passed by entry start"))
            elif self.state is State.TRADING and now >= flatten:
                moves.append(self._go(now, State.FLATTEN, "flatten time"))
            elif self.state is State.TRADING and now >= no_new:
                moves.append(self._go(now, State.NO_NEW_ENTRIES, "no new entries from here"))
            elif self.state is State.NO_NEW_ENTRIES and now >= flatten:
                moves.append(self._go(now, State.FLATTEN, "flatten time"))
            else:
                return moves

    def halt(self, now: datetime, reason: str) -> list[Transition]:
        """Stop the night: flatten now. Before trading starts, a halt means no session."""
        self.halt_reasons.append(reason)
        if self.state is State.PRE_OPEN:
            return [self._go(now, State.NO_SESSION, f"halt before the session: {reason}")]
        if self.state in (State.TRADING, State.NO_NEW_ENTRIES):
            return [self._go(now, State.HALTED, reason), self._go(now, State.FLATTEN, "halted")]
        return []  # already flattening, verifying or done: the reason is kept for the report

    def flatten_sent(self, now: datetime) -> list[Transition]:
        return [self._go(now, State.VERIFY_ZERO, "flatten orders done")]

    def verified(self, now: datetime, zero: bool, detail: str = "") -> list[Transition]:
        if zero:
            return [self._go(now, State.REPORT, "zero option and share positions confirmed")]
        return [self._go(now, State.FLATTEN, f"positions remain{': ' + detail if detail else ''}")]

    def reported(self, now: datetime) -> list[Transition]:
        moves = []
        if self.state is State.NO_SESSION:
            moves.append(self._go(now, State.REPORT, "no session tonight"))
        moves.append(self._go(now, State.OFF, "report written"))
        return moves

    def _go(self, now: datetime, to: State, reason: str) -> Transition:
        if to not in ALLOWED[self.state]:
            raise InvalidTransition(f"{self.state.value} → {to.value} is not allowed")
        move = Transition(now, self.state, to, reason)
        self.state = to
        return move
