"""A broker simulator for tests and fault drills (KICKOFF M6, M8). Never used on a trading night.

It holds orders the way IBKR is expected to: a bracket's children wait until their parent fills; children in one
OCA group cancel each other when one fills; an order with a good-after time waits until then; cancelling an
unfilled parent cancels its children. `step(now)` matches every working order against the market: a buy limit
fills at the far side once the far side is at or under it; a sell limit fills at the bid side once it reaches the
limit (at the limit if it was resting, at the bid if it was marketable when sent); a sell stop fills at the bid
side once that falls to the stop. Faults are scripted: partial fills, rejections, and a lost connection.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Sequence

from adapters.broker import BrokerDisconnected, Execution, OpenOrder, OrderState, Position, Ticket
from core.gate import Leg
from core.market import Market


@dataclass
class _Order:
    ticket: Ticket
    status: str
    filled: int = 0
    avg: Decimal | None = None
    resting: bool = True  # False while marketable on arrival, so a fill takes the bid rather than the limit


@dataclass
class FakeBroker:
    market: Market
    kind: str = "paper"
    orders: dict[str, _Order] = field(default_factory=dict)
    holdings: dict[int, int] = field(default_factory=dict)  # con_id → contracts held
    fills: list[Execution] = field(default_factory=list)
    partial: dict[str, int] = field(default_factory=dict)  # ref → fill only this many, once
    reject: set[str] = field(default_factory=set)  # refs the broker refuses on arrival
    connected: bool = False
    lost: bool = False
    placed: list[list[Ticket]] = field(default_factory=list)
    modified: list[Ticket] = field(default_factory=list)
    cancelled: list[str] = field(default_factory=list)
    shares: int = 0  # shares of the underlying, for exercise drills
    clock: object = None  # when set, reading the order states first steps the exchange to the clock's time
    combos_fill: bool = True  # False: no one trades the spread as one order (the legs still trade)
    global_cancels: int = 0
    _stepped_at: datetime | None = None
    _execs: int = 0

    def _check(self) -> None:
        if self.lost:
            raise BrokerDisconnected("IB Gateway connection lost")

    def connect(self) -> None:
        self._check()
        self.connected = True

    def account_kind(self) -> str:
        return self.kind

    def place(self, tickets: Sequence[Ticket]) -> None:
        self._check()
        self.placed.append(list(tickets))
        for t in tickets:
            status = "Inactive" if t.ref in self.reject else ("PreSubmitted" if t.parent_ref or t.good_after
                                                               else "Submitted")
            self.orders[t.ref] = _Order(t, status)

    def modify(self, ticket: Ticket) -> bool:
        self._check()
        o = self.orders[ticket.ref]
        if o.status in ("Filled", "Cancelled", "ApiCancelled", "Inactive"):
            return False  # as the IBKR adapter: a finished order is not changed, and nothing is sent
        self.modified.append(ticket)
        o.ticket = ticket
        o.resting = False  # judged afresh on the next step
        return True

    def cancel(self, ref: str) -> None:
        self._check()
        self.cancelled.append(ref)
        o = self.orders.get(ref)
        if o is None or o.status in ("Filled", "Cancelled", "Inactive"):
            return
        o.status = "Cancelled"
        if o.filled == 0:
            for child in self.orders.values():
                if child.ticket.parent_ref == ref and child.status not in ("Filled", "Inactive"):
                    child.status = "Cancelled"

    def cancel_all(self) -> None:
        self._check()
        self.global_cancels += 1
        for ref, o in self.orders.items():
            if o.status not in ("Filled", "Cancelled", "Inactive"):
                o.status = "Cancelled"

    def states(self) -> list[OrderState]:
        self._check()
        if self.clock is not None and self.clock.now() != self._stepped_at:  # the exchange moves once per moment
            self.step(self.clock.now())
        return [OrderState(ref, f"perm-{ref}", o.status, o.filled, o.ticket.quantity - o.filled, o.avg,
                           "201: Order rejected - reason: scripted by the test" if ref in self.reject else "")
                for ref, o in self.orders.items()]

    def executions(self) -> list[Execution]:
        self._check()
        return list(self.fills)

    def positions(self) -> list[Position]:
        self._check()
        out = [Position(c, "SPY", "OPT", None, None, None, float(q), 0.0) for c, q in self.holdings.items() if q]
        if self.shares:
            out.append(Position(self.market.underlying_con_id, "SPY", "STK", None, None, None, float(self.shares), 0.0))
        return out

    def open_orders(self) -> list[OpenOrder]:
        self._check()
        return [OpenOrder(f"perm-{ref}", f"perm-{o.ticket.parent_ref}" if o.ticket.parent_ref else None,
                          o.ticket.legs[0].con_id, "SPY", o.ticket.action, float(o.ticket.quantity - o.filled),
                          o.ticket.order_type, o.status)
                for ref, o in self.orders.items() if o.status in ("Submitted", "PreSubmitted")]

    def quotes(self, con_ids: Sequence[int]) -> dict[int, tuple[Decimal | None, Decimal | None]]:
        self._check()
        out = {}
        for c in con_ids:
            q = self.market.latest.get(c)
            if q is not None:
                out[c] = (q.bid, q.ask)
        return out

    def wait(self, seconds: float) -> None:
        self._check()
        if self.clock is not None:
            self.clock.advance(timedelta(seconds=seconds))
            self.step(self.clock.now())

    def close(self) -> None:
        self.connected = False

    # --- the simulated exchange ---

    def step(self, now: datetime) -> None:
        self._stepped_at = now
        for ref, o in list(self.orders.items()):
            t = o.ticket
            if o.status == "PreSubmitted":
                parent = self.orders.get(t.parent_ref) if t.parent_ref else None
                if (parent is None or parent.filled > 0) and (t.good_after is None or now >= t.good_after):
                    o.status = "Submitted"
                    o.resting = False
            if o.status != "Submitted":
                continue
            price = self._fill_price(o)
            if price is not None:
                self._fill(o, price, now)
            else:
                o.resting = True

    def _legs(self, t: Ticket) -> tuple[Leg, ...]:
        return tuple(Leg(*self.market.key_of[leg.con_id], leg.side) for leg in t.legs)

    def _fill_price(self, o: _Order) -> Decimal | None:
        t = o.ticket
        if len(t.legs) > 1 and not self.combos_fill:
            return None
        if t.legs[0].con_id == self.market.underlying_con_id:  # shares
            u = self.market.underlying()
            if t.action == "BUY":
                return u.ask if u is not None and u.ask is not None and u.ask <= t.limit_price else None
            return u.bid if u is not None and u.bid is not None and u.bid >= t.limit_price else None
        legs = self._legs(t)
        if t.action == "BUY":
            far = self.market.cost_to_open(legs)
            return far if far is not None and far <= t.limit_price else None
        bid = self.market.value_to_close(legs)
        if bid is None:
            return None
        if t.order_type == "STP":
            return bid if bid <= t.stop_price else None
        if bid >= t.limit_price:
            return t.limit_price if o.resting else bid
        return None

    def _fill(self, o: _Order, price: Decimal, now: datetime) -> None:
        t = o.ticket
        qty = min(self.partial.pop(t.ref, t.quantity - o.filled), t.quantity - o.filled)
        o.avg = price if o.avg is None else (o.avg * o.filled + price * qty) / (o.filled + qty)
        o.filled += qty
        if o.filled >= t.quantity:
            o.status = "Filled"
        sign = 1 if t.action == "BUY" else -1
        if t.legs[0].con_id == self.market.underlying_con_id:
            self.shares += sign * qty
            return
        for leg in t.legs:
            held = sign * qty * (1 if leg.side == "buy" else -1)
            self.holdings[leg.con_id] = self.holdings.get(leg.con_id, 0) + held
            self._execs += 1
            side = "BOT" if held > 0 else "SLD"
            self.fills.append(Execution(f"x{self._execs}", t.ref, f"perm-{t.ref}", leg.con_id, side, qty, price, now,
                                        Decimal("0.65") * qty))
        if t.oca_group and qty > 0:  # IBKR's OCA type 2: the others in the group shrink by what filled
            for other in self.orders.values():
                if other is not o and other.ticket.oca_group == t.oca_group and other.status in ("Submitted",
                                                                                                 "PreSubmitted"):
                    other.ticket = replace(other.ticket, quantity=other.ticket.quantity - qty)
                    if other.ticket.quantity <= other.filled:
                        other.status = "Cancelled"
