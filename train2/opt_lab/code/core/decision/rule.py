"""The deterministic rule plugin (SPEC §6): the same JSON as the agent, from fixed code. It is the baseline the agent
must beat (`docs/PROMOTION.md` item 8) and, by the owner's choice, the fallback when the agent fails repeatedly.

A rule reads the same snapshot the agent reads and answers through the same validator and gate. Which rule runs, and
every number it uses, is in `agent/rule.yaml`, pinned by the release like the agent profile and loaded as strictly:

- `stand_aside` never trades: the agent has to beat doing nothing, after costs.
- `opening_range` trades the first break of the opening range: once the range (`range_start` to `range_end`) is set,
  the first time SPY's mid trades above its high it buys calls, below its low it buys puts, at the nearest strike
  past the mid (a debit spread adds the next strike out as the sold leg); entry at the far side of the quote; stop
  and target as fractions and multiples of that price (a spread's target capped at its width); invalidation at the
  other side of the range; out at `time_exit`. One attempt a night. The range comes from the complete bars the
  snapshot shows, by their start times; set `range_end` on a bar boundary.
- `intraday_momentum` trades in the direction of the morning's move (Gao, Han, Li & Zhou, "Market Intraday Momentum",
  2018: SPY's early return predicts its last half-hour, weakly): SPY's move from the open of the first bar at or after
  `measure_start` to the close of the last bar starting before `measure_end`; at the first decision at or after
  `entry_after`, if the move is at least `min_move_fraction` of the starting price, it buys calls after a rise and
  puts after a fall, with the same strikes, entry, stop, target and time exit as `opening_range`; invalidation where
  the morning's move would be erased (the window's starting price). One attempt a night; set `measure_end` on a bar
  boundary.
- `premium_selling` (bench only: docs/decisions/DECISION_2026-10-31_bench-premium-selling.md) sells a credit spread
  or an iron condor at the first decision at or after `entry_at`: each sold strike is the nearest quoted one at least
  `short_distance` from SPY's mid, each bought strike the nearest at least `wing_width` further out; the credit is
  the far side's (bids of the sold legs less asks of the bought ones), and below `min_credit` it stands aside; the
  stop is the cost to buy it back reaching `stop_multiple` of the credit (at most the widest wing), the target that
  cost falling to `target_fraction` of it; out at `time_exit`. One attempt a night. Only a bench candidate may name
  it (with `bench_structures`); the release's `agent/rule.yaml` may not, and the gate refuses its structures on any
  book that can send orders.
- `range_fade`, `midday_range` and `trend_pullback` (proposal, 3 November 2026:
  docs/decisions/PROPOSAL_2026-11-03_new-setups.md): a failed opening-range break traded the other way; the
  opening-range break on a later window, with its own block; and buying a pullback in the morning's trend. Each class
  says how it trades. Their numbers are blank in `agent/rule.yaml` until the owner fills them.
- `band_reversal` (3 November 2026): a completed candle closing outside its Bollinger band with the RSI past the
  owner's level, traded back the other way; its numbers are the owner's, kept out of the repository (blank here).
- `menu` (owner, 3 November 2026: docs/decisions/DECISION_2026-11-03_rule-menu.md) takes every setup listed under
  the file's `menu` block, as soon as each is offered: the baseline for an agent that picks from the same menu
  (`decides: menu` in its profile; `core/decision/menu.py`). A menu lists `opening_range` and `intraday_momentum`,
  each with every value of its block filled; `premium_selling` is never on it.
"""
from __future__ import annotations

import bisect
import copy
import math
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Protocol

import yaml

from core.config import ConfigError, _choice, _et_time, _Invalid, _StrictLoader, _walk, _whole, _whole_or_none
from core.decision import menu


class Rule(Protocol):
    name: str
    version: str

    def decide(self, snapshot: dict, underlying: str) -> dict:
        """An answer in the decision contract's shape."""
        ...


def _answer(underlying: str, action: str, rationale: str, enter: dict | None = None) -> dict:
    return {"action": action, "underlying": underlying, "enter": enter, "exit": None, "adjust_exit": None,
            "confidence": 1.0, "drivers": [], "rationale": rationale}


class StandAside:
    name = "stand_aside"
    version = "1"

    def decide(self, snapshot: dict, underlying: str) -> dict:
        return _answer(underlying, "hold" if snapshot.get("positions") else "stand_aside", "Baseline: never trades.")


@dataclass(frozen=True)
class RangeSettings:
    range_start: time
    range_end: time
    structure: str  # debit_spread or long_option
    stop_fraction: Decimal  # of the entry price, above 0 and below 1
    target_multiple: Decimal  # of the entry price, above 1
    time_exit: time


def _dec(value: Any) -> Decimal:
    return Decimal(repr(float(value)))


def _strike(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


class OpeningRange:
    name = "opening_range"
    version = "1"

    def __init__(self, settings: RangeSettings, name: str = "opening_range"):
        self.name = name  # midday_range is the same rule on a later window, with its own block of numbers
        self.s = settings
        self.high: Decimal | None = None
        self.low: Decimal | None = None
        self.attempted = False

    def _update_range(self, bars: list) -> None:
        for start, _open, high, low, _close, _n in bars:
            begins = time.fromisoformat(start)
            if self.s.range_start <= begins < self.s.range_end:
                self.high = _dec(high) if self.high is None else max(self.high, _dec(high))
                self.low = _dec(low) if self.low is None else min(self.low, _dec(low))

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        if now.time() < self.s.range_end:
            self._update_range(snapshot.get("bars", []))
            return _answer(underlying, "stand_aside", "Opening range still forming.")
        self._update_range(snapshot.get("bars", []))  # the last range bar completes just after range_end
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        u = snapshot.get("underlying") or {}
        if self.high is None or u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No opening range or no SPY price.")
        mid = _dec(u["mid"])
        if mid > self.high:
            direction, right, level = "long", "C", self.low
        elif mid < self.low:
            direction, right, level = "short", "P", self.high
        else:
            return _answer(underlying, "stand_aside", f"SPY {mid} inside the range {self.low}–{self.high}.")
        enter = self._entry(snapshot, mid, direction, right, level)
        if enter is None:
            return _answer(underlying, "stand_aside", "Range broken, but no quoted strikes to trade it.")
        self.attempted = True
        return _answer(underlying, "enter", f"Opening range {self.low}–{self.high} broken {'up' if right == 'C' else
                       'down'} at {mid}.", enter)

    def _entry(self, snapshot: dict, mid: Decimal, direction: str, right: str, level: Decimal) -> dict | None:
        return _entry(snapshot, self.s, mid, direction, right, level)


def _entry(snapshot: dict, s, mid: Decimal, direction: str, right: str, level: Decimal) -> dict | None:
    """The nearest strike past the mid (a debit spread adds the next one out, sold), at the far side of the quote;
    stop and target from `s` (stop_fraction, target_multiple, a spread's target capped at its width), out at
    `s.time_exit`."""
    quoted = {_dec(o["strike"]): o for o in snapshot.get("options", [])
              if o["right"] == right and o.get("bid") is not None and o.get("ask") is not None}
    if right == "C":
        past = sorted(k for k in quoted if k >= mid)
    else:
        past = sorted((k for k in quoted if k <= mid), reverse=True)
    spread = s.structure == "debit_spread"
    if len(past) < (2 if spread else 1):
        return None
    buy = past[0]
    legs = [{"right": right, "strike": _strike(buy), "side": "buy"}]
    price = _dec(quoted[buy]["ask"])
    width = None
    if spread:
        sell = past[1]
        legs.append({"right": right, "strike": _strike(sell), "side": "sell"})
        price -= _dec(quoted[sell]["bid"])
        width = abs(sell - buy)
    if not price > 0:
        return None
    target = price * s.target_multiple
    if width is not None:
        target = min(target, width)
    structure = {("C", True): "call_debit_spread", ("P", True): "put_debit_spread",
                 ("C", False): "long_call", ("P", False): "long_put"}[(right, spread)]
    return {
        "direction": direction,
        "structure": structure,
        "legs": legs,
        "max_entry_price": float(price),
        "exit_plan": {"stop_premium": float(price * s.stop_fraction), "target_premium": float(target),
                      "invalidation_price": None if level is None else float(level),
                      "time_exit": f"{s.time_exit:%H:%M}"},
        "trigger": None,
    }


@dataclass(frozen=True)
class MomentumSettings:
    measure_start: time
    measure_end: time
    entry_after: time
    min_move_fraction: Decimal  # of the window's starting price, above 0 and below 1
    structure: str  # debit_spread or long_option
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time


class IntradayMomentum:
    name = "intraday_momentum"
    version = "1"

    def __init__(self, settings: MomentumSettings):
        self.s = settings
        self.start: Decimal | None = None  # the open of the window's first bar
        self.close: Decimal | None = None  # the close of its latest bar
        self.attempted = False

    def _measure(self, bars: list) -> None:
        for start, open_, _high, _low, close, _n in bars:
            begins = time.fromisoformat(start)
            if self.s.measure_start <= begins < self.s.measure_end:
                if self.start is None:
                    self.start = _dec(open_)
                self.close = _dec(close)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        self._measure(snapshot.get("bars", []))  # the last window bar completes just after measure_end
        if now.time() < self.s.measure_end:
            return _answer(underlying, "stand_aside", "Measuring the morning move.")
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        if self.start is None or self.close is None:
            return _answer(underlying, "stand_aside", "No morning move measured.")
        move = self.close - self.start
        if now.time() < self.s.entry_after:
            return _answer(underlying, "stand_aside", f"Morning move {move:+} from {self.start}; waiting for "
                                                      f"{self.s.entry_after:%H:%M}.")
        if abs(move) < self.s.min_move_fraction * self.start:
            self.attempted = True  # the move is fixed: it will not grow later
            return _answer(underlying, "stand_aside", f"Morning move {move:+} is below "
                                                      f"{self.s.min_move_fraction} of {self.start}.")
        u = snapshot.get("underlying") or {}
        if u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No SPY price.")
        mid = _dec(u["mid"])
        direction, right = ("long", "C") if move > 0 else ("short", "P")
        if (right == "C" and mid <= self.start) or (right == "P" and mid >= self.start):
            return _answer(underlying, "stand_aside", f"SPY {mid} has already erased the morning move from "
                                                      f"{self.start}.")
        enter = _entry(snapshot, self.s, mid, direction, right, self.start)
        if enter is None:
            return _answer(underlying, "stand_aside", "No quoted strikes to trade the move.")
        self.attempted = True
        return _answer(underlying, "enter", f"Morning move {move:+} from {self.start}: buying "
                                            f"{'calls' if right == 'C' else 'puts'} at {mid}.", enter)


@dataclass(frozen=True)
class FadeSettings:
    range_start: time
    range_end: time
    fade_until: time  # a fade may start only before this
    structure: str  # debit_spread or long_option
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time


class RangeFade:
    """A failed break of the opening range, traded the other way (proposal 3 November 2026): once the range is set, a
    completed bar trades above its high (or below its low), and SPY's mid then comes back inside the range before
    `fade_until`: buy puts after a failed break up, calls after a failed break down. Invalidation at the failed
    break's extreme (the highest high, or lowest low, of the bars since the range ended); the same strikes, price,
    stop, target and time exit as `opening_range`. A range broken both ways is no signal. One attempt a night."""
    name = "range_fade"
    version = "1"

    def __init__(self, settings: FadeSettings):
        self.s = settings
        self.high: Decimal | None = None
        self.low: Decimal | None = None
        self.peak: Decimal | None = None  # the highest high of the completed bars since the range ended
        self.trough: Decimal | None = None  # their lowest low
        self.attempted = False

    def _update(self, bars: list) -> None:
        for start, _open, high, low, _close, _n in bars:
            begins = time.fromisoformat(start)
            h, lo = _dec(high), _dec(low)
            if self.s.range_start <= begins < self.s.range_end:
                self.high = h if self.high is None else max(self.high, h)
                self.low = lo if self.low is None else min(self.low, lo)
            elif begins >= self.s.range_end:
                self.peak = h if self.peak is None else max(self.peak, h)
                self.trough = lo if self.trough is None else min(self.trough, lo)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        self._update(snapshot.get("bars", []))
        if now.time() < self.s.range_end:
            return _answer(underlying, "stand_aside", "Opening range still forming.")
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        if now.time() >= self.s.fade_until:
            self.attempted = True  # too late to start a fade tonight
            return _answer(underlying, "stand_aside", f"No failed break before {self.s.fade_until:%H:%M}.")
        u = snapshot.get("underlying") or {}
        if self.high is None or u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No opening range or no SPY price.")
        mid = _dec(u["mid"])
        up = self.peak is not None and self.peak > self.high
        down = self.trough is not None and self.trough < self.low
        if up and down:
            self.attempted = True
            return _answer(underlying, "stand_aside", f"The range {self.low}–{self.high} broke both ways: no signal.")
        if not self.low < mid < self.high:
            return _answer(underlying, "stand_aside", f"SPY {mid} is outside the range {self.low}–{self.high}"
                                                      f"{': the break holds' if up or down else ''}.")
        if up:
            direction, right, level, what = "short", "P", self.peak, f"break up to {self.peak} failed"
        elif down:
            direction, right, level, what = "long", "C", self.trough, f"break down to {self.trough} failed"
        else:
            return _answer(underlying, "stand_aside", f"SPY {mid} inside the range {self.low}–{self.high}; no break"
                                                      " yet.")
        enter = _entry(snapshot, self.s, mid, direction, right, level)
        if enter is None:
            return _answer(underlying, "stand_aside", "Failed break, but no quoted strikes to trade it.")
        self.attempted = True
        return _answer(underlying, "enter", f"Opening range {self.low}–{self.high}: {what}, SPY back inside at {mid}.",
                       enter)


@dataclass(frozen=True)
class PullbackSettings:
    measure_start: time
    measure_end: time
    min_move_fraction: Decimal  # of the window's starting price
    pullback_fraction: Decimal  # the share of the morning move given back that triggers the entry
    entry_until: time  # an entry may start only before this
    structure: str  # debit_spread or long_option
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time


class TrendPullback:
    """Buying a pullback in the morning's trend (proposal 3 November 2026): SPY's move is measured as
    `intraday_momentum` measures it (from the open of the first bar at or after `measure_start` to the close of the
    last bar starting before `measure_end`). If it is at least `min_move_fraction` of the starting price, code waits
    for SPY's mid to give back `pullback_fraction` of the move, then buys in the move's direction (calls after a rise,
    puts after a fall) before `entry_until`. Invalidation at the window's starting price, where the move is erased;
    the same strikes, price, stop, target and time exit as `opening_range`. One attempt a night."""
    name = "trend_pullback"
    version = "1"

    def __init__(self, settings: PullbackSettings):
        self.s = settings
        self.start: Decimal | None = None
        self.close: Decimal | None = None
        self.attempted = False

    def _measure(self, bars: list) -> None:
        for start, open_, _high, _low, close, _n in bars:
            begins = time.fromisoformat(start)
            if self.s.measure_start <= begins < self.s.measure_end:
                if self.start is None:
                    self.start = _dec(open_)
                self.close = _dec(close)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        self._measure(snapshot.get("bars", []))
        if now.time() < self.s.measure_end:
            return _answer(underlying, "stand_aside", "Measuring the morning move.")
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        if self.start is None or self.close is None:
            return _answer(underlying, "stand_aside", "No morning move measured.")
        move = self.close - self.start
        if abs(move) < self.s.min_move_fraction * self.start:
            self.attempted = True  # the move is fixed: no trend tonight
            return _answer(underlying, "stand_aside", f"Morning move {move:+} is below {self.s.min_move_fraction} "
                                                      f"of {self.start}: no trend.")
        if now.time() >= self.s.entry_until:
            self.attempted = True
            return _answer(underlying, "stand_aside", f"No pullback before {self.s.entry_until:%H:%M}.")
        u = snapshot.get("underlying") or {}
        if u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No SPY price.")
        mid = _dec(u["mid"])
        level = self.start + (1 - self.s.pullback_fraction) * move
        rising = move > 0
        if (rising and mid <= self.start) or (not rising and mid >= self.start):
            self.attempted = True
            return _answer(underlying, "stand_aside", f"SPY {mid} has erased the morning move from {self.start}.")
        if (rising and mid > level) or (not rising and mid < level):
            return _answer(underlying, "stand_aside", f"Morning move {move:+} from {self.start}; waiting for a "
                                                      f"pullback to {level}.")
        direction, right = ("long", "C") if rising else ("short", "P")
        enter = _entry(snapshot, self.s, mid, direction, right, self.start)
        if enter is None:
            return _answer(underlying, "stand_aside", "Pullback reached, but no quoted strikes to trade it.")
        self.attempted = True
        return _answer(underlying, "enter", f"Morning move {move:+} from {self.start}, pulled back to {mid}: buying "
                                            f"{'calls' if rising else 'puts'}.", enter)


@dataclass(frozen=True)
class ReversalSettings:
    bar_minutes: int  # the candle length, built from the bot's own bars (a whole multiple of them)
    history_sessions: int  # earlier sessions carried in so the indicators start warmed up (core/history.py); 0: none
    band_period: int  # Bollinger: the candles in the average and the standard deviation
    band_width: Decimal  # Bollinger: how many standard deviations from the average to each band
    rsi_period: int  # the RSI's smoothing length
    rsi_above: Decimal  # puts when the RSI is above this (0 to 100)
    rsi_below: Decimal  # calls when the RSI is below this (0 to 100)
    entry_from: time
    entry_until: time
    max_attempts: int  # entries a night
    new0_for_puts: str  # required: puts also need NEW0's 看顶 (see top); ignore: they do not
    new0_for_calls: str  # required: calls also need NEW0's 看底 (see bottom); ignore: they do not
    trend_minutes: tuple[int, ...]  # the longer charts whose trend filters each signal (e.g. 15, 60, 240); () none
    trend_swing_bars: int  # a swing high (low) is a candle above (below) this many candles on each side
    trend_rule: str  # with: every listed chart trends the trade's way; not_against: none trends against it;
                     # majority: more known charts trend its way than against it (unknown charts do not vote)
    structure: str  # debit_spread or long_option
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time
    hold_minutes: int | None = None  # optional `hold_minutes`: out this long after entry (never after time_exit);
                                     # left out or none: out at time_exit, as before (owner, 3 November 2026)
    # Optional regime filters (owner, 3 November 2026), each group all or nothing:
    adx_minutes: int | None = None  # ADX on candles of this length (from the open): trend strength
    adx_period: int | None = None
    adx_level: Decimal | None = None  # below it the trend is weak: the trend filter is set aside, reversals both ways
    natr_period: int | None = None  # NATR (ATR as a share of the close) on the signal's candles
    natr_lookback: int | None = None  # compared with its value this many candles earlier
    natr_state: str | None = None  # rising or falling: the volatility state signals need
    candle_patterns: tuple[str, ...] | None = None  # the signal candle must form one of these, pointing its way
    shadow_to_body_min: Decimal | None = None  # hammer / shooting star: the long shadow at least this many bodies
    tiny_shadow_to_range_max: Decimal | None = None  # ... and the other shadow at most this share of the range


# NEW0, the owner's own oscillator, as the owner's formula defines it (moomoo/TDX; the dashboard repository,
# DECISION_2026-08-19_new0-owner-oscillator.md): 中线 (the mid line) = SMA(RSV(21), 5, 1); 看顶 (see top) = 中线 > 80,
# 看底 (see bottom) = 中线 < 20. These are the formula's own constants, not tuning settings.
NEW0_MID_PERIOD, NEW0_MID_SMOOTH, NEW0_TOP, NEW0_BOTTOM = 21, 5, Decimal(80), Decimal(20)
# The band reversal reads its indicators on the latest 300 candles: the RSI's and NEW0's running averages forget an
# older candle by (5/6)^300 and (4/5)^300, below 10^-23, so more candles cannot change a signal; fewer keeps it fast.
INDICATOR_CANDLES = 300


def new0_mid(highs: list[Decimal], lows: list[Decimal], closes: list[Decimal]) -> list[Decimal | None]:
    """NEW0's mid line per candle, as the dashboard's analyzer computes it: RSV = 100·(close − lowest low)/(highest
    high − lowest low) over 21 candles (50 when the range is zero), smoothed Y = (RSV + 4·Y')/5, seeded at 50 on the
    first candle with a full window; None before it. Causal: candle i reads candles up to i."""
    out: list[Decimal | None] = [None] * len(closes)
    prev = Decimal(50)
    n = NEW0_MID_PERIOD
    for i in range(n - 1, len(closes)):
        hi, lo = max(highs[i - n + 1:i + 1]), min(lows[i - n + 1:i + 1])
        rsv = Decimal(50) if hi == lo else 100 * (closes[i] - lo) / (hi - lo)
        prev = (rsv + (NEW0_MID_SMOOTH - 1) * prev) / NEW0_MID_SMOOTH
        out[i] = prev
    return out


SESSION_OPEN = 9 * 3600 + 30 * 60  # NYSE's regular open, ET: longer candles start here, as on charting platforms


def structure_trend(highs: list[Decimal], lows: list[Decimal], closes: list[Decimal], swing: int) -> str | None:
    """The trend read from support and resistance (market structure, break of structure): resistance is the last
    confirmed swing high, support the last confirmed swing low. A swing high is a candle whose high is above the
    `swing` candles before it and not below the `swing` after it (a swing low the mirror), so it is confirmed only
    `swing` candles later. The trend turns up when a completed candle closes above resistance and down when one
    closes below support, and holds until the other happens. None until the first break. Causal: candle i reads
    candles up to i."""
    trend, resistance, support = None, None, None
    for i in range(len(closes)):
        j = i - swing  # the candle a swing can be confirmed at now
        if j >= swing:
            left_h, right_h = highs[j - swing:j], highs[j + 1:i + 1]
            left_l, right_l = lows[j - swing:j], lows[j + 1:i + 1]
            if all(highs[j] > h for h in left_h) and all(highs[j] >= h for h in right_h):
                resistance = highs[j]
            if all(lows[j] < x for x in left_l) and all(lows[j] <= x for x in right_l):
                support = lows[j]
        if resistance is not None and closes[i] > resistance:
            trend = "up"
        elif support is not None and closes[i] < support:
            trend = "down"
    return trend


def _true_ranges(highs: list[Decimal], lows: list[Decimal], closes: list[Decimal]) -> list[Decimal]:
    return [max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
            for i in range(1, len(closes))]


def natr(highs: list[Decimal], lows: list[Decimal], closes: list[Decimal], period: int) -> list[Decimal]:
    """NATR per candle from the `period`-th change on: Wilder's ATR (seeded with the average of the first `period`
    true ranges, then Y = (TR + (N-1)·Y') / N) as a percentage of that candle's close."""
    ranges = _true_ranges(highs, lows, closes)
    if len(ranges) < period:
        return []
    atr = sum(ranges[:period]) / period
    out = [atr / closes[period] * 100]
    for i in range(period, len(ranges)):
        atr = (ranges[i] + (period - 1) * atr) / period
        out.append(atr / closes[i + 1] * 100)
    return out


def adx(highs: list[Decimal], lows: list[Decimal], closes: list[Decimal], period: int) -> Decimal | None:
    """Wilder's ADX on the latest candle: +DM and −DM against the candle before, true range, each summed and
    smoothed S = S − S/N + x; DX = 100·|+DI − −DI| / (+DI + −DI); ADX = the first N DX averaged, then
    Y = (DX + (N-1)·Y') / N. None until 2N candles."""
    if len(closes) < 2 * period + 1:
        return None
    zero = Decimal(0)
    plus, minus = [], []
    for i in range(1, len(closes)):
        up, down = highs[i] - highs[i - 1], lows[i - 1] - lows[i]
        plus.append(up if up > down and up > 0 else zero)
        minus.append(down if down > up and down > 0 else zero)
    ranges = _true_ranges(highs, lows, closes)

    def smoothed(xs: list[Decimal]) -> list[Decimal]:
        total = sum(xs[:period])
        out = [total]
        for x in xs[period:]:
            total = total - total / period + x
            out.append(total)
        return out

    dx = []
    for tr, p, m in zip(smoothed(ranges), smoothed(plus), smoothed(minus)):
        pdi, mdi = (100 * p / tr, 100 * m / tr) if tr else (zero, zero)
        dx.append(100 * abs(pdi - mdi) / (pdi + mdi) if pdi + mdi else zero)
    value = sum(dx[:period]) / period
    for x in dx[period:]:
        value = (x + (period - 1) * value) / period
    return value


BULLISH_PATTERNS = ("hammer", "bullish_engulfing")
BEARISH_PATTERNS = ("shooting_star", "bearish_engulfing")


def candle_patterns(previous: tuple | None, candle: tuple, shadow_min: Decimal | None,
                    tiny_max: Decimal | None) -> set[str]:
    """The reversal patterns a candle (open, high, low, close) forms, with the previous candle for the engulfings;
    the geometry of the dashboard repository's analyzer (Nison): a hammer's lower shadow is at least `shadow_min`
    bodies and its upper shadow at most `tiny_max` of the range (a shooting star the mirror); an engulfing candle's
    real body covers the previous candle's opposite-coloured body. The reversal setup gives the context the book
    asks for (a close beyond the band after a run), so no separate prior-trend test is made here."""
    o, h, low, c = candle
    found: set[str] = set()
    body, rng = abs(c - o), h - low
    top, bottom = max(o, c), min(o, c)
    upper, lower = h - top, bottom - low
    if rng > 0 and shadow_min is not None and tiny_max is not None:
        if lower > 0 and lower >= shadow_min * body and upper <= tiny_max * rng:
            found.add("hammer")
        if upper > 0 and upper >= shadow_min * body and lower <= tiny_max * rng:
            found.add("shooting_star")
    if previous is not None:
        po, _ph, _pl, pc = previous
        p_top, p_bottom = max(po, pc), min(po, pc)
        if pc < po and c > o and top >= p_top and bottom <= p_bottom:
            found.add("bullish_engulfing")
        if pc > po and c < o and top >= p_top and bottom <= p_bottom:
            found.add("bearish_engulfing")
    return found


def bollinger(closes: list[Decimal], period: int, width: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """(lower, middle, upper) over the last `period` closes, as moomoo's BOLL computes it: the simple average, plus
    and minus `width` times the population standard deviation (STDP)."""
    window = closes[-period:]
    mean = sum(window) / len(window)
    sd = (sum((c - mean) ** 2 for c in window) / len(window)).sqrt()
    return mean - width * sd, mean, mean + width * sd


def rsi(closes: list[Decimal], period: int) -> Decimal | None:
    """The RSI as moomoo computes RSI1: SMA(MAX(CLOSE-LC,0),N,1) / SMA(ABS(CLOSE-LC),N,1) * 100, where SMA(X,N,1) is
    the running Y = (X + (N-1)·Y') / N, seeded with the first change (the dashboard analyzer's `rsi_tdx`). 50 when
    nothing has moved, as there."""
    up = moved = None
    for prev, cur in zip(closes, closes[1:]):
        change = cur - prev
        gain, size = max(change, Decimal(0)), abs(change)
        up = gain if up is None else (gain + (period - 1) * up) / period
        moved = size if moved is None else (size + (period - 1) * moved) / period
    if up is None:
        return None
    if not moved:
        return Decimal(50)
    return up / moved * 100


def _chart(minutes: int) -> str:
    return f"{minutes // 60}h" if minutes % 60 == 0 else f"{minutes}m"


class BandReversal:
    """A reversal at the Bollinger bands confirmed by the RSI (3 November 2026): on candles of
    `bar_minutes` built from the bot's bars, when a completed candle closes above the upper band with the RSI above
    `rsi_above` (and, if `new0_for_puts` is required, NEW0 showing 看顶), buy puts; when one closes below the lower
    band with the RSI below `rsi_below` (and, if `new0_for_calls` is required, NEW0 showing 看底), buy calls. The
    bands, RSI and NEW0 are computed as moomoo computes them (`bollinger`, `rsi`, `new0_mid`), on completed candles
    only; a candle's high and low are its bars' highest high and lowest low. Each candle is judged
    once, at the first decision after it completes; up to `max_attempts` entries a night, between `entry_from` and
    `entry_until`. No invalidation price (the stop, target and time exit end the trade); the same strikes, price, stop
    and target as `opening_range`. The candles start with tonight's session: until `band_period` candles have
    completed (the RSI has its changes, and NEW0 its 21 candles when it is required), it waits; with
    `history_sessions`, the earlier sessions' candles count, as on a chart (`warm`, from core/history.py).

    The trend filter (owner, 3 November 2026): on each longer chart in `trend_minutes` (candles from the 09:30 open,
    completed ones only), the trend is read from support and resistance (`structure_trend`). With `trend_rule: with`,
    puts need every listed chart trending down and calls every one trending up; with `not_against`, no listed chart
    may trend against the trade. A chart whose trend is not known yet blocks (fail closed): carry in enough earlier
    sessions for its swings."""
    name = "band_reversal"
    version = "1"

    def __init__(self, settings: ReversalSettings):
        self.s = settings
        # bar start (session date, s after midnight) -> high, low, close; earlier sessions' too once warmed
        self.bars: dict[tuple[date, int], tuple[Decimal, Decimal, Decimal, Decimal]] = {}  # high, low, close, open
        self._keys: list[tuple[date, int]] = []  # self.bars' keys in time order
        self._groups: dict[tuple[int, bool], list] = {}  # (length, from_open) -> [keys read, {candle: [h, l, c, o]}]
        self.judged: tuple[date, int] | None = None  # the last candle judged
        self.attempts = 0

    @property
    def history_sessions(self) -> int:
        return self.s.history_sessions

    def _store(self, key: tuple[date, int], value: tuple[Decimal, Decimal, Decimal, Decimal]) -> None:
        """Keep a bar; the candles built so far stay valid while bars arrive in time order and never change."""
        if key not in self.bars:
            if self._keys and key < self._keys[-1]:
                bisect.insort(self._keys, key)
                self._groups.clear()  # an earlier bar arrived late: build the candles again
            else:
                self._keys.append(key)
        elif self.bars[key] != value:
            self._groups.clear()
        self.bars[key] = value

    def warm(self, bars) -> None:
        """Earlier sessions' bars (core/history.py: eventlog.Bar, all before tonight)."""
        for b in bars:
            at = b.start.hour * 3600 + b.start.minute * 60 + b.start.second
            self._store((b.start.date(), at), (b.high, b.low, b.close, b.open))

    def trend(self, day: date, clock: int, minutes: int) -> str | None:
        """One longer chart's trend from support and resistance (`structure_trend`), on its completed candles."""
        done = self.candles(day, clock, minutes, from_open=True)
        return structure_trend([c[1] for c in done], [c[2] for c in done], [c[3] for c in done],
                               self.s.trend_swing_bars)

    def _update(self, bars: list, day: date) -> None:
        for start, open_, high, low, close, _n in bars:
            t = time.fromisoformat(start)
            self._store((day, t.hour * 3600 + t.minute * 60 + t.second),
                        (_dec(high), _dec(low), _dec(close), _dec(open_)))

    def candles(self, day: date, clock: int, minutes: int | None = None,
                from_open: bool = False) -> list[tuple[tuple[date, int], Decimal, Decimal, Decimal, Decimal]]:
        """Completed candles at `clock` (s after midnight) on `day`, oldest first: ((session, start), high, low,
        close, open), the close being the candle's latest bar's and the open its first bar's. A candle never spans two sessions; an earlier session's
        candles are all complete. `minutes`: another length than `bar_minutes`; `from_open`: candles counted from the
        09:30 open (the longer charts), bars before it left out."""
        length = (minutes or self.s.bar_minutes) * 60
        cache = self._groups.setdefault((length, from_open), [0, {}])
        groups: dict[tuple[date, int], list[Decimal]] = cache[1]
        for key in self._keys[cache[0]:]:  # only the bars not read yet, in time order
            session, at = key
            if from_open:
                if at < SESSION_OPEN:
                    continue
                start = SESSION_OPEN + (at - SESSION_OPEN) // length * length
            else:
                start = at - at % length
            high, low, close, open_ = self.bars[key]
            g = groups.get((session, start))
            if g is None:
                groups[(session, start)] = [high, low, close, open_]
            else:
                g[0], g[1], g[2] = max(g[0], high), min(g[1], low), close
        cache[0] = len(self._keys)
        return [(start, g[0], g[1], g[2], g[3]) for start, g in groups.items()
                if start[0] < day or (start[0] == day and start[1] + length <= clock)]  # completed ones only

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        self._update(snapshot.get("bars", []), now.date())
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempts >= self.s.max_attempts:
            return _answer(underlying, "stand_aside", f"Tonight's {self.s.max_attempts} attempts are used.")
        if not self.s.entry_from <= now.time() < self.s.entry_until:
            return _answer(underlying, "stand_aside", f"Outside {self.s.entry_from:%H:%M}–{self.s.entry_until:%H:%M}.")
        done = self.candles(now.date(), now.hour * 3600 + now.minute * 60 + now.second)
        uses_new0 = "required" in (self.s.new0_for_puts, self.s.new0_for_calls)
        need = max(self.s.band_period, self.s.rsi_period + 1, NEW0_MID_PERIOD if uses_new0 else 0)
        if len(done) < need:
            return _answer(underlying, "stand_aside", f"Warming up: {len(done)} of {need} {self.s.bar_minutes}-minute "
                                                      "candles.")
        if done[-1][0] == self.judged:
            return _answer(underlying, "stand_aside", "No new candle since the last one judged.")
        self.judged = done[-1][0]
        done = done[-INDICATOR_CANDLES:]
        closes = [c[3] for c in done]
        close = closes[-1]
        lower, _middle, upper = bollinger(closes, self.s.band_period, self.s.band_width)
        strength = rsi(closes, self.s.rsi_period)
        mid_line = new0_mid([c[1] for c in done], [c[2] for c in done], closes)[-1]
        label = (f"{self.s.bar_minutes}-minute close {close}, bands {lower:.3f}–{upper:.3f}, RSI "
                 + ("none" if strength is None else f"{strength:.1f}")
                 + ("" if mid_line is None else f", NEW0 mid {mid_line:.1f}"))
        top = mid_line is not None and mid_line > NEW0_TOP
        bottom = mid_line is not None and mid_line < NEW0_BOTTOM
        if (strength is not None and close > upper and strength > self.s.rsi_above
                and (self.s.new0_for_puts == "ignore" or top)):
            direction, right = "short", "P"
        elif (strength is not None and close < lower and strength < self.s.rsi_below
              and (self.s.new0_for_calls == "ignore" or bottom)):
            direction, right = "long", "C"
        else:
            return _answer(underlying, "stand_aside", f"No reversal signal: {label}.")
        side = "puts" if right == "P" else "calls"
        if self.s.natr_period:  # the volatility state on the signal's own candles
            series = natr([c[1] for c in done], [c[2] for c in done], closes, self.s.natr_period)
            if len(series) <= self.s.natr_lookback:
                return _answer(underlying, "stand_aside", f"Signal for {side} ({label}), but the volatility state "
                                                          "is not known yet.")
            now_v, then_v = series[-1], series[-1 - self.s.natr_lookback]
            rising = now_v > then_v
            label += f", volatility {'rising' if rising else 'falling'} (NATR {then_v:.3f} to {now_v:.3f})"
            if rising != (self.s.natr_state == "rising"):
                return _answer(underlying, "stand_aside", f"Signal for {side} ({label}), but the volatility filter "
                                                          f"wants it {self.s.natr_state}.")
        if self.s.candle_patterns:  # the signal candle's own formation must point the trade's way
            last = done[-1]
            before = done[-2] if len(done) > 1 else None
            formed = candle_patterns(None if before is None else (before[4], before[1], before[2], before[3]),
                                     (last[4], last[1], last[2], last[3]), self.s.shadow_to_body_min,
                                     self.s.tiny_shadow_to_range_max)
            wanted = set(self.s.candle_patterns) & set(BEARISH_PATTERNS if right == "P" else BULLISH_PATTERNS)
            label += ", candle " + (", ".join(sorted(formed)) or "no pattern")
            if not formed & wanted:
                return _answer(underlying, "stand_aside", f"Signal for {side} ({label}), but the candle forms none of "
                                                          f"{', '.join(sorted(wanted)) or 'the patterns for ' + side}.")
        clock = now.hour * 3600 + now.minute * 60 + now.second  # the longer charts are read only on a signal
        trends = {m: self.trend(now.date(), clock, m) for m in self.s.trend_minutes}
        if trends:
            label += ", trend " + ", ".join(f"{_chart(m)} {t or 'unknown'}" for m, t in trends.items())
        apply_trend = True
        if self.s.adx_minutes:  # trend strength decides whether the trend filter applies
            longer = self.candles(now.date(), clock, self.s.adx_minutes, from_open=True)[-INDICATOR_CANDLES:]
            strength_now = adx([c[1] for c in longer], [c[2] for c in longer], [c[3] for c in longer],
                               self.s.adx_period)
            if strength_now is None:
                return _answer(underlying, "stand_aside", f"Signal for {side} ({label}), but the "
                                                          f"{_chart(self.s.adx_minutes)} ADX is not known yet.")
            apply_trend = strength_now >= self.s.adx_level
            label += f", {_chart(self.s.adx_minutes)} ADX {strength_now:.1f}" + (
                "" if apply_trend else " (a weak trend: the trend filter is set aside)")
        want, against = ("down", "up") if right == "P" else ("up", "down")
        if not apply_trend:
            blocked = []
        elif self.s.trend_rule == "with":
            blocked = [m for m, t in trends.items() if t != want]
        elif self.s.trend_rule == "majority":  # the longer charts confirm by a vote; one may be unknown or disagree
            votes_for = [m for m, t in trends.items() if t == want]
            votes_against = [m for m, t in trends.items() if t == against]
            blocked = [] if len(votes_for) > len(votes_against) else (votes_against or list(trends))
        else:
            blocked = [m for m, t in trends.items() if t is None or t == against]
        if blocked:
            charts = ", ".join(_chart(m) for m in blocked)
            return _answer(underlying, "stand_aside", f"Signal for {'puts' if right == 'P' else 'calls'} ({label}), "
                                                      f"but the trend filter blocks it ({charts}).")
        u = snapshot.get("underlying") or {}
        if u.get("mid") is None:
            return _answer(underlying, "stand_aside", f"Signal ({label}) but no SPY price.")
        enter = _entry(snapshot, self.s, _dec(u["mid"]), direction, right, None)
        if enter is None:
            return _answer(underlying, "stand_aside", f"Signal ({label}) but no quoted strikes to trade it.")
        if self.s.hold_minutes:  # out the owner's minutes after entry, rounded up to the minute, never after time_exit
            out = now + timedelta(minutes=self.s.hold_minutes)
            if out.second or out.microsecond:
                out = out.replace(second=0, microsecond=0) + timedelta(minutes=1)
            enter["exit_plan"]["time_exit"] = f"{min(out.time(), self.s.time_exit):%H:%M}"
        self.attempts += 1
        return _answer(underlying, "enter", f"{'Above the upper' if right == 'P' else 'Below the lower'} band: {label}"
                                            f": buying {'puts' if right == 'P' else 'calls'}.", enter)


class _SessionBars:
    """Bars by (session date, s after midnight): tonight's from the snapshot, earlier sessions' from core/history.py
    (`warm`). Each value is (open, high, low, close)."""

    def __init__(self) -> None:
        self.bars: dict[tuple[date, int], tuple[Decimal, Decimal, Decimal, Decimal]] = {}

    def warm(self, bars) -> None:
        for b in bars:
            at = b.start.hour * 3600 + b.start.minute * 60 + b.start.second
            self.bars[(b.start.date(), at)] = (b.open, b.high, b.low, b.close)

    def _update(self, bars: list, day: date) -> None:
        for start, open_, high, low, close, _n in bars:
            t = time.fromisoformat(start)
            self.bars[(day, t.hour * 3600 + t.minute * 60 + t.second)] = (_dec(open_), _dec(high), _dec(low),
                                                                          _dec(close))

    def day(self, session: date) -> list[tuple[int, tuple[Decimal, Decimal, Decimal, Decimal]]]:
        """One session's regular-hours bars, oldest first: (s after midnight, (open, high, low, close))."""
        return sorted((at, v) for (d, at), v in self.bars.items() if d == session and at >= SESSION_OPEN)

    def earlier_sessions(self, today: date) -> list[date]:
        return sorted({d for d, _ in self.bars if d < today})


@dataclass(frozen=True)
class NoiseSettings:
    lookback_sessions: int  # earlier sessions averaged for the noise area (and carried in)
    check_every_minutes: int  # checks at the open plus whole multiples of this (30: 10:00, 10:30 ...)
    entry_from: time
    entry_until: time
    max_attempts: int
    structure: str
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time


class NoiseBreakout(_SessionBars):
    """The intraday momentum of Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy
    for S&P500 ETF (SPY)" (2024), on the bot's own bars: the noise area at each time of day is the average, over the
    last `lookback_sessions` sessions, of SPY's absolute move from that session's open to the same time of day (σ).
    Its bounds are max(today's open, the previous close) × (1 + σ) and min(today's open, the previous close) × (1 −
    σ). At each check (every `check_every_minutes` from the open), SPY above the upper bound buys calls and below the
    lower bound buys puts; the bound crossed is the invalidation (the paper's exit back inside the noise area; its
    VWAP trailing stop needs volume, not in the data yet). Up to `max_attempts` entries a night. Needs the earlier
    sessions carried in (core/history.py); until it has `lookback_sessions` of them, it stands aside."""
    name = "noise_breakout"
    version = "1"

    def __init__(self, settings: NoiseSettings):
        super().__init__()
        self.s = settings
        self.checked: int | None = None  # the last check slot judged
        self.attempts = 0

    @property
    def history_sessions(self) -> int:
        return self.s.lookback_sessions

    def sigma(self, sessions: list[date], minutes: int) -> Decimal | None:
        """The average absolute move from the open to `minutes` after it, over `sessions`; None if one lacks it."""
        moves = []
        for d in sessions:
            bars = self.day(d)
            done = [v for at, v in bars if at < SESSION_OPEN + minutes * 60]  # bars that started, so ended, by then
            if not bars or not done:
                return None
            moves.append(abs(done[-1][3] / bars[0][1][0] - 1))
        return sum(moves) / len(moves)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        today = now.date()
        self._update(snapshot.get("bars", []), today)
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempts >= self.s.max_attempts:
            return _answer(underlying, "stand_aside", f"Tonight's {self.s.max_attempts} attempts are used.")
        if not self.s.entry_from <= now.time() < self.s.entry_until:
            return _answer(underlying, "stand_aside", f"Outside {self.s.entry_from:%H:%M}–{self.s.entry_until:%H:%M}.")
        clock = now.hour * 3600 + now.minute * 60 + now.second
        every = self.s.check_every_minutes * 60
        slot = (clock - SESSION_OPEN) // every
        if slot == self.checked:
            return _answer(underlying, "stand_aside", "Waiting for the next check.")
        self.checked = slot
        minutes = slot * self.s.check_every_minutes
        earlier = self.earlier_sessions(today)[-self.s.lookback_sessions:]
        if len(earlier) < self.s.lookback_sessions:
            return _answer(underlying, "stand_aside", f"Only {len(earlier)} of {self.s.lookback_sessions} earlier "
                                                      "sessions carried in: no noise area.")
        sigma = self.sigma(earlier, minutes)
        bars, last = self.day(today), self.day(earlier[-1])
        u = snapshot.get("underlying") or {}
        if sigma is None or not bars or not last or u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No noise area: a session lacks bars, or no SPY price.")
        opened, before = bars[0][1][0], last[-1][1][3]
        upper = max(opened, before) * (1 + sigma)
        lower = min(opened, before) * (1 - sigma)
        mid = _dec(u["mid"])
        label = f"SPY {mid}, noise area {lower:.2f}–{upper:.2f} ({minutes} min after the open, σ {sigma:.4%})"
        if mid > upper:
            direction, right, level = "long", "C", upper
        elif mid < lower:
            direction, right, level = "short", "P", lower
        else:
            return _answer(underlying, "stand_aside", f"Inside the noise area: {label}.")
        enter = _entry(snapshot, self.s, mid, direction, right, level)
        if enter is None:
            return _answer(underlying, "stand_aside", f"Breakout ({label}) but no quoted strikes to trade it.")
        self.attempts += 1
        return _answer(underlying, "enter", f"Breakout {'above' if right == 'C' else 'below'} the noise area: {label}"
                                            ".", enter)


@dataclass(frozen=True)
class GapSettings:
    mode: str  # fade: trade back toward the previous close; follow: trade the gap's way
    min_gap_fraction: Decimal  # the gap, as a share of the previous close, from this
    max_gap_fraction: Decimal  # up to this
    entry_at: time  # the first decision at or after this judges the gap, once a night
    structure: str
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time


class GapTrade(_SessionBars):
    """The opening gap (owner, 3 November 2026): today's open against the previous session's close (carried in by
    core/history.py). If the gap is between `min_gap_fraction` and `max_gap_fraction` of the previous close, at the
    first decision at or after `entry_at`:

    - `fade`: buy puts after a gap up (calls after a gap down) while the gap is not yet filled; invalidation at the
      day's extreme so far (the high for puts, the low for calls);
    - `follow`: buy calls after a gap up while SPY holds above the open (puts after a gap down, below it);
      invalidation at the previous close, where the gap is filled.

    One attempt a night; anything else at that moment means no trade tonight."""
    name = "gap"
    version = "1"
    history_sessions = 1

    def __init__(self, settings: GapSettings):
        super().__init__()
        self.s = settings
        self.attempted = False

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        today = now.date()
        self._update(snapshot.get("bars", []), today)
        if now.time() < self.s.entry_at:
            return _answer(underlying, "stand_aside", f"Waiting for {self.s.entry_at:%H:%M}.")
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        self.attempted = True  # judged once, whatever happens next
        earlier, bars = self.earlier_sessions(today), self.day(today)
        u = snapshot.get("underlying") or {}
        if not earlier or not bars or u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No previous close carried in, no open, or no SPY price.")
        before = self.day(earlier[-1])[-1][1][3] if self.day(earlier[-1]) else None
        if before is None:
            return _answer(underlying, "stand_aside", "The previous session has no regular-hours bars.")
        opened, mid = bars[0][1][0], _dec(u["mid"])
        gap = (opened - before) / before
        label = f"open {opened}, previous close {before}, gap {gap:+.3%}, SPY {mid}"
        if not self.s.min_gap_fraction <= abs(gap) <= self.s.max_gap_fraction:
            return _answer(underlying, "stand_aside", f"Gap outside {self.s.min_gap_fraction}–"
                                                      f"{self.s.max_gap_fraction}: {label}.")
        up = gap > 0
        if self.s.mode == "fade":
            if (up and mid <= before) or (not up and mid >= before):
                return _answer(underlying, "stand_aside", f"The gap is already filled: {label}.")
            high, low = max(v[1] for _, v in bars), min(v[2] for _, v in bars)
            direction, right = ("short", "P") if up else ("long", "C")
            level = (high if high > mid else None) if up else (low if low < mid else None)
        else:
            if (up and mid <= opened) or (not up and mid >= opened):
                return _answer(underlying, "stand_aside", f"SPY is not holding the gap: {label}.")
            direction, right = ("long", "C") if up else ("short", "P")
            level = before
        enter = _entry(snapshot, self.s, mid, direction, right, level)
        if enter is None:
            return _answer(underlying, "stand_aside", f"Gap ({label}) but no quoted strikes to trade it.")
        return _answer(underlying, "enter", f"Gap {'up' if up else 'down'}, {self.s.mode}: {label}.", enter)


@dataclass(frozen=True)
class ComboSettings:
    factors: tuple[str, ...]  # every one must hold on the latest bar (names from agent/factors.yaml)
    direction: str  # calls or puts
    history_sessions: int  # earlier sessions carried in, so the slower factors start known
    entry_from: time
    entry_until: time
    max_attempts: int
    cooldown_minutes: int  # after an entry, no other before this many minutes
    structure: str
    stop_fraction: Decimal
    target_multiple: Decimal
    time_exit: time
    hold_minutes: int | None = None  # optional: out this long after entry, never after time_exit


class FactorCombo:
    """A combination of factors from the factor library (owner, 3 November 2026; core/factors.py): when every factor
    named holds on the latest completed bar, buy the owner's direction, with the same strikes, price, stop and target
    as `opening_range`. The factors are worked out by the same code the factor lab uses, on the same bars, so a
    combination the lab finds is traded exactly as found. A factor not known yet blocks (fail closed). Up to
    `max_attempts` entries a night, `cooldown_minutes` apart; each bar judged once."""
    name = "factor_combo"
    version = "1"

    def __init__(self, settings: ComboSettings, library):
        from core import factors  # here: core/factors.py reads this module's indicators
        self.s = settings
        self.state = factors.FactorState(library)
        self.attempts = 0
        self.fired_at: datetime | None = None
        self.judged: tuple[date, int] | None = None

    @property
    def history_sessions(self) -> int:
        return self.s.history_sessions

    def warm(self, bars) -> None:
        for b in bars:
            self.state.add(b.start.date(), b.start.hour * 3600 + b.start.minute * 60 + b.start.second, b.open,
                           b.high, b.low, b.close)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        for start, open_, high, low, close, _n in snapshot.get("bars", []):
            t = time.fromisoformat(start)
            self.state.add(now.date(), t.hour * 3600 + t.minute * 60 + t.second, _dec(open_), _dec(high), _dec(low),
                           _dec(close))
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempts >= self.s.max_attempts:
            return _answer(underlying, "stand_aside", f"Tonight's {self.s.max_attempts} attempts are used.")
        if not self.s.entry_from <= now.time() < self.s.entry_until:
            return _answer(underlying, "stand_aside", f"Outside {self.s.entry_from:%H:%M}–{self.s.entry_until:%H:%M}.")
        if self.fired_at is not None and now - self.fired_at < timedelta(minutes=self.s.cooldown_minutes):
            return _answer(underlying, "stand_aside", f"Cooling down after the {self.fired_at:%H:%M} entry.")
        if self.state.last_key is None or self.state.last_key[0] != now.date() or self.state.last_key == self.judged:
            return _answer(underlying, "stand_aside", "No new bar to judge.")
        self.judged = self.state.last_key
        values = self.state.current
        unknown = [f for f in self.s.factors if values.get(f) is None]
        if unknown:
            return _answer(underlying, "stand_aside", f"Not known yet: {', '.join(unknown)}.")
        missing = [f for f in self.s.factors if not values[f]]
        if missing:
            return _answer(underlying, "stand_aside", f"Not holding: {', '.join(missing)}.")
        u = snapshot.get("underlying") or {}
        if u.get("mid") is None:
            return _answer(underlying, "stand_aside", "All factors hold, but no SPY price.")
        mid = _dec(u["mid"])
        direction, right = ("long", "C") if self.s.direction == "calls" else ("short", "P")
        enter = _entry(snapshot, self.s, mid, direction, right, None)
        if enter is None:
            return _answer(underlying, "stand_aside", "All factors hold, but no quoted strikes.")
        if self.s.hold_minutes:
            out = now + timedelta(minutes=self.s.hold_minutes)
            if out.second or out.microsecond:
                out = out.replace(second=0, microsecond=0) + timedelta(minutes=1)
            enter["exit_plan"]["time_exit"] = f"{min(out.time(), self.s.time_exit):%H:%M}"
        self.attempts += 1
        self.fired_at = now
        return _answer(underlying, "enter", f"All hold: {', '.join(self.s.factors)}; buying {self.s.direction} at "
                                            f"{mid}.", enter)


@dataclass(frozen=True)
class EnsembleSettings:
    min_score: Decimal  # minimum 4-model ensemble score in (0, 1), e.g. train_q75 (0.376-0.418 by fold; 0.4259 full-sample)
    history_sessions: int
    entry_from: time
    entry_until: time
    max_attempts: int
    cooldown_minutes: int
    structure: str
    stop_fraction: Decimal | None
    target_multiple: Decimal | None
    time_exit: time
    hold_minutes: int | None = None
    clv_veto: bool = False


class EnsembleSpy:
    """4-Model Stacked Meta-Ensemble (`L2 Logistic + Ridge + HistGBM/LightGBM + XGBoost`) on SPY same-day options
    (`core/decision/ensemble.py`, model in `agent/ensemble_spy.json`). Matches the `build_spy_opra_events.py` label
    definition: entries from 10:15 ET (after 30 session bars from 09:45 ET), 5-bar same-side candidate spacing,
    `round(spot)` ATM strike selection, and plain 45-minute hold when `stop_fraction` / `target_multiple` are null."""
    name = "ensemble_spy"
    version = "1"

    def __init__(self, settings: EnsembleSettings, library, model: dict | None = None):
        from core import factors
        from core.decision import ensemble
        self.s = settings
        self.state = factors.FactorState(library)
        self.model = model if model is not None else ensemble.load_model()
        self.attempts = 0
        self.fired_at: datetime | None = None
        self.judged: tuple[date, int] | None = None
        self.session_date: date | None = None
        self.session_closes: list[Decimal] = []
        self.last_call_idx: int = -10
        self.last_put_idx: int = -10
        self._bar_candidates: list[tuple[str, str, int, int]] = []

    @property
    def history_sessions(self) -> int:
        return self.s.history_sessions

    def warm(self, bars) -> None:
        for b in bars:
            self.state.add(b.start.date(), b.start.hour * 3600 + b.start.minute * 60 + b.start.second, b.open,
                           b.high, b.low, b.close)

    def _feed_session_bar(self, day: date, at_sec: int, o: Decimal, h: Decimal, low: Decimal, c: Decimal) -> None:
        if not self.state.add(day, at_sec, o, h, low, c):
            return
        if day != self.session_date:
            self.session_date = day
            self.session_closes = []
            self.last_call_idx = -10
            self.last_put_idx = -10
        self._bar_candidates = []
        # In factors.csv / build_spy_opra_events.py, row 0 of each session is minute-end 09:45 ET (bar start 09:44 ET = 35040s)
        if at_sec < 9 * 3600 + 44 * 60:
            return
        self.session_closes.append(c)
        i = len(self.session_closes) - 1
        if i < 30:
            return
        v = self.state.current
        call_rev = (v.get("bb_below_lower") is True or v.get("rsi_low") is True) and (
            v.get("rsi_rising") is True or v.get("bull_candle") is True
        )
        put_rev = (v.get("bb_above_upper") is True or v.get("rsi_high") is True) and (
            v.get("rsi_falling") is True or v.get("bear_candle") is True
        )
        call_mom = (
            v.get("ma_fast_above_slow") is True
            and v.get("macd_hist_rising") is True
            and v.get("adx_strong") is True
            and v.get("vol_rising") is True
        )
        put_mom = (
            v.get("ma_fast_below_slow") is True
            and v.get("macd_hist_falling") is True
            and v.get("adx_strong") is True
            and v.get("vol_rising") is True
        )
        if (call_rev or call_mom) and (i - self.last_call_idx >= 5):
            self._bar_candidates.append(("C", "long", 1 if call_rev else 0, 1 if call_mom else 0))
            self.last_call_idx = i
        if (put_rev or put_mom) and (i - self.last_put_idx >= 5):
            self._bar_candidates.append(("P", "short", 1 if put_rev else 0, 1 if put_mom else 0))
            self.last_put_idx = i

    def _entry_round_atm(self, snapshot: dict, mid: Decimal, direction: str, right: str) -> dict | None:
        from core.decision import ensemble
        if not ensemble._quote_is_fresh(snapshot):
            return None
        opts = snapshot.get("options") or []
        quoted: dict[Decimal, dict] = {}
        all_calls: set[Decimal] = set()
        all_puts: set[Decimal] = set()
        for o in opts:
            if not isinstance(o, dict) or not ensemble._quote_is_fresh(o):
                continue
            if o.get("bid") is None or o.get("ask") is None or o.get("strike") is None:
                continue
            bf, af = _dec(o["bid"]), _dec(o["ask"])
            if bf < Decimal(0) or af <= Decimal(0) or af < bf:
                continue
            k_dec = _dec(o["strike"])
            if o.get("right") == "C":
                all_calls.add(k_dec)
            elif o.get("right") == "P":
                all_puts.add(k_dec)
            if o.get("right") == right:
                quoted[k_dec] = o

        # Match build_spy_opra_events.py: strike is round(spot), and both C and P at round(spot) must be quoted
        atm_k = _dec(round(float(mid)))
        if atm_k not in all_calls or atm_k not in all_puts or atm_k not in quoted:
            return None

        spread = self.s.structure == "debit_spread"
        buy = atm_k
        price = _dec(quoted[buy]["ask"])
        if price < Decimal("0.25"):
            return None
        legs = [{"right": right, "strike": _strike(buy), "side": "buy"}]
        width = None
        if spread:
            sell = buy + Decimal(3) if right == "C" else buy - Decimal(3)
            if sell not in quoted:
                return None
            legs.append({"right": right, "strike": _strike(sell), "side": "sell"})
            price -= _dec(quoted[sell]["bid"])
            width = abs(sell - buy)
            if price <= Decimal("0.15") or price >= width - Decimal("0.15"):
                return None
        if not price > Decimal(0):
            return None

        # When stop_fraction / target_multiple are null, use 0.0 / unreached 100x (or width) so
        # contract.parse + validate.py accept a plain 45-minute time-exit hold matching ror_atm_45.
        stop_prem = 0.0 if self.s.stop_fraction is None else float(price * self.s.stop_fraction)
        if self.s.target_multiple is None:
            t_val = price * Decimal(100)
        else:
            t_val = price * self.s.target_multiple
        if width is not None:
            t_val = min(t_val, width)
        target_prem = float(t_val)

        structure = {
            ("C", True): "call_debit_spread",
            ("P", True): "put_debit_spread",
            ("C", False): "long_call",
            ("P", False): "long_put",
        }[(right, spread)]
        return {
            "direction": direction,
            "structure": structure,
            "legs": legs,
            "max_entry_price": float(price),
            "exit_plan": {
                "stop_premium": stop_prem,
                "target_premium": target_prem,
                "invalidation_price": None,
                "time_exit": f"{self.s.time_exit:%H:%M}",
            },
            "trigger": None,
        }

    def decide(self, snapshot: dict, underlying: str) -> dict:
        from core.decision import ensemble
        now = datetime.fromisoformat(snapshot["now"])
        for start, open_, high, low, close, _n in snapshot.get("bars", []):
            t = time.fromisoformat(start)
            self._feed_session_bar(
                now.date(),
                t.hour * 3600 + t.minute * 60 + t.second,
                _dec(open_),
                _dec(high),
                _dec(low),
                _dec(close),
            )
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs at the broker and in code.")
        if self.attempts >= self.s.max_attempts:
            return _answer(underlying, "stand_aside", f"Tonight's {self.s.max_attempts} attempts are used.")
        if not self.s.entry_from <= now.time() < self.s.entry_until:
            return _answer(underlying, "stand_aside", f"Outside {self.s.entry_from:%H:%M}–{self.s.entry_until:%H:%M}.")
        if self.fired_at is not None and now - self.fired_at < timedelta(minutes=self.s.cooldown_minutes):
            return _answer(underlying, "stand_aside", f"Cooling down after the {self.fired_at:%H:%M} entry.")
        if self.state.last_key is None or self.state.last_key[0] != now.date() or self.state.last_key == self.judged:
            return _answer(underlying, "stand_aside", "No new bar to judge.")
        self.judged = self.state.last_key

        if len(self.session_closes) < 31:
            return _answer(underlying, "stand_aside", "Warming up tonight's 30-minute session return/volatility window.")
        if not self._bar_candidates:
            return _answer(underlying, "stand_aside", "No spaced primary momentum or reversal candidate on this bar.")

        u = snapshot.get("underlying") or {}
        if u.get("mid") is None or not ensemble._quote_is_fresh(u) or not ensemble._quote_is_fresh(snapshot):
            return _answer(underlying, "stand_aside", "Primary candidate triggered, but SPY price is missing or stale.")
        # Match build_spy_opra_events.py: spot s_now is the current bar's close (or underlying mid when equal)
        mid = self.session_closes[-1]

        req_features = list(self.model.get("features") or [])
        if not req_features:
            return _answer(underlying, "stand_aside", "Model has no features.")

        best_choice = None
        best_score = -1.0
        for right, direction, is_rev, is_mom in self._bar_candidates:
            if self.s.clv_veto and self.state._prev_bar is not None:
                _o, bh, bl, bc = self.state._prev_bar
                if bh > bl and ((right == "C" and bc < (bh + bl) / 2) or (right == "P" and bc > (bh + bl) / 2)):
                    continue
            fmap = ensemble.extract_features(
                self.state,
                snapshot,
                now,
                right,
                is_rev,
                is_mom,
                session_closes=[float(c) for c in self.session_closes],
            )
            if fmap is None:
                continue
            # Audit Item F.1: Missing or non-finite feature must stand aside, NEVER default to 0.0
            if any(
                col not in fmap
                or fmap[col] is None
                or isinstance(fmap[col], bool)
                or not isinstance(fmap[col], (int, float))
                or not math.isfinite(float(fmap[col]))
                for col in req_features
            ):
                continue
            x_vec = [float(fmap[col]) for col in req_features]
            sc = ensemble.score_vector(x_vec, self.model)
            if sc is None or not math.isfinite(sc):
                continue
            if sc > best_score:
                best_score = sc
                best_choice = (right, direction, is_rev, is_mom, sc)

        if best_choice is None:
            return _answer(underlying, "stand_aside", "Missing, non-finite, or stale feature/option inputs.")
        right, direction, is_rev, is_mom, sc = best_choice
        if _dec(sc) < self.s.min_score:
            return _answer(
                underlying, "stand_aside",
                f"Ensemble score {sc:.4f} below threshold {self.s.min_score} ({'calls' if right == 'C' else 'puts'})."
            )

        enter = self._entry_round_atm(snapshot, mid, direction, right)
        if enter is None:
            return _answer(underlying, "stand_aside", f"Ensemble score {sc:.4f} passed, but no valid round(spot) ATM quote.")
        if self.s.hold_minutes:
            out = now + timedelta(minutes=self.s.hold_minutes)
            if out.second or out.microsecond:
                out = out.replace(second=0, microsecond=0) + timedelta(minutes=1)
            enter["exit_plan"]["time_exit"] = f"{min(out.time(), self.s.time_exit):%H:%M}"
        self.attempts += 1
        self.fired_at = now
        kind = "momentum" if is_mom else "reversal"
        return _answer(
            underlying, "enter",
            f"Ensemble {kind} ({'calls' if right == 'C' else 'puts'}): score {sc:.4f} >= {self.s.min_score} at {mid}.",
            enter,
        )


@dataclass(frozen=True)
class PremiumSettings:
    entry_at: time
    structure: str  # iron_condor, put_credit_spread or call_credit_spread
    short_distance: Decimal  # USD from SPY's mid to each sold strike
    wing_width: Decimal  # USD from each sold strike to its bought strike
    min_credit: Decimal  # per share: less at the far side means no trade
    stop_multiple: Decimal  # of the credit, above 1: out when buying it back costs this much (at most the widest wing)
    target_fraction: Decimal  # of the credit, above 0 and below 1: out when buying it back costs this little
    time_exit: time


class PremiumSelling:
    name = "premium_selling"
    version = "1"
    DIRECTION = {"iron_condor": "neutral", "put_credit_spread": "long", "call_credit_spread": "short"}

    def __init__(self, settings: PremiumSettings):
        self.s = settings
        self.attempted = False

    def decide(self, snapshot: dict, underlying: str) -> dict:
        now = datetime.fromisoformat(snapshot["now"])
        if snapshot.get("positions"):
            return _answer(underlying, "hold", "Holding; the exit plan runs in the simulated book and in code.")
        if self.attempted:
            return _answer(underlying, "stand_aside", "One attempt a night, already made.")
        if now.time() < self.s.entry_at:
            return _answer(underlying, "stand_aside", f"Waiting for {self.s.entry_at:%H:%M}.")
        self.attempted = True  # whatever the market offers now: one attempt
        u = snapshot.get("underlying") or {}
        if u.get("mid") is None:
            return _answer(underlying, "stand_aside", "No SPY price.")
        mid = _dec(u["mid"])
        quotes = {(o["right"], _dec(o["strike"])): o for o in snapshot.get("options", [])
                  if o.get("bid") is not None and o.get("ask") is not None}
        legs = self._legs(quotes, mid)
        if legs is None:
            return _answer(underlying, "stand_aside", "No quoted strikes far enough from SPY for the wings.")
        credit = sum((_dec(quotes[(r, k)]["bid"]) if side == "sell" else -_dec(quotes[(r, k)]["ask"])
                      for r, k, side in legs), Decimal(0))
        width = max(abs(a[1] - b[1]) for a in legs for b in legs if a[0] == b[0])
        if credit < self.s.min_credit or not credit < width:
            return _answer(underlying, "stand_aside", f"Credit {credit} at the far side; the minimum is "
                                                      f"{self.s.min_credit} and it must be below the wing {width}.")
        enter = {
            "direction": self.DIRECTION[self.s.structure],
            "structure": self.s.structure,
            "legs": [{"right": r, "strike": _strike(k), "side": side} for r, k, side in legs],
            "max_entry_price": float(credit),  # for a credit: the least accepted
            "exit_plan": {"stop_premium": float(min(credit * self.s.stop_multiple, width)),
                          "target_premium": float(credit * self.s.target_fraction), "invalidation_price": None,
                          "time_exit": f"{self.s.time_exit:%H:%M}"},
            "trigger": None,
        }
        return _answer(underlying, "enter", f"Selling a {self.s.structure} around {mid} for {credit} "
                                            "(bench only).", enter)

    def _legs(self, quotes: dict, mid: Decimal) -> list[tuple[str, Decimal, str]] | None:
        d, w = self.s.short_distance, self.s.wing_width
        legs: list[tuple[str, Decimal, str]] = []
        if self.s.structure in ("iron_condor", "put_credit_spread"):
            puts = sorted(k for r, k in quotes if r == "P")
            sold = max((k for k in puts if k <= mid - d), default=None)
            bought = max((k for k in puts if sold is not None and k <= sold - w), default=None)
            if bought is None:
                return None
            legs += [("P", bought, "buy"), ("P", sold, "sell")]
        if self.s.structure in ("iron_condor", "call_credit_spread"):
            calls = sorted(k for r, k in quotes if r == "C")
            sold = min((k for k in calls if k >= mid + d), default=None)
            bought = min((k for k in calls if sold is not None and k >= sold + w), default=None)
            if bought is None:
                return None
            legs += [("C", sold, "sell"), ("C", bought, "buy")]
        return legs


def _above_zero(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0:
        raise _Invalid("must be a number above 0")
    return _dec(value)


def _fraction(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1:
        raise _Invalid("must be a number above 0 and below 1")
    return _dec(value)


def _multiple(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 1:
        raise _Invalid("must be a number above 1")
    return _dec(value)


_RANGE = {
    "range_start": _et_time,
    "range_end": _et_time,
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_MOMENTUM = {
    "measure_start": _et_time,
    "measure_end": _et_time,
    "entry_after": _et_time,
    "min_move_fraction": _fraction,
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_FADE = {
    "range_start": _et_time,
    "range_end": _et_time,
    "fade_until": _et_time,
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_PULLBACK = {
    "measure_start": _et_time,
    "measure_end": _et_time,
    "min_move_fraction": _fraction,
    "pullback_fraction": _fraction,
    "entry_until": _et_time,
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
def _minutes_list(value: Any) -> tuple[int, ...]:
    if not isinstance(value, list) or len(value) > 5 or any(
            isinstance(v, bool) or not isinstance(v, int) or v < 1 for v in value) or len(set(value)) != len(value):
        raise _Invalid("must be a list of up to 5 different candle lengths in minutes, like [15, 60, 240], or []")
    return tuple(value)


def _percent(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 100:
        raise _Invalid("must be a number above 0 and below 100")
    return _dec(value)


_REVERSAL = {
    "bar_minutes": _whole(1),
    "history_sessions": _whole(0),
    "band_period": _whole(2),
    "band_width": _above_zero,
    "rsi_period": _whole(2),
    "rsi_above": _percent,
    "rsi_below": _percent,
    "entry_from": _et_time,
    "entry_until": _et_time,
    "max_attempts": _whole(1),
    "new0_for_puts": _choice(("required", "ignore")),
    "new0_for_calls": _choice(("required", "ignore")),
    "trend_minutes": _minutes_list,
    "trend_swing_bars": _whole(1),
    "trend_rule": _choice(("with", "not_against", "majority")),
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_NOISE = {
    "lookback_sessions": _whole(1),
    "check_every_minutes": _whole(1),
    "entry_from": _et_time,
    "entry_until": _et_time,
    "max_attempts": _whole(1),
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_GAP = {
    "mode": _choice(("fade", "follow")),
    "min_gap_fraction": _fraction,
    "max_gap_fraction": _fraction,
    "entry_at": _et_time,
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
_REVERSAL_ADX = {"adx_minutes": _whole(1), "adx_period": _whole(2), "adx_level": _percent}
_REVERSAL_NATR = {"natr_period": _whole(2), "natr_lookback": _whole(1), "natr_state": _choice(("rising", "falling"))}


def _patterns(value: Any) -> tuple[str, ...]:
    names = BULLISH_PATTERNS + BEARISH_PATTERNS
    if not isinstance(value, list) or not value or any(v not in names for v in value) or len(set(value)) != len(value):
        raise _Invalid(f"must be a list of different names from {', '.join(names)}")
    return tuple(value)


def _above_zero_number(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0:
        raise _Invalid("must be a number above 0")
    return _dec(value)


_REVERSAL_CANDLES = {"candle_patterns": _patterns, "shadow_to_body_min": _above_zero_number,
                     "tiny_shadow_to_range_max": _fraction}
def _factor_list(value: Any) -> tuple[str, ...]:
    from core import factors
    names = {n for n, _ in factors.factor_names(factors.load_library())}
    if not isinstance(value, list) or not 1 <= len(value) <= 4 or len(set(value)) != len(value) or any(
            v not in names for v in value):
        raise _Invalid("must be a list of 1 to 4 different factor names from agent/factors.yaml (tools/factor_lab.py"
                       " prints them)")
    return tuple(value)


_COMBO = {
    "factors": _factor_list,
    "direction": _choice(("calls", "puts")),
    "history_sessions": _whole(0),
    "entry_from": _et_time,
    "entry_until": _et_time,
    "max_attempts": _whole(1),
    "cooldown_minutes": _whole(1),
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction,
    "target_multiple": _multiple,
    "time_exit": _et_time,
}
def _fraction_or_none(value: Any) -> Decimal | None:
    return None if value is None else _fraction(value)


def _multiple_or_none(value: Any) -> Decimal | None:
    return None if value is None else _multiple(value)


def _bool_or_false(value: Any) -> bool:
    if value is None:
        return False
    if not isinstance(value, bool):
        raise _Invalid("must be true or false")
    return value


_ENSEMBLE_SPY = {
    "min_score": _fraction,
    "history_sessions": _whole(0),
    "entry_from": _et_time,
    "entry_until": _et_time,
    "max_attempts": _whole(1),
    "cooldown_minutes": _whole(1),
    "structure": _choice(("debit_spread", "long_option")),
    "stop_fraction": _fraction_or_none,
    "target_multiple": _multiple_or_none,
    "time_exit": _et_time,
}
_PREMIUM = {
    "entry_at": _et_time,
    "structure": _choice(tuple(PremiumSelling.DIRECTION)),
    "short_distance": _above_zero,
    "wing_width": _above_zero,
    "min_credit": _above_zero,
    "stop_multiple": _multiple,
    "target_fraction": _fraction,
    "time_exit": _et_time,
}
MIDDAY = "midday_range"  # the opening-range rule on a later window, with its own block of numbers
MENU_KINDS = (OpeningRange.name, IntradayMomentum.name, RangeFade.name, MIDDAY, TrendPullback.name,
              BandReversal.name, NoiseBreakout.name, GapTrade.name, FactorCombo.name, EnsembleSpy.name)  # never premium_selling
RULES = (StandAside.name, OpeningRange.name, IntradayMomentum.name, RangeFade.name, MIDDAY, TrendPullback.name,
         BandReversal.name, NoiseBreakout.name, GapTrade.name, FactorCombo.name, EnsembleSpy.name, PremiumSelling.name, "menu")
BLOCKS = ("opening_range", "intraday_momentum", RangeFade.name, MIDDAY, TrendPullback.name, BandReversal.name,
          NoiseBreakout.name, GapTrade.name, FactorCombo.name, EnsembleSpy.name, "premium_selling")
BENCH_ONLY_RULES = (PremiumSelling.name,)


class Menu:
    """The setups code works out for the AI to pick from (`core/decision/menu.py`), each a fresh rule with the
    owner's numbers. Build one a night: each setup keeps its own state (its range, its one attempt)."""
    version = "1"

    def __init__(self, setups: list[tuple[str, Rule]]):
        self.setups = setups

    @property
    def ids(self) -> tuple[str, ...]:
        return tuple(name for name, _ in self.setups)

    @property
    def history_sessions(self) -> int:
        """The most earlier sessions any setup on the menu asks for (core/history.py)."""
        return max([getattr(setup, "history_sessions", 0) for _, setup in self.setups] + [0])

    def warm(self, bars) -> None:
        for _, setup in self.setups:
            if hasattr(setup, "warm"):
                setup.warm(bars)

    def offer(self, snapshot: dict, underlying: str) -> tuple[list[menu.Offer], list[menu.Note]]:
        """Every setup run on this snapshot. Open positions are left out of what the setups read, so one setup's
        position never hides another's signal; whether a second entry fits is the gate's call (max_open_positions,
        max_trades_per_session). A setup that fails to run offers nothing (fail closed) and says why."""
        flat = {**snapshot, "positions": []}
        offers: list[menu.Offer] = []
        notes: list[menu.Note] = []
        for name, setup in self.setups:
            try:
                answer = setup.decide(flat, underlying)
            except Exception as exc:  # a broken setup offers nothing
                notes.append(menu.Note(name, False, f"cannot run: {type(exc).__name__}: {exc}"[:200]))
                continue
            if answer.get("action") == "enter" and answer.get("enter") is not None:
                offers.append(menu.Offer(name, answer["enter"], answer.get("rationale", "")))
                notes.append(menu.Note(name, True, answer.get("rationale", "")))
            else:
                notes.append(menu.Note(name, False, answer.get("rationale", "")))
        return offers, notes


class TakeEvery:
    """`name: menu` in a rule file: every setup on the menu, taken as soon as it is offered (the first in the menu's
    order when two come at once). The baseline the AI's picking must beat: if picking does no better than taking
    every setup, the AI adds nothing."""
    name = "menu"
    version = "1"

    def __init__(self, the_menu: Menu):
        self.menu = the_menu

    @property
    def history_sessions(self) -> int:
        return self.menu.history_sessions

    def warm(self, bars) -> None:
        self.menu.warm(bars)

    def decide(self, snapshot: dict, underlying: str) -> dict:
        offers, notes = self.menu.offer(snapshot, underlying)
        if not offers:
            if snapshot.get("positions"):
                return _answer(underlying, "hold", "Holding; no setup offered.")
            return _answer(underlying, "stand_aside", "No setup offered: " + "; ".join(
                f"{n.setup}: {n.why}" for n in notes))
        first = offers[0]
        return _answer(underlying, "enter", f"Taking {first.setup}: {first.why}", copy.deepcopy(first.enter))


def load(path: Path) -> Rule:
    """The release's rule from `agent/rule.yaml`, strictly: every value of the chosen rule filled, nothing defaulted."""
    data = _read(path)
    if isinstance(data, dict) and data.get("name") in BENCH_ONLY_RULES:
        raise ConfigError(f"{path}:\n  name: {data['name']} is bench only; only a bench candidate may name it")
    return from_data(data, str(path))


def load_menu(path: Path) -> Menu:
    """The menu from `agent/rule.yaml` (its `menu` block), for an agent whose profile says `decides: menu`."""
    the_menu = menu_from_data(_read(path), str(path))
    if the_menu is None:
        raise ConfigError(f"{path}:\n  menu: missing; an agent that decides from the menu needs its setups listed")
    return the_menu


def _read(path: Path) -> Any:
    path = Path(path)
    try:
        return yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None


def _build(name: str, data: dict, errors: list[str]) -> Rule | None:
    """One rule from its block, every value required; None (with the problems in `errors`) when it cannot be built."""
    before = len(errors)
    if name == StandAside.name:
        return StandAside()
    if name == PremiumSelling.name:
        values = _walk(_PREMIUM, data.get("premium_selling"), "premium_selling.", errors)
        if len(errors) == before and not values["entry_at"] < values["time_exit"]:
            errors.append("premium_selling: times must run entry_at < time_exit")
        return PremiumSelling(PremiumSettings(**values)) if len(errors) == before else None
    if name == IntradayMomentum.name:
        values = _walk(_MOMENTUM, data.get("intraday_momentum"), "intraday_momentum.", errors)
        if len(errors) == before and not (values["measure_start"] < values["measure_end"] <= values["entry_after"]
                                          < values["time_exit"]):
            errors.append("intraday_momentum: times must run measure_start < measure_end <= entry_after < time_exit")
        return IntradayMomentum(MomentumSettings(**values)) if len(errors) == before else None
    if name == RangeFade.name:
        values = _walk(_FADE, data.get("range_fade"), "range_fade.", errors)
        if len(errors) == before and not (values["range_start"] < values["range_end"] < values["fade_until"]
                                          < values["time_exit"]):
            errors.append("range_fade: times must run range_start < range_end < fade_until < time_exit")
        return RangeFade(FadeSettings(**values)) if len(errors) == before else None
    if name == TrendPullback.name:
        values = _walk(_PULLBACK, data.get("trend_pullback"), "trend_pullback.", errors)
        if len(errors) == before and not (values["measure_start"] < values["measure_end"] < values["entry_until"]
                                          < values["time_exit"]):
            errors.append("trend_pullback: times must run measure_start < measure_end < entry_until < time_exit")
        return TrendPullback(PullbackSettings(**values)) if len(errors) == before else None
    if name == FactorCombo.name:
        values = _walk({**_COMBO, "hold_minutes": _whole_or_none}, data.get("factor_combo"), "factor_combo.", errors,
                       frozenset({"factor_combo.hold_minutes"}))
        if len(errors) == before and not values["entry_from"] < values["entry_until"] < values["time_exit"]:
            errors.append("factor_combo: times must run entry_from < entry_until < time_exit")
        if len(errors) != before:
            return None
        from core import factors
        return FactorCombo(ComboSettings(**values), factors.load_library())
    if name == EnsembleSpy.name:
        values = _walk(
            {**_ENSEMBLE_SPY, "hold_minutes": _whole_or_none, "clv_veto": _bool_or_false},
            data.get("ensemble_spy"),
            "ensemble_spy.",
            errors,
            frozenset({"ensemble_spy.hold_minutes", "ensemble_spy.stop_fraction", "ensemble_spy.target_multiple", "ensemble_spy.clv_veto"}),
        )
        if values.get("clv_veto") is None:
            values["clv_veto"] = False
        if len(errors) == before and not values["entry_from"] < values["entry_until"] < values["time_exit"]:
            errors.append("ensemble_spy: times must run entry_from < entry_until < time_exit")
        if len(errors) != before:
            return None
        from core import factors
        return EnsembleSpy(EnsembleSettings(**values), factors.load_library())
    if name == NoiseBreakout.name:
        values = _walk(_NOISE, data.get("noise_breakout"), "noise_breakout.", errors)
        if len(errors) == before and not values["entry_from"] < values["entry_until"] < values["time_exit"]:
            errors.append("noise_breakout: times must run entry_from < entry_until < time_exit")
        return NoiseBreakout(NoiseSettings(**values)) if len(errors) == before else None
    if name == GapTrade.name:
        values = _walk(_GAP, data.get("gap"), "gap.", errors)
        if len(errors) == before:
            if not values["min_gap_fraction"] < values["max_gap_fraction"]:
                errors.append("gap: min_gap_fraction must be under max_gap_fraction")
            if not values["entry_at"] < values["time_exit"]:
                errors.append("gap: times must run entry_at < time_exit")
        return GapTrade(GapSettings(**values)) if len(errors) == before else None
    if name == BandReversal.name:
        optional = {"hold_minutes": _whole_or_none, **_REVERSAL_ADX, **_REVERSAL_NATR, **_REVERSAL_CANDLES}
        values = _walk({**_REVERSAL, **optional}, data.get("band_reversal"), "band_reversal.", errors,
                       frozenset(f"band_reversal.{k}" for k in optional))
        if len(errors) == before:
            for group, label in ((_REVERSAL_ADX, "the ADX filter"), (_REVERSAL_NATR, "the volatility filter")):
                given = [k for k in group if values[k] is not None]
                if given and len(given) != len(group):
                    errors.append(f"band_reversal: {label} needs all of {', '.join(group)} (or none of them)")
            if values["candle_patterns"] and ({"hammer", "shooting_star"} & set(values["candle_patterns"])) and (
                    values["shadow_to_body_min"] is None or values["tiny_shadow_to_range_max"] is None):
                errors.append("band_reversal: hammer and shooting_star need shadow_to_body_min and "
                              "tiny_shadow_to_range_max")
            if values["adx_minutes"] is not None and not values["trend_minutes"]:
                errors.append("band_reversal: the ADX filter decides when the trend filter applies; give "
                              "trend_minutes too")
            if not values["rsi_below"] < values["rsi_above"]:
                errors.append("band_reversal: rsi_below must be under rsi_above")
            if not values["entry_from"] < values["entry_until"] < values["time_exit"]:
                errors.append("band_reversal: times must run entry_from < entry_until < time_exit")
        return BandReversal(ReversalSettings(**values)) if len(errors) == before else None
    block = MIDDAY if name == MIDDAY else "opening_range"
    values = _walk(_RANGE, data.get(block), f"{block}.", errors)
    if len(errors) == before and not values["range_start"] < values["range_end"] < values["time_exit"]:
        errors.append(f"{block}: times must run range_start < range_end < time_exit")
    return OpeningRange(RangeSettings(**values), block) if len(errors) == before else None


def _menu_setups(data: dict, errors: list[str]) -> list[str] | None:
    """The menu block's setup names, checked; None when there is no menu block."""
    if data.get("menu") is None:
        return None
    block = data["menu"]
    if not isinstance(block, dict):
        errors.append("menu: must be a mapping with setups")
        return []
    for key in sorted(set(block) - {"setups"}, key=str):
        errors.append(f"menu.{key}: unknown key")
    names = block.get("setups")
    if not isinstance(names, list) or not names:
        errors.append("menu.setups: must be a list of one or more setups, like [opening_range, intraday_momentum]")
        return []
    out: list[str] = []
    for n in names:
        if n in BENCH_ONLY_RULES:
            errors.append(f"menu.setups: {n} is bench only and never on the menu")
        elif n not in MENU_KINDS:
            errors.append(f"menu.setups: {n!r} is not a setup (one of {', '.join(MENU_KINDS)})")
        elif n in out:
            errors.append(f"menu.setups: {n} is listed twice")
        else:
            out.append(n)
    return out


def menu_from_data(data: Any, path: str) -> Menu | None:
    """The menu from already-read rule values (a bench candidate's `rule`), fresh state; None when it has none."""
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: must be a mapping of keys")
    errors: list[str] = []
    names = _menu_setups(data, errors)
    if names is None:
        return None
    setups = [(n, _build(n, data, errors)) for n in names]
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    return Menu(setups)


def from_data(data: Any, path: str) -> Rule:
    """A rule from already-read values (the research bench's candidates), as strictly as `load`. A `menu` block is
    checked whenever it is there, so a broken menu never waits for the night that uses it."""
    errors: list[str] = []
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: must be a mapping of keys")
    for key in sorted(set(data) - {"name", "menu", *BLOCKS}, key=str):
        errors.append(f"{key}: unknown key")
    try:
        name = _choice(RULES)(data.get("name"))
    except _Invalid as exc:
        raise ConfigError(f"{path}:\n  name: {exc}") from None
    names = _menu_setups(data, errors)
    if name == TakeEvery.name and names is None:
        errors.append("menu: missing; name: menu takes every setup on the menu, so list them")
    built = {n: _build(n, data, errors) for n in (names or [])}
    the_rule = None
    if name == TakeEvery.name:
        if not errors:
            the_rule = TakeEvery(Menu(list(built.items())))
    else:
        the_rule = built.get(name) or _build(name, data, errors)
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    return the_rule
