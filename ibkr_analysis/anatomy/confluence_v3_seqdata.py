"""Cycle 3 (owner: "transformer sequence where possible"): sequence data for the GPU model. Market data only.
Per-bar channels on 1m / 5m / 15m (TA + trend + candle + Nison formations + MA / EMA), a context vector per decision minute, and option-like labels
(Bachelier ATM option on SPY moves: real gamma and time decay; quick exit +8 / -11 / 15 min and run exit -15 stop / 60 min; before the spread).
  py -3.14 -X utf8 confluence_v3_seqdata.py  ->  conf_v3_seq/*.npy + meta.parquet"""
import os, json, math, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AN, "conf_v3_seq"); os.makedirs(OUT, exist_ok=True)
G = {"__file__": os.path.join(AN, "x.py"), "os": os, "np": np, "pd": pd, "json": json}
b1 = open(os.path.join(AN, "confluence_v1_build.py"), encoding="utf8").read()
exec(b1.split('"""', 2)[2].split("K1, F1, R1 = tf_table(1)")[0], G)                       # S, days, helpers, tf_table
b2 = open(os.path.join(AN, "confluence_v2_bookfeats.py"), encoding="utf8").read()
exec("sh = lambda x, k=1: pd.Series(x).shift(k).to_numpy()\nsma = lambda x, n: pd.Series(x).rolling(n, min_periods=n).mean().to_numpy()\n"
     "rmax = lambda x, n: pd.Series(np.asarray(x, float)).rolling(n, min_periods=1).max().to_numpy()\n" + "def patterns" + b2.split("def patterns", 1)[1].split("def table(w):")[0], G)
S, tf_table, patterns, ma_ema = G["S"], G["tf_table"], G["patterns"], G["ma_ema"]
TAK = ("bb", "rsi", "n0m", "n0s", "n0l", "macd", "stack", "de20", "de60", "body", "uw", "lw", "rgrel", "slope", "vsurge", "dbb3")
q = S.di.to_numpy(np.int64) * 1000 + (S.m.to_numpy(np.int64) + 1); chan = None; IDX = {}
for w, tag in ((1, "1m"), (5, "5m"), (15, "15m")):
    K, F, R = tf_table(w); Pt = patterns(R["o"], R["h"], R["l"], R["c"]); Mt = ma_ema(R["o"], R["h"], R["l"], R["c"])
    cols = [R["o"], R["h"], R["l"], R["c"], R["atr"]] + [F[k] for k in TAK] + [Pt[k] for k in Pt] + [Mt[k] for k in Mt] + [((K % 1000) - 570) / 390.0]
    X = np.nan_to_num(np.stack(cols, 1).astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0); np.save(os.path.join(OUT, f"X_{tag}.npy"), X)
    chan = ["o", "h", "l", "c", "atr"] + list(TAK) + ["N_" + k for k in Pt] + ["M_" + k for k in Mt] + ["tod"]
    IDX[tag] = np.searchsorted(K, q, side="right") - 1; print(tag, X.shape, flush=True)
di = S.di.to_numpy(); m = S.m.to_numpy(); e = m + 1; c = S.c.to_numpy(float)
F1 = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet")); F2 = pd.read_parquet(os.path.join(AN, "confluence_v2_bookfeats.parquet"))
keep = np.zeros(len(S), bool); pos = pd.Series(np.arange(len(S)), index=pd.MultiIndex.from_arrays([S.date.values, e]))
rows = pos.reindex(pd.MultiIndex.from_arrays([F1.date.values, F1.e.values.astype(int)])).to_numpy(); assert not np.isnan(rows).any(); rows = rows.astype(np.int64)
ctx_cols = [k for k in F1.columns if k.startswith(("T_D_", "T_4h_", "T_agree", "L_"))] + [k for k in F2.columns if k.startswith(("N_D_", "M_D_", "C_D_"))]
CTX = np.nan_to_num(np.concatenate([F1[[k for k in ctx_cols if k in F1.columns]].to_numpy(np.float32), F2[[k for k in ctx_cols if k in F2.columns]].to_numpy(np.float32)], 1), nan=0.0)
np.save(os.path.join(OUT, "ctx.npy"), CTX)
for tag in IDX: np.save(os.path.join(OUT, f"idx_{tag}.npy"), IDX[tag][rows].astype(np.int64))
# ---- Bachelier option labels
erf = np.vectorize(math.erf); P = F1.P_est.to_numpy(float); rem = np.maximum(960 - F1.e.to_numpy(float), 5); s0 = P / 0.398942; c0 = c[rows]; n = len(rows)
def path(j):
    r = rows + j; ok = (r < len(S)); rr = np.minimum(r, len(S) - 1); ok &= (di[rr] == di[rows])
    dS = c[rr] - c0; sig = s0 * np.sqrt(np.maximum((rem - j) / rem, 1e-4)); d = dS / sig
    Vc = sig * (np.exp(-0.5 * d * d) / 2.5066283 + d * 0.5 * (1 + erf(d / 1.41421356))); Vp = Vc - dS
    return ok, (Vc / P - 1) * 100, (Vp / P - 1) * 100
Y = {k: np.full(n, np.nan) for k in ("cq", "pq", "cr", "pr")}; done = {k: np.zeros(n, bool) for k in Y}; last = {k: np.zeros(n) for k in Y}
mv60 = np.zeros(n)
for j in range(1, 61):
    ok, rc, rp = path(j); mv60 = np.where(ok, np.maximum(mv60, np.abs(c[np.minimum(rows + j, len(S) - 1)] - c0) / s0), mv60)
    for k, r, tp, sl, hold in (("cq", rc, 8, -11, 15), ("pq", rp, 8, -11, 15), ("cr", rc, None, -15, 60), ("pr", rp, None, -15, 60)):
        live = ok & ~done[k] & (j <= hold); last[k] = np.where(live, r, last[k])
        hit = live & (((r >= tp) if tp is not None else False) | (r <= sl) | (j == hold)); Y[k][hit] = r[hit]; done[k] |= hit
    if j % 20 == 0: print("label step", j, flush=True)
LAB = np.stack([np.clip(np.where(done[k], Y[k], last[k]), -60, 150) for k in ("cq", "pq", "cr", "pr")] + [np.clip(mv60, 0, 6)], 1).astype(np.float32)
np.save(os.path.join(OUT, "labels.npy"), LAB); F1[["date", "e", "c", "P_est"]].to_parquet(os.path.join(OUT, "meta.parquet"), index=False)
json.dump(dict(chan=chan, ctx=ctx_cols, labels=["cq", "pq", "cr", "pr", "mv60"]), open(os.path.join(OUT, "cols.json"), "w"))
print(f"rows {n:,} | channels {len(chan)} | ctx {CTX.shape[1]} | label means cq {LAB[:,0].mean():+.2f} pq {LAB[:,1].mean():+.2f} cr {LAB[:,2].mean():+.2f} pr {LAB[:,3].mean():+.2f} (before spread)")
