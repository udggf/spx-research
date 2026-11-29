"""FREE cost check only (no data bought): SPY open interest ('statistics') for the whole chain on sample days 2022-2025, to price a
backward extension of the GEX test (the band pull costs about 8% of the whole chain, from 26 Nov). Key via the reviewed loader, never printed."""
import os, sys
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdQ"))
import fwd_realquotes_v1 as base  # noqa: E402
import databento as db  # noqa: E402
c = db.Historical(base.load_key())
for d0, d1 in (("2022-06-15", "2022-06-16"), ("2023-06-14", "2023-06-15"), ("2024-06-12", "2024-06-13"), ("2025-06-11", "2025-06-12")):
    cost = c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=["SPY.OPT"], stype_in="parent", schema="statistics", start=d0, end=d1)
    print(d0, f"whole SPY chain OI one day: US${float(cost):.3f}  -> band estimate ~US${0.08 * float(cost):.3f} a day")
for s, e in (("2022-01-01", "2023-01-01"), ("2023-01-01", "2024-01-01"), ("2024-01-01", "2025-01-01"), ("2025-01-01", "2025-11-01")):
    cost = c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=["SPY.OPT"], stype_in="parent", schema="statistics", start=s, end=e)
    print(s[:4], f"whole chain year: US${float(cost):.2f} -> band ~US${0.08 * float(cost):.2f}")
