"""The structure lab (owner, 3 November 2026: "strike selection ... buy call sell call is safe but not necessarily the
best ... a factor comparison on if greeks are included, IV ... which one is best"): for each signal of a setup, the
same trade made many ways, priced with the real option quotes.

    python tools/structure_lab.py --spec config/bench-measure.yaml --only below-open
    python tools/structure_lab.py --spec config/bench-measure.yaml --only rev-trend-30m --last 50

1. The setup's own rule runs on SPY's bars, as in the signal screen, and gives its signals (when, calls or puts).
2. At each signal, every structure on the menu is bought at the real quotes in force (the ask of a bought leg, the
   bid of a sold one): a single option two strikes in the money to two out, and debit spreads from one in the money
   to one out, 1, 2 or 3 strikes wide. "At the money" is the listed strike nearest SPY.
3. Each is closed after 15, 30 and 60 minutes at the quotes then (selling at the bid, buying back at the ask), less
   the bench's commission on every leg each way. No stops or targets: one plain time exit, so the structures are
   compared like with like.
4. For each structure and hold: trades, average P&L a contract, the share that made money, the average cost (the
   most a contract can lose, commissions in), the return on that risk, and the bought leg's delta at entry (from its
   implied volatility, core/greeks.py). Then the signals split by the at-the-money implied volatility at entry, to see
   whether the best structure changes with IV.

Real prices, so the bid-ask spread is paid as the bench pays it; fills are assumed at those quotes (the bench's
missed fills are not modelled here). Development nights only; read-only; nothing here can send an order.
"""
from __future__ import annotations

import argparse
import bisect
import statistics
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from adapters.replay import ReplayError, load_night  # noqa: E402
from core import bench, config, eventlog, greeks  # noqa: E402
from core.market_hours import MarketHours, Xnys  # noqa: E402
import signal_screen  # noqa: E402

HOLDS = (15, 30, 60)  # minutes
SINGLES = (-2, -1, 0, 1, 2)  # strikes from the money: negative in the money, positive out of it
SPREADS = [(o, w) for o in (-1, 0, 1) for w in (1, 2, 3)]  # (the bought leg's strikes from the money, the width)
STALE_US = 120_000_000  # a quote older than two minutes is not in force


def _where(o: int) -> str:
    return "ATM" if o == 0 else f"{abs(o)} {'ITM' if o < 0 else 'OTM'}"


def structures() -> list[tuple[str, tuple]]:
    out = [(f"single {_where(o)}", ((o, "buy"),)) for o in SINGLES]
    out += [(f"spread {_where(o)} +{w}", ((o, "buy"), (o + w, "sell"))) for o, w in SPREADS]
    return out


class NightQuotes:
    """One night's option quotes, by (strike, right), each a time-ordered list."""

    def __init__(self, conn, symbol: str, day: date, lo_us: int, hi_us: int):
        contracts = eventlog.contracts_expiring(conn, symbol, day.strftime("%Y%m%d"))
        self.key_of = {c.con_id: (float(c.strike), c.right) for c in contracts}
        self.strikes = {r: sorted({float(c.strike) for c in contracts if c.right == r}) for r in "CP"}
        self.rows: dict[tuple, tuple[list[int], list[tuple[float, float]]]] = {}
        ids = ",".join(str(i) for i in self.key_of) or "NULL"
        for received, con_id, bid, ask in conn.execute(
                f"SELECT received_us, con_id, bid, ask FROM quotes WHERE received_us >= ? AND received_us <= ? AND "
                f"data_type = 1 AND con_id IN ({ids}) ORDER BY received_us", (lo_us, hi_us)):
            if bid is None or ask is None or bid < 0 or ask <= 0 or ask < bid:
                continue
            times, quotes = self.rows.setdefault(self.key_of[con_id], ([], []))
            times.append(received)
            quotes.append((float(bid), float(ask)))

    def at(self, strike: float, right: str, moment_us: int) -> tuple[float, float] | None:
        """The quote in force at the moment: the latest at or before it, no older than two minutes."""
        series = self.rows.get((strike, right))
        if series is None:
            return None
        i = bisect.bisect_right(series[0], moment_us) - 1
        if i < 0 or moment_us - series[0][i] > STALE_US:
            return None
        return series[1][i]


def price_signal(q: NightQuotes, right: str, spot: float, at: datetime, close: datetime, commission: float) -> dict:
    """{(structure, hold): (P&L a contract, the cost at risk, the bought leg's delta, the ATM IV)} for one signal."""
    strikes = q.strikes[right]
    if not strikes:
        return {}
    atm = min(range(len(strikes)), key=lambda i: abs(strikes[i] - spot))
    step = 1 if right == "C" else -1  # out of the money: up for calls, down for puts

    def strike(offset: int) -> float | None:
        i = atm + offset * step
        return strikes[i] if 0 <= i < len(strikes) else None

    entry_us = eventlog.micros(at)
    years = greeks.years_to((close - at).total_seconds())
    atm_quote = q.at(strikes[atm], right, entry_us)
    atm_iv = None if atm_quote is None else greeks.implied_vol(right, spot, strikes[atm], years,
                                                                (atm_quote[0] + atm_quote[1]) / 2)
    out = {}
    for name, legs in structures():
        ks = [strike(o) for o, _ in legs]
        if None in ks:
            continue
        entry = [q.at(k, right, entry_us) for k in ks]
        if None in entry:
            continue
        paid = sum(a if side == "buy" else -b for (b, a), (_, side) in zip(entry, legs))
        if not paid > 0:
            continue
        cost = paid * 100 + commission * len(legs) * 2
        bought = entry[0]
        iv = greeks.implied_vol(right, spot, ks[0], years, (bought[0] + bought[1]) / 2)
        delta = None if iv is None else abs(greeks.greeks(right, spot, ks[0], years, iv)["delta"])
        for hold in HOLDS:
            leave = at + timedelta(minutes=hold)
            if leave > close - timedelta(minutes=1):
                continue
            exit_q = [q.at(k, right, eventlog.micros(leave)) for k in ks]
            if None in exit_q:
                continue
            got = sum(b if side == "buy" else -a for (b, a), (_, side) in zip(exit_q, legs))
            out[(name, hold)] = ((got - paid) * 100 - commission * len(legs) * 2, cost, delta, atm_iv)
    return out


def main(argv: list[str] | None = None, hours: MarketHours | None = None) -> int:
    parser = argparse.ArgumentParser(description="Price each signal of a setup many ways with the real quotes.")
    parser.add_argument("--spec", type=Path, required=True, help="the bench spec (e.g. config/bench-measure.yaml)")
    parser.add_argument("--only", required=True, help="the setup (a candidate name in the spec)")
    parser.add_argument("--last", type=int, help="only the latest N development nights")
    args = parser.parse_args(argv)
    hours = hours or Xnys()
    try:
        spec = bench.load_spec(args.spec, ROOT)
        cfg = config.load(spec.config_path, spec.env).config
    except (bench.BenchError, config.ConfigError) as exc:
        print(f"LAB NOT RUN: {exc}", file=sys.stderr)
        return 1
    chosen = [c for c in spec.candidates if c.name == args.only and c.profile is None and not c.bench_structures]
    if not chosen:
        print(f"LAB NOT RUN: no directional rule candidate named {args.only}", file=sys.stderr)
        return 1
    c = chosen[0]
    if not Path(spec.ledger).exists():
        print("LAB NOT RUN: no night split yet; run bench.py --split once first", file=sys.stderr)
        return 1
    ledger = signal_screen.read_only(spec.ledger)
    split = {date.fromisoformat(n): s for n, s in ledger.execute("SELECT night, night_set FROM assignments")}
    ledger.close()
    nights = sorted(d for d, s in split.items() if s == "development")
    if args.last:
        nights = nights[-args.last:]
    every = sorted(split)
    need = getattr(c.new_rule(), "history_sessions", 0) or 0
    wanted = every[max(0, every.index(nights[0]) - need):every.index(nights[-1]) + 1]
    conn = signal_screen.read_only(spec.recorded_log)
    try:
        con_id = load_night(conn, nights[0], cfg.underlyings[0]).underlying_con_id
    except ReplayError as exc:
        print(f"LAB NOT RUN: {exc}", file=sys.stderr)
        return 1
    print(f"Reading SPY's bars for {len(wanted)} nights ...", flush=True)
    cache = {d: signal_screen.night_bars(conn, con_id, d, hours, c.bar_seconds) for d in wanted}
    result = signal_screen.screen(c, nights, cache, cfg)
    commission = float(spec.commission)
    rows: dict[tuple, list] = {}
    priced = 0
    by_night: dict[date, list] = {}
    for sig in result.signals:
        by_night.setdefault(sig.night, []).append(sig)
    print(f"{len(result.signals)} signals on {result.nights} nights; reading the option quotes ...", flush=True)
    for day, sigs in sorted(by_night.items()):
        session = hours.hours(day)
        lo = eventlog.micros(min(s.at for s in sigs) - timedelta(minutes=3))
        hi = eventlog.micros(min(max(s.at for s in sigs) + timedelta(minutes=max(HOLDS) + 1), session.close))
        q = NightQuotes(conn, cfg.underlyings[0], day, lo, hi)
        ends = {b.start + timedelta(seconds=c.bar_seconds): float(b.close) for b in cache.get(day) or []}
        for sig in sigs:
            spot = ends.get(sig.at)
            if spot is None:
                continue
            got = price_signal(q, "C" if sig.direction > 0 else "P", spot, sig.at, session.close, commission)
            priced += bool(got)
            for key, value in got.items():
                rows.setdefault(key, []).append(value)
    conn.close()
    print(f"\nStructure lab: {c.name}, {priced} signals priced on {len(by_night)} development nights. Bought at the "
          f"ask, sold at the bid; closed after the hold the same way; commissions {commission} a contract a leg each "
          "way. No stops or targets. Sorted by return on risk.")
    for hold in HOLDS:
        table = []
        for (name, h), values in rows.items():
            if h != hold or not values:
                continue
            pnl = [v[0] for v in values]
            cost = [v[1] for v in values]
            deltas = [v[2] for v in values if v[2] is not None]
            table.append((sum(pnl) / sum(cost), name, len(values), statistics.fmean(pnl),
                          sum(p > 0 for p in pnl) / len(pnl), statistics.fmean(cost),
                          statistics.fmean(deltas) if deltas else None))
        table.sort(reverse=True)
        print(f"\nHold {hold} minutes:\n  {'structure':22} {'trades':>6} {'avg P&L':>9} {'won':>5} {'avg cost':>9} "
              f"{'return on risk':>15} {'delta':>6}")
        for ror, name, n, avg, won, cost, delta in table:
            print(f"  {name:22} {n:6} {avg:+9.2f} {won:5.0%} {cost:9.2f} {ror:+15.1%} "
                  f"{'' if delta is None else f'{delta:6.2f}'}")
    main_hold = 30
    ivs = sorted(v[3] for (n, h), vs in rows.items() if h == main_hold for v in vs if v[3] is not None)
    if ivs:
        cut = statistics.median(ivs)
        print(f"\nBy implied volatility at entry ({main_hold}-minute hold; the at-the-money IV's median {cut:.1%}): "
              "return on risk with lower and higher IV")
        for (name, h), values in sorted(rows.items()):
            if h != main_hold:
                continue
            low = [v for v in values if v[3] is not None and v[3] <= cut]
            high = [v for v in values if v[3] is not None and v[3] > cut]
            if low and high:
                print(f"  {name:22} lower IV {sum(v[0] for v in low) / sum(v[1] for v in low):+7.1%} ({len(low)}), "
                      f"higher IV {sum(v[0] for v in high) / sum(v[1] for v in high):+7.1%} ({len(high)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
