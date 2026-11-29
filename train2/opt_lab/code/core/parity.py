"""SPY's price worked out from its own options (put-call parity), for nights when SPY's quotes come late.

On 30 October the account's real-time subscriptions were cancelled: the options still came real-time, but SPY came
about 15 minutes late, so a replay paired today's option prices with SPY's price from a quarter of an hour before.
At any strike, a call less a put with the same expiry is worth SPY less the strike, so SPY is about K + C − P. On
the day of expiry the interest on the strike is a cent or two at the open and nothing by the close, and an
at-the-money pair's early-exercise value is negligible, so the strike where call and put are worth most alike gives
SPY's price to within the quotes' own spreads:

    bid = K + call bid − put ask        ask = K + call ask − put bid

Only quotes no older than the owner's `gate.max_quote_age_seconds` and, by default, real-time ones are used; a pair
with a missing side is skipped. A derived price is research input (replay, the night study), never a trading input.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable

from adapters.broker import OptionContract, Quote

REAL_TIME = 1


class ParitySpot:
    def __init__(self, contracts: Iterable[OptionContract], max_age_seconds: float, real_time_only: bool = True):
        self._pairs: dict[float, list[int | None]] = {}  # strike → [call con_id, put con_id]
        for c in contracts:
            pair = self._pairs.setdefault(c.strike, [None, None])
            pair[0 if c.right == "C" else 1] = c.con_id
        self._max_age = timedelta(seconds=max_age_seconds)
        self._real_time_only = real_time_only
        self._latest: dict[int, tuple[float | None, float | None, int, datetime]] = {}

    def update(self, quotes: Iterable[Quote], at: datetime) -> None:
        for q in quotes:
            self._latest[q.con_id] = (q.bid, q.ask, q.data_type, at)

    def spot(self, at: datetime) -> tuple[float, float, float] | None:
        """(bid, mid, ask) of SPY derived at `at` from the pair nearest the money, or None if no pair is usable."""
        best = None
        for strike, (call, put) in self._pairs.items():
            c, p = self._usable(call, at), self._usable(put, at)
            if c is None or p is None:
                continue
            closeness = abs((c[0] + c[1]) - (p[0] + p[1]))
            if best is None or closeness < best[0]:
                best = (closeness, strike, c, p)
        if best is None:
            return None
        _, strike, (call_bid, call_ask), (put_bid, put_ask) = best
        bid, ask = strike + call_bid - put_ask, strike + call_ask - put_bid
        return round(bid, 4), round((bid + ask) / 2, 4), round(ask, 4)

    def quote(self, con_id: int, at: datetime) -> Quote | None:
        """The derived price as a quote for the underlying `con_id`, typed real-time (it is built from real-time
        quotes), or None."""
        s = self.spot(at)
        if s is None:
            return None
        bid, _, ask = s
        return Quote(con_id, None, bid, ask, None, None, None, None, REAL_TIME)

    def _usable(self, con_id: int | None, at: datetime) -> tuple[float, float] | None:
        q = self._latest.get(con_id) if con_id is not None else None
        if q is None:
            return None
        bid, ask, data_type, seen = q
        if bid is None or ask is None or ask < bid or at - seen > self._max_age:
            return None
        if self._real_time_only and data_type != REAL_TIME:
            return None
        return bid, ask
