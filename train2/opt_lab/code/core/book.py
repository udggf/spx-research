"""The book: open positions, closed trades and today's P&L.

`SimBook` simulates the broker for shadow nights and replay (SPEC §11), so the agent sees the consequences of
its own decisions while no order can be sent. Its fills are deliberately unflattering: an entry whose limit reaches the far side (the ask of each
bought leg, the bid of each sold one) is accepted and waits for its legs' next quote, because an order reaches the
market after the decision (owner, 31 October): if the far side has moved past the limit by then, it is missed; if not,
it fills at its limit, never at the better price; a limit that does not reach the far side is missed, never filled
later at a better price; the stop plays the broker-held stop and fills at the far side when
the far-side value touches it (so a gap fills below the stop); the target fills at its limit once the far side
reaches it; every other exit fills at the far side. A position that cannot be valued at flatten is closed at 0,
its worst case. Commissions are not counted (SPEC §16). M6's order manager offers the same methods for paper and
live.

A bench-only credit structure (core/gate.py) is priced the other way round: it opens at the far side's credit (the
bids of the sold legs less the asks of the bought ones), its price while open is the far-side cost to buy it back,
the stop fills at that cost once it reaches the stop, the target at its limit once the cost falls to it, and one with
no quote at flatten is closed at its widest wing, its worst case.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal

from core.gate import Decision, EntryIntent, ExitPlan, Leg, _width, is_credit
from core import sizing
from core.market import Market


@dataclass(frozen=True)
class BookPosition:
    id: str
    structure: str
    direction: str  # "long" or "short"
    legs: tuple[Leg, ...]
    entry_price: Decimal  # per share, as filled
    quantity: int
    multiplier: int
    exit_plan: ExitPlan
    opened_at: datetime
    source: str  # agent or rule: who decided it
    agent_call_id: int | None
    gate_decision_id: int | None

    @property
    def credit(self) -> bool:
        return is_credit(self.structure)

    def pnl_at(self, price: Decimal) -> Decimal:
        """At `price`: what it sells for, or for a credit structure what it costs to buy back."""
        change = self.entry_price - price if self.credit else price - self.entry_price
        return change * self.multiplier * self.quantity

    def price_now(self, market: Market) -> Decimal | None:
        """Its far-side exit price: the value to sell it, or the cost to buy a credit structure back."""
        value = market.value_to_close(self.legs)
        return None if value is None else (-value if self.credit else value)

    def worst_price(self) -> Decimal:
        """The exit price of its worst case: 0 for a debit, the widest wing for a credit structure."""
        return _width(self.legs) if self.credit else Decimal(0)


@dataclass(frozen=True)
class ClosedTrade:
    position: BookPosition
    exit_price: Decimal
    closed_at: datetime
    reason: str

    @property
    def pnl(self) -> Decimal:
        return self.position.pnl_at(self.exit_price)


@dataclass(frozen=True)
class Missed:
    reason: str


@dataclass(frozen=True)
class Working:
    ref: str


@dataclass(frozen=True)
class Opened:
    position: BookPosition


@dataclass(frozen=True)
class _Entry:
    ref: str
    intent: EntryIntent
    direction: str
    decided_at: datetime
    far: Decimal  # the far side the decision saw: a debit, or for a credit structure the credit
    source: str
    agent_call_id: int | None
    gate_decision_id: int | None
    step: int = 0  # the price walk's try (0 = the first price)
    priced_at: datetime | None = None  # when the current limit was set


class SimBook:
    simulated = True

    def __init__(self) -> None:
        self.positions: dict[str, BookPosition] = {}
        self.closed: list[ClosedTrade] = []
        self.working: dict[str, _Entry] = {}  # accepted entries waiting for their legs' next quote
        self._opened = 0
        self._sent = 0
        # the price walk, set by the engine from orders.walk_fractions (None: one price, as before), and the gate
        # check every re-price passes
        self.walk: tuple[Decimal, ...] | None = None
        self.requote_seconds: int = 0
        self.recheck = None

    def share_position(self) -> int:
        return 0  # the simulator never holds shares

    def verify_zero(self) -> tuple[bool, str]:
        return not self.positions, ", ".join(sorted(self.positions))

    def cancel_working(self, now: datetime, why: str = "") -> None:
        self.working.clear()  # not filled yet: nothing to undo

    def escalate(self, now: datetime, market: Market) -> None:
        pass  # a simulated close always fills

    def reconcile_problems(self) -> list[str]:
        return []  # the simulator is its own broker

    @property
    def realised_pnl(self) -> Decimal:
        return sum((t.pnl for t in self.closed), Decimal(0))

    def open_pnl(self, market: Market) -> Decimal:
        """Open P&L if everything were sold now at the far side; a position with no quote counts its whole debit."""
        total = Decimal(0)
        for p in self.positions.values():
            price = p.price_now(market)
            total += p.pnl_at(price if price is not None else p.worst_price())
        return total

    def enter(self, intent: EntryIntent, direction: str, now: datetime, market: Market, source: str,
              agent_call_id: int | None, gate_decision_id: int | None, approval: Decision) -> Working | Missed:
        if approval is None or approval.approved is not True:
            raise RuntimeError("an entry needs an approved gate decision")
        far = market.cost_to_open(intent.legs)
        if far is None:
            return Missed("a leg has no usable quote")
        if is_credit(intent.structure):
            far = -far  # the credit the far side gives
            if intent.limit_price > far:
                return Missed(f"credit limit {intent.limit_price} is above the far side's {far}")
        elif intent.limit_price < far and not self.walk:
            return Missed(f"limit {intent.limit_price} is below the far side {far}")
        self._sent += 1
        ref = f"s{self._sent}"
        self.working[ref] = _Entry(ref, intent, direction, now, far, source, agent_call_id, gate_decision_id,
                                   priced_at=now)
        return Working(ref)

    def _fill(self, now: datetime, market: Market) -> list:
        """Accepted entries whose legs have quoted again since the decision: missed if the far side has moved past
        the limit, otherwise filled at the limit."""
        opened = []
        quotes = market.leg_quotes()
        for ref, w in list(self.working.items()):
            legs = [quotes.get(leg.key) for leg in w.intent.legs]
            since = w.priced_at or w.decided_at
            if any(q is None for q in legs) or not any(q.received_at > since for q in legs):
                continue
            far = market.cost_to_open(w.intent.legs)
            if far is None:
                continue
            i = w.intent
            if self.walk and not is_credit(i.structure) and far > i.limit_price:
                walked = self._walk(w, now, market)  # not filled at this price: the next step, or missed
                if walked is not None:
                    opened.append(walked)
                continue
            del self.working[ref]
            moved = -far < i.limit_price if is_credit(i.structure) else far > i.limit_price
            if moved:
                opened.append(Missed(f"{ref}: by the legs' next quote the far side was {abs(far)}, past the limit "
                                     f"{i.limit_price}: missed"))
                continue
            price = i.limit_price  # what the order offered: the price the decision saw, never a better one
            self._opened += 1
            position = BookPosition(f"p{self._opened}", i.structure, w.direction, i.legs, price, i.quantity,
                                    i.multiplier, i.exit_plan, now, w.source, w.agent_call_id, w.gate_decision_id)
            self.positions[position.id] = position
            opened.append(Opened(position))
        return opened

    def _walk(self, w: _Entry, now: datetime, market: Market) -> Missed | None:
        """The price walk on a quote that did not reach the limit: wait out requote_seconds, then the next share of
        the way to the far side, re-checked by the gate; after the last share, missed (as the order manager does)."""
        if now - (w.priced_at or w.decided_at) < timedelta(seconds=self.requote_seconds):
            return None
        nxt = w.step + 1
        if nxt >= len(self.walk):
            del self.working[w.ref]
            return Missed(f"{w.ref}: not filled after the price walk's last step (limit {w.intent.limit_price}, far "
                          f"side {market.cost_to_open(w.intent.legs)}): missed")
        limit, why = sizing.entry_limit(w.intent.legs, market, w.intent.max_entry_price, Decimal(0),
                                        walk_fraction=self.walk[nxt])
        if limit is None:
            del self.working[w.ref]
            return Missed(f"{w.ref}: no price for the walk's step {nxt + 1}: {why}")
        intent = replace(w.intent, limit_price=limit)
        if self.recheck is not None:
            decision = self.recheck(intent, now)  # every re-price passes the gate, as live
            if not decision.approved:
                del self.working[w.ref]
                return Missed(f"{w.ref}: the walk's step {nxt + 1} at {limit} refused by the gate: "
                              + "; ".join(f"{c.name}: {c.reason}" for c in decision.failures))
        self.working[w.ref] = replace(w, intent=intent, step=nxt, priced_at=now)
        return None

    def adjust(self, position_id: str, plan: ExitPlan) -> None:
        self.positions[position_id] = replace(self.positions[position_id], exit_plan=plan)

    def close(self, position_id: str, now: datetime, market: Market, reason: str,
              force: bool = False) -> ClosedTrade | None:
        """Close at the far side. Without a quote: None, or with `force` (the flatten) its worst case."""
        p = self.positions[position_id]
        price = p.price_now(market)
        if price is None:
            if not force:
                return None
            price = p.worst_price()
            reason = f"{reason}; no quote, closed at its worst case {price}"
        return self._close(p, price, now, reason)

    def on_market(self, now: datetime, market: Market) -> list:
        """Waiting entries filled, then the broker-held stop and target, simulated."""
        done: list = self._fill(now, market)
        for p in list(self.positions.values()):
            price = p.price_now(market)
            if price is None:
                continue
            stop, target = p.exit_plan.stop_premium, p.exit_plan.target_premium
            stopped = price >= stop if p.credit else price <= stop
            reached = price <= target if p.credit else price >= target
            if stopped:
                done.append(self._close(p, price, now, f"stop {stop}"))
            elif reached:
                done.append(self._close(p, target, now, f"target {target}"))
        return done

    def _close(self, p: BookPosition, price: Decimal, now: datetime, reason: str) -> ClosedTrade:
        del self.positions[p.id]
        trade = ClosedTrade(p, price, now, reason)
        self.closed.append(trade)
        return trade
