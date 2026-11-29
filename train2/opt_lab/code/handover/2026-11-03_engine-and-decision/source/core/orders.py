"""The order manager (SPEC §8, KICKOFF M6): gate-approved entries become broker orders, and broker fills become the
book's positions and trades.

Every entry goes out as one bracket, placed together so nothing works until all of it is at the broker:

- the entry: a limit order to buy the structure (one option, or a spread as one combo order);
- its target: a limit order to sell at the agent's target;
- its stop: a stop order to sell at the agent's stop (none when the stop is 0: it could only trigger at worthless);
- its close-out: a sell order held at the broker, inactive until the flatten time, priced at one tick so it sells to
  any bid (SPEC §8: the backstop if this server is gone at the flatten; for SPY a position left at the bell can
  become shares).

The three exits are children of the entry and one OCA group: when one fills, the broker cancels the others. They are
held at the broker, so they keep working if this server stops. To close early, the target is re-priced to the bid
(marketable), so the position stays protected by the same group while it closes.

An unfilled entry is re-priced every `orders.requote_seconds`, to no more than the agent's ceiling, the mid plus the
owner's allowance and what keeps the whole debit inside the max loss, up to `orders.max_requotes` times; then it is
cancelled and logged as missed. A partly filled entry that is cancelled keeps what filled, with its exits resized
to that quantity. An exit order the broker rejects or cancels while the position is open halts the night (SPEC §10).

The manager refuses any entry without an approved gate decision, so no agent output can reach the broker on its
own. Every order, state change and execution is logged. [Verify on paper before the first Preview night: combo
stop orders, a third OCA child on a bracket, the held close-out's good-after time, and how IBKR resizes children
after a partial fill. `docs/ARCHITECTURE.md` §3.]
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field, replace
from typing import Callable
from datetime import date, datetime, timedelta
from decimal import Decimal

from adapters.broker import Execution, OrderLeg, Orders, OrderState, Ticket
from core import eventlog, flatten, reconcile, sizing
from core.book import BookPosition, ClosedTrade, Missed, Opened, Working  # noqa: F401 (Working, Opened: both books)
from core.clock import at_et
from core.config import Config
from core.gate import BENCH_LABEL, Decision, EntryIntent, ExitPlan, Leg, is_credit
from core.market import Market

COMMISSION_WAIT = timedelta(seconds=30)  # an execution is logged once its commission is known, or after this long


class Refused(RuntimeError):
    """The order manager will not send this."""


@dataclass(frozen=True)
class Closing:
    position_id: str
    new: bool  # False when a close was already working


@dataclass(frozen=True)
class Halt:
    reason: str


@dataclass
class _Entry:
    ref: str
    intent: EntryIntent
    direction: str
    source: str
    call_id: int | None
    gate_id: int | None
    tickets: dict[str, Ticket]  # role → ticket: entry, target, stop, closeout
    rows: dict[str, int]  # role → orders table row id
    priced_at: datetime
    requotes: int = 0
    cancelling: bool = False


@dataclass
class _Held:
    position: BookPosition
    tickets: dict[str, Ticket]  # the exits: target, stop, closeout
    rows: dict[str, int]
    closing: str | None = None  # why a close was asked for
    close_priced_at: datetime | None = None
    booked: dict[str, tuple[int, Decimal]] = field(default_factory=dict)  # exit ref → (filled, avg) already closed


@dataclass
class _Seen:
    states: dict[str, tuple] = field(default_factory=dict)  # ref → (status, filled, remaining, avg, why)
    executions: dict[str, datetime] = field(default_factory=dict)  # exec_id → first seen
    logged: set[str] = field(default_factory=set)


def _order_legs(legs: tuple[Leg, ...], market: Market) -> tuple[OrderLeg, ...]:
    return tuple(OrderLeg(market.con_of[leg.key], leg.side) for leg in legs)


def bracket(ref: str, legs: tuple[OrderLeg, ...], quantity: int, limit: Decimal, plan: ExitPlan, tick: Decimal,
            closeout_at: datetime) -> dict[str, Ticket]:
    """The orders of one entry, by role, placed together. Exit prices are put on the tick the way that never risks
    more than the plan: the stop rounded up, the target rounded down."""
    group = f"{ref}-exits"
    tickets = {"entry": Ticket(ref, legs, "BUY", quantity, "LMT", limit, None)}
    tickets["target"] = Ticket(f"{ref}-t", legs, "SELL", quantity, "LMT", sizing.round_down(plan.target_premium, tick),
                               None, ref, group)
    if plan.stop_premium > 0:
        tickets["stop"] = Ticket(f"{ref}-s", legs, "SELL", quantity, "STP", None,
                                 sizing.round_up(plan.stop_premium, tick), ref, group)
    tickets["closeout"] = Ticket(f"{ref}-c", legs, "SELL", quantity, "LMT", tick, None, ref, group,
                                 good_after=closeout_at)
    return tickets


class OrderManager:
    simulated = False

    def __init__(self, broker: Orders, cfg: Config, conn: sqlite3.Connection, day: date, env: str, symbol: str):
        self.broker = broker
        self.cfg = cfg
        self.conn = conn
        self.day = day
        self.env = env
        self.symbol = symbol
        self.positions: dict[str, BookPosition] = {}
        self.closed: list[ClosedTrade] = []
        self.working: dict[str, _Entry] = {}
        self._held: dict[str, _Held] = {}
        self._seen = _Seen()
        self._rows: dict[str, int] = {}  # our order ref → its orders table row
        self._entries = 0
        self._opened = 0
        self._tick: Decimal | None = None  # today's options' minimum tick, from the first entry
        self._legging = False  # the last-resort flatten: legs closed one by one (core/flatten.py)
        self._waves = 0
        self._settling = flatten.Settling(symbol, timedelta(seconds=cfg.orders.requote_seconds))
        # the engine's gate, run again on every re-quote of a working entry (SPEC §7: every order passes it)
        self.recheck: Callable[[EntryIntent, datetime], Decision] | None = None
        self._wave: list[Ticket] = []  # the current wave's orders
        self._wave_at: datetime | None = None
        self._legged: list[Ticket] = []  # every leg order sent
        self._leg_done: set[str] = set()
        self._leg_fills: dict[int, list[tuple[str, int, Decimal]]] = {}  # con_id → (action, qty, price)

    # --- the book, as the engine reads it ---

    @property
    def realised_pnl(self) -> Decimal:
        return sum((t.pnl for t in self.closed), Decimal(0))

    def open_pnl(self, market: Market) -> Decimal:
        total = Decimal(0)
        for p in self.positions.values():
            value = market.value_to_close(p.legs)
            total += p.pnl_at(value if value is not None else Decimal(0))
        return total

    def expected_holdings(self) -> dict[int, int]:
        """Contracts the book holds, by contract ID (negative when sold), for reconcile."""
        out: dict[int, int] = {}
        for held in self._held.values():
            for leg in held.tickets["target"].legs:
                out[leg.con_id] = out.get(leg.con_id, 0) + held.position.quantity * (1 if leg.side == "buy" else -1)
        return out

    def reconcile_problems(self) -> list[str]:
        """Broker versus book (rule 5), only while nothing is in flight: no entry working, no close or leg-by-leg
        flatten under way. Empty otherwise."""
        if self.working or self._legging or any(h.closing for h in self._held.values()):
            return []
        return reconcile.problems(self.expected_holdings(), self.broker.positions(), self.symbol)

    def share_position(self) -> int:
        return int(sum(p.quantity for p in self.broker.positions() if p.sec_type == "STK" and p.symbol == self.symbol))

    def verify_zero(self) -> tuple[bool, str]:
        """Zero option and zero share positions in the underlying, as the broker reports them (rule 7)."""
        held = [p for p in self.broker.positions() if p.symbol == self.symbol and p.quantity]
        return not held, ", ".join(f"{p.quantity:g} {p.sec_type} {p.con_id}" for p in held)

    # --- entries ---

    def enter(self, intent: EntryIntent, direction: str, now: datetime, market: Market, source: str,
              agent_call_id: int | None, gate_decision_id: int | None, approval: Decision) -> Working | Missed:
        if approval is None or approval.approved is not True:
            raise Refused("an entry needs an approved gate decision")
        if is_credit(intent.structure):  # the gate's bench_only check refuses it first; never sent regardless
            raise Refused(f"{intent.structure} is {BENCH_LABEL}")
        tick = market.min_tick
        if tick is None:
            return Missed("today's options have no single minimum tick")
        self._entries += 1
        self._tick = tick
        ref = f"{self.day:%Y%m%d}-{self.env}-e{self._entries}"
        tickets = bracket(ref, _order_legs(intent.legs, market), intent.quantity, intent.limit_price,
                          intent.exit_plan, tick, at_et(self.day, self.cfg.session.flatten))
        self.broker.place(list(tickets.values()))
        rows = {role: self._order_row(now, gate_decision_id, role, t) for role, t in tickets.items()}
        self.working[ref] = _Entry(ref, intent, direction, source, agent_call_id, gate_decision_id, tickets, rows,
                                   now)
        return Working(ref)

    def cancel_working(self, now: datetime, why: str = "flatten or halt") -> None:
        for entry in self.working.values():
            if not entry.cancelling:
                self.broker.cancel(entry.ref)
                entry.cancelling = True
                self._order_event(entry.rows["entry"], now, "CancelRequested", 0, entry.intent.quantity, None, why)

    # --- exits ---

    def adjust(self, position_id: str, plan: ExitPlan) -> None:
        held = self._held[position_id]
        if held.closing:
            return
        # an exit the broker has already finished is not changed (modify says so); the next step reads its state
        if "target" in held.tickets:
            held.tickets["target"] = replace(held.tickets["target"],
                                             limit_price=sizing.round_down(plan.target_premium, self._tick))
            self.broker.modify(held.tickets["target"])
        if "stop" in held.tickets and plan.stop_premium > 0:
            held.tickets["stop"] = replace(held.tickets["stop"],
                                           stop_price=sizing.round_up(plan.stop_premium, self._tick))
            self.broker.modify(held.tickets["stop"])
        held.position = replace(held.position, exit_plan=plan)
        self.positions[position_id] = held.position

    def close(self, position_id: str, now: datetime, market: Market, reason: str,
              force: bool = False) -> Closing | None:
        """Re-price the target to sell now. Without a quote: None, or with `force` (the flatten) one tick."""
        held = self._held[position_id]
        if held.closing:
            return Closing(position_id, new=False)
        price = self._close_price(held.position, market, force)
        if price is None:
            return None
        held.tickets["target"] = replace(held.tickets["target"], limit_price=price)
        sent = self.broker.modify(held.tickets["target"])
        held.closing, held.close_priced_at = reason, now
        self._order_event(held.rows["target"], now, "CloseRequested", 0, held.position.quantity, None,
                          f"{reason}: target re-priced to {price}" if sent else
                          f"{reason}: the target is already finished at the broker; its state decides")
        return Closing(position_id, new=True)

    def _close_price(self, p: BookPosition, market: Market, force: bool) -> Decimal | None:
        tick = market.min_tick
        value = market.value_to_close(p.legs)
        if value is None or tick is None:
            return tick if force else None
        return max(tick, sizing.round_down(value, tick))

    def escalate(self, now: datetime, market: Market) -> None:
        """Stop closing spreads as one order: cancel every exit and working entry, then close what the broker holds
        leg by leg, short legs first (`core/flatten.py`). Shares the broker holds are sold the same way."""
        if self._legging:
            return
        self._legging = True
        self.cancel_working(now)
        for held in self._held.values():
            for ticket in held.tickets.values():
                self.broker.cancel(ticket.ref)

    # --- what came back from the broker ---

    def on_market(self, now: datetime, market: Market) -> list:
        events: list = []
        states = {s.ref: s for s in self.broker.states()}
        for s in states.values():
            self._log_state(now, s)
        self._log_executions(now, self.broker.executions())
        for entry in list(self.working.values()):
            events += self._entry_step(entry, states.get(entry.ref), now, market)
        if self._legging:
            return events + self._leg_step(states, now, market)
        for held in list(self._held.values()):
            events += self._held_step(held, states, now, market)
        return events

    def _leg_step(self, states: dict[str, OrderState], now: datetime, market: Market) -> list:
        """One step of the leg-by-leg flatten: wait for the current wave; past the re-quote time, cancel what is
        left of it; once it is done, send the next wave at fresh prices."""
        for t in self._legged:
            st = states.get(t.ref)
            if st is not None and st.done and t.ref not in self._leg_done:
                self._leg_done.add(t.ref)
                if st.filled:  # with no average price reported, at its limit: the worst price it could have had
                    self._leg_fills.setdefault(t.legs[0].con_id, []).append(
                        (t.action, st.filled, st.avg_fill_price if st.avg_fill_price is not None else t.limit_price))
        working = [t for t in self._wave if t.ref not in self._leg_done]
        if working:
            if now - self._wave_at >= timedelta(seconds=self.cfg.orders.requote_seconds):
                for t in working:
                    self.broker.cancel(t.ref)
                self._wave_at = now
            return []
        positions = self.broker.positions()
        if not self._settling.ready(now, self.broker.open_orders(), positions, states):
            return []  # an exit still cancelling, or positions not yet showing the last wave (core/flatten.py)
        events: list = self._closed_by_legs(positions, now)
        if market.min_tick is None:  # the pre-open check makes this impossible; never an invented tick (rule 2)
            return events + [Halt("cannot price the leg-by-leg flatten: today's options state no single minimum tick")]
        quotes = {c: (q.bid, q.ask) for c, q in market.latest.items()}
        self._waves += 1
        wave = flatten.next_wave(positions, self.symbol, quotes, market.min_tick,
                                 f"{self.day:%Y%m%d}-{self.env}-f{self._waves}")
        for t in wave.tickets:
            self.broker.place([t])
            self._order_row(now, None, "flatten", t)
        self._wave, self._wave_at = wave.tickets, now
        self._settling.sent(positions, wave.tickets)
        self._legged += wave.tickets
        return events + [Halt(f"cannot close: {why}") for why in wave.unpriced]

    def _closed_by_legs(self, positions, now: datetime) -> list:
        """Book positions whose legs the broker no longer holds, closed at what their legs sold and bought for."""
        held = {p.con_id for p in positions if p.symbol == self.symbol and p.quantity}
        out = []
        for h in list(self._held.values()):
            cons = [leg.con_id for leg in h.tickets["target"].legs]
            if any(c in held for c in cons):
                continue
            value = Decimal(0)
            for c in cons:
                for action, qty, price in self._leg_fills.get(c, []):
                    value += (price if action == "SELL" else -price) * qty
            p = h.position
            del self._held[p.id]
            del self.positions[p.id]
            trade = ClosedTrade(p, value / p.quantity if p.quantity else Decimal(0), now,
                                "flatten: legs closed one by one")
            self.closed.append(trade)
            out.append(trade)
        return out

    def _entry_step(self, entry: _Entry, state: OrderState | None, now: datetime, market: Market) -> list:
        if state is None:
            return []
        if state.status == "Filled" or (state.done and state.filled > 0):
            if state.avg_fill_price is None:  # booked at its limit, the most a debit can have cost; and halt
                limit = entry.tickets["entry"].limit_price
                return [self._open(entry, replace(state, avg_fill_price=limit), now),
                        Halt(f"entry {entry.ref} filled with no average price reported: booked at its limit {limit}")]
            return [self._open(entry, state, now)]
        if state.done:
            del self.working[entry.ref]
            return [Missed(f"entry {state.status.lower()}" + ("" if entry.cancelling else " by the broker"))]
        if entry.cancelling or now - entry.priced_at < timedelta(seconds=self.cfg.orders.requote_seconds):
            return []
        if entry.requotes >= self.cfg.orders.tries():
            self.broker.cancel(entry.ref)
            entry.cancelling = True
            self._order_event(entry.rows["entry"], now, "CancelRequested", state.filled, state.remaining, None,
                              f"not filled after {entry.requotes} re-quotes")
            return []
        price = self._requote_price(entry, market)
        entry.requotes += 1
        entry.priced_at = now
        if price is not None and price != entry.tickets["entry"].limit_price and self.recheck is not None:
            decision = self.recheck(replace(entry.intent, limit_price=price), now)  # every order passes the gate
            if not decision.approved:
                self.broker.cancel(entry.ref)
                entry.cancelling = True
                self._order_event(entry.rows["entry"], now, "CancelRequested", state.filled, state.remaining, None,
                                  "re-quote refused by the gate: " + "; ".join(f"{c.name}: {c.reason}"
                                                                              for c in decision.failures))
                return []
        if price is not None and price != entry.tickets["entry"].limit_price:
            entry.tickets["entry"] = replace(entry.tickets["entry"], limit_price=price)
            if self.broker.modify(entry.tickets["entry"]):
                self._order_event(entry.rows["entry"], now, "Requoted", state.filled, state.remaining, None,
                                  f"re-quote {entry.requotes}: limit {price}")
        return []

    def _requote_price(self, entry: _Entry, market: Market) -> Decimal | None:
        """The fresh entry limit, never letting the whole debit exceed the max loss."""
        i = entry.intent
        walk = self.cfg.orders.walk_fractions
        step = walk[min(entry.requotes + 1, len(walk) - 1)] if walk else None  # the next share of the way to the far side
        limit, _ = sizing.entry_limit(i.legs, market, i.max_entry_price, self.cfg.gate.max_entry_above_mid,
                                      credit=is_credit(i.structure), walk_fraction=step)
        if limit is None:
            return None
        cap = sizing.round_down(self.cfg.gate.max_loss_per_trade / (i.quantity * i.multiplier), market.min_tick)
        return min(limit, cap)

    def _open(self, entry: _Entry, state: OrderState, now: datetime) -> Opened:
        del self.working[entry.ref]
        i = entry.intent
        filled = state.filled
        exits = {role: t for role, t in entry.tickets.items() if role != "entry"}
        rows = {role: r for role, r in entry.rows.items() if role != "entry"}
        if filled < i.quantity:  # a partial fill: the exits cover what filled, no more
            for role, t in exits.items():
                exits[role] = replace(t, quantity=filled)
                self.broker.modify(exits[role])
        self._opened += 1
        position = BookPosition(f"p{self._opened}", i.structure, entry.direction, i.legs,
                                state.avg_fill_price, filled, i.multiplier, i.exit_plan, now, entry.source,
                                entry.call_id, entry.gate_id)
        self._held[position.id] = _Held(position, exits, rows)
        self.positions[position.id] = position
        return Opened(position)

    def _held_step(self, held: _Held, states: dict[str, OrderState], now: datetime, market: Market) -> list:
        closed = self._exit_fills(held, states, now)
        if closed:
            return closed  # in full, or in part: the next step goes on with what is left
        p = held.position
        for role, ticket in held.tickets.items():
            state = states.get(ticket.ref)
            if state is not None and state.done and state.status != "Filled":
                return [Halt(f"{p.id}: its {role} order was {state.status.lower()} by the broker while the position"
                             " is open")]
        if held.closing and now - held.close_priced_at >= timedelta(seconds=self.cfg.orders.requote_seconds):
            price = self._close_price(p, market, force=True)
            held.close_priced_at = now
            if price is not None and price != held.tickets["target"].limit_price:
                held.tickets["target"] = replace(held.tickets["target"], limit_price=price)
                if self.broker.modify(held.tickets["target"]):
                    self._order_event(held.rows["target"], now, "Requoted", 0, p.quantity, None, f"close at {price}")
        return []

    def _exit_fills(self, held: _Held, states: dict[str, OrderState], now: datetime) -> list:
        """Each new fill of an exit closes that many contracts at that fill's own price. The exits share one OCA
        group of IBKR's type 2: a fill of one shrinks the others to what is left, so a partial exit keeps the stop
        and the close-out on the rest (type 1 would cancel them)."""
        out: list = []
        for role, ticket in held.tickets.items():
            s = states.get(ticket.ref)
            before, before_avg = held.booked.get(ticket.ref, (0, Decimal(0)))
            if s is None or s.filled <= before:
                continue
            if s.avg_fill_price is None:
                return out + [Halt(f"{held.position.id}: its {role} order filled with no average price")]
            qty = s.filled - before
            price = (s.avg_fill_price * s.filled - before_avg * before) / qty
            held.booked[ticket.ref] = (s.filled, s.avg_fill_price)
            out.append(self._closed(held, role, qty, price, now))
            if held.position.id not in self._held:
                break
        return out

    def _closed(self, held: _Held, role: str, qty: int, price: Decimal, now: datetime) -> ClosedTrade:
        p = held.position
        plan = p.exit_plan
        reason = held.closing if held.closing and role == "target" else {
            "target": f"target {plan.target_premium}", "stop": f"stop {plan.stop_premium}",
            "closeout": "close-out order at the flatten time"}[role]
        left = p.quantity - qty
        if left > 0:
            reason += f" ({qty} of {p.quantity}; {left} still held)"
            held.position = replace(p, quantity=left)
            self.positions[p.id] = held.position
            for r, t in held.tickets.items():  # as IBKR now holds them: what each filled, plus what is left
                held.tickets[r] = replace(t, quantity=held.booked.get(t.ref, (0, Decimal(0)))[0] + left)
        else:
            del self._held[p.id]
            del self.positions[p.id]
        trade = ClosedTrade(replace(p, quantity=qty), price, now, reason)
        self.closed.append(trade)
        return trade

    # --- the log ---

    def _order_row(self, now: datetime, gate_id: int | None, role: str, t: Ticket) -> int:
        self._rows[t.ref] = eventlog.append(self.conn, eventlog.OrderRecord(
            session_date=self.day, env=self.env, at=now, gate_decision_id=gate_id, role=role, broker_order_id=t.ref,
            parent_broker_order_id=t.parent_ref, legs=[{"con_id": leg.con_id, "side": leg.side} for leg in t.legs],
            action=t.action, quantity=t.quantity, order_type=t.order_type, limit_price=t.limit_price,
            aux_price=t.stop_price, shadow=False,
        ))
        return self._rows[t.ref]

    def _log_state(self, now: datetime, s: OrderState) -> None:
        key = (s.status, s.filled, s.remaining, s.avg_fill_price, s.why)
        if self._seen.states.get(s.ref) == key:
            return
        self._seen.states[s.ref] = key
        row = self._rows.get(s.ref)
        if row is not None:
            detail = "; ".join(x for x in (f"broker id {s.broker_order_id}" if s.broker_order_id else "",
                                           f"IBKR: {s.why}" if s.why else "") if x)  # a rejection's reason (R24)
            self._order_event(row, now, s.status, s.filled, s.remaining, s.avg_fill_price, detail)

    def _order_event(self, row: int, now: datetime, status: str, filled: int, remaining: int,
                     avg: Decimal | None, detail: str) -> None:
        eventlog.append(self.conn, eventlog.OrderEvent(row, now, status, filled, remaining, avg, detail))

    def _log_executions(self, now: datetime, executions: list[Execution]) -> None:
        for x in executions:
            if x.exec_id in self._seen.logged:
                continue
            first = self._seen.executions.setdefault(x.exec_id, now)
            if x.commission is None and now - first < COMMISSION_WAIT:
                continue
            self._seen.logged.add(x.exec_id)
            eventlog.append(self.conn, eventlog.Fill(
                session_date=self.day, env=self.env, at=x.at, broker_exec_id=x.exec_id,
                broker_order_id=x.broker_order_id, con_id=x.con_id, side=x.side, quantity=x.quantity,
                price=x.price, commission=x.commission, order_ref=x.ref,
            ))
