#!/usr/bin/env python3
"""DESIGN_2026-12-06_quote-path-table_v1.md: per signal, the same-day option book (3 strikes around the money, the signal's right) minute by minute for 60
minutes after the decision, at real bid / ask (cbbo-1m, book at the end of each minute = ts_recv). SPY bars END-labelled. No result is judged here."""
import os, sys, glob, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "qpath"); os.makedirs(OUT, exist_ok=True); QDIR = os.path.join(L.MM, "in", "opra_0dte"); P = lambda *a: print(*a, flush=True); T0 = time.time()  # noqa: E731
V = os.path.join(HERE, "v33_out")
S = []
for nm, f, lo, hi in (("push", os.path.join(V, "v33c5_trades.csv"), 20160101, 20181119), ("push", os.path.join(V, "v33p2_trades.csv"), 20181220, 20201222),
                      ("push", os.path.join(V, "v33s0_baseline_trades.csv"), 20220110, 20231229), ("v2", os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv"), 20220110, 20231229)):
    x = pd.read_csv(f); x = x[(x["date"] >= lo) & (x["date"] <= hi)][["date", "tm", "action"]].copy(); x["set"] = nm; S.append(x)
S = pd.concat(S, ignore_index=True); S = S[HO.keep(S["date"].to_numpy())]; HO.refuse(S["date"].to_numpy(), "qpath signals")
S["right"] = np.where(S["action"] == 1, "C", "P"); S = S.drop_duplicates(["set", "date", "tm"]).sort_values(["date", "tm"]).reset_index(drop=True); S["sid"] = np.arange(len(S))
# SPY closes: panel (converted, END-labelled) before 20 Nov 2018, moomoo after
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120)][["di", "m", "close"]]
mo = L.load_rth("SPY", cols=("close",), first="2018-11", last="2023-12"); mo["di"] = L.date_int(mo["date"]); mo = mo[HO.keep(mo["di"].to_numpy()) & (mo["di"] >= 20181120)][["di", "m", "close"]]
SP = pd.concat([old, mo], ignore_index=True); HO.refuse(SP["di"].to_numpy(), "qpath bars"); SPC = SP.set_index(["di", "m"])["close"]


def quotes(d):
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "qpath quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]
    q["right"] = body.str[6].to_numpy(); q["K"] = body.str[7:].astype(float).to_numpy() / 1000.0
    ny = q["ts_recv"].dt.tz_convert("America/New_York"); q["qm"] = (ny.dt.hour * 60 + ny.dt.minute).astype(int).to_numpy()
    return q[["right", "K", "qm", "bid_px_00", "ask_px_00"]].rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})


rows, meta = [], []
for d, g in S.groupby("date"):
    q = quotes(int(d))
    for r in g.itertuples():
        m0 = int(r.tm); spy0 = SPC.get((int(d), m0), np.nan); rec = dict(sid=r.sid, set=r.set, date=int(d), tm=m0, right=r.right, has_file=q is not None, spy0=spy0, K0=np.nan)
        if q is not None and np.isfinite(spy0):
            qq = q[q["right"] == r.right]; ks = np.sort(qq.loc[(qq["qm"] <= m0) & (qq["qm"] >= m0 - 3), "K"].unique())
            if len(ks):
                i0 = int(np.argmin(np.abs(ks - spy0))); rec["K0"] = float(ks[i0])
                for off in (-1, 0, 1):
                    if not 0 <= i0 + off < len(ks): continue
                    c = qq[qq["K"] == ks[i0 + off]].sort_values("qm"); qms = c["qm"].to_numpy()
                    for k in range(0, 61):
                        mm = m0 + k
                        if mm > 959: break
                        j = np.searchsorted(qms, mm, side="right") - 1
                        if j < 0 or qms[j] < mm - 3: bid = ask = np.nan
                        else: bid, ask = float(c["bid"].iloc[j]), float(c["ask"].iloc[j])
                        rows.append((r.sid, k, off, float(ks[i0 + off]), bid, ask, SPC.get((int(d), mm), np.nan)))
        meta.append(rec)
M = pd.DataFrame(meta); M.to_csv(os.path.join(OUT, "qpath_signals_v1.csv"), index=False)
Q = pd.DataFrame(rows, columns=["sid", "k", "off", "K", "bid", "ask", "spy"]); Q.to_parquet(os.path.join(OUT, "qpath_v1.parquet"), index=False)
P("[qpath] signals %d (%s); with a same-day quote file %d; with a strike %d; path rows %d; book present %.1f%% [%.0fs]" % (
  len(M), M["set"].value_counts().to_dict(), int(M["has_file"].sum()), int(M["K0"].notna().sum()), len(Q), 100 * float(Q["ask"].notna().mean()), time.time() - T0))
