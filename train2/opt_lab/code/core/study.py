"""A recorded night, studied without any AI (the strategy review's recommendation 1): what trading would have cost
and how the market moved, so a strategy is judged against real spreads before money goes to a model.

For the regular session it reports SPY's range, from the recorded quotes and from the options (core/parity.py), and
how far apart the two were in time (a late SPY feed shows up as a lag); how often quotes updated; the bid-ask spread
by distance from SPY; and what a one-strike-wide debit spread nearest the money cost each half hour, with the
round-trip friction of paying the far side in and out plus four commissions at the owner's rate. Every figure comes
from quotes no older than the owner's `gate.max_quote_age_seconds` at each minute's end.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from statistics import median

from adapters.replay import DATA_TYPES, ReplayError, batches, load_night
from core import delay, eventlog
from core.clock import at_et
from core.market_hours import MarketHours
from core.parity import ParitySpot

DISTANCES = ((0, 1), (1, 3), (3, 6), (6, None))  # dollars from SPY to the strike
LAGS = range(0, 31)  # minutes tried between the recorded SPY and the one from the options


@dataclass
class _Night:
    rec: list[tuple[datetime, float]] = field(default_factory=list)  # each minute's recorded SPY mid
    der: list[tuple[datetime, float]] = field(default_factory=list)  # and the one from the options
    spreads: dict[tuple, list[tuple[float, float]]] = field(default_factory=dict)  # distance → (spread, mid)
    debits: dict[str, list[tuple[float, float]]] = field(default_factory=dict)  # "HH:MM C|P" → (mid, far)
    updates: dict[int, int] = field(default_factory=dict)  # con_id → quote updates in the session


def _bucket(distance: float) -> tuple:
    for lo, hi in DISTANCES:
        if distance >= lo and (hi is None or distance < hi):
            return lo, hi
    return DISTANCES[-1]


def _ohlc(series: list[tuple[datetime, float]]) -> str:
    if not series:
        return "none"
    values = [v for _, v in series]
    hi, lo = max(values), min(values)
    return (f"open {values[0]:.2f}, high {hi:.2f}, low {lo:.2f}, close {values[-1]:.2f}; range {hi - lo:.2f}"
            f" ({(hi - lo) / values[0]:.2%})")


def _lag(rec: list[tuple[datetime, float]], der: list[tuple[datetime, float]]) -> tuple[int, float, float] | None:
    """(minutes, mean gap at that lag, mean gap at none): the shift that best lines the recorded SPY up with the
    options' SPY of that many minutes before. None with under 30 minutes of both."""
    derived = dict(der)
    gaps = {}
    for lag in LAGS:
        pairs = [(v, derived.get(t - timedelta(minutes=lag))) for t, v in rec]
        pairs = [(a, b) for a, b in pairs if b is not None]
        if len(pairs) >= 30:
            gaps[lag] = sum(abs(a - b) for a, b in pairs) / len(pairs)
    if 0 not in gaps:
        return None
    best = min(gaps, key=lambda k: (gaps[k], k))
    return best, gaps[best], gaps[0]


def _collect(conn: sqlite3.Connection, day: date, symbol: str, session, max_age_seconds: float):
    rec = load_night(conn, day, symbol)
    open_, close = session.open, session.close
    by_con = {c.con_id: c for c in rec.contracts}
    strikes = sorted({c.strike for c in rec.contracts})
    pairs = {(c.strike, c.right): c.con_id for c in rec.contracts}
    parity = ParitySpot(rec.contracts, max_age_seconds)
    latest: dict[int, tuple[float | None, float | None, int, datetime]] = {}
    max_age = timedelta(seconds=max_age_seconds)
    n = _Night()
    spy_type: set[int] = set()
    minute = open_ + timedelta(minutes=1)

    def fresh(con_id: int, now: datetime) -> tuple[float, float] | None:
        q = latest.get(con_id)
        if q is None or q[0] is None or q[1] is None or q[1] < q[0] or now - q[3] > max_age:
            return None
        return q[0], q[1]

    def sample(now: datetime) -> None:
        spy = fresh(rec.underlying_con_id, now)
        derived = parity.spot(now)
        if spy is not None:
            n.rec.append((now, (spy[0] + spy[1]) / 2))
        if derived is not None:
            n.der.append((now, derived[1]))
        ref = derived[1] if derived is not None else (n.rec[-1][1] if spy is not None else None)
        if ref is None:
            return
        for con_id, c in by_con.items():
            q = fresh(con_id, now)
            if q is not None and q[1] > 0:
                n.spreads.setdefault(_bucket(abs(c.strike - ref)), []).append((q[1] - q[0], (q[0] + q[1]) / 2))
        half = now - timedelta(minutes=1)
        slot = half.replace(minute=0 if half.minute < 30 else 30, second=0, microsecond=0)
        for right, past in (("C", [k for k in strikes if k >= ref]), ("P", [k for k in reversed(strikes) if k <= ref])):
            if len(past) < 2:
                continue
            buy, sell = fresh(pairs.get((past[0], right), -1), now), fresh(pairs.get((past[1], right), -1), now)
            if buy is None or sell is None:
                continue
            mid, far = (buy[0] + buy[1]) / 2 - (sell[0] + sell[1]) / 2, buy[1] - sell[0]
            if far > 0:
                n.debits.setdefault(f"{slot:%H:%M} {right}", []).append((mid, far))

    for at, quotes in batches(conn, day):
        while minute <= close and minute < at:
            sample(minute)
            minute += timedelta(minutes=1)
        for q in quotes:
            latest[q.con_id] = (q.bid, q.ask, q.data_type, at)
            if open_ <= at < close:
                n.updates[q.con_id] = n.updates.get(q.con_id, 0) + 1
                if q.con_id == rec.underlying_con_id:
                    spy_type.add(q.data_type)
        parity.update([q for q in quotes if q.con_id != rec.underlying_con_id], at)
    while minute <= close:
        sample(minute)
        minute += timedelta(minutes=1)
    return rec, n, spy_type


def _friction(rows: list[tuple[float, float]], commission: Decimal) -> float:
    mid, far = median(m for m, _ in rows), median(f for _, f in rows)
    return (4 * float(commission) + 2 * (far - mid) * 100) / (far * 100)


def night(conn: sqlite3.Connection, day: date, symbol: str, hours: MarketHours, max_age_seconds: float,
          commission: Decimal) -> str:
    session = hours.hours(day)
    if session is None:
        return f"{day} is not a trading session."
    open_, close = session.open, session.close
    rec, n, spy_type = _collect(conn, day, symbol, session, max_age_seconds)
    by_con = {c.con_id: c for c in rec.contracts}
    kinds = ", ".join(f"{DATA_TYPES.get(t, t)} {k:,}" for t, k in sorted(rec.data_types.items()))
    lines = [f"Night study, {day} (ET), {symbol}: {rec.quote_rows:,} quote rows from {len(by_con) + 1} contracts"
             f" ({kinds}), {rec.first:%H:%M:%S}–{rec.last:%H:%M:%S} ET. Regular session {open_:%H:%M}–{close:%H:%M}.",
             "", symbol]
    spy_kind = "/".join(DATA_TYPES.get(t, str(t)) for t in sorted(spy_type)) or "no quotes"
    lines.append(f"  recorded ({spy_kind}): {_ohlc(n.rec)}")
    lines.append(f"  from the real-time options: {_ohlc(n.der)}")
    if rec.delayed:
        start = at_et(day, time(0))
        late = delay.measure(eventlog.delayed_trade_times(conn, start, start + timedelta(days=1)))
        lines.append(f"  delayed quotes' delay from the exchange's trade times: {delay.label(late)}" if late else
                     "  delayed quotes' delay from the exchange's trade times: not measurable (none recorded; the"
                     " recorder keeps them since 30 October's update)")
    lag = _lag(n.rec, n.der)
    if lag is None:
        lines.append("  the two cannot be lined up: under 30 minutes of both")
    elif lag[0] == 0:
        lines.append(f"  the two agree in time: mean gap {lag[2]:.3f}")
    else:
        lines.append(f"  the recorded {symbol} matched the options' price {lag[0]} minutes earlier (mean gap {lag[1]:.3f};"
                     f" {lag[2]:.3f} with no lag): it came about {lag[0]} minutes late")

    minutes = max((close - open_).total_seconds() / 60, 1)
    option_rates = [k / minutes for c, k in n.updates.items() if c != rec.underlying_con_id]
    lines += ["", "Quote updates in the regular session",
              f"  {symbol}: {n.updates.get(rec.underlying_con_id, 0) / minutes:.1f} a minute; options: median"
              f" {median(option_rates):.1f} a minute per contract over {len(option_rates)} contracts"
              if option_rates else f"  {symbol}: {n.updates.get(rec.underlying_con_id, 0) / minutes:.1f} a minute; no"
              " option quotes"]

    lines += ["", "Bid-ask spread by distance from SPY (median of each minute's fresh quotes)",
              "  distance     spread   share of the mid   samples"]
    for lo, hi in DISTANCES:
        rows = n.spreads.get((lo, hi), [])
        if rows:
            label = f"${lo}–{hi}" if hi is not None else f"${lo} and more"
            lines.append(f"  {label:<12} ${median(s for s, _ in rows):.3f}   "
                         f"{median(s / m for s, m in rows if m > 0):>8.1%}         {len(rows):,}")

    lines += ["", f"One-wide debit spread nearest the money, by half hour (median); friction = 4 commissions at "
                  f"${commission} + the far side paid in and out, as a share of the far-side debit",
              "  from    calls: mid   far   friction      puts: mid   far   friction"]
    slots = sorted({k.split()[0] for k in n.debits})
    for slot in slots:
        cells = []
        for right in ("C", "P"):
            rows = n.debits.get(f"{slot} {right}", [])
            if not rows:
                cells.append(f"{'-':>10} {'-':>5} {'-':>9}")
                continue
            mid, far = median(m for m, _ in rows), median(f for _, f in rows)
            cells.append(f"{mid:>10.2f} {far:>5.2f} {_friction(rows, commission):>9.1%}")
        lines.append(f"  {slot}  {cells[0]}      {cells[1]}")
    if not slots:
        lines.append("  no pair of fresh quotes near the money")
    if rec.delayed:
        lines += ["", "Some quotes were delayed: good for testing the setup and for the option side of these figures;"
                      " never evidence about a strategy."]
    return "\n".join(lines)


def nights(conn: sqlite3.Connection, symbol: str, hours: MarketHours, max_age_seconds: float, commission: Decimal,
           days: list[date]) -> str:
    """One line per night, to compare nights as they accumulate."""
    lines = [f"Recorded nights, {symbol}: SPY's range, how late its quotes were, the median spread within $1 of SPY,"
             f" and the median friction of a one-wide spread near the money (commission ${commission})",
             "  night        quote rows  data         SPY range   SPY late by   spread   friction"]
    for day in days:
        session = hours.hours(day)
        if session is None:
            continue
        try:
            rec, n, _ = _collect(conn, day, symbol, session, max_age_seconds)
        except ReplayError as exc:
            lines.append(f"  {day}   not readable: {exc}")
            continue
        series = n.der or n.rec
        values = [v for _, v in series]
        span = f"{(max(values) - min(values)) / values[0]:.2%}" if values else "-"
        lag = _lag(n.rec, n.der)
        late = "-" if lag is None else f"{lag[0]} min"
        near = n.spreads.get(DISTANCES[0], [])
        spread = f"${median(x for x, _ in near):.3f}" if near else "-"
        rows = [r for k, v in n.debits.items() for r in v]
        friction = f"{_friction(rows, commission):.1%}" if rows else "-"
        data = "real-time" if not rec.delayed else "mixed/delayed"
        lines.append(f"  {day}   {rec.quote_rows:>10,}  {data:<13}{span:>9}   {late:>11}   {spread:>6}   {friction:>8}")
    if len(lines) == 2:
        lines.append("  no recorded nights")
    return "\n".join(lines)
