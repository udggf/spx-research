"""What the engine knows about the market right now: the latest quote of every contract it streams.

Fed by broker batches live and by recorded rows in replay, so both see exactly the same thing. Each IBKR quote is
a full snapshot of the contract's top of book, so the newest one replaces the last. Prices are Decimals made from
the quoted floats' shortest representation (0.42, not 0.41999...).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterable, Mapping

from adapters.broker import OptionContract, Quote
from core.bars import BarBuilder
from core.eventlog import Bar
from core.gate import Key, Leg, LegQuote


def _dec(value: float | None) -> Decimal | None:
    return None if value is None else Decimal(repr(float(value)))


@dataclass(frozen=True)
class Latest:
    bid: Decimal | None
    ask: Decimal | None
    last: Decimal | None
    data_type: int
    received_at: datetime  # ET


def two_sided(q: Latest | None) -> bool:
    return q is not None and q.bid is not None and q.ask is not None and q.bid > 0 and q.ask >= q.bid


class MarketError(RuntimeError):
    """Today's contracts cannot be used as loaded."""


class Market:
    def __init__(self, underlying_con_id: int, contracts: Iterable[OptionContract], bar_seconds: int):
        self.underlying_con_id = underlying_con_id
        self.contracts: dict[int, OptionContract] = {c.con_id: c for c in contracts}
        if not self.contracts:
            raise MarketError("no option contracts")
        self.key_of: dict[int, Key] = {c.con_id: (c.right, _dec(c.strike)) for c in self.contracts.values()}
        self.con_of: dict[Key, int] = {key: con_id for con_id, key in self.key_of.items()}
        multipliers = {c.multiplier for c in self.contracts.values()}
        if len(multipliers) != 1:
            raise MarketError(f"today's options carry different multipliers: {sorted(multipliers)}")
        try:
            self.multiplier = int(multipliers.pop())
        except ValueError as exc:
            raise MarketError(f"the multiplier is not a whole number: {exc}") from None
        ticks = {c.min_tick for c in self.contracts.values()}
        self.min_tick: Decimal | None = _dec(ticks.pop()) if len(ticks) == 1 and None not in ticks else None
        self.latest: dict[int, Latest] = {}
        self.streamed: frozenset[int] = frozenset()
        self.bars = BarBuilder(underlying_con_id, bar_seconds)
        self.completed: list[Bar] = []

    @property
    def chain(self) -> frozenset[Key]:
        return frozenset(self.con_of)

    @property
    def streamed_keys(self) -> frozenset[Key]:
        return frozenset(self.key_of[c] for c in self.streamed if c in self.key_of)

    def update(self, quotes: Iterable[Quote], received_at: datetime) -> list[Bar]:
        """Take one batch; returns the underlying bars it completed."""
        done: list[Bar] = []
        for q in quotes:
            latest = Latest(_dec(q.bid), _dec(q.ask), _dec(q.last), q.data_type, received_at)
            self.latest[q.con_id] = latest
            if q.con_id == self.underlying_con_id and two_sided(latest):
                done += self.bars.add(received_at, (latest.bid + latest.ask) / 2, q.data_type)
        done += self.bars.close_through(received_at)
        self.completed += done
        return done

    def close_bars_through(self, now: datetime) -> list[Bar]:
        done = self.bars.close_through(now)
        self.completed += done
        return done

    def underlying(self) -> Latest | None:
        return self.latest.get(self.underlying_con_id)

    def underlying_mid(self) -> Decimal | None:
        q = self.underlying()
        return (q.bid + q.ask) / 2 if two_sided(q) else None

    def leg_quotes(self) -> Mapping[Key, LegQuote]:
        """The streamed options' latest quotes, in the form the gate reads."""
        out = {}
        for con_id in self.streamed:
            q = self.latest.get(con_id)
            if q is not None and con_id in self.key_of:
                out[self.key_of[con_id]] = LegQuote(q.bid, q.ask, q.data_type, q.received_at)
        return out

    def quote(self, key: Key) -> Latest | None:
        con_id = self.con_of.get(key)
        return None if con_id is None else self.latest.get(con_id)

    def _quoted(self, legs: Iterable[Leg]) -> list[tuple[Leg, Decimal, Decimal]] | None:
        """(leg, bid, ask) for every leg, a missing bid read as 0 (nobody bids for a worthless option); None if
        any leg has no ask or a crossed quote."""
        out = []
        for leg in legs:
            q = self.quote(leg.key)
            if q is None or q.ask is None:
                return None
            bid = q.bid if q.bid is not None and q.bid > 0 else Decimal(0)
            if q.ask < bid:
                return None
            out.append((leg, bid, q.ask))
        return out

    def mid_value(self, legs: Iterable[Leg]) -> Decimal | None:
        """The position's value at the legs' midpoints, per share."""
        quoted = self._quoted(legs)
        if quoted is None:
            return None
        return sum(((bid + ask) / 2 * (1 if leg.side == "buy" else -1) for leg, bid, ask in quoted), Decimal(0))

    def cost_to_open(self, legs: Iterable[Leg]) -> Decimal | None:
        """Buying at the far side: asks of the bought legs less bids of the sold ones, per share."""
        quoted = self._quoted(legs)
        if quoted is None:
            return None
        return sum(((ask if leg.side == "buy" else -bid) for leg, bid, ask in quoted), Decimal(0))

    def value_to_close(self, legs: Iterable[Leg]) -> Decimal | None:
        """Selling at the far side: bids of the bought legs less asks of the sold ones, per share."""
        quoted = self._quoted(legs)
        if quoted is None:
            return None
        return sum(((bid if leg.side == "buy" else -ask) for leg, bid, ask in quoted), Decimal(0))
