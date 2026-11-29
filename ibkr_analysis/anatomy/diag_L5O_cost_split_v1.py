"""DIAGNOSTIC (not a test, no model fitted): where does the loss of the L5-O v1 single-option trades come from?

Splits each trade's return per $ at risk (the ask paid) into three parts that add up exactly:
  gross  = (mid at exit - mid at entry) / ask at entry      the price move itself, no costs
  spread = ((ask - mid) at entry + (mid - bid) at exit) / ask at entry
  comm   = 2 * $0.007 a share / ask at entry
  net    = gross - spread - comm                            what v1 scored

Reads only v1's own decision rows and out-of-sample predictions (2016-2023). Usage: python -I diag_L5O_cost_split_v1.py ~/mm
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]
OPTD = f"{MM}/in/opra_0dte"
OUT = f"{MM}/out/L5O"
NS = 392; COMM = 0.007; MINPX = 0.05; LAT = 1
INST = {"C0": (0, 0), "C1": (0, 1), "C2": (0, 2), "P0": (1, 0), "P1": (1, -1), "P2": (1, -2)}
HOLDS = (15, 30, 60, 120)
P = lambda *a: print(*a, flush=True)  # noqa: E731


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32)
        arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32)
        out[nm] = arr
    return out


def ok_q(b, a):
    return np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0


oos = pd.read_parquet(f"{OUT}/L5O_oos_v1.parquet")
rows = oos[["date", "minute", "k0"]].copy()
pcols = {c[2:]: c for c in oos.columns if c.startswith("p_")}
trA = pd.read_csv(f"{OUT}/L5O_trades_singles_policyA_v1.csv")
trB = pd.read_csv(f"{OUT}/L5O_trades_singles_policyB_v1.csv")
want = {}
for nm, T in (("A", trA), ("B", trB)):
    for r_ in T.itertuples(index=False):
        want.setdefault((r_.date, int(r_.minute), r_.inst), []).append((nm, int(r_.minutes), float(r_.r), r_.head))

rec = []      # every-time trades: row, inst, hold, ask_e, bid_e, ask_x, bid_x
pol = []      # policy trades
for date, g in rows.groupby("date", sort=True):
    st = load_day(date)
    if st is None:
        continue
    K, B, A = st["K"], st["B"], st["A"]
    for i, minute, k0 in zip(g.index.values, g.minute.values.astype(int), g.k0.values.astype(int)):
        e = minute + 1 - 570 + LAT
        if e >= NS:
            continue
        for inst, (ty, off) in INST.items():
            j = int(np.searchsorted(K, k0 + off))
            if j >= len(K) or K[j] != k0 + off:
                continue
            b, a = B[ty, j], A[ty, j]
            if not ok_q(b[e], a[e]) or a[e] < MINPX:
                continue
            for h in HOLDS:
                x = e + h
                if x < NS and ok_q(b[x], a[x]):
                    rec.append((i, inst, h, float(a[e]), float(b[e]), float(a[x]), float(b[x])))
            for nm, k, r_csv, head in want.get((date, minute, inst), ()):
                x = e + k
                if x < NS and ok_q(b[x], a[x]):
                    pol.append((nm, date, head, k, r_csv, float(a[e]), float(b[e]), float(a[x]), float(b[x])))


def split(D):
    D = D.copy()
    me = (D.ask_e + D.bid_e) / 2; mx = (D.ask_x + D.bid_x) / 2
    D["gross"] = (mx - me) / D.ask_e
    D["spread"] = ((D.ask_e - me) + (mx - D.bid_x)) / D.ask_e
    D["comm"] = 2 * COMM / D.ask_e
    D["net"] = D.gross - D.spread - D.comm
    D["usd_gross"] = (mx - me) * 100; D["usd_spread"] = ((D.ask_e - me) + (mx - D.bid_x)) * 100; D["usd_comm"] = 2 * COMM * 100
    return D


E = split(pd.DataFrame(rec, columns=["row", "inst", "hold", "ask_e", "bid_e", "ask_x", "bid_x"]))
E["year"] = oos.date.values[E.row.values].astype(str); E["year"] = E.year.str[:4]
E["minute"] = oos.minute.values[E.row.values]
res = {}
P("TAKE EVERY TIME - mean per trade, share of the money at risk (ask paid); net = gross - spread - commission")
t1 = E.groupby(["inst", "hold"])[["gross", "spread", "comm", "net", "ask_e"]].mean().round(4)
t1["n"] = E.groupby(["inst", "hold"]).size()
P(t1.to_string())
res["every_time"] = {f"{k[0]}_H{k[1]}": {c: float(v[c]) for c in t1.columns} for k, v in t1.iterrows()}
P("\nTAKE EVERY TIME - $ a one-contract trade")
P(E.groupby(["inst", "hold"])[["usd_gross", "usd_spread", "usd_comm"]].mean().round(2).to_string())
P("\nTAKE EVERY TIME - gross (mid to mid) by year, 30-minute hold")
P(E[E.hold == 30].pivot_table(index="inst", columns="year", values="gross", aggfunc="mean").round(3).to_string())
P("\nTAKE EVERY TIME - gross and net by decision hour, 30-minute hold, at the money")
E["hour"] = E.minute // 60
P(E[(E.hold == 30) & E.inst.isin(["C0", "P0"])].groupby(["inst", "hour"])[["gross", "spread", "comm", "net"]].mean().round(4).to_string())

# the model's top fifth by out-of-sample probability, per year, each time-exit single head
P("\nMODEL'S TOP FIFTH (by out-of-sample probability, per year) - time-exit single heads")
out = []
for inst in INST:
    for h in HOLDS:
        hd = f"{inst}_H{h}_T"
        if hd not in pcols:
            continue
        D = E[(E.inst == inst) & (E.hold == h)].copy()
        D["p"] = oos[pcols[hd]].values[D.row.values]
        D = D[np.isfinite(D.p)]
        top = D.groupby("year").p.transform(lambda s: s >= s.quantile(0.8))
        bot = D.groupby("year").p.transform(lambda s: s <= s.quantile(0.2))
        T_, B_ = D[top], D[bot]
        out.append(dict(head=hd, n_top=len(T_), top_gross=T_.gross.mean(), top_spread=T_.spread.mean(), top_comm=T_.comm.mean(), top_net=T_.net.mean(),
                        all_gross=D.gross.mean(), all_net=D.net.mean(), bottom_gross=B_.gross.mean(), bottom_net=B_.net.mean(),
                        top_gross_pos_years=int((T_.groupby("year").gross.mean() > 0).sum()), top_ask=T_.ask_e.mean(), all_ask=D.ask_e.mean()))
TF = pd.DataFrame(out).set_index("head")
P(TF.round(4).to_string())
res["top_fifth"] = json.loads(TF.round(5).to_json(orient="index"))

# the policies' own trades
Pp = split(pd.DataFrame(pol, columns=["policy", "date", "head", "minutes", "r_csv", "ask_e", "bid_e", "ask_x", "bid_x"]))
Pp["year"] = Pp.date.str[:4]
P("\nPOLICY TRADES (singles) - check and split")
for nm, T in (("A", trA), ("B", trB)):
    D = Pp[Pp.policy == nm]
    P(f"policy {nm}: {len(D)} of {len(T)} trades rebuilt; largest |net - recorded r| = {float((D.net - D.r_csv).abs().max()):.5f}")
    P(f"  mean per trade: gross {D.gross.mean():+.4f}  spread {D.spread.mean():.4f}  commission {D.comm.mean():.4f}  net {D.net.mean():+.4f}"
      f" | $ a trade: gross {D.usd_gross.mean():+.2f}  spread {D.usd_spread.mean():.2f}  commission {D.usd_comm.mean():.2f} | mean ask {D.ask_e.mean():.3f}")
    by = D.groupby("year")[["gross", "net"]].mean().round(4)
    P("  by year (gross, net): " + "; ".join(f"{y} {v.gross:+.3f} / {v.net:+.3f}" for y, v in by.iterrows()))
    res[f"policy_{nm}"] = dict(n=int(len(D)), gross=float(D.gross.mean()), spread=float(D.spread.mean()), comm=float(D.comm.mean()), net=float(D.net.mean()),
                               gross_positive_years=int((by.gross > 0).sum()), mean_ask=float(D.ask_e.mean()))
json.dump(res, open(f"{OUT}/L5O_diag_cost_split_v1.json", "w"), indent=1)
P("\nwritten", f"{OUT}/L5O_diag_cost_split_v1.json")
