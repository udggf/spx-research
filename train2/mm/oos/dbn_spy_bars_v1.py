"""Final OOS data (PREREG_2026-11-26_toolkit-prune_v1.md): SPY regular-hours 1-minute bars from the owner's Databento EQUS.MINI bbo-1s quotes,
3 Nov 2025 .. 29 Oct 2026. Midpoint bars; DATA ONLY (no returns, no signals). Bar `minute` m covers quotes stamped in (m:00, m+1:00] New York,
so minute 570 closes on the 09:31:00 quote (lockbox convention: 570 = the 09:30-09:31 bar).
usage: python -I dbn_spy_bars_v1.py <raw root> <out dir>"""
import sys, os, glob, subprocess, io
import numpy as np, pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
files = sorted(glob.glob(os.path.join(ROOT, "raw", "20251101", "spy", "*.bbo-1s.csv.zst")) + glob.glob(os.path.join(ROOT, "raw", "spy", "*.bbo-1s.csv.zst")))
rows, qa = [], []
for fp in files:
    raw = subprocess.run(["zstdcat", fp], capture_output=True, check=True).stdout
    q = pd.read_csv(io.BytesIO(raw), usecols=["ts_recv", "bid_px_00", "ask_px_00"])
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York")
    q = q.assign(t=t.dt.tz_localize(None)).dropna(subset=["bid_px_00", "ask_px_00"])
    q = q[(q.ask_px_00 > q.bid_px_00) & (q.bid_px_00 > 0)]
    sec = (q.t - q.t.dt.normalize()).dt.total_seconds().values
    m = np.ceil(sec / 60.0).astype(int) - 1  # (m:00, m+1:00] -> m
    q = q.assign(minute=m)[(m >= 570) & (m <= 959)]
    if q.empty:
        qa.append(dict(file=os.path.basename(fp), date=None, minutes=0)); continue
    q = q.assign(mid=(q.bid_px_00 + q.ask_px_00) / 2, spr=q.ask_px_00 - q.bid_px_00)
    d = q.t.dt.strftime("%Y-%m-%d").iloc[0]
    g = q.groupby("minute")
    b = pd.DataFrame(dict(M_open=g.mid.first(), M_high=g.mid.max(), M_low=g.mid.min(), M_close=g.mid.last(), bid_close=g.bid_px_00.last(),
                          ask_close=g.ask_px_00.last(), spread_med=g.spr.median(), n_quotes=g.mid.size())).reset_index()
    b.insert(0, "date", d); rows.append(b)
    qa.append(dict(file=os.path.basename(fp), date=d, minutes=int(len(b)), first=int(b.minute.min()), last=int(b.minute.max()),
                   spread_med=float(b.spread_med.median()), wide_minutes=int((b.spread_med > 0.05).sum())))
    print(d, len(b), flush=True)
A = pd.concat(rows, ignore_index=True)
for y, g in A.groupby(A.date.str[:4]):
    g.to_parquet(os.path.join(OUT, f"{y}.parquet"), index=False)
pd.DataFrame(qa).to_csv(os.path.join(OUT, "qa_days.csv"), index=False)
print("done", A.date.nunique(), "days", len(A), "rows")
