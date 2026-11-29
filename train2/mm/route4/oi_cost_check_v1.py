"""FREE cost check only (no data bought): what would Databento OPRA open interest (schema 'statistics') cost for SPY and SPX options?
Uses only metadata calls (get_dataset_range, get_cost), which Databento does not charge for. Key loaded by the reviewed loader, never printed.
train2: ~/mm/venv/bin/python -I oi_cost_check_v1.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdQ"))
import fwd_realquotes_v1 as base  # noqa: E402
import databento as db  # noqa: E402

c = db.Historical(base.load_key())
print("OPRA.PILLAR range:", c.metadata.get_dataset_range(dataset="OPRA.PILLAR"))
for parent in ("SPY.OPT", "SPX.OPT", "SPXW.OPT"):
    for nm, s, e in (("one day 2026-10-29", "2026-10-29", "2026-10-30"), ("Nov 2025 - Oct 2026", "2025-11-03", "2026-10-30"),
                     ("2023-04 - 2025-10", "2023-04-01", "2025-11-01"), ("2016 - 2025-10", "2016-01-01", "2025-11-01")):
        try:
            cost = c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=[parent], stype_in="parent", schema="statistics", start=s, end=e)
            print(f"{parent:9s} {nm:22s} statistics (open interest etc.): US${float(cost):.2f}")
        except Exception as ex:  # noqa: BLE001
            print(f"{parent:9s} {nm:22s} not available: {str(ex)[:120]}")
