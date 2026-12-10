#!/usr/bin/env python3
"""DESIGN_2026-12-06_quote-path-table_v1.md (+ Amendment 1, after the table review and the module-1 review): per signal, the same-day option book (3 strikes around
the money, the signal's right) for EVERY minute from the signal to the session's last book (15:59, or 12:59 on a 13:00 close), at real bid / ask.
cbbo-1m: the book at the END of each minute = ts_recv on whole minutes (asserted). Each row carries the age of the book used (minutes, up to 15) and quality flags,
so a missing book is never mistaken for a zero bid. SPY bars END-labelled. No result is judged here. Writes qpath/qpath_v2.parquet, qpath/qpath_signals_v2.csv."""
import os, sys, glob, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "qpath"); os.makedirs(OUT, exist_ok=True); QDIR = os.path.join(L.MM, "in", "opra_0dte"); P = lambda *a: print(*a, flush=True); T0 = time.time()  # noqa: E731
V = os.path.join(HERE, "v33_out"); MAXAGE = 15
S = []
for nm, f, lo, hi in (("push", os.path.join(V, "v33c5_trades.csv"), 20160101, 20181119), ("push", os.path.join(V, "v33p2_trades.csv"), 20181220, 20201222),
                      ("push", os.path.join(V, "v33s0_baseline_trades.csv"), 20220110, 20231229), ("v2", os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv"), 20220110, 20231229)):
    x = pd.read_csv(f); x = x[(x["date"] >= lo) & (x["date"] <= hi)][["date", "tm", "action"]].copy(); x["set"] = nm; S.append(x)
S = pd.concat(S, ignore_index=True); S = S[HO.keep(S["date"].to_numpy())]; HO.refuse(S["date"].to_numpy(), "qpath signals"); assert S["action"].isin([1, 5]).all()
S["right"] = np.where(S["action"] == 1, "C", "P"); S = S.drop_duplicates(["set", "date", "tm"]).sort_values(["date", "tm"]).reset_index(drop=True); S["sid"] = np.arange(len(S))
# SPY closes (review 4, 7): panel (converted, END-labelled) before 20 Nov 2018; moomoo 2018-11..2020-12 and 2022-01..2023-12 (no 2021 file is opened)
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120) & (old["m"] >= 571) & (old["m"] <= 960)][["di", "m", "close"]]
mo = pd.concat([L.load_rth("SPY", cols=("close",), first=a, last=b) for a, b in (("2018-11", "2020-12"), ("2022-01", "2023-12"))], ignore_index=True)
mo["di"] = L.date_int(mo["date"]); mo = mo[HO.keep(mo["di"].to_numpy()) & (mo["di"] >= 20181120)][["di", "m", "close"]]
SP = pd.concat([old, mo], ignore_index=True).drop_duplicates(["di", "m"]); HO.refuse(SP["di"].to_numpy(), "qpath bars")
DAYS = np.array(sorted(SP["di"].unique())); DI = {int(d): i for i, d in enumerate(DAYS)}
SPM = pd.DataFrame(SP.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)).ffill(axis=1).to_numpy()   # review 8: carried within the day
LASTM = {int(d): int(g["m"].max()) for d, g in SP.groupby("di")}                                                   # review 5: the session's last bar (960, or 780 on a 13:00 close)


def quotes(d):
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "qpath quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]
    ny = q["ts_recv"].dt.tz_convert("America/New_York"); assert ((ny.dt.second == 0) & (ny.dt.microsecond == 0) & (ny.dt.nanosecond == 0)).all(), "ts_recv not on whole minutes"   # review 6
    q["right"] = body.str[6].to_numpy(); q["K"] = body.str[7:].astype(float).to_numpy() / 1000.0; q["qm"] = (ny.dt.hour * 60 + ny.dt.minute).astype(int).to_numpy()
    q = q[["right", "K", "qm", "bid_px_00", "ask_px_00"]].rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"}); assert not q.duplicated(["right", "K", "qm"]).any()
    return q.sort_values(["right", "K", "qm"], kind="stable")


rows, meta = [], []
for d, g in S.groupby("date"):
    q = quotes(int(d)); i = DI.get(int(d), -1); last_m = LASTM.get(int(d), -1); cap = last_m - 1                    # the last book of the session: end of 15:59 (or 12:59)
    for r in g.itertuples():
        m0 = int(r.tm); spy0 = SPM[i, m0 - 571] if i >= 0 else np.nan
        rec = dict(sid=r.sid, set=r.set, date=int(d), tm=m0, right=r.right, has_file=q is not None, spy0=spy0, last_m=last_m, K0=np.nan, reason="")
        if q is None: rec["reason"] = "no same-day quote file"
        elif not np.isfinite(spy0): rec["reason"] = "no SPY bar"
        else:
            qq = q[q["right"] == r.right]; ks = np.sort(qq.loc[(qq["qm"] <= m0) & (qq["qm"] >= m0 - 3) & (qq["ask"] > 0), "K"].unique())   # review 3: ask > 0
            if not len(ks): rec["reason"] = "no strike quoted with an ask in the 3 minutes up to the signal"
            else:
                i0 = int(np.argmin(np.abs(ks - spy0))); rec["K0"] = float(ks[i0])
                for off in (-1, 0, 1):
                    if not 0 <= i0 + off < len(ks): continue
                    K = float(ks[i0 + off]); c = qq[qq["K"] == K]; qms = c["qm"].to_numpy(); bids = c["bid"].to_numpy(float); asks = c["ask"].to_numpy(float)
                    mny = (spy0 - K) / spy0 * (1.0 if r.right == "C" else -1.0)                                     # review 9: > 0 = in the money for this right
                    for mm in range(m0, cap + 1):
                        j = np.searchsorted(qms, mm, side="right") - 1; age = mm - qms[j] if j >= 0 else 999
                        if j < 0 or age > MAXAGE: bid = ask = np.nan; age = -1                                       # no book within 15 minutes
                        else: bid, ask = bids[j], asks[j]
                        spy = SPM[i, mm - 571] if mm <= 960 else np.nan
                        rows.append((r.sid, mm - m0, off, K, mny, bid, ask, age, spy))
        meta.append(rec)
M = pd.DataFrame(meta); M.to_csv(os.path.join(OUT, "qpath_signals_v2.csv"), index=False)
Q = pd.DataFrame(rows, columns=["sid", "k", "off", "K", "mny", "bid", "ask", "age", "spy"])
Q["has_book"] = Q["age"] >= 0; Q["no_ask"] = Q["has_book"] & ~(Q["ask"] > 0); Q["crossed"] = Q["has_book"] & (Q["bid"] > Q["ask"])               # review 1, 2
Q["valid"] = Q["has_book"] & ~Q["no_ask"] & ~Q["crossed"]
Q.to_parquet(os.path.join(OUT, "qpath_v2.parquet"), index=False)
P("[qpath v2] signals %d %s; reasons %s; rows %d; book within 15 min %.2f%%, fresh (age 0) %.2f%%, no ask %d, crossed %d; max k %d [%.0fs]" % (
  len(M), M["set"].value_counts().to_dict(), M["reason"].value_counts().to_dict(), len(Q), 100 * float(Q["has_book"].mean()), 100 * float((Q["age"] == 0).mean()),
  int(Q["no_ask"].sum()), int(Q["crossed"].sum()), int(Q["k"].max()), time.time() - T0))
