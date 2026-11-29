"""The last-resort flatten (SPEC §10, rule 7): for a spread that will not close as one order near the bell, for
shares that appear, and for the watchdog when the engine has gone quiet.

Pure: the caller passes what the broker holds and the latest quotes, and sends the orders. Every order is a
marketable limit: a sale at the bid (or one tick when nobody bids: it then sells to any bid that appears), a
buy-back at the ask. Short option legs are bought back first, in a first wave, and long legs are sold only once no
short leg is left, so a long leg is never sold while the short leg it covers stays open (an uncovered short option
near the bell can be assigned). A short position with no ask cannot be priced: it is reported, never guessed.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Iterable, Mapping

from adapters.broker import DONE_STATES, OpenOrder, OrderLeg, OrderState, Position, Ticket
from core.sizing import round_down, round_up


@dataclass(frozen=True)
class Wave:
    tickets: list[Ticket]
    unpriced: list[str]  # positions that could not be priced, in words


def next_wave(positions: Iterable[Position], symbol: str, quotes: Mapping[int, tuple[Decimal | None, Decimal | None]],
              tick: Decimal, ref: str) -> Wave:
    """The orders to send now: buy-backs of short options and any share orders; once no short option is left, the
    sales of long options. Empty when nothing in `symbol` is held."""
    held = [p for p in positions if p.symbol == symbol and p.quantity]
    shorts = [p for p in held if p.sec_type == "OPT" and p.quantity < 0]
    longs = [p for p in held if p.sec_type == "OPT" and p.quantity > 0]
    shares = [p for p in held if p.sec_type == "STK"]
    wave = shorts + shares if shorts or shares else longs
    tickets: list[Ticket] = []
    unpriced: list[str] = []
    for n, p in enumerate(wave):
        bid, ask = quotes.get(p.con_id, (None, None))
        qty = int(abs(p.quantity))
        leg = (OrderLeg(p.con_id, "buy"),)
        name = f"{ref}-{p.sec_type.lower()}{p.con_id}-{n}"
        if p.quantity > 0:  # sell what is held
            price = round_down(bid, tick) if bid is not None and bid > 0 else tick
            tickets.append(Ticket(name, leg, "SELL", qty, "LMT", max(price, tick), None))
        elif ask is None or ask <= 0:
            unpriced.append(f"{qty} short {p.sec_type} {p.con_id}: no ask to buy back at")
        else:
            tickets.append(Ticket(name, leg, "BUY", qty, "LMT", round_up(ask, tick), None))
    return Wave(tickets, unpriced)


def working_in(open_orders: Iterable[OpenOrder], symbol: str) -> list[OpenOrder]:
    """Orders still working in `symbol` (a cancel IBKR has not confirmed included)."""
    return [o for o in open_orders if o.symbol == symbol and o.status not in DONE_STATES]


def after_wave(before: Mapping[int, float], wave: Iterable[Ticket], states: Mapping[str, OrderState]) -> dict[int, float]:
    """What the broker should hold once a wave is done: each leg's quantity when the wave went out, moved by what
    filled."""
    out = dict(before)
    for t in wave:
        s = states.get(t.ref)
        filled = s.filled if s is not None else 0
        con_id = t.legs[0].con_id
        out[con_id] = out.get(con_id, 0) + (filled if t.action == "BUY" else -filled)
    return out


class Settling:
    """Before each wave (review R10). IBKR confirms cancels after a delay, an order being cancelled can still fill,
    and it reports positions apart from fills, so a wave sized from what it reports too soon closes twice:

    - nothing else may still be working in the underlying;
    - before the first wave, the account must stay quiet for `patience` (the owner's `orders.requote_seconds`):
      an exit that filled during the cancel, perhaps placed by another connection, then shows in the positions;
    - before each later wave, the positions must show every fill of the last one; after `patience` the broker's
      report decides (rule 5). Orders still working after `patience` do not hold the flatten up for ever either."""

    def __init__(self, symbol: str, patience: timedelta):
        self.symbol = symbol
        self.patience = patience
        self.waiting_since: datetime | None = None
        self.waited: str | None = None  # what it last waited for, in words
        self._before: dict[int, float] = {}
        self._wave: list[Ticket] = []
        self._first = True
        self._quiet_since: datetime | None = None

    def sent(self, positions: Iterable[Position], wave: Iterable[Ticket]) -> None:
        self._before = {p.con_id: p.quantity for p in positions if p.symbol == self.symbol}
        self._wave = list(wave)

    def ready(self, now: datetime, open_orders: Iterable[OpenOrder], positions: Iterable[Position],
              states: Mapping[str, OrderState]) -> bool:
        working = working_in(open_orders, self.symbol)
        if self._first and not working:
            self._quiet_since = self._quiet_since or now
            if now - self._quiet_since < self.patience:
                self.waited = "the positions to settle after the cancels"
                return False
            self._first = False
        elif working:
            self._quiet_since = None
        lagging: list[str] = []
        if not working and self._wave:
            held = {p.con_id: p.quantity for p in positions if p.symbol == self.symbol}
            lagging = [f"{c}: {held.get(c, 0):g}, expected {q:g}"
                       for c, q in after_wave(self._before, self._wave, states).items() if held.get(c, 0) != q]
        if not working and not lagging:
            self.waiting_since, self.waited, self._wave = None, None, []
            return True
        self.waiting_since = self.waiting_since or now
        self.waited = (f"{len(working)} orders still working" if working else
                       "the positions do not show the last wave's fills yet (" + "; ".join(lagging) + ")")
        if now - self.waiting_since < self.patience:
            return False
        self.waiting_since, self._wave, self._first = None, [], False  # waited long enough: the broker decides
        return True
