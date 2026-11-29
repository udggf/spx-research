"""The decision loop (SPEC §3, §6): agent decides → gate checks → the book executes.

Each decision interval it asks for one decision, checks it and acts on it. On every quote it runs what code owns
without asking again: the bracket's stop and target (simulated by a SimBook; at the broker from M6), the
invalidation and time exits, conditional entries, and the daily loss stop. Time moves the night through its states
(`core/session.py`); a halt or the flatten time closes everything.

Shadow mode (KICKOFF M5) and replay (M8) run this loop with a SimBook, so no order can be sent while every
decision, gate check and simulated fill is logged as on a trading night. The rule baseline decides alongside the
agent every interval, logged and never traded (`docs/PROMOTION.md` item 8).

Pure of I/O except the event log and the config hash: the caller feeds quotes and ticks with times from the
injected clock, so live and replay behave identically.
"""
from __future__ import annotations

import sqlite3
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_FLOOR, Decimal
from enum import Enum
from typing import Callable, Iterable, Sequence

from adapters.broker import Quote
from core import eventlog, events, exits, gate, pending, sizing
from core.book import BookPosition, ClosedTrade, Missed
from core.config import Config
from core.decision import bundle, contract, validate
from core.decision import rule as rules
from core.decision.menu import view as menu_view
from core.decision.agent import CAPPED, Agent, Outcome, RuleDecider
from core.events import MarketEvent
from core.market import Market
from core.orders import Closing, Halt, Opened, Working
from core.session import PreOpenChecks, Session, State, Transition

LIVE = (State.TRADING, State.NO_NEW_ENTRIES, State.HALTED, State.FLATTEN, State.VERIFY_ZERO)
NEVER = datetime.max.replace(tzinfo=timezone.utc)  # a schedule's last decision is past


@dataclass(frozen=True)
class Night:
    env: str
    day: date
    underlying: str
    armed_sha256: str | None  # the config hash locked at arming; None when tonight is not armed
    last_trade_time: datetime  # the options' last trading time, ET
    events: tuple[MarketEvent, ...] = ()  # tonight's market events, from the calendar


class Mode(str, Enum):
    AGENT = "agent"  # the agent decides; the rule decides alongside, in shadow
    RULE = "rule"  # the rule decides (rule-only runs, or the owner's fallback after repeated agent failures)
    STAND_ASIDE = "stand_aside"  # nobody decides: no new entries; open positions keep their exit plans


@dataclass
class _InFlight:
    future: Future
    decided_at: datetime
    user: str
    offered: tuple | None = None  # the rule menu's offers the agent was shown


def _bench_note(p) -> str:
    return f" ({gate.BENCH_LABEL})" if gate.is_credit(p.structure) else ""


def _legs(legs: Iterable[gate.Leg]) -> list[dict]:
    return [{"right": leg.right, "strike": str(leg.strike), "side": leg.side} for leg in legs]


class DecisionLoop:
    def __init__(self, *, cfg: Config, night: Night, conn: sqlite3.Connection, market: Market, book,
                 session: Session, rule: RuleDecider, agent: Agent | None, prompt: str, bars_lookback: int,
                 config_sha256: Callable[[], str], asynchronous: bool = False,
                 schedule: Sequence[datetime] | None = None, worker=None, bench_structures: Sequence[str] = (),
                 menu: "rules.Menu | None" = None):
        """`asynchronous`: the model is asked on a worker thread, so quotes, exits and conditional entries keep
        running while it thinks (live nights). Replay asks inline, so a replayed night is repeatable.

        A replay of logged answers passes the live night's own decision times (`schedule`, in place of every
        `decision_interval_seconds` from the first) and a `worker` that hands each answer back after the latency
        it had live (agent.ClockExecutor), so it decides when live did and acts no sooner (review R18).

        `bench_structures`: bench-only credit structures a bench candidate turned on (core/gate.py); refused with any
        book that can send orders.

        `menu`: the rule menu's setups (agent/rule.yaml), required when the agent's profile says `decides: menu`
        (owner, 3 November 2026; core/decision/menu.py). Code works out every setup each interval; the agent is asked
        only when one is offered, and may only pick one or stand aside."""
        unknown = set(bench_structures) - set(gate.BENCH_SHAPES)
        if unknown:
            raise ValueError(f"not bench-only structures: {', '.join(sorted(unknown))}")
        if bench_structures and getattr(book, "simulated", False) is not True:
            raise ValueError("bench-only structures run only on the simulated book")
        self.bench_structures = tuple(bench_structures)
        self.menu = menu
        self.picks_from_menu = agent is not None and agent.profile.decides == "menu"
        if self.picks_from_menu and menu is None:
            raise ValueError("the agent's profile says decides: menu, but no menu was loaded (agent/rule.yaml: menu)")
        if self.picks_from_menu and cfg.agent.asks_on_events:
            raise ValueError("agent.ask_on: events is for an agent that designs its trades; an agent picking from "
                             "the menu is asked when a setup is offered: leave ask_on out or set it to interval")
        if self.picks_from_menu and schedule is not None:
            raise ValueError("a menu night is replayed on its decision interval, not on the logged decision times: "
                             "the setups must see every interval")
        self.cfg = cfg
        self._worker = worker if worker is not None else (
            ThreadPoolExecutor(max_workers=1, thread_name_prefix="agent") if asynchronous else None)
        self._schedule = sorted(schedule) if schedule is not None else None
        self._in_flight: _InFlight | None = None
        self.night = night
        self.conn = conn
        self.market = market
        self.book = book
        self.session = session
        self.rule = rule
        self.agent = agent
        self.mode = Mode.AGENT if agent is not None else Mode.RULE
        self.system = (prompt, bundle.box(cfg, night.underlying, market.multiplier, night.last_trade_time,
                                          night.events))
        self.bars_lookback = bars_lookback
        self.config_sha256 = config_sha256
        self.config_sha_now = night.armed_sha256 or ""
        self.waiting: list[pending.Pending] = []  # waiting conditional entries; two only from a plan (one cancels the other)
        self.entries = 0
        self._calls = 0  # decisions asked tonight, counted against agent.events.max_calls_per_night
        self._calls_used = False
        self._moves: list[tuple[datetime, Decimal]] = []  # the underlying's recent prices, for the move event
        self._progressed: set[tuple[str, str]] = set()  # (position, "target" or "stop") already asked about
        self.next_decision: datetime | None = self._next_after(None) if self._schedule is not None else None
        self._waiting: set[str] = set()  # positions whose exit is waiting for a quote, logged once
        self._verify_after: datetime | None = None
        self._flatten_since: datetime | None = None
        self._escalated = False
        self._next_heartbeat: datetime | None = None
        self._mismatch: list[str] = []  # last heartbeat's reconcile problems; the same twice in a row halts
        self.hands_off = False  # the watchdog has tripped: it owns the flatten, and the engine sends nothing more
        self._ibkr_down: tuple[str, datetime] | None = None  # IBKR's notice that stopped new entries, and when
        if hasattr(book, "recheck"):
            book.recheck = self._recheck  # every re-quote of a working entry passes the gate again (review R13)
        if hasattr(book, "walk"):  # the simulated book walks the price as the order manager does
            book.walk, book.requote_seconds = cfg.orders.walk_fractions, cfg.orders.requote_seconds

    @property
    def pending(self) -> pending.Pending | None:
        """The first waiting entry (the only one unless a plan left two)."""
        return self.waiting[0] if self.waiting else None

    @property
    def _on_events(self) -> bool:
        """Asked on events (plan-ahead design) rather than every interval: the agent only; a rule reads every bar."""
        return self.cfg.agent.asks_on_events and self.mode is Mode.AGENT and self._schedule is None

    # --- driven by the caller ---

    def start(self, now: datetime, checks: PreOpenChecks) -> None:
        self._transitions(self.session.pre_open(now, checks))

    def on_notices(self, notices: list[str], now: datetime) -> None:
        """IBKR's notices (review R24). While IB Gateway has lost IBKR (1100) or another login has taken the market
        data (10197), no new entry is sent: an order could not reach IBKR, and the quotes have stopped. Positions keep
        their broker-held exits. 1101 or 1102 says IBKR is back; after 10197, the underlying's next quote does."""
        for notice in notices:
            code = notice.split(":", 1)[0].strip()
            if code in ("1100", "10197"):
                if self._ibkr_down is None:
                    self._event(now, "connectivity", f"{notice}: no new entries until it is back")
                self._ibkr_down = (notice, now)
            elif code in ("1101", "1102") and self._ibkr_down is not None:
                self._event(now, "connectivity", f"{notice}: new entries allowed again")
                self._ibkr_down = None

    def on_quotes(self, quotes: list[Quote], received_at: datetime) -> None:
        if (self._ibkr_down is not None and self._ibkr_down[0].startswith("10197") and received_at > self._ibkr_down[1]
                and any(q.con_id == self.market.underlying_con_id for q in quotes)):
            self._event(received_at, "connectivity", "quotes are back after the competing session: new entries "
                                                     "allowed again")
            self._ibkr_down = None
        self._bars(self.market.update(quotes, received_at))
        if self.watchdog_took_over(received_at):
            return
        self._answer_arrived(received_at)
        self._react(received_at)

    def tick(self, now: datetime) -> None:
        self._bars(self.market.close_bars_through(now))
        self._heartbeat(now)
        if self.watchdog_took_over(now):
            return
        self._check_config(now)
        self._transitions(self.session.tick(now))
        self._answer_arrived(now)
        self._react(now)
        self._stop_working_entries(now)
        if self.session.state in (State.TRADING, State.NO_NEW_ENTRIES):
            if self.next_decision is None or now >= self.next_decision:
                self._decide(now)
        self._flatten(now)

    def finish(self, now: datetime) -> None:
        """The run is over: close anything still open, write the report transition and the night's final state."""
        if self._worker is not None:
            self._worker.shutdown(wait=True)  # a call in flight ends within its deadline; it is logged, not acted on
            if self._in_flight is not None:
                self._conclude(now, act=False)
        if self.session.state in (State.PRE_OPEN, State.TRADING, State.NO_NEW_ENTRIES):
            self._halt(now, "the run ended before the night finished")
        self._flatten(now)
        if self.session.state in (State.REPORT, State.NO_SESSION):
            self._transitions(self.session.reported(now))
        trades = self.book.closed
        outcome = "halted: " + "; ".join(self.session.halt_reasons) if self.session.halted else "clean"
        self._event(now, "final_state", f"{self.session.state.value}; {outcome}; {len(trades)} trades, realised "
                                        f"{self.book.realised_pnl} USD" + (" (simulated)" if self.book.simulated else ""))

    # --- every quote: what code owns ---

    def _react(self, now: datetime) -> None:
        if self.session.state not in LIVE:
            return
        for event in self.book.on_market(now, self.market):
            self._book_event(event, now)
        if self.session.state not in (State.TRADING, State.NO_NEW_ENTRIES):
            return
        shares = self.book.share_position()
        if shares:
            self._halt(now, f"{shares} shares of the underlying are held")
            return
        price = self.market.underlying_mid()
        watched = [exits.Watched(p.id, p.direction, p.exit_plan) for p in self.book.positions.values()]
        for position_id, reason in exits.due(watched, price, now):
            self._close_result(position_id, reason, self.book.close(position_id, now, self.market, reason), now)
        if self.waiting:
            statuses = [(w, pending.status(w, price, now)) for w in self.waiting]
            fired = next((w for w, status in statuses if status == pending.FIRE), None)
            if fired is not None:
                self.waiting = []  # one cancels the other, before any order
                for w, _ in statuses:
                    if w is not fired:
                        self._event(now, "pending", f"conditional entry ({w.decision.enter.trigger.when} "
                                                    f"{w.decision.enter.trigger.price}) cancelled: the other side fired")
                e = fired.decision.enter
                if exits.through_invalidation(e.direction, e.exit_plan, price):  # a sure loss on its first quote
                    self._event(now, "pending", f"conditional entry dropped: the underlying {price} is already "
                                                f"through its invalidation {e.exit_plan.invalidation_price}")
                else:
                    self._event(now, "pending", f"trigger hit: underlying {price} {e.trigger.when} {e.trigger.price}")
                    self._enter(fired.decision, now, fired.agent_call_id, fired.source)
                self._ask_soon(now, "a waiting entry fired")
            else:
                lapsed = [w for w, status in statuses if status == pending.EXPIRED]
                for w in lapsed:
                    self._event(now, "pending", "conditional entry lapsed at its time")
                self.waiting = [w for w in self.waiting if w not in lapsed]
                if lapsed and not self.waiting:
                    self._ask_soon(now, "the plan's waiting entries lapsed")
        if self._on_events:
            self._watch_events(now, price)
        loss = -(self.book.realised_pnl + self.book.open_pnl(self.market))
        if self.session.state in (State.TRADING, State.NO_NEW_ENTRIES) and loss >= self.cfg.gate.daily_loss_stop:
            self._halt(now, f"daily loss stop: today's loss {loss} has reached {self.cfg.gate.daily_loss_stop}")

    # --- each interval: ask, check, act ---

    def _next_after(self, now: datetime | None) -> datetime:
        if self._schedule is None and self._on_events:
            beat = self.cfg.agent.events.heartbeat_minutes
            return NEVER if beat is None else now + timedelta(minutes=beat)
        if self._schedule is None:
            return now + timedelta(seconds=self.cfg.agent.decision_interval_seconds)
        return next((at for at in self._schedule if now is None or at > now), NEVER)

    def _ask_soon(self, now: datetime, why: str) -> None:
        """Asked on events: decide at the next tick, unless the night's calls are used up."""
        if not self._on_events or self.session.state is not State.TRADING or self._nothing_left():
            return
        if self._calls >= self.cfg.agent.events.max_calls_per_night:
            return
        if self.next_decision is None or self.next_decision > now:
            self.next_decision = now
            self._event(now, "ask", why)

    def _watch_events(self, now: datetime, price: Decimal | None) -> None:
        """The events that ask the agent again (owner's numbers, agent.events), from prices at or before now."""
        ev = self.cfg.agent.events
        if price is not None:
            if not self._moves or (now - self._moves[-1][0]).total_seconds() >= 1:
                self._moves.append((now, price))
            start = now - timedelta(minutes=ev.move_minutes)
            self._moves = [m for m in self._moves if m[0] >= start]
            then = self._moves[0][1]
            if then and abs(price - then) / then >= ev.move_fraction:
                self._moves = [(now, price)]  # measured afresh from here
                self._ask_soon(now, f"the underlying moved from {then} to {price} within {ev.move_minutes} min")
        for p in self.book.positions.values():
            if gate.is_credit(p.structure):
                continue
            value = self.market.mid_value(p.legs)
            if value is None:
                continue
            plan, entry = p.exit_plan, p.entry_price
            for side, gained, room in (("target", value - entry, plan.target_premium - entry),
                                       ("stop", entry - value, entry - plan.stop_premium)):
                if room > 0 and (p.id, side) not in self._progressed and gained / room >= ev.position_progress:
                    self._progressed.add((p.id, side))
                    self._ask_soon(now, f"{p.id} is {gained / room:.0%} of the way to its {side}")

    def _nothing_left(self) -> bool:
        """Tonight's entries are used and nothing is open or waiting: an answer could change nothing."""
        return (self.entries >= self.cfg.gate.max_trades_per_session and not self.book.positions
                and not self.waiting)

    def _decide(self, now: datetime) -> None:
        self.next_decision = self._next_after(now)
        if self._on_events and self._nothing_left():  # asked on events: no call that cannot change anything
            if not self._calls_used:
                self._calls_used = True
                self._event(now, "no_decision", f"tonight's {self.entries} entr{'y is' if self.entries == 1 else 'ies are'}"
                                                " used and nothing is open: no more asks tonight")
            self.next_decision = NEVER
            return
        if self._on_events:
            if self._calls >= self.cfg.agent.events.max_calls_per_night:
                if not self._calls_used:
                    self._calls_used = True
                    self._event(now, "no_decision", f"tonight's {self._calls} calls are used "
                                                    "(agent.events.max_calls_per_night): no more asks tonight")
                self.next_decision = NEVER
                return
            self._calls += 1
        if self._ibkr_down is not None:
            self._event(now, "no_decision", f"IBKR unreachable ({self._ibkr_down[0][:60]}); standing aside this"
                                            " interval")
            self._cancel_pending(now, "IBKR unreachable")
            return
        u = self.market.underlying()
        if u is not None and u.data_type != gate.REAL_TIME:
            self._halt(now, f"the underlying's market data is type {u.data_type}, not real-time")
            return
        age = None if u is None else (now - u.received_at).total_seconds()
        if age is not None and age > self.cfg.gate.halt_quote_age_seconds:
            self._halt(now, f"the underlying's last quote is {age:.0f} s old")
            return
        if age is None or age > self.cfg.gate.max_quote_age_seconds:
            self._event(now, "no_decision", "no fresh underlying quote; standing aside this interval")
            self._cancel_pending(now, "no fresh underlying quote")
            return

        ctx = self._context(now)
        snap = bundle.snapshot(now, self.cfg, self.market, self.bars_lookback, self.book.positions.values(),
                               self.waiting, bundle.SessionView(self.session.state.value, self.entries,
                                                                self.book.realised_pnl,
                                                                self.book.open_pnl(self.market)))
        user = bundle.render(snap)
        if self.mode is Mode.AGENT and self._worker is not None and self._in_flight is not None \
                and not self.agent.capped:
            self._event(now, "no_decision", "the previous answer has not arrived; this interval is skipped")
            return
        agent_ctx, agent_user, offered = ctx, user, None
        if self.picks_from_menu and self.mode is Mode.AGENT:
            offered = self._offer(now, snap)
            if offered is None:  # nothing offered, or nothing an answer could change: no call, no cost
                self.rule.decide(now, snap, user, ctx, shadow=True)
                return
            agent_user = bundle.render(snap)  # the same snapshot, with the setups and their trades
            agent_ctx = replace(ctx, offered=offered)
        if self.mode is Mode.AGENT and self._worker is not None and not self.agent.capped:
            self.rule.decide(now, snap, user, ctx, shadow=True)
            self._in_flight = _InFlight(self._worker.submit(self.agent.call, self.system, agent_user, now), now,
                                        agent_user, offered)
            return  # judged and acted on when it arrives (_answer_arrived)
        if self.mode is Mode.AGENT:
            outcome = self.agent.decide(now, self.system, agent_user, agent_ctx)
            self.rule.decide(now, snap, user, ctx, shadow=True)
            self._agent_health(now, outcome)
        elif self.mode is Mode.RULE:
            outcome = self.rule.decide(now, snap, user, ctx, shadow=False)
        else:
            self.rule.decide(now, snap, user, ctx, shadow=True)
            return
        self._act(outcome, now)

    def _context(self, now: datetime, offered: tuple | None = None) -> validate.Context:
        return validate.Context(now, self.night.underlying, self.market.underlying_mid(),
                                frozenset(self.book.positions), self.cfg.session.no_new_entries,
                                self.cfg.session.flatten, self.cfg.agent.waiting_entries, offered)

    def _offer(self, now: datetime, snap: dict) -> tuple | None:
        """The rule menu, worked out on this interval's snapshot: the offers to show the agent, or None when there is
        nothing to ask (no setup offered, or tonight's entries are used, or no new entries now). Each offer is logged,
        taken or not, and the snapshot gains the setups (`setups`) so the agent sees every one and why."""
        offers, notes = self.menu.offer(snap, self.night.underlying)
        snap["setups"] = menu_view(notes, offers)
        if not offers:
            return None
        for o in offers:
            e = o.enter
            legs = "/".join(f"{leg['side']} {leg['strike']}{leg['right']}" for leg in e["legs"])
            self._event(now, "setup_offered", f"{o.setup}: {e['structure']} {legs} up to {e['max_entry_price']}; "
                                              f"{o.why}")
        blocked = None
        if not self.session.entries_allowed:
            blocked = f"no new entries in state {self.session.state.value}"
        elif self.entries >= self.cfg.gate.max_trades_per_session:
            blocked = f"tonight's {self.entries} entr{'y is' if self.entries == 1 else 'ies are'} used"
        elif len(self.book.positions) >= self.cfg.gate.max_open_positions:
            blocked = f"{len(self.book.positions)} open; the limit is {self.cfg.gate.max_open_positions}"
        if blocked is not None:
            self._event(now, "no_decision", f"setup offered but not asked: {blocked} (the setup's one offer is used)")
            return None
        return tuple(offers)

    def _answer_arrived(self, now: datetime) -> None:
        if self._in_flight is not None and self._in_flight.future.done():
            self._conclude(now, act=True)

    def _conclude(self, now: datetime, act: bool) -> None:
        """Judge the answer against the market as it is now, log it, and act if the night still allows it."""
        flight, self._in_flight = self._in_flight, None
        outcome = self.agent.conclude(flight.decided_at, self.system, flight.user, flight.future.result(),
                                      self._context(now, flight.offered))
        if act and self.session.state in (State.TRADING, State.NO_NEW_ENTRIES):
            self._agent_health(now, outcome)
            if self.mode is Mode.AGENT:
                self._act(outcome, now)
            elif not outcome.usable:  # the failure that switched the agent off still cancels its pending entry
                self._cancel_pending(now, f"{outcome.source} answer {outcome.status}")

    def _agent_health(self, now: datetime, outcome: Outcome) -> None:
        if outcome.status == CAPPED:
            self._event(now, "spend_cap", f"{outcome.problems[0]}; no more agent calls tonight, no new entries")
            self.mode = Mode.STAND_ASIDE
            return
        limit = self.cfg.agent.max_consecutive_failures
        if self.agent.failures < limit:
            return
        choice = self.cfg.agent.on_repeated_failure
        self._event(now, "agent_failures", f"{self.agent.failures} failed answers in a row; owner's choice: {choice}")
        self._cancel_pending(now, "the agent is off for tonight")  # nobody decides for its conditional entry now
        if choice == "rule":
            self.mode = Mode.RULE
        elif choice == "stand_aside":
            self.mode = Mode.STAND_ASIDE
        else:
            self._halt(now, f"the agent failed {self.agent.failures} times in a row")

    def _act(self, outcome: Outcome, now: datetime) -> None:
        if not outcome.usable:
            self._cancel_pending(now, f"{outcome.source} answer {outcome.status}")
            return
        d = outcome.decision
        if d.action == "enter":
            if not self.session.entries_allowed:
                self._event(now, "entry_not_taken", f"{outcome.source} asked to enter in state "
                                                    f"{self.session.state.value}")
                return
            self.waiting = []  # a new entry replaces any waiting one
            if d.enter.trigger is not None:
                t = d.enter.trigger
                self.waiting = [pending.Pending(d, outcome.call_id, now, outcome.source)]
                self._event(now, "pending", f"{d.enter.structure} {_text_legs(d.enter.legs)} if the underlying "
                                            f"trades {t.when} {t.price} before {t.until:%H:%M}")
            else:
                self._enter(d, now, outcome.call_id, outcome.source)
        elif d.action == "exit":
            reason = f"{outcome.source} exit: {d.exit.reason}"
            self._close_result(d.exit.position_id, reason,
                               self.book.close(d.exit.position_id, now, self.market, reason), now)
        elif d.action == "adjust_exit":
            self._adjust(d, now, outcome.call_id)
        elif d.action == "plan":
            if not self.session.entries_allowed:
                self._event(now, "entry_not_taken", f"{outcome.source} left a plan in state "
                                                    f"{self.session.state.value}")
                return
            self.waiting = []  # a plan replaces whatever was waiting
            for e in d.plan:
                one = replace(d, action="enter", enter=e, plan=None)
                self.waiting.append(pending.Pending(one, outcome.call_id, now, outcome.source))
                self._event(now, "pending", f"plan: {e.structure} {_text_legs(e.legs)} if the underlying trades "
                                            f"{e.trigger.when} {e.trigger.price} before {e.trigger.until:%H:%M}")
        elif d.action == "stand_aside":
            self._cancel_pending(now, f"{outcome.source} stands aside")

    def _enter(self, d: contract.TradeDecision, now: datetime, call_id: int | None, source: str) -> None:
        if self._ibkr_down is not None:  # a conditional entry firing while IBKR is unreachable
            self._event(now, "entry_not_taken", f"IBKR unreachable ({self._ibkr_down[0][:60]})")
            return
        e = d.enter
        credit = gate.is_credit(e.structure)
        walk = self.cfg.orders.walk_fractions
        limit, why = sizing.entry_limit(e.legs, self.market, e.max_entry_price, self.cfg.gate.max_entry_above_mid,
                                        walk_fraction=walk[0] if walk else None,
                                        credit=credit)
        quantity = 0
        top = limit
        if limit is not None and walk and not credit:  # sized for the walk's highest price, so every step fits
            top, _ = sizing.entry_limit(e.legs, self.market, e.max_entry_price, self.cfg.gate.max_entry_above_mid,
                                        walk_fraction=walk[-1])
            top = top if top is not None else limit
        if limit is not None:
            try:
                risk = gate.risk_per_share(e.structure, e.legs, top)
            except ValueError as exc:  # malformed wings: no size, and the gate says why
                why = str(exc)
            else:
                quantity = sizing.quantity(self.cfg.gate.max_loss_per_trade, risk, self.market.multiplier)
        allowed, view = quantity, e.size_view if self.cfg.agent.size_view == "use" else None
        if view is not None:  # the AI's size view (owner, 2 November 2026): it can only lower code's size
            quantity = int((quantity * view).to_integral_value(rounding=ROUND_FLOOR))
            self._event(now, "size_view", f"code allows {allowed}, the AI's view {view}: {quantity}")
            if allowed > 0 and quantity == 0:
                self._event(now, "entry_not_taken", f"the AI's size view {view} of {allowed} contract"
                                                    f"{'s' if allowed != 1 else ''} leaves less than one: no trade")
                return
        intent = gate.EntryIntent(
            underlying=d.underlying, structure=e.structure, legs=e.legs, max_entry_price=e.max_entry_price,
            limit_price=limit if limit is not None else Decimal(0), quantity=quantity,
            multiplier=self.market.multiplier, exit_plan=e.exit_plan,
            # the order manager places a broker-held stop only for a stop above 0 (core/orders.bracket), and the
            # SimBook mirrors it: no stop means no bracket, and the gate refuses the entry (rule 6; review R16)
            bracket_attached=e.exit_plan.stop_premium > 0,
            agent_keys=d.keys,
        )
        decision = gate.evaluate(intent, self._state(now), self.cfg)
        record = {"structure": e.structure, "legs": _legs(e.legs), "max_entry_price": e.max_entry_price,
                  "limit_price": intent.limit_price, "quantity": quantity, "multiplier": intent.multiplier,
                  "exit_plan": contract.plan_dict(e.exit_plan), "no_price_reason": why,
                  "code_allows": allowed, "size_view": None if view is None else str(view)}
        gate_id = self._gate_record(now, call_id, "entry", record, decision)
        if decision.halt:
            self._halt(now, "gate: " + "; ".join(c.reason for c in decision.failures if c.halts))
            return
        if not decision.approved:
            self._event(now, "entry_rejected", "; ".join(f"{c.name}: {c.reason}" for c in decision.failures))
            return
        self.entries += 1
        result = self.book.enter(intent, e.direction, now, self.market, source, call_id, gate_id, decision)
        if isinstance(result, Working):
            self._event(now, "entry_sent", f"{result.ref}: {quantity} × {e.structure} {_text_legs(e.legs)} limit "
                                           f"{intent.limit_price}, with its target, stop and close-out")
        else:
            self._book_event(result, now)

    def _adjust(self, d: contract.TradeDecision, now: datetime, call_id: int | None) -> None:
        p = self.book.positions[d.adjust_exit.position_id]
        plan = d.adjust_exit.exit_plan
        held = gate.OpenPosition(p.structure, p.legs, p.entry_price, p.quantity, p.multiplier, p.exit_plan)
        decision = gate.evaluate_adjustment(held, plan, self._state(now), self.cfg)
        self._gate_record(now, call_id, "adjustment", {"position_id": p.id, "old": contract.plan_dict(p.exit_plan),
                                                         "new": contract.plan_dict(plan)}, decision)
        if decision.approved:
            self.book.adjust(p.id, plan)
            self._event(now, "exit_adjusted", f"{p.id}: {contract.plan_dict(plan)}")
        else:
            self._event(now, "adjust_rejected", "; ".join(f"{c.name}: {c.reason}" for c in decision.failures))

    # --- the end of the night ---

    def _halt(self, now: datetime, reason: str) -> None:
        self.waiting = []
        self._event(now, "halt", reason)
        self._transitions(self.session.halt(now, reason))
        self._flatten(now)

    def _flatten(self, now: datetime) -> None:
        if self.session.state is not State.FLATTEN or self.hands_off:
            return
        self.waiting = []
        self.book.cancel_working(now)
        for position_id in list(self.book.positions):
            self._close_result(position_id, "flatten",
                               self.book.close(position_id, now, self.market, "flatten", force=True), now)
        self._flatten_since = self._flatten_since or now
        if self.book.positions or self.book.working:
            # The broker is still filling the closes; they are re-priced while they wait. After as long as an entry
            # may wait for its fill, close leg by leg instead.
            budget = timedelta(seconds=self.cfg.orders.requote_seconds * (self.cfg.orders.max_requotes + 1))
            if now - self._flatten_since >= budget:
                self._escalate(now, "the spreads have not closed as one order")
            return
        if self._verify_after is not None and now < self._verify_after:
            return
        self._transitions(self.session.flatten_sent(now))
        zero, detail = self.book.verify_zero()
        self._transitions(self.session.verified(now, zero, detail))
        if not zero:  # the broker still holds something: close it leg by leg, and look again shortly
            self._escalate(now, f"the broker still holds {detail}")
            self._verify_after = now + timedelta(seconds=self.cfg.orders.requote_seconds)

    def _escalate(self, now: datetime, why: str) -> None:
        if not self._escalated:
            self._escalated = True
            self._event(now, "flatten_escalated", f"{why}: closing legs one by one, short legs first")
            self.book.escalate(now, self.market)

    # --- helpers ---

    def _heartbeat(self, now: datetime, state: str | None = None) -> None:
        """Tell the watchdog the engine is alive, and stop at once if the watchdog has halted the night. `state`:
        what the engine is doing when it is not the session's state (an emergency flatten after a restart)."""
        if self._next_heartbeat is not None and now < self._next_heartbeat:
            return
        self._next_heartbeat = now + timedelta(seconds=self.cfg.watchdog.heartbeat_seconds)
        eventlog.append(self.conn, eventlog.Heartbeat(self.night.day, self.night.env, now,
                                                      state or self.session.state.value))
        if self.watchdog_took_over(now):
            return
        if self.session.state in (State.TRADING, State.NO_NEW_ENTRIES):
            problems = self.book.reconcile_problems()
            if problems and problems == self._mismatch:  # seen at two heartbeats: not a fill still arriving
                self._halt(now, "reconcile: " + "; ".join(problems))
            self._mismatch = problems

    def _stop_working_entries(self, now: datetime) -> None:
        """Once new entries stop (the no-new-entries time, or an event window), an entry still working at the broker
        is cancelled, so it cannot fill afterwards (review R13)."""
        if not any(not getattr(e, "cancelling", True) for e in self.book.working.values()):
            return
        why = None
        if self.session.state is State.NO_NEW_ENTRIES:
            why = "no new entries from now on"
        else:
            blocks = events.blocks(self.night.events, self.cfg.events.rules, now)
            if blocks:
                why = "; ".join(blocks)
        if why:
            self.book.cancel_working(now, why)
            self._event(now, "entry_cancelled", f"working entry cancelled: {why}")

    def _recheck(self, intent: gate.EntryIntent, now: datetime) -> gate.Decision:
        """The gate on a re-quoted entry, as if it were sent now: the entry itself is counted once, not twice."""
        state = self._state(now)
        state = replace(state, open_positions=state.open_positions - 1, entries_today=state.entries_today - 1)
        decision = gate.evaluate(intent, state, self.cfg)
        self._gate_record(now, None, "requote", {"structure": intent.structure, "legs": _legs(intent.legs),
                                                 "limit_price": intent.limit_price, "quantity": intent.quantity},
                          decision)
        return decision

    def in_use(self) -> frozenset[int]:
        """The options the book holds or has working: streamed wherever the band moves (`core/band.py`)."""
        legs = [leg for p in self.book.positions.values() for leg in p.legs]
        legs += [leg for entry in self.book.working.values() for leg in entry.intent.legs]
        return frozenset(self.market.con_of[leg.key] for leg in legs if leg.key in self.market.con_of)

    def watchdog_took_over(self, now: datetime) -> bool:
        """One flattener at a time: once the watchdog has tripped it cancels and flattens, and the engine, alive or
        back from a crash, sends nothing more in any state (two flatteners overshoot into naked shorts)."""
        if self.hands_off:
            return True
        halts = eventlog.watchdog_halts(self.conn, self.night.day, self.night.env)
        if not halts:
            return False
        self.hands_off, self.waiting = True, []
        self._event(now, "halt", f"the watchdog halted the night: {halts[-1]}")
        if self.session.state in (State.PRE_OPEN, State.TRADING, State.NO_NEW_ENTRIES):
            self._transitions(self.session.halt(now, f"the watchdog halted the night: {halts[-1]}"))
        self._event(now, "engine_flatten", "the watchdog owns the flatten; the engine sends no more orders")
        return True

    def _check_config(self, now: datetime) -> None:
        if self.session.state not in (State.TRADING, State.NO_NEW_ENTRIES) or self.night.armed_sha256 is None:
            return
        try:
            self.config_sha_now = self.config_sha256()
        except Exception as exc:  # unreadable counts as changed: fail closed
            self.config_sha_now = ""
            self._halt(now, f"the config cannot be read: {type(exc).__name__}: {exc}")
            return
        if self.config_sha_now != self.night.armed_sha256:
            self._halt(now, "the config changed since arming")

    def _state(self, now: datetime) -> gate.SessionState:
        u = self.market.underlying()
        return gate.SessionState(
            now=now,
            armed=self.night.armed_sha256 is not None,
            armed_config_sha256=self.night.armed_sha256,
            config_sha256=self.config_sha_now,
            entries_today=self.entries,
            open_positions=len(self.book.positions) + len(self.book.working),  # an entry still working counts
            realised_pnl=self.book.realised_pnl,
            open_pnl=self.book.open_pnl(self.market),
            share_position=self.book.share_position(),
            underlying_data_type=u.data_type if u is not None else 0,
            underlying_quote_at=u.received_at if u is not None else now - timedelta(days=1),
            chain=self.market.chain,
            streamed=self.market.streamed_keys,
            quotes=self.market.leg_quotes(),
            last_trade_time=self.night.last_trade_time,
            event_blocks=tuple(events.blocks(self.night.events, self.cfg.events.rules, now)),
            simulated=self.book.simulated is True,
            bench_structures=self.bench_structures,
        )

    def _book_event(self, event, now: datetime) -> None:
        if isinstance(event, ClosedTrade):
            self._closed(event)
        elif isinstance(event, (BookPosition, Opened)):
            p = event.position if isinstance(event, Opened) else event
            self._event(now, "entry_filled", f"{p.id}: {p.quantity} × {p.structure} {_text_legs(p.legs)} at "
                                             f"{p.entry_price}" + (" credit" if gate.is_credit(p.structure) else "")
                                             + (" (simulated)" if self.book.simulated else "") + _bench_note(p))
        elif isinstance(event, Missed):
            self._event(now, "entry_missed", event.reason)
        elif isinstance(event, Halt):
            self._halt(now, event.reason)

    def _close_result(self, position_id: str, reason: str, result, now: datetime) -> None:
        if isinstance(result, ClosedTrade):
            self._closed(result)
        elif isinstance(result, Closing):
            if result.new:
                self._event(now, "exit_sent", f"{position_id}: {reason}")
        elif position_id not in self._waiting:
            self._waiting.add(position_id)
            self._event(now, "exit_waiting", f"{position_id}: {reason}, but a leg has no quote to sell into")

    def _cancel_pending(self, now: datetime, why: str) -> None:
        if self.waiting:
            n, self.waiting = len(self.waiting), []
            self._event(now, "pending", f"conditional entry cancelled: {why}" if n == 1 else
                                        f"{n} waiting entries cancelled: {why}")

    def _closed(self, trade: ClosedTrade) -> None:
        p = trade.position
        eventlog.append(self.conn, eventlog.TradeRecord(
            session_date=self.night.day, env=self.night.env, position_id=p.id, source=p.source,
            simulated=self.book.simulated, structure=p.structure, legs=_legs(p.legs), quantity=p.quantity,
            multiplier=p.multiplier, entry_price=p.entry_price, exit_price=trade.exit_price, opened_at=p.opened_at,
            closed_at=trade.closed_at, exit_reason=trade.reason, pnl_usd=trade.pnl,
            agent_call_id=p.agent_call_id, gate_decision_id=p.gate_decision_id,
        ))
        self._event(trade.closed_at, "closed", f"{p.id} at {trade.exit_price} ({trade.reason}): P&L {trade.pnl} USD"
                                               + (" (simulated)" if self.book.simulated else "") + _bench_note(p))

    def _gate_record(self, now: datetime, call_id: int | None, kind: str, intent: dict,
                     decision: gate.Decision) -> int:
        return eventlog.append(self.conn, eventlog.GateDecisionRecord(
            session_date=self.night.day, env=self.night.env, at=now, agent_call_id=call_id, kind=kind,
            intent=intent, approved=decision.approved, halt=decision.halt,
            checks=[asdict(c) for c in decision.checks],
        ))

    def _bars(self, bars: list[eventlog.Bar]) -> None:
        for bar in bars:
            eventlog.append(self.conn, bar)

    def _transitions(self, moves: list[Transition]) -> None:
        for t in moves:
            self._event(t.at, "state", t.detail())

    def _event(self, at: datetime, kind: str, detail: str) -> None:
        eventlog.append(self.conn, eventlog.Event(self.night.day, self.night.env, at, kind, detail))


def _text_legs(legs: Iterable[gate.Leg]) -> str:
    return "/".join(f"{leg.side} {leg.strike}{leg.right}" for leg in legs)
