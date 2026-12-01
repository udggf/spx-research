"""Cycle 8 packer: ONE data file for Colab (market data only; no owner trades, no strategy).
Q   [days, 23401, 4] float32 : SPY best bid, ask, bid size, ask size at every second 09:30:00..16:00:00 New York (forward-filled)
C   [days, 346, F]  float32  : the confluence inputs (trend / TA / pattern / levels / Nison / MA-EMA / Crabel) at each decision minute 09:45..15:30
dates, feat names. Source: the owner's Databento 1-second SPY quotes, 3 Nov 2025 - 30 Oct 2026.   py -3.14 -X utf8 cycle8_pack.py"""
import os, json, numpy as np, pandas as pd, pyarrow as pa, pyarrow.csv as pcsv
AN = os.path.dirname(os.path.abspath(__file__)); DB = r"D:\0dte\databento"; OUT = os.path.join(AN, "colab_cycle8"); os.makedirs(OUT, exist_ok=True)
F1 = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet")); F2 = pd.read_parquet(os.path.join(AN, "confluence_v2_bookfeats.parquet"))
F = F1[(F1.date >= "2025-11-03") & (F1.date <= "2026-10-30")].drop(columns=["y_call", "y_put"]).merge(F2, on=["date", "e"])
blk = json.load(open(os.path.join(AN, "confluence_v1_blocks.json"))); blk.update(json.load(open(os.path.join(AN, "confluence_v2_bookblocks.json"))))
feats = [f for f in blk if f in F.columns]; days = sorted(F.date.unique()); Q = []; C = []; keep = []
for d in days:
    fn = f"equs-mini-{d.replace('-', '')}.bbo-1s.csv.zst"; p = next((os.path.join(DB, s, fn) for s in ("20251101/spy", "spy") if os.path.exists(os.path.join(DB, s, fn))), None)
    if p is None:
        continue
    t = pcsv.read_csv(pa.input_stream(p, compression="zstd"), convert_options=pcsv.ConvertOptions(include_columns=["ts_recv", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"])).to_pandas()
    ts = pd.to_datetime(t.ts_recv, utc=True).dt.tz_convert("America/New_York"); t["s"] = ts.dt.hour * 3600 + ts.dt.minute * 60 + ts.dt.second
    t = t[(t.s >= 34200 - 600) & (t.s <= 57600)].dropna(subset=["bid_px_00", "ask_px_00"]).drop_duplicates("s", keep="last").set_index("s")
    g = t[["bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"]].reindex(range(34200 - 600, 57601)).ffill().loc[34200:57600]
    if g.isna().any().any() or len(t) < 15000:
        print("skip", d, len(t)); continue
    c = F[F.date == d].set_index("e")[feats].reindex(range(585, 931))
    Q.append(g.to_numpy(np.float32)); C.append(np.nan_to_num(c.to_numpy(np.float32), nan=0.0, posinf=0.0, neginf=0.0)); keep.append(d)
Q = np.stack(Q); C = np.stack(C); P = F.set_index(["date", "e"]).P_est
PE = np.stack([P.loc[d].reindex(range(585, 931)).to_numpy(np.float32) for d in keep])
np.savez_compressed(os.path.join(OUT, "cycle8_data.npz"), Q=Q, C=C, P_est=PE, dates=np.array(keep), feats=np.array(feats))
print("days", len(keep), keep[0], keep[-1], "| Q", Q.shape, "C", C.shape, "| file MB", round(os.path.getsize(os.path.join(OUT, "cycle8_data.npz")) / 1e6, 1))
print("spread median (cents):", round(float(np.median(Q[:, :, 1] - Q[:, :, 0]) * 100), 2), "| crossed share:", float((Q[:, :, 1] < Q[:, :, 0]).mean()))
