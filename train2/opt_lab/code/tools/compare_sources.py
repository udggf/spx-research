"""Compare one night held by two sources: your recording (IBKR, every quote change) and a Databento import (one
quote a minute), to see whether the past nights the bench uses look like the nights the bot really sees.

    python tools/compare_sources.py --recorded <your event log> --databento D:\\0dte\\databento\\databento.db --day 2026-10-30

At the end of each minute of the regular session it takes, for every SPY option of that day held by both sources and
for SPY itself, the quote each source had in force (its last quote at or before that moment, no older than a minute),
and prints how far apart their midpoints and spreads are. Recorded quotes that came delayed (IBKR's 15-minute feed)
belong to an earlier moment: they are left out and counted, or with `--shift-delayed` moved back by the delay
measured from that night's own exchange trade times (as replay.py --shift-delayed and the bench do; never a guessed
15 minutes). Read-only: both files are opened so that nothing can be written, and nothing here can send an order.
"""
from __future__ import annotations

import argparse
import sqlite3
import statistics
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import delay, eventlog  # noqa: E402
from core.market_hours import Xnys  # noqa: E402

DELAYED = (3, 4)  # IBKR's delayed and delayed-frozen data types
MINUTE_US = 60_000_000
SPY = ("SPY", "")


def read_only(path: Path) -> sqlite3.Connection:
    if not Path(path).exists():
        raise SystemExit(f"no such file: {path}")
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


@dataclass
class Source:
    name: str
    contracts: dict[tuple, int]  # (strike, right) or SPY -> con_id
    states: dict[tuple, dict[int, tuple[float, float]]] = field(default_factory=dict)  # key -> minute end -> (bid, ask)
    delayed_rows: int = 0
    rows: int = 0
    shifted: timedelta | None = None  # the measured delay delayed quotes were moved back by


def load(name: str, conn: sqlite3.Connection, symbol: str, day: date, open_: datetime, close: datetime,
         shift_delayed: bool = False) -> Source:
    """Each contract's quote in force at each minute's end: the last two-sided quote at or before it, no older than a
    minute (causal: nothing after the moment counts). Delayed quotes are left out, or moved back by the night's
    measured delay; a contract's quotes keep their order either way, so each kind is swept on its own."""
    options = {(c.strike, c.right): c.con_id for c in eventlog.contracts_expiring(conn, symbol, day.strftime("%Y%m%d"))}
    lo, hi = eventlog.micros(open_ - timedelta(minutes=1)), eventlog.micros(close)
    quoted = {row[0] for row in conn.execute(
        "SELECT DISTINCT con_id FROM quotes WHERE received_us >= ? AND received_us <= ?", (lo, hi))}
    others = quoted - set(options.values())
    contracts = dict(options)
    if len(others) == 1:
        contracts[SPY] = others.pop()
    key_of = {con_id: key for key, con_id in contracts.items()}
    src = Source(name, contracts)
    ends = list(range(eventlog.micros(open_) + MINUTE_US, hi + 1, MINUTE_US))
    live = ",".join(str(t) for t in DELAYED)
    src.rows, src.delayed_rows = conn.execute(
        f"SELECT COUNT(*), SUM(data_type IN ({live})) FROM quotes WHERE received_us >= ? AND received_us <= ?"
        f" AND con_id IN ({','.join(str(c) for c in key_of) or 'NULL'})", (lo, hi)).fetchone()
    src.delayed_rows = src.delayed_rows or 0
    _sweep(src, conn, key_of, ends, lo, hi, f"data_type NOT IN ({live})", 0)
    if shift_delayed and src.delayed_rows:
        src.shifted = delay.measure(eventlog.delayed_trade_times(conn, open_ - timedelta(minutes=1),
                                                                 close + timedelta(minutes=30)))
        if src.shifted is not None:  # the last minutes' delayed prices arrive after the close
            late = src.shifted // timedelta(microseconds=1)
            _sweep(src, conn, key_of, ends, lo + late, hi + late, f"data_type IN ({live})", late)
    return src


def _sweep(src: Source, conn: sqlite3.Connection, key_of: dict, ends: list[int], lo: int, hi: int, where: str,
           late: int) -> None:
    last: dict[tuple, tuple[int, float, float]] = {}
    i = 0
    for received, con_id, bid, ask in conn.execute(
            f"SELECT received_us, con_id, bid, ask FROM quotes WHERE received_us >= ? AND received_us <= ? AND {where}"
            " ORDER BY received_us", (lo, hi)):
        received -= late  # when the price was true
        while i < len(ends) and received > ends[i]:
            _snapshot(src, last, ends[i])
            i += 1
        key = key_of.get(con_id)
        if key is None or bid is None or ask is None or bid <= 0 or ask < bid:
            continue
        last[key] = (received, bid, ask)
    while i < len(ends):
        _snapshot(src, last, ends[i])
        i += 1


def _snapshot(src: Source, last: dict, end: int) -> None:
    for key, (received, bid, ask) in last.items():
        if end - received <= MINUTE_US:
            src.states.setdefault(key, {})[end] = (bid, ask)


def _pct(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def _rows_line(s: Source) -> str:
    text = f"{s.name}: {len(s.contracts) - (SPY in s.contracts)} options, {s.rows:,} quote rows in the session"
    if s.delayed_rows and s.shifted is not None:
        text += f", {s.delayed_rows:,} of them delayed, moved back by the measured {s.shifted.total_seconds():.0f} s"
    elif s.delayed_rows:
        text += f", {s.delayed_rows:,} of them delayed (left out)"
    return text


def compare(a: Source, b: Source) -> list[str]:
    lines = [_rows_line(a), _rows_line(b)]
    both = sorted(set(a.contracts) & set(b.contracts), key=str)
    lines.append(f"held by both: {len([k for k in both if k != SPY])} options; only {a.name}: "
                 f"{len([k for k in a.contracts if k not in b.contracts and k != SPY])}; only {b.name}: "
                 f"{len([k for k in b.contracts if k not in a.contracts and k != SPY])}")
    for label, keys in (("SPY", [k for k in both if k == SPY]), ("options", [k for k in both if k != SPY])):
        mids, spreads_a, spreads_b, only_a, only_b = [], [], [], 0, 0
        for key in keys:
            sa, sb = a.states.get(key, {}), b.states.get(key, {})
            for end in set(sa) | set(sb):
                if end in sa and end in sb:
                    (ba, aa), (bb, ab) = sa[end], sb[end]
                    mids.append((ba + aa) / 2 - (bb + ab) / 2)
                    spreads_a.append(aa - ba)
                    spreads_b.append(ab - bb)
                elif end in sa:
                    only_a += 1
                else:
                    only_b += 1
        if not mids:
            left_out = any(s.delayed_rows and s.shifted is None for s in (a, b))
            lines.append(f"{label}: no minute where both had a live quote"
                         f"{' (a delayed feed is left out)' if label == 'SPY' and left_out else ''}")
            continue
        gaps = [abs(m) for m in mids]
        lines.append(f"{label}: {len(mids):,} minutes compared ({only_a:,} with only {a.name}, {only_b:,} with only "
                     f"{b.name})")
        lines.append(f"  midpoint gap ({a.name} minus {b.name}): median {statistics.median(mids):+.4f}, typical size "
                     f"{statistics.median(gaps):.4f}, 95% within {_pct(gaps, 0.95):.4f}, largest {max(gaps):.4f}")
        lines.append(f"  within 0.01: {sum(g <= 0.0101 for g in gaps) / len(gaps):.0%}; within 0.05: "
                     f"{sum(g <= 0.0501 for g in gaps) / len(gaps):.0%}")
        lines.append(f"  spread (ask minus bid), median: {a.name} {statistics.median(spreads_a):.4f}, {b.name} "
                     f"{statistics.median(spreads_b):.4f}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare one night held by your recording and by a Databento import.")
    parser.add_argument("--recorded", type=Path, required=True, help="your event log (config's eventlog)")
    parser.add_argument("--databento", type=Path, required=True, help="the Databento import (databento.db)")
    parser.add_argument("--day", required=True, help="the New York date, YYYY-MM-DD")
    parser.add_argument("--symbol", default="SPY")
    parser.add_argument("--shift-delayed", action="store_true",
                        help="move delayed recorded quotes back by the night's measured delay instead of leaving them out")
    args = parser.parse_args(argv)
    day = date.fromisoformat(args.day)
    hours = Xnys().hours(day)
    if hours is None:
        print(f"{day}: the exchange was closed")
        return 1
    sources = []
    for name, path in (("recorded", args.recorded), ("databento", args.databento)):
        conn = read_only(path)
        try:
            sources.append(load(name, conn, args.symbol, day, hours.open, hours.close, args.shift_delayed))
        finally:
            conn.close()
    a, b = sources
    print(f"{day}, {hours.open:%H:%M}-{hours.close:%H:%M} New York, at each minute's end")
    if not a.rows or not b.rows:
        missing = [s.name for s in sources if not s.rows]
        print(f"no quotes for this night in: {', '.join(missing)}. Pick a night both hold.")
        return 1
    print("\n".join(compare(a, b)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
