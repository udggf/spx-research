"""The factor lab (owner, 3 November 2026: "try combinations ... a factor analysis ... lower test to 50 [nights]
leaving us a lot more time for out-of-sample testing"): every factor of the library, and every pair of factors from
two different families, measured on SPY alone, found on a first set of nights and checked on the rest.

    python tools/factor_lab.py --spec config/bench-measure.yaml
    python tools/factor_lab.py --spec config/bench-measure.yaml --discovery 50 --top 20

1. Every development night's SPY bars go through `core.factors.FactorState` in time order (the same code the
   `factor_combo` setup trades with), so each minute between your entry start and no-new-entries time gets the
   factors that hold on it.
2. For each minute, SPY's move over the next 15 and 30 minutes, less the average move of all those minutes (the
   drift: a market that mostly rose must not pass for an edge).
3. Discovery: the first `--discovery` development nights. Each condition (one factor, or a pair) is measured night
   by night (each night's minutes count once, so a busy night cannot outvote the others): the average excess move
   and a t value across nights. The `--top` strongest are kept.
4. Check: those same conditions, in the same direction, on the remaining development nights they never saw. With
   hundreds of conditions some look strong by luck in discovery; a condition counts only if it HOLDS in the check.

No options, no costs, no fills: a condition that holds then becomes a `factor_combo` candidate for the signal screen
(random comparison) and the bench (options and costs); the sealed evaluation nights stay the owner's one final look.
Development nights only; read-only; nothing here can send an order.
"""
from __future__ import annotations

import argparse
import math
import statistics
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from adapters.replay import ReplayError, load_night  # noqa: E402
from core import bench, config, eventlog, factors  # noqa: E402
from core.clock import ET  # noqa: E402
from core.market_hours import MarketHours, Xnys  # noqa: E402
import signal_screen  # noqa: E402

HORIZONS = (15, 30)  # minutes


def _measure(rows: dict, nights: list[date], cond: int, h: int, drift: float, min_nights: int):
    """(average excess move, t across nights, nights with the condition, minutes) or None below `min_nights`."""
    means, minutes = [], 0
    for d in nights:
        values = [r[2 + h] - drift for r in rows.get(d, ()) if r[2 + h] is not None and r[0] & cond == cond]
        if values:
            means.append(statistics.fmean(values))
            minutes += len(values)
    if len(means) < min_nights:
        return None
    mean = statistics.fmean(means)
    sd = statistics.stdev(means) if len(means) > 2 else 0.0
    return mean, (mean / (sd / math.sqrt(len(means))) if sd > 0 else 0.0), len(means), minutes


def _drift(rows: dict, nights: list[date], h: int) -> float:
    values = [r[2 + h] for d in nights for r in rows.get(d, ()) if r[2 + h] is not None]
    return statistics.fmean(values) if values else 0.0


EXPORT_HORIZONS = (5, 15, 30, 60)  # minutes: SPY's move after each exported minute, in USD


def _implied(conn, symbol: str, day: date, hours: MarketHours, taken: list) -> dict[int, tuple[str, str, str]]:
    """{minute end: (at-the-money implied volatility, its change over the last 15 minutes, skew)} for one night, from
    the option quotes in force at each minute's end (core/greeks.py). The at-the-money IV is the average of the call's
    and the put's at the strike nearest SPY; the skew is the put's IV two strikes below it less the call's two above.
    Blank where a quote is missing."""
    import structure_lab
    from core import greeks
    session = hours.hours(day)
    if session is None or not taken:
        return {}
    start = datetime.combine(day, time(0), tzinfo=ET)
    q = structure_lab.NightQuotes(conn, symbol, day, eventlog.micros(start + timedelta(seconds=taken[0][0] - 180)),
                                  eventlog.micros(start + timedelta(seconds=taken[-1][0])))
    calls, puts = q.strikes["C"], q.strikes["P"]
    if not calls or not puts:
        return {}
    out: dict[int, tuple] = {}
    atm_by_end: dict[int, float] = {}
    for end, close, _mask, _known in taken:
        spot = float(close)
        moment = start + timedelta(seconds=end)
        years = greeks.years_to((session.close - moment).total_seconds())
        us = eventlog.micros(moment)

        def iv(right: str, strike: float | None) -> float | None:
            if strike is None:
                return None
            quote = q.at(strike, right, us)
            return None if quote is None else greeks.implied_vol(right, spot, strike, years, (quote[0] + quote[1]) / 2)

        i = min(range(len(calls)), key=lambda k: abs(calls[k] - spot))
        atm = calls[i]
        both = [v for v in (iv("C", atm), iv("P", atm if atm in puts else None)) if v is not None]
        atm_iv = sum(both) / len(both) if both else None
        j = puts.index(atm) if atm in puts else None
        put_k = puts[j - 2] if j is not None and j >= 2 else None
        call_k = calls[i + 2] if i + 2 < len(calls) else None
        p_iv, c_iv = iv("P", put_k), iv("C", call_k)
        if atm_iv is not None:
            atm_by_end[end] = atm_iv
        before = atm_by_end.get(end - 900)
        out[end] = ("" if atm_iv is None else f"{atm_iv:.4f}",
                    "" if atm_iv is None or before is None else f"{atm_iv - before:+.4f}",
                    "" if p_iv is None or c_iv is None else f"{p_iv - c_iv:+.4f}")
    return out


def main(argv: list[str] | None = None, hours: MarketHours | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find factor combinations on some nights, check them on the rest.")
    parser.add_argument("--spec", type=Path, required=True, help="the bench spec (e.g. config/bench-measure.yaml)")
    parser.add_argument("--discovery", type=int, default=50, help="the first N development nights find; the rest check")
    parser.add_argument("--top", type=int, default=20, help="how many of discovery's strongest go to the check")
    parser.add_argument("--min-nights", type=int, default=15, help="a condition must hold on at least this many nights")
    parser.add_argument("--export", type=Path, help="also write every minute of the development nights to this CSV "
                                                   "file, for an analysis elsewhere (never the sealed nights)")
    parser.add_argument("--with-iv", action="store_true", help="with --export: add the at-the-money implied "
                                                               "volatility, its 15-minute change and the skew, from "
                                                               "the option quotes (slower)")
    args = parser.parse_args(argv)
    hours = hours or Xnys()
    try:
        spec = bench.load_spec(args.spec, ROOT)
        cfg = config.load(spec.config_path, spec.env).config
        lib = factors.load_library()
    except (bench.BenchError, config.ConfigError) as exc:
        print(f"LAB NOT RUN: {exc}", file=sys.stderr)
        return 1
    if not Path(spec.ledger).exists():
        print("LAB NOT RUN: no night split yet; run bench.py --split once first", file=sys.stderr)
        return 1
    ledger = signal_screen.read_only(spec.ledger)
    split = {date.fromisoformat(n): s for n, s in ledger.execute("SELECT night, night_set FROM assignments")}
    ledger.close()
    development = sorted(d for d, s in split.items() if s == "development")
    if len(development) <= args.discovery:
        print(f"LAB NOT RUN: {len(development)} development nights; --discovery must leave some to check",
              file=sys.stderr)
        return 1
    found_on, checked_on = development[:args.discovery], development[args.discovery:]
    seconds = spec.candidates[0].bar_seconds if spec.candidates else 60
    conn = signal_screen.read_only(spec.recorded_log)
    try:
        con_id = load_night(conn, development[0], cfg.underlyings[0]).underlying_con_id
    except ReplayError as exc:
        print(f"LAB NOT RUN: {exc}", file=sys.stderr)
        return 1
    names = factors.factor_names(lib)
    index = {n: i for i, (n, _) in enumerate(names)}
    state = factors.FactorState(lib, seconds)
    print(f"Reading SPY's bars for {len(development)} development nights (factor library {lib.version}) ...",
          flush=True)
    rows: dict[date, list[tuple]] = {}
    exported: list[list] = []
    discovery_set = set(found_on)
    import time as clock
    began = clock.monotonic()
    for count, d in enumerate(development, 1):  # in time order: each night reads only itself and the nights before
        if count > 1:  # progress, and the time left from the nights done so far
            done = clock.monotonic() - began
            left = done / (count - 1) * (len(development) - count + 1)
            print(f"  night {count} of {len(development)} ({d}); about {left / 60:.0f} min left", flush=True)
        bars = signal_screen.night_bars(conn, con_id, d, hours, seconds)
        closes = {}
        taken = []
        for b in bars:
            at = b.start.hour * 3600 + b.start.minute * 60 + b.start.second
            end = at + seconds
            closes[end] = b.close
            if not state.add(d, at, b.open, b.high, b.low, b.close):
                continue
            if not cfg.session.entry_start <= time(end // 3600, end % 3600 // 60, end % 60) < \
                    cfg.session.no_new_entries:
                continue
            mask = known = 0
            for n, value in state.current.items():
                if value is not None:
                    known |= 1 << index[n]
                if value:
                    mask |= 1 << index[n]
            taken.append((end, b.close, mask, known))
        rows[d] = [(mask, end, *[None if closes.get(end + h * 60) is None else float(closes[end + h * 60] - close)
                                 for h in HORIZONS]) for end, close, mask, _known in taken]
        if args.export is not None:
            iv = _implied(conn, cfg.underlyings[0], d, hours, taken) if args.with_iv else {}
            for end, close, mask, known in taken:
                exported.append([d.isoformat(), f"{end // 3600:02d}:{end % 3600 // 60:02d}",
                                 "discovery" if d in discovery_set else "check",
                                 f"{float(close):.3f}",
                                 *[("1" if mask >> i & 1 else "0") if known >> i & 1 else "" for i in range(len(names))],
                                 *["" if closes.get(end + h * 60) is None else
                                   f"{float(closes[end + h * 60] - close):.3f}" for h in EXPORT_HORIZONS],
                                 *iv.get(end, ("", "", "") if args.with_iv else ())])
    conn.close()
    if args.export is not None:
        import csv
        with open(args.export, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["night", "time_et", "set", "spy", *[n for n, _ in names],
                        *[f"move_{h}m" for h in EXPORT_HORIZONS],
                        *(["atm_iv", "atm_iv_change_15m", "skew_2_strikes"] if args.with_iv else [])])
            w.writerows(exported)
        print(f"Wrote {len(exported):,} minutes of {len(development)} development nights to {args.export} "
              "(the sealed nights are not in it).", flush=True)

    conditions = [(1 << i, (n,)) for i, (n, _) in enumerate(names)]
    conditions += [((1 << i) | (1 << j), (names[i][0], names[j][0])) for i in range(len(names))
                   for j in range(i + 1, len(names)) if names[i][1] != names[j][1]]
    tests = len(conditions) * len(HORIZONS)
    drift_found = [_drift(rows, found_on, h) for h in range(len(HORIZONS))]
    drift_checked = [_drift(rows, checked_on, h) for h in range(len(HORIZONS))]
    print(f"\nDiscovery: the first {len(found_on)} development nights ({found_on[0]} to {found_on[-1]}); check: the "
          f"other {len(checked_on)} ({checked_on[0]} to {checked_on[-1]}). SPY's move 15 and 30 minutes after each "
          f"minute from {cfg.session.entry_start:%H:%M} to {cfg.session.no_new_entries:%H:%M}, against the average "
          f"move (drift {drift_found[0]:+.3f} and {drift_found[1]:+.3f} USD in discovery).")
    print(f"{len(names)} factors and {len(conditions) - len(names)} pairs across families: {tests:,} tests. By chance "
          f"alone about 1 in 20 (≈ {tests // 20}) looks strong (t 2 or more) in discovery; the check tells luck from "
          f"an edge.\n")

    singles = []
    for bit, (name,) in conditions[:len(names)]:
        result = _measure(rows, found_on, bit, 1, drift_found[1], 1)
        if result:
            singles.append((result[1], name, result))
    print("Each factor alone, discovery, 30 minutes (average excess move, t, nights):")
    for t, name, (mean, _t, nights, minutes) in sorted(singles, reverse=True):
        print(f"  {name:20} {mean:+.3f} USD  t {t:+.1f}  ({nights} nights, {minutes:,} minutes)")

    found = []
    for bit, label in conditions:
        best = None
        for h in range(len(HORIZONS)):
            result = _measure(rows, found_on, bit, h, drift_found[h], args.min_nights)
            if result and (best is None or abs(result[1]) > abs(best[1][1])):
                best = (h, result)
        if best:
            found.append((abs(best[1][1]), label, bit, best[0], best[1]))
    found.sort(reverse=True)
    top = found[:args.top]
    print(f"\nThe {len(top)} strongest in discovery (at least {args.min_nights} nights each), checked on the other "
          f"{len(checked_on)} nights:")
    holds = []
    for rank, (_, label, bit, h, (mean, t, nights, _m)) in enumerate(top, 1):
        side = 1 if mean > 0 else -1
        checked = _measure(rows, checked_on, bit, h, drift_checked[h], 1)
        if checked is None:
            verdict, text = "NOT SEEN", "never holds on the check nights"
        else:
            c_mean, c_t, c_nights, _ = checked
            verdict = "HOLDS" if c_t * side >= 2 else "PARTLY" if c_mean * side > 0 else "FAILS"
            text = f"check {c_mean:+.3f} (t {c_t:+.1f}, {c_nights} nights)"
            if verdict == "HOLDS":
                holds.append((label, side, HORIZONS[h]))
        print(f"  {rank:2}. {' + '.join(label):42} -> {'calls' if side > 0 else 'puts '}, {HORIZONS[h]} min | "
              f"discovery {mean:+.3f} USD (t {t:+.1f}, {nights} nights) | {text} -> {verdict}")
    print(f"\n{len(holds)} of {len(top)} hold in the check (the same direction, t 2 or more). By luck alone about "
          f"{len(top) / 40:.1f} would, and about half would keep their direction.")
    if holds:
        print("\nBench candidates for those that hold (paste into your bench file; the times, attempts, cooldown, "
              "stop and target are suggestions, yours to change), then screen them with tools/signal_screen.py:")
        for n, (label, side, h) in enumerate(holds, 1):
            print(f"  - name: combo-{n}\n    bar_seconds: {seconds}\n    bars_lookback: 30\n    rule: {{name: "
                  f"factor_combo, factor_combo: {{factors: [{', '.join(label)}], direction: "
                  f"{'calls' if side > 0 else 'puts'}, history_sessions: 25, entry_from: '10:00', entry_until: "
                  f"'15:00', max_attempts: 2, cooldown_minutes: 30, structure: debit_spread, stop_fraction: 0.5, "
                  f"target_multiple: 2, time_exit: '15:30', hold_minutes: {h}}}}}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
