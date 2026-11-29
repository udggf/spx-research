"""The quote recorder (SPEC §11, KICKOFF M4a): bank every quote the bot would see, from the open to the close.

It streams the underlying and today's options in a band of strikes around spot, moves the band when spot moves
past the owner's re-centre distance, and writes every update to the event log. It never trades: the broker
connection it is given is read-only.
"""
from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import Callable

from adapters.broker import MarketData, OptionContract, Quote
from core import band, config, eventlog
from core.clock import Clock

POLL_SECONDS = 1.0  # how long each wait lets the connection work before the recorder checks the clock
REAL_TIME, DELAYED = 1, 3  # IBKR market data types
ALWAYS_SAID = {"1100", "1101", "1102", "10197"}  # IB Gateway losing or regaining IBKR, another login taking the data


class RecorderError(RuntimeError):
    """The recorder cannot record correctly and has stopped."""


class Recorder:
    def __init__(
        self,
        source: MarketData,
        conn: sqlite3.Connection,
        clock: Clock,
        symbol: str,
        data: config.Data,
        expiry: date,
        on_batch: Callable[[list[Quote], datetime], None] | None = None,
        say: Callable[[str], None] | None = None,
    ):
        self._source = source
        self._conn = conn
        self._clock = clock
        self._symbol = symbol
        self._data = data
        self._expiry = expiry
        self._underlying: int | None = None
        self._streamed: set[int] = set()
        self._band: band.Tracker | None = None
        self._last_type: dict[int, int] = {}
        self._expected_type = config.DATA_TYPE_CODES[data.market_data_type]
        # the underlying types the band may follow: the one asked for, and real-time when delayed was asked for (an
        # account can still stream some data real-time; better than asked, and labelled as such in the log)
        self._band_types = {self._expected_type} | ({REAL_TIME} if self._expected_type == DELAYED else set())
        self._on_batch = on_batch  # shadow mode feeds each batch to the decision loop, after the band is placed
        self._say = say  # the console: the first IBKR notice of each code, in one line (all of them are in the log)
        self._said: set[str] = set()
        self.on_notices: Callable[[list[str], datetime], None] | None = None  # the engine hears IBKR's notices
        self.keep: Callable[[], frozenset[int]] = frozenset  # the options in use, streamed wherever the band goes
        self.contracts: list[OptionContract] = []
        self.rows = 0

    @property
    def underlying_con_id(self) -> int | None:
        return self._underlying

    @property
    def streamed(self) -> frozenset[int]:
        """The options streamed now."""
        return frozenset(self._streamed)

    def setup(self) -> None:
        self._underlying = self._source.underlying(self._symbol)
        contracts = self._source.options_expiring(self._symbol, self._expiry)
        if not contracts:
            raise RecorderError(f"IBKR lists no {self._symbol} options expiring {self._expiry}")
        self.contracts = list(contracts)
        by_strike: dict[float, list[int]] = {}
        for c in contracts:
            by_strike.setdefault(c.strike, []).append(c.con_id)
        self._band = band.Tracker(by_strike, self._data.strike_band_half_width, self._data.recentre_move,
                                  self._data.max_market_data_lines)
        eventlog.append_contracts(self._conn, contracts, self._clock.now())
        self._event("contracts", f"{len(contracts)} {self._symbol} options expiring {self._expiry}")
        self._source.subscribe(self._underlying)
        self._event("subscribed", f"{self._symbol} con_id {self._underlying}")

    def step(self, seconds: float = POLL_SECONDS) -> None:
        batch = self._source.wait(seconds)
        now = self._clock.now()
        for notice in batch.notices:
            self._event("broker", notice)
            code = notice.split(":", 1)[0]
            if self._say is not None and code not in self._said:
                self._said.add(code)
                self._say(f"IBKR notice {notice[:200]}" + ("" if code in ALWAYS_SAID else
                                                           " (any more like it go to the log only)"))
            if code in ALWAYS_SAID:
                self._said.discard(code)
        if batch.notices and self.on_notices is not None:
            self.on_notices(batch.notices, now)
        if not batch.quotes:
            return
        self.rows += eventlog.append_quotes(self._conn, batch.quotes, now)
        for q in batch.quotes:
            self._watch_data_type(q)
        spot = self._spot(batch.quotes)
        if spot is not None:
            self._place_band(spot)
        if self._on_batch is not None:
            self._on_batch(batch.quotes, now)

    def run_until(self, stop: datetime) -> None:
        while self._clock.now() < stop:
            self.step()

    def stop(self) -> None:
        for con_id in sorted(self._streamed):
            self._source.unsubscribe(con_id)
        if self._underlying is not None:
            self._source.unsubscribe(self._underlying)
        self._event("stopped", f"{self.rows} quote rows")

    def _spot(self, quotes: list[Quote]) -> float | None:
        latest = [q for q in quotes if q.con_id == self._underlying and q.data_type in self._band_types]
        return band.mid(latest[-1].bid, latest[-1].ask) if latest else None

    def _place_band(self, spot: float) -> None:
        before = self._band.centre
        try:
            moved = self._band.update(spot, self.keep())
        except band.BandError as exc:
            raise RecorderError(f"{self._symbol}: {exc}") from None
        if not moved:
            return
        wanted = set(self._band.streamed)
        for con_id in sorted(self._streamed - wanted):  # free lines first, so the limit is never exceeded
            self._source.unsubscribe(con_id)
        for con_id in sorted(wanted - self._streamed):
            self._source.subscribe(con_id)
        self._streamed = wanted
        strikes = self._band.strikes
        where = "placed" if before is None else f"moved from {before:.2f}"
        extra = (f"; {len(self._band.kept)} options in use kept outside the band" if self._band.kept else "") + \
            (f"; strikes {', '.join(f'{s:g}' for s in self._band.dropped)} left out for the line limit"
             if self._band.dropped else "")
        self._event("band", f"{where} to {spot:.2f}: strikes {strikes[0]:g}–{strikes[-1]:g}, {len(wanted)} options"
                            + extra)

    def _watch_data_type(self, q: Quote) -> None:
        if self._last_type.get(q.con_id) != q.data_type:
            if q.data_type != self._expected_type or q.con_id in self._last_type:
                self._event("data_type", f"con_id {q.con_id} data type {q.data_type} (expected {self._expected_type}:"
                                         f" {self._data.market_data_type})")
            self._last_type[q.con_id] = q.data_type

    def _event(self, kind: str, detail: str) -> None:
        eventlog.append_recorder_event(self._conn, self._clock.now(), kind, detail)
