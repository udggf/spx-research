"""FREE cost checks only: SPX/SPXW band (expiry <= 7 days, strikes +-5% of SPY open x 10.05, 5-point grid) cbbo-1m + statistics."""
import os, sys, time
import pandas as pd
sys.path.insert(0, os.path.expanduser("~/mm/gex"))
import friend_db_key_v1 as fk
import databento as db
c = db.Historical(fk.load_key())
B = {}
for y in (2023, 2024, 2025):
    b = pd.read_parquet(os.path.expanduser(f"~/mm/in/lockbox_build/base/{y}.parquet"), columns=["date", "minute", "B_open"])
    b = b[(b.minute == 570)]; B.update({str(d)[:10]: float(v) for d, v in zip(b.date, b.B_open)})
for d in ["2023-04-12", "2023-10-11", "2024-04-10", "2024-10-09", "2025-04-09", "2025-10-08"]:
    S = B[d] * 10.05; d0 = pd.Timestamp(d); syms = []
    for k in range(0, 8):
        e = d0 + pd.Timedelta(days=k)
        if e.weekday() >= 5:
            continue
        for K in range(int(S * 0.95 // 5 * 5), int(S * 1.05) + 5, 5):
            for r in "CP":
                syms.append(f"SPXW  {e:%y%m%d}{r}{K * 1000:08d}")
                if e.weekday() == 4 and 15 <= e.day <= 21:
                    syms.append(f"SPX   {e:%y%m%d}{r}{K * 1000:08d}")
    end = (d0 + pd.Timedelta(days=1)).strftime("%Y-%m-%d"); out = []
    for sch in ("cbbo-1m", "statistics"):
        for a in range(4):
            try:
                v = float(c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=syms, stype_in="raw_symbol", schema=sch, start=d, end=end)); break
            except Exception as ex:
                v = float("nan"); print("  retry", d, sch, str(ex)[:60], flush=True); time.sleep(15)
        out.append(f"{sch} ${v:.4f}")
    print(d, f"{len(syms)} symbols (SPX ~{S:.0f})", " | ".join(out), flush=True)
