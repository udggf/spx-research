"""The factor library (owner, 3 November 2026: "try combinations ... a factor analysis"): simple yes/no statements
about SPY's bars, each from one family of technical analysis, worked out bar by bar and causally.

One class, `FactorState`, takes SPY's bars in time order (earlier sessions first, then tonight's) and keeps every
indicator up to date; after each bar, `current` says which factors hold on it (True or False), or that one is not
known yet (None, while its indicator warms up). The factor lab (tools/factor_lab.py) feeds it every development
night to measure what each factor and each pair of factors says about SPY's next 15 and 30 minutes; the
`factor_combo` setup (core/decision/rule.py) feeds it the same bars to trade a combination. Both read the settings
of `agent/factors.yaml`, so what the lab finds is exactly what the setup trades.

Families (one factor of a family at most in a pair): Bollinger (the close beyond a band), RSI level and RSI change
(moomoo's formula), MACD position and histogram direction, moving-average position and gap (converging or
diverging), support-and-resistance trend on the longer charts, ADX strength, volatility (NATR) direction, the days
before today (daily RSI, daily Bollinger, the previous day up or down), price against today's open and the previous
close, the hour of the day, and the last candle's formation. Volume is not in the data, so no volume factor.

Pure: no I/O but reading the library; no clock (the bars carry their times). Regular hours only (from 09:30 ET).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

from core.config import ConfigError, _Invalid, _StrictLoader, _walk, _whole

SESSION_OPEN = 9 * 3600 + 30 * 60  # NYSE's regular open, ET
LIBRARY = Path(__file__).resolve().parent.parent / "agent" / "factors.yaml"
HTF_KEEP = 600  # longer-chart candles kept (25 sessions of 15-minute candles); older ones cannot change a reading


def _number(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0:
        raise _Invalid("must be a number above 0")
    return Decimal(repr(float(value)))


def _percent(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 100:
        raise _Invalid("must be a number above 0 and below 100")
    return Decimal(repr(float(value)))


def _share(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1:
        raise _Invalid("must be a number above 0 and below 1")
    return Decimal(repr(float(value)))


def _charts(value: Any) -> tuple[int, ...]:
    if not isinstance(value, list) or not 1 <= len(value) <= 5 or len(set(value)) != len(value) or any(
            isinstance(v, bool) or not isinstance(v, int) or v < 1 for v in value):
        raise _Invalid("must be a list of 1 to 5 different candle lengths in minutes, like [15, 60]")
    return tuple(value)


def _hours(value: Any) -> tuple[int, ...]:
    if not isinstance(value, list) or not value or len(set(value)) != len(value) or any(
            isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 23 for v in value):
        raise _Invalid("must be a list of different hours, 0 to 23, like [10, 11, 12]")
    return tuple(value)


SCHEMA = {
    "bollinger": {"period": _whole(2), "width": _number},
    "rsi": {"period": _whole(2), "high": _percent, "low": _percent, "change_bars": _whole(1)},
    "macd": {"fast": _whole(1), "slow": _whole(2), "signal": _whole(1)},
    "moving_averages": {"fast": _whole(1), "slow": _whole(2), "converge_bars": _whole(1)},
    "trend": {"charts": _charts, "swing_bars": _whole(1)},
    "adx": {"minutes": _whole(1), "period": _whole(2), "strong": _percent, "weak": _percent},
    "volatility": {"natr_period": _whole(2), "lookback": _whole(1)},
    "daily": {"rsi_period": _whole(2), "rsi_low": _percent, "rsi_high": _percent, "bollinger_period": _whole(2),
              "bollinger_width": _number},
    "candles": {"shadow_to_body_min": _number, "tiny_shadow_to_range_max": _share},
    "hours": _hours,
}


@dataclass(frozen=True)
class Library:
    values: dict  # section -> settings, as read and checked
    version: str  # a short hash of the file's settings: results found with one library are only valid for it

    def __getitem__(self, section: str) -> Any:
        return self.values[section]


def load_library(path: Path = LIBRARY) -> Library:
    """The factor library, strictly: every value present and in range, nothing defaulted."""
    path = Path(path)
    try:
        data = yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None
    errors: list[str] = []
    values = _walk(SCHEMA, data, "", errors)
    if not errors:
        checks = [
            (values["rsi"]["low"] < values["rsi"]["high"], "rsi: low must be under high"),
            (values["macd"]["fast"] < values["macd"]["slow"], "macd: fast must be under slow"),
            (values["moving_averages"]["fast"] < values["moving_averages"]["slow"],
             "moving_averages: fast must be under slow"),
            (values["adx"]["weak"] <= values["adx"]["strong"], "adx: weak must not be above strong"),
            (values["daily"]["rsi_low"] < values["daily"]["rsi_high"], "daily: rsi_low must be under rsi_high"),
        ]
        errors += [message for ok, message in checks if not ok]
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    import hashlib
    version = hashlib.sha256(repr(sorted((k, repr(v)) for k, v in values.items())).encode()).hexdigest()[:12]
    return Library(values, version)


def chart_name(minutes: int) -> str:
    return f"{minutes // 60}h" if minutes % 60 == 0 else f"{minutes}m"


def factor_names(lib: Library) -> list[tuple[str, str]]:
    """Every factor, with its family (a pair never joins two of one family)."""
    out = [("bb_above_upper", "bollinger"), ("bb_below_lower", "bollinger"),
           ("rsi_high", "rsi_level"), ("rsi_low", "rsi_level"), ("rsi_rising", "rsi_change"),
           ("rsi_falling", "rsi_change"),
           ("macd_above_signal", "macd"), ("macd_below_signal", "macd"), ("macd_hist_rising", "macd_hist"),
           ("macd_hist_falling", "macd_hist"),
           ("ma_fast_above_slow", "ma"), ("ma_fast_below_slow", "ma"), ("ma_converging", "ma_gap"),
           ("ma_diverging", "ma_gap")]
    for m in lib["trend"]["charts"]:
        out += [(f"trend_{chart_name(m)}_up", f"trend_{m}"), (f"trend_{chart_name(m)}_down", f"trend_{m}")]
    out += [("adx_strong", "adx"), ("adx_weak", "adx"), ("vol_rising", "volatility"), ("vol_falling", "volatility"),
            ("daily_rsi_low", "daily_rsi"), ("daily_rsi_high", "daily_rsi"), ("daily_below_band", "daily_band"),
            ("daily_above_band", "daily_band"), ("prev_day_up", "prev_day"), ("prev_day_down", "prev_day"),
            ("above_open", "open"), ("below_open", "open"), ("above_prev_close", "prev_close"),
            ("below_prev_close", "prev_close")]
    out += [(f"hour_{h}", "hour") for h in lib["hours"]]
    out += [("bull_candle", "candle"), ("bear_candle", "candle")]
    return out


def _mean_sd(values: list[Decimal]) -> tuple[Decimal, Decimal]:
    mean = sum(values) / len(values)
    return mean, (sum((v - mean) ** 2 for v in values) / len(values)).sqrt()


class FactorState:
    """Every factor, kept up to date bar by bar. Feed bars in time order with `add`; a bar already seen, or one
    before the 09:30 open, is ignored, so tonight's snapshot can be fed again on every decision."""

    def __init__(self, lib: Library, bar_seconds: int = 60):
        from core.decision import rule as _rule  # here, not at the top: rule.py imports this module
        self._rule = _rule
        self.lib = lib
        self.bar_seconds = bar_seconds
        self.names = [n for n, _ in factor_names(lib)]
        self.last_key: tuple[date, int] | None = None
        b, r, m, ma, v = lib["bollinger"], lib["rsi"], lib["macd"], lib["moving_averages"], lib["volatility"]
        self.closes: deque[Decimal] = deque(maxlen=max(b["period"], ma["slow"]))
        self._prev_close: Decimal | None = None
        self._prev_bar: tuple | None = None  # tonight's previous bar, for the engulfings
        self._up = self._moved = None
        self._rsi_changes = 0
        self.rsi_values: deque = deque(maxlen=r["change_bars"] + 1)
        self._ema_fast = self._ema_slow = self._signal = None
        self._macd_bars = 0
        self.hist: deque = deque(maxlen=2)
        self.ma_gaps: deque = deque(maxlen=ma["converge_bars"] + 1)
        self._ranges: list[Decimal] = []
        self._atr: Decimal | None = None
        self.natr_values: deque = deque(maxlen=v["lookback"] + 1)
        self.day: date | None = None
        self.day_open: Decimal | None = None
        self.day_close: Decimal | None = None
        self.daily_closes: list[Decimal] = []
        self._d_up = self._d_moved = None
        self._d_changes = 0
        self.daily_rsi: Decimal | None = None
        charts = set(lib["trend"]["charts"]) | {lib["adx"]["minutes"]}
        self.htf = {mins: {"cur": None, "h": [], "l": [], "c": []} for mins in charts}
        self.trend: dict[int, str | None] = {mins: None for mins in lib["trend"]["charts"]}
        self.adx_value: Decimal | None = None
        self.current: dict[str, bool | None] = {name: None for name in self.names}

    # --- feeding ---

    def add(self, day: date, at: int, o: Decimal, h: Decimal, low: Decimal, c: Decimal) -> bool:
        """One bar (its session date, its start in seconds after midnight ET, open, high, low, close). Returns
        whether it was taken."""
        key = (day, at)
        if at < SESSION_OPEN or (self.last_key is not None and key <= self.last_key):
            return False
        self.last_key = key
        if day != self.day:
            self._new_session(day, o)
        self.day_close = c
        self._series(o, h, low, c)
        self._longer_charts(day, at, h, low, c)
        self.current = self._values(at, (o, h, low, c))
        self._prev_bar = (o, h, low, c)
        return True

    def _new_session(self, day: date, opened: Decimal) -> None:
        for mins in self.htf:  # the last session's unfinished longer candles are complete: the session ended
            self._finish(mins)
        if self.day is not None and self.day_close is not None:
            if self.daily_closes:
                change = self.day_close - self.daily_closes[-1]
                gain, size, n = max(change, Decimal(0)), abs(change), self.lib["daily"]["rsi_period"]
                if self._d_up is None:
                    self._d_up, self._d_moved = gain, size
                else:
                    self._d_up = (gain + (n - 1) * self._d_up) / n
                    self._d_moved = (size + (n - 1) * self._d_moved) / n
                self._d_changes += 1
                if self._d_changes >= n:
                    self.daily_rsi = 100 * self._d_up / self._d_moved if self._d_moved else Decimal(50)
            self.daily_closes.append(self.day_close)
        self.day, self.day_open, self._prev_bar = day, opened, None

    def _series(self, o: Decimal, h: Decimal, low: Decimal, c: Decimal) -> None:
        lib = self.lib
        self.closes.append(c)
        if self._prev_close is not None:  # the RSI, moomoo's formula, on 1-minute closes
            change = c - self._prev_close
            gain, size, n = max(change, Decimal(0)), abs(change), lib["rsi"]["period"]
            if self._up is None:
                self._up, self._moved = gain, size
            else:
                self._up = (gain + (n - 1) * self._up) / n
                self._moved = (size + (n - 1) * self._moved) / n
            self._rsi_changes += 1
            rsi = None
            if self._rsi_changes >= n:
                rsi = 100 * self._up / self._moved if self._moved else Decimal(50)
            self.rsi_values.append(rsi)
            ranges = max(h - low, abs(h - self._prev_close), abs(low - self._prev_close))
            p = lib["volatility"]["natr_period"]
            if self._atr is None:
                self._ranges.append(ranges)
                if len(self._ranges) == p:
                    self._atr = sum(self._ranges) / p
            else:
                self._atr = (ranges + (p - 1) * self._atr) / p
            if self._atr is not None:
                self.natr_values.append(self._atr / c * 100)
        mc = lib["macd"]
        fast_k, slow_k, sig_k = (Decimal(2) / (mc[k] + 1) for k in ("fast", "slow", "signal"))
        self._ema_fast = c if self._ema_fast is None else self._ema_fast + fast_k * (c - self._ema_fast)
        self._ema_slow = c if self._ema_slow is None else self._ema_slow + slow_k * (c - self._ema_slow)
        line = self._ema_fast - self._ema_slow
        self._signal = line if self._signal is None else self._signal + sig_k * (line - self._signal)
        self._macd_bars += 1
        if self._macd_bars >= mc["slow"] + mc["signal"]:
            self.hist.append(line - self._signal)
        ma = lib["moving_averages"]
        if len(self.closes) >= ma["slow"]:
            window = list(self.closes)
            fast = sum(window[-ma["fast"]:]) / ma["fast"]
            slow = sum(window[-ma["slow"]:]) / ma["slow"]
            self._ma = (fast, slow)
            self.ma_gaps.append(abs(fast - slow))
        else:
            self._ma = None
        self._prev_close = c

    def _longer_charts(self, day: date, at: int, h: Decimal, low: Decimal, c: Decimal) -> None:
        for mins, chart in self.htf.items():
            length = mins * 60
            start = SESSION_OPEN + (at - SESSION_OPEN) // length * length
            cur = chart["cur"]
            if cur is not None and cur[0] != (day, start):
                self._finish(mins)
                cur = None
            if cur is None:
                chart["cur"] = [(day, start), h, low, c]
            else:
                cur[1], cur[2], cur[3] = max(cur[1], h), min(cur[2], low), c
            if at + self.bar_seconds >= start + length:  # its last bar is in: the candle is complete
                self._finish(mins)

    def _finish(self, mins: int) -> None:
        chart = self.htf[mins]
        cur = chart["cur"]
        if cur is None:
            return
        chart["cur"] = None
        for k, value in (("h", cur[1]), ("l", cur[2]), ("c", cur[3])):
            chart[k].append(value)
            del chart[k][:-HTF_KEEP]
        if mins in self.trend:
            self.trend[mins] = self._rule.structure_trend(chart["h"], chart["l"], chart["c"],
                                                          self.lib["trend"]["swing_bars"])
        if mins == self.lib["adx"]["minutes"]:
            self.adx_value = self._rule.adx(chart["h"][-300:], chart["l"][-300:], chart["c"][-300:],
                                            self.lib["adx"]["period"])

    # --- reading ---

    def _values(self, at: int, bar: tuple) -> dict[str, bool | None]:
        lib, c = self.lib, bar[3]
        v: dict[str, bool | None] = {name: None for name in self.names}
        b = lib["bollinger"]
        if len(self.closes) >= b["period"]:
            mean, sd = _mean_sd(list(self.closes)[-b["period"]:])
            v["bb_above_upper"], v["bb_below_lower"] = c > mean + b["width"] * sd, c < mean - b["width"] * sd
        r = lib["rsi"]
        rsi = self.rsi_values[-1] if self.rsi_values else None
        if rsi is not None:
            v["rsi_high"], v["rsi_low"] = rsi > r["high"], rsi < r["low"]
            then = self.rsi_values[0]
            if len(self.rsi_values) == r["change_bars"] + 1 and then is not None:
                v["rsi_rising"], v["rsi_falling"] = rsi > then, rsi < then
        if self.hist:
            v["macd_above_signal"], v["macd_below_signal"] = self.hist[-1] > 0, self.hist[-1] < 0
            if len(self.hist) == 2:
                v["macd_hist_rising"], v["macd_hist_falling"] = self.hist[-1] > self.hist[0], \
                    self.hist[-1] < self.hist[0]
        if self._ma is not None:
            fast, slow = self._ma
            v["ma_fast_above_slow"], v["ma_fast_below_slow"] = fast > slow, fast < slow
            if len(self.ma_gaps) == self.ma_gaps.maxlen:
                v["ma_converging"], v["ma_diverging"] = self.ma_gaps[-1] < self.ma_gaps[0], \
                    self.ma_gaps[-1] > self.ma_gaps[0]
        for mins, state in self.trend.items():
            if state is not None:
                name = chart_name(mins)
                v[f"trend_{name}_up"], v[f"trend_{name}_down"] = state == "up", state == "down"
        if self.adx_value is not None:
            a = lib["adx"]
            v["adx_strong"], v["adx_weak"] = self.adx_value >= a["strong"], self.adx_value < a["weak"]
        if len(self.natr_values) == self.natr_values.maxlen:
            v["vol_rising"], v["vol_falling"] = self.natr_values[-1] > self.natr_values[0], \
                self.natr_values[-1] < self.natr_values[0]
        d = lib["daily"]
        if self.daily_rsi is not None:
            v["daily_rsi_low"], v["daily_rsi_high"] = self.daily_rsi < d["rsi_low"], self.daily_rsi > d["rsi_high"]
        if len(self.daily_closes) >= d["bollinger_period"]:
            mean, sd = _mean_sd(self.daily_closes[-d["bollinger_period"]:])
            last = self.daily_closes[-1]
            v["daily_below_band"] = last < mean - d["bollinger_width"] * sd
            v["daily_above_band"] = last > mean + d["bollinger_width"] * sd
        if len(self.daily_closes) >= 2:
            v["prev_day_up"] = self.daily_closes[-1] > self.daily_closes[-2]
            v["prev_day_down"] = self.daily_closes[-1] < self.daily_closes[-2]
        if self.day_open is not None:
            v["above_open"], v["below_open"] = c > self.day_open, c < self.day_open
        if self.daily_closes:
            v["above_prev_close"], v["below_prev_close"] = c > self.daily_closes[-1], c < self.daily_closes[-1]
        hour = (at + self.bar_seconds) // 3600  # the hour the bar ends in
        for h in lib["hours"]:
            v[f"hour_{h}"] = hour == h
        cd = lib["candles"]
        formed = self._rule.candle_patterns(self._prev_bar, bar, cd["shadow_to_body_min"],
                                            cd["tiny_shadow_to_range_max"])
        v["bull_candle"] = bool(formed & {"hammer", "bullish_engulfing"})
        v["bear_candle"] = bool(formed & {"shooting_star", "bearish_engulfing"})
        return v
