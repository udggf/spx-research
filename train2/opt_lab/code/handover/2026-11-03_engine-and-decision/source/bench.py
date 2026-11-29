"""The research bench (`docs/research/BENCH_PLAN.md`): candidates run on recorded nights, ranked by what they would
have done to the account.

    python bench.py --spec config/bench.yaml --split                     # the night split and the trial count
    python bench.py --spec config/bench.yaml --set development --last 50 # a first look on the latest 50 nights
    python bench.py --spec config/bench.yaml --set development           # tune: as often as you like
    python bench.py --spec config/bench.yaml --set evaluation --only a,b # sealed nights: each run a counted trial

`config/bench.yaml` (copy `config/bench.example.yaml`) holds every number: the starting balance, the commission,
the AI budget, the split and the candidates. Evaluation runs need a clean, tagged checkout, so every trial is tied to
the exact code it ran. Nothing here can reach a broker: it only replays recorded nights.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import replay
from core import bench, config, eventlog, release
from core.clock import ET
from core.decision import agent
from core.market_hours import Xnys

ROOT = Path(__file__).resolve().parent


def main(argv: list[str] | None = None, now: datetime | None = None, backend_for=None, hours=None,
         current_release=None) -> int:
    parser = argparse.ArgumentParser(description="Compare candidates on recorded nights by the account they leave.")
    parser.add_argument("--spec", type=Path, required=True, help="the bench spec (config/bench.yaml)")
    parser.add_argument("--set", choices=bench.SETS, help="which nights to run on")
    parser.add_argument("--only", help="comma-separated candidate names (default: all)")
    parser.add_argument("--split", action="store_true", help="show the split and the trial count, run nothing")
    parser.add_argument("--last", type=int, help="development only: run just the latest N nights, a quick first look "
                                                 "(owner, 3 November 2026); the rest can run later, kept nights reused")
    args = parser.parse_args(argv)
    now = now or datetime.now(ET)
    try:
        spec = bench.load_spec(args.spec, ROOT)
        cfg = config.load(spec.config_path, spec.env).config
        if not spec.recorded_log.exists():
            raise bench.BenchError(f"no recorded log at {spec.recorded_log}")
        source = eventlog.open_log(spec.recorded_log)
        real, delayed = bench.recorded_nights(source, cfg.underlyings[0])
        ledger = bench.Ledger(spec.ledger)
        split = ledger.assign(real, delayed, spec.development_nights, spec.evaluation_nights, now)
        if args.split or not args.set:
            for night, night_set in sorted(split.items()):
                print(f"{night}  {night_set}" + ("  (delayed data)" if night in delayed else ""))
            unassigned = sorted(set(real) - set(split))
            if unassigned:
                print(f"not yet assigned: {', '.join(map(str, unassigned))}")
            print(f"counted trials on evaluation nights: {ledger.trials()}")
            return 0
        nights = [(d, s) for d, s in sorted(split.items()) if s == args.set]
        if not nights:
            raise bench.BenchError(f"no {args.set} nights yet")
        if args.last is not None:
            if args.set != "development":
                raise bench.BenchError("--last is for development nights only: an evaluation trial runs on every "
                                       "sealed night")
            if args.last < 1:
                raise bench.BenchError("--last must be 1 or more")
            print(f"A first look: the latest {min(args.last, len(nights))} of {len(nights)} development nights "
                  f"({nights[-args.last:][0][0]} to {nights[-1][0]}); few trades, so a screen, not a verdict.")
            nights = nights[-args.last:]
        chosen = [c for c in spec.candidates if not args.only or c.name in args.only.split(",")]
        if args.only and len(chosen) != len(args.only.split(",")):
            raise bench.BenchError(f"unknown candidate in --only {args.only}")
        if args.set == "evaluation":
            rel = (current_release or (lambda: release.current(ROOT)))().tag  # a trial is tied to its exact code
        else:
            rel = release.describe(ROOT)
        for c in chosen:
            bench.limits_kept(spec, c)  # every candidate checked before any of them runs
        code = release.fingerprint(ROOT)  # a night kept from other code is run again
        for c in chosen:
            ledger.register(c, now)
        backend_for = backend_for or agent.backend_for
        spent = [Decimal(0)]
        results = []
        for c in chosen:
            result = bench.run(spec, c, nights, source, hours or Xnys(), backend_for, replay.replay, spent, code,
                               say=lambda line: print(line, flush=True))
            ledger.record(now, c, args.set, rel, result)
            results.append(result)
    except (bench.BenchError, config.ConfigError, release.ReleaseError, agent.BackendError) as exc:
        print(f"BENCH STOPPED: {exc}", file=sys.stderr)
        return 1
    try:
        from core import events
        calendar = events.load(events.resolve(cfg.events.calendar, ROOT))
        tags = bench.night_tags(source, [d for d, _ in nights], cfg.underlyings[0], calendar)
    except config.ConfigError:
        tags = None  # the report still has every night; only the breakdown by events and range is left out
    print(bench.report(results, args.set, ledger.trials(), tags, spec.cash_rate, spec.fixed_costs_month))
    return 0


if __name__ == "__main__":
    sys.exit(main())
