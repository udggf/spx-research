"""A quick screen of the setups' signals on SPY alone (owner, 3 November 2026): minutes for all nights, instead of
hours of option replay on the bench.

    python tools/signal_screen.py --spec config/bench-measure.yaml --set development
    python tools/signal_screen.py --spec config/bench-measure.yaml --set development --only fade,noise --last 50

For each candidate in the bench spec whose rule trades a direction (not premium selling, not an agent), it runs the
candidate's own rule, minute by minute, on SPY's bars only (from the same recorded log, real-time quotes, regular
hours; earlier sessions carried in as the bench does). Every time the rule would enter, it measures what SPY did
next in the trade's direction: after 5, 15 and 30 minutes and up to the rule's own time exit. No options, no costs,
no fills: it asks only whether the signal points the right way. A signal that does not cannot make money with
options either; one that does still has to pay the options' costs, which the bench measures.

The options the rule sees are made up (every strike around SPY, one price), only so the rule can name its trade;
their prices are never used. Read-only: the log is opened so nothing can be written, and nothing here can send an
order. Evaluation nights are refused: a look at them is a counted trial, only through the bench.
"""
from __future__ import annotations

import argparse
import math
import sqlite3
import statistics
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.replay import ReplayError, load_night  # noqa: E402
from core import bench, config, eventlog  # noqa: E402
from core.bars import BarBuilder  # noqa: E402
from core.clock import ET  # noqa: E402
from core.decision import rule as rules  # noqa: E402
from core.eventlog import Bar  # noqa: E402
from core.market_hours import MarketHours, Xnys  # noqa: E402

HORIZONS = (5, 15, 30)  # minutes after the signal
RANDOM_SETS = 1000  # random comparison sets per candidate
RANDOM_SEED = 20261103  # fixed, so a screen run twice prints the same comparison
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
REAL_TIME = 1


def read_only(path: Path) -> sqlite3.Connection:
    if not Path(path).exists():
        raise SystemExit(f"no such file: {path}")
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def night_bars(conn: sqlite3.Connection, con_id: int, day: date, hours: MarketHours, seconds: int) -> list[Bar]:
    """SPY's bars for one night's regular hours, from its real-time quotes, built as the engine builds them."""
    session = hours.hours(day)
    if session is None:
        return []
    builder = BarBuilder(con_id, seconds)
    out: list[Bar] = []
    for received, bid, ask in conn.execute(
            "SELECT received_us, bid, ask FROM quotes WHERE con_id = ? AND data_type = ? AND received_us >= ?"
            " AND received_us < ? ORDER BY received_us, id",
            (con_id, REAL_TIME, eventlog.micros(session.open), eventlog.micros(session.close))):
        if bid is None or ask is None or bid <= 0 or ask < bid:
            continue
        mid = (Decimal(repr(float(bid))) + Decimal(repr(float(ask)))) / 2
        out += builder.add((_EPOCH + timedelta(microseconds=received)).astimezone(ET), mid, REAL_TIME)
    out += builder.close_through(session.close)
    return out


def made_up_options(mid: Decimal) -> list[dict]:
    """Every whole strike within 6 of SPY, calls and puts, at one price: only so a rule can name its trade."""
    base = int(mid)
    return [{"right": r, "strike": float(k), "bid": 1.0, "ask": 1.02, "mid": 1.01, "spread": 0.02,
             "age_seconds": 0.0} for k in range(base - 6, base + 7) for r in "CP"]


@dataclass
class Signal:
    night: date
    at: datetime
    direction: int  # +1 calls (SPY up), -1 puts (SPY down)
    moves: dict[str, Decimal]  # horizon label -> SPY's move in the trade's direction, USD per share
    hold_seconds: int = 0  # from the signal to the trade's own time exit


@dataclass
class Screen:
    name: str
    signals: list[Signal] = field(default_factory=list)
    nights: int = 0
    skipped: list[str] = field(default_factory=list)
    screened: list[date] = field(default_factory=list)  # the nights screened, in order


def screen(c: bench.Candidate, nights: list[date], cache: dict[date, list[Bar]], cfg: config.Config) -> Screen:
    out = Screen(c.name)
    ordered = sorted(cache)
    for day in nights:
        bars = cache.get(day) or []
        if not bars:
            out.skipped.append(f"{day}: no real-time SPY bars")
            continue
        out.nights += 1
        out.screened.append(day)
        the_rule = c.new_rule()
        wanted = getattr(the_rule, "history_sessions", 0) or 0
        if wanted and hasattr(the_rule, "warm"):
            earlier = [d for d in ordered if d < day][-wanted:]
            the_rule.warm([b for d in earlier for b in cache[d]])
        for i, bar in enumerate(bars):
            now = bar.start + timedelta(seconds=c.bar_seconds)  # decided as the bar completes
            if not cfg.session.entry_start <= now.time() < cfg.session.no_new_entries:
                continue
            seen = bars[max(0, i + 1 - c.bars_lookback):i + 1]
            snap = {"now": now.isoformat(timespec="seconds"), "underlying": {"mid": bar.close},
                    "bars": [[f"{b.start:%H:%M:%S}", b.open, b.high, b.low, b.close, b.quotes] for b in seen],
                    "options": made_up_options(bar.close), "positions": []}
            try:
                answer = the_rule.decide(snap, cfg.underlyings[0])
            except Exception as exc:  # a broken rule screens nothing on this night
                out.skipped.append(f"{day}: {type(exc).__name__}: {exc}"[:120])
                break
            if answer.get("action") != "enter" or not answer.get("enter"):
                continue
            direction = 1 if answer["enter"]["direction"] == "long" else -1
            after = bars[i + 1:]
            moves: dict[str, Decimal] = {}
            for h in HORIZONS:
                ahead = [b for b in after if b.start + timedelta(seconds=c.bar_seconds) <= now + timedelta(minutes=h)]
                if ahead and ahead[-1].start + timedelta(seconds=c.bar_seconds) >= now + timedelta(minutes=h - 1):
                    moves[f"{h}m"] = (ahead[-1].close - bar.close) * direction
            exit_at = time.fromisoformat(answer["enter"]["exit_plan"]["time_exit"])  # the trade's own time exit
            held = [b for b in after if (b.start + timedelta(seconds=c.bar_seconds)).time() <= exit_at]
            if held:
                moves["exit"] = (held[-1].close - bar.close) * direction
            hold = int((datetime.combine(day, exit_at, tzinfo=ET) - now).total_seconds())
            out.signals.append(Signal(day, now, direction, moves, max(hold, 0)))
    return out


def _stats(values: list[Decimal]) -> str:
    if not values:
        return "no data"
    xs = [float(v) for v in values]
    mean = statistics.fmean(xs)
    hit = sum(x > 0 for x in xs) / len(xs)
    t = mean / (statistics.stdev(xs) / math.sqrt(len(xs))) if len(xs) > 2 and statistics.stdev(xs) > 0 else 0.0
    return f"avg {mean:+.3f} USD, right way {hit:.0%}, t {t:+.1f}"


def random_comparison(s: Screen, cache: dict[date, list[Bar]], nights: list[date], seconds: int,
                      sets: int = RANDOM_SETS, seed: int = RANDOM_SEED) -> tuple[float, float] | None:
    """How the signals' average exit move compares with random trades: each random set keeps every signal's time of
    day, direction and hold, on a night drawn at random from the screened nights. Returns (the random sets' average
    move, the share of random sets at or above the signals' own average: the p value), or None without signals.
    This answers "would trading at those times, that way, on any night have done as well?": time-of-day drift and a
    market that mostly rose cannot pass for an edge."""
    import bisect
    import random
    actual = [(sig, sig.moves["exit"]) for sig in s.signals if "exit" in sig.moves]
    if not actual:
        return None
    closes: dict[date, tuple[list[int], list[Decimal]]] = {}
    for d in nights:
        ends, values = [], []
        for b in cache.get(d) or []:
            end = b.start + timedelta(seconds=seconds)
            ends.append(end.hour * 3600 + end.minute * 60 + end.second)
            values.append(b.close)
        if ends:
            closes[d] = (ends, values)
    pool = sorted(closes)
    if not pool:
        return None
    rng = random.Random(seed)
    target = statistics.fmean(float(m) for _, m in actual)
    averages = []
    for _ in range(sets):
        moves = []
        for sig, _move in actual:
            at = sig.at.hour * 3600 + sig.at.minute * 60 + sig.at.second
            for _try in range(5):  # a night without a bar at that moment is drawn again
                ends, values = closes[rng.choice(pool)]
                i = bisect.bisect_left(ends, at)
                j = bisect.bisect_right(ends, at + sig.hold_seconds) - 1
                if i < len(ends) and ends[i] == at and j > i:
                    moves.append(float(values[j] - values[i]) * sig.direction)
                    break
        if moves:
            averages.append(statistics.fmean(moves))
    if not averages:
        return None
    return statistics.fmean(averages), sum(a >= target for a in averages) / len(averages)


def _halves(s: Screen) -> tuple[list[Signal], list[Signal]]:
    """The signals of the first and the second half of the screened nights."""
    nights = sorted({sig.night for sig in s.signals})
    cut = nights[len(nights) // 2] if nights else None
    return [x for x in s.signals if x.night < cut], [x for x in s.signals if cut is not None and x.night >= cut]


def _mean(values: list[Decimal]) -> float:
    return statistics.fmean(float(v) for v in values) if values else 0.0


def verdict(s: Screen, compared: tuple[float, float] | None = None) -> str:
    """Judged at the trade's own exit: right way on average, clearly more than chance, in both halves of the nights
    (an edge that shows in one half only is more likely luck), and better than 95% of random trades at the same
    times, directions and holds."""
    at_exit = [sig.moves["exit"] for sig in s.signals if "exit" in sig.moves]
    if len(s.signals) < 20:
        return "TOO FEW SIGNALS to judge (under 20)"
    values = [float(v) for v in at_exit] or [float(sig.moves.get("30m", 0)) for sig in s.signals]
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if len(values) > 2 else 0.0
    t = mean / (sd / math.sqrt(len(values))) if sd > 0 else 0.0
    if mean <= 0:
        return "DROP: SPY moved against the signal on average"
    if t < 2:
        return "WEAK: right way on average, but not clearly more than chance (t under 2)"
    first, second = _halves(s)
    if min(_mean([x.moves["exit"] for x in first if "exit" in x.moves]),
           _mean([x.moves["exit"] for x in second if "exit" in x.moves])) <= 0:
        return "WEAK: clearly right overall, but not in both halves of the nights (likely luck)"
    if compared is not None and compared[1] > 0.05:
        return (f"WEAK: right way, but random trades at the same times and directions did as well in "
                f"{compared[1]:.0%} of sets (needs 5% or less)")
    return "KEEP: points the right way, clearly more than chance, in both halves; now the bench must show it pays " \
           "the options' costs"


def report(s: Screen, compared: tuple[float, float] | None = None) -> list[str]:
    lines = [f"{s.name}: {len(s.signals)} signals on {s.nights} nights"
             + (f" ({sum(1 for x in s.signals if x.direction > 0)} up, "
                f"{sum(1 for x in s.signals if x.direction < 0)} down)" if s.signals else "")]
    if s.screened:  # how often: a strategy that rarely trades leaves the fund idle (owner, 3 November 2026)
        with_signal = {sig.night for sig in s.signals}
        longest = run = 0
        for night in s.screened:
            run = 0 if night in with_signal else run + 1
            longest = max(longest, run)
        lines.append(f"  how often: {len(s.signals) * 21 / len(s.screened):.1f} signals a month (21 nights), a signal "
                     f"on {len(with_signal) / len(s.screened):.0%} of nights, the longest stretch without one {longest} "
                     "nights")
    for label in [f"{h}m" for h in HORIZONS] + ["exit"]:
        values = [sig.moves[label] for sig in s.signals if label in sig.moves]
        if values:
            lines.append(f"  after {label:>4}: {_stats(values)}")
    first, second = _halves(s)
    if first and second:
        for label in ("30m", "exit"):
            a = [x.moves[label] for x in first if label in x.moves]
            b = [x.moves[label] for x in second if label in x.moves]
            if a and b:
                lines.append(f"  halves at {label:>4}: first {len(first)} signals {_stats(a)}; second {len(second)} "
                             f"signals {_stats(b)}")
    if compared is not None:
        lines.append(f"  random trades at the same times, directions and holds ({RANDOM_SETS} sets): average "
                     f"{compared[0]:+.3f} USD; as good as this setup in {compared[1]:.1%} of sets")
    lines.append(f"  -> {verdict(s, compared)}")
    if s.skipped:
        lines.append(f"  ({len(s.skipped)} nights skipped, e.g. {s.skipped[0]})")
    return lines


def main(argv: list[str] | None = None, hours: MarketHours | None = None) -> int:
    parser = argparse.ArgumentParser(description="Screen the setups' signals on SPY alone, quickly.")
    parser.add_argument("--spec", type=Path, required=True, help="the bench spec (e.g. config/bench-measure.yaml)")
    parser.add_argument("--set", choices=("development",), default="development",
                        help="development only: evaluation nights are looked at only through the bench")
    parser.add_argument("--only", help="comma-separated candidate names (default: every directional rule)")
    parser.add_argument("--last", type=int, help="only the latest N development nights")
    args = parser.parse_args(argv)
    hours = hours or Xnys()
    try:
        spec = bench.load_spec(args.spec, ROOT)
        cfg = config.load(spec.config_path, spec.env).config
    except (bench.BenchError, config.ConfigError) as exc:
        print(f"SCREEN NOT RUN: {exc}", file=sys.stderr)
        return 1
    if not Path(spec.ledger).exists():
        print("SCREEN NOT RUN: no night split yet; run bench.py --split once first", file=sys.stderr)
        return 1
    ledger = read_only(spec.ledger)
    split = {date.fromisoformat(n): s for n, s in ledger.execute("SELECT night, night_set FROM assignments")}
    ledger.close()
    nights = sorted(d for d, s in split.items() if s == "development")
    if args.last:
        nights = nights[-args.last:]
    chosen = [c for c in spec.candidates if c.profile is None and not c.bench_structures
              and (not args.only or c.name in args.only.split(","))]
    if args.only and len(chosen) != len(args.only.split(",")):
        print("SCREEN NOT RUN: an --only name is unknown, an agent, or sells premium (not screened)", file=sys.stderr)
        return 1
    if not nights or not chosen:
        print("SCREEN NOT RUN: no development nights or no directional candidates", file=sys.stderr)
        return 1
    conn = read_only(spec.recorded_log)
    try:
        con_id = load_night(conn, nights[0], cfg.underlyings[0]).underlying_con_id
    except ReplayError as exc:
        print(f"SCREEN NOT RUN: {exc}", file=sys.stderr)
        return 1
    need = max([(getattr(c.new_rule(), "history_sessions", 0) or 0) for c in chosen] + [0])
    every = sorted(split)
    first = every.index(nights[0])
    wanted_days = every[max(0, first - need):every.index(nights[-1]) + 1]  # earlier nights to carry in, never later
    lengths = {c.bar_seconds for c in chosen}
    if len(lengths) != 1:
        print("SCREEN NOT RUN: the candidates use different bar lengths; screen them separately", file=sys.stderr)
        return 1
    seconds = lengths.pop()
    print(f"Reading SPY's bars for {len(wanted_days)} nights ({nights[0]} to {nights[-1]}, plus "
          f"{first - every.index(wanted_days[0])} earlier to carry in) ...", flush=True)
    cache = {d: night_bars(conn, con_id, d, hours, seconds) for d in wanted_days}
    conn.close()
    print(f"Signals on SPY alone, {len(nights)} development nights: what SPY did next in the trade's direction "
          "(USD per SPY share; no options, no costs).\n")
    for c in chosen:
        result = screen(c, nights, cache, cfg)
        compared = random_comparison(result, cache, nights, seconds)
        print("\n".join(report(result, compared)) + "\n", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
