"""Scorecard step 1 (PREREG_2026-11-18_scorecard-band-reversal-step1.md): the owner's band reversal, run by the
workbench's own rule and screen code, on SPY 1-minute bars 2018-2023 (HF trade bars, bar-start stamps). Read-only.
Run with the workbench's Python:  0dte-workbench/.venv/Scripts/python.exe step1_band_reversal.py"""
import csv
import sys
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

WB = Path(r"C:\Users\ZheZheng Xin\0dte-workbench")
sys.path.insert(0, str(WB)); sys.path.insert(0, str(WB / "tools"))
from core import bench, config  # noqa: E402
from core.clock import ET  # noqa: E402
from core.eventlog import Bar  # noqa: E402
import signal_screen as ss  # noqa: E402

HERE = Path(__file__).parent
spec = bench.load_spec(WB / "config" / "bench-measure.yaml", WB)
cfg = config.load(spec.config_path, spec.env).config
names = ("rev-trend-single-60", "rev-afternoon-single-60")
chosen = [c for c in spec.candidates if c.name in names]
assert len(chosen) == 2 and {c.bar_seconds for c in chosen} == {60}

cache: dict[date, list[Bar]] = defaultdict(list)
with open(HERE / "spy_1m_2017_2023.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        start = datetime.strptime(r["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ET)
        d = start.date()
        assert d < date(2024, 1, 1)
        cache[d].append(Bar(d, 0, start, Decimal(r["open"]), Decimal(r["high"]), Decimal(r["low"]), Decimal(r["close"]), 1, 1))
cache = {d: sorted(b, key=lambda x: x.start) for d, b in cache.items() if len(b) >= 380}   # full sessions only
nights = sorted(d for d in cache if d.year >= 2018)
print(f"SPY 1-minute bars: {len(cache)} full sessions, screening {len(nights)} ({nights[0]} to {nights[-1]}); "
      "the owner's band reversal, the workbench's own rule and screen code\n", flush=True)
for c in chosen:
    res = ss.screen(c, nights, cache, cfg)
    comp = ss.random_comparison(res, cache, nights, 60)
    print("\n".join(ss.report(res, comp)) + "\n", flush=True)
    by = defaultdict(list)
    for sig in res.signals:
        if "exit" in sig.moves:
            by[sig.night.year].append(float(sig.moves["exit"]))
    print("  by year at the exit (avg USD per share, right way, signals): " + "; ".join(
        f"{y} {sum(v) / len(v):+.3f} {sum(x > 0 for x in v) / len(v):.0%} n{len(v)}" for y, v in sorted(by.items())) + "\n", flush=True)
