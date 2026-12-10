"""Cycle 35 (design: CYCLE_LOG_0dte_v1.md, "Cycle 35 design"; committed to git BEFORE the first run). Pure market data, train2, free.
Cycle 34: on SPY's dip-buy signal days the other dipped names bounce 1.8 times as much as SPY in % - but their options cost more, because they
swing more. Question: measured against each name's OWN typical daily swing (what its option is priced on), is any vehicle better than SPY on
the same days?
Data: the Yahoo daily files of cycle 34 (~/mm/conf_v1/c34/data). Days: SPY's own dip-buy v2.0 signal days D (2006 - 25 Nov 2026).
z = (the name's move from D's close to the next close, minus its own average daily move) / (the sd of its last 20 daily moves up to D).
Baskets, all known at D's close, each compared with SPY's z on the same day (paired, one row a day):
  DIPPED-ALL     the non-SPY equity names that have their own v2.0 signal on D (average z)
  DIPPED-FUNDS   the same among QQQ DIA IWM SMH XLE XLF XLK          DIPPED-STOCKS  among AAPL AMZN GOOGL META MSFT NVDA TSLA
  ALL-14         all 14 equity names, signal or not
  TOP3-OVERSOLD  the 3 equity names with the lowest 2-day RSI sum on D
  each single name (information only: 14 comparisons)
Control: the same paired differences on every day that is NOT a SPY signal day (should be near zero).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle35_vehicle_on_spy_days_v1.py"""
import json, os, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, "mm", "conf_v1", "c34", "data"); sys.path.insert(0, f"{H}/fwdV")
import fwd_v20_tracker_v1 as trk  # noqa: E402

FUNDS = ["QQQ", "DIA", "IWM", "SMH", "XLE", "XLF", "XLK"]; STOCKS = ["AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]; EQ = FUNDS + STOCKS; END = "2026-11-25"
PER = (("2006-2015", "2006", "2015"), ("2016-2021", "2016", "2021"), ("2022-2026", "2022", "2026"))
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731
vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vmap = dict(zip(vx.date.astype(str).str[:10], vx.close)); rows = []
for t in ["SPY"] + EQ:
    px = pd.read_csv(os.path.join(DD, f"{t}_daily.csv")); px["date"] = px.date.astype(str).str[:10]; px = px[px.date <= END].reset_index(drop=True)
    dv = pd.read_csv(os.path.join(DD, f"{t}_div.csv")); vix = np.array([vmap.get(x, np.nan) for x in px.date.values], float)
    G = trk.signals(px, dv, vix); ac = G["ac"]; ret = (ac / sh(ac, 1) - 1) * 100; y = sh(ret, -1); vol = S(ret).rolling(20).std().to_numpy()      # the swing uses moves up to D only
    ok = np.isfinite(y) & np.isfinite(vol) & np.isfinite(vix) & (np.arange(G["n"]) >= 260) & (px.date.values >= "2006-01-01")
    T = pd.DataFrame(dict(date=px.date.values, tick=t, y=y, vol=vol, sig=BL(G["A"]) | BL(G["B"]) | BL(G["C"]), cum=G["cum"]))[ok]
    T["z"] = (T.y - T.y.mean()) / T.vol; T["ex"] = T.y - T.y.mean(); rows.append(T)
A = pd.concat(rows, ignore_index=True); Z = A.pivot(index="date", columns="tick", values="z"); SG = A.pivot(index="date", columns="tick", values="sig").fillna(False).astype(bool)
CU = A.pivot(index="date", columns="tick", values="cum"); EX = A.pivot(index="date", columns="tick", values="ex"); spy_days = SG.index[SG["SPY"] & Z["SPY"].notna()]


def st(d):
    """[days, mean, t] of a one-row-a-day series, overall, by period, and without its 2 best days"""
    d = d.dropna(); f = lambda q: [int(len(q)), None, None] if len(q) < 3 else [int(len(q)), round(float(q.mean()), 3), round(float(q.mean() / (q.std(ddof=1) / np.sqrt(len(q)))), 2)]   # noqa: E731
    return dict(all=f(d), without_2_best=f(d.drop(d.nlargest(2).index)) if len(d) > 4 else None, **{lab: f(d[(d.index.str[:4] >= a) & (d.index.str[:4] <= b)]) for lab, a, b in PER})


def baskets(days):
    z = Z.loc[days]; sg = SG.loc[days]; cu = CU.loc[days][EQ].where(z[EQ].notna()); out = {}
    out["DIPPED-ALL"] = z[EQ].where(sg[EQ]).mean(axis=1); out["DIPPED-FUNDS"] = z[FUNDS].where(sg[FUNDS]).mean(axis=1); out["DIPPED-STOCKS"] = z[STOCKS].where(sg[STOCKS]).mean(axis=1)
    out["ALL-14"] = z[EQ].mean(axis=1); rk = cu.rank(axis=1, method="first"); out["TOP3-OVERSOLD"] = z[EQ].where(rk <= 3).mean(axis=1)
    for t in EQ: out[t] = z[t]
    return out, z["SPY"]


res = dict(spy_signal_days=int(len(spy_days)), spy_z=st(Z.loc[spy_days, "SPY"]), spy_pct=st(EX.loc[spy_days, "SPY"]))
B, zs = baskets(spy_days); other = Z.index.difference(spy_days); Bc, zc = baskets(other)
print("SPY on its own signal days: z", res["spy_z"]["all"], "| % move", res["spy_pct"]["all"], flush=True)
for nm in B:
    res[nm] = dict(z_on_spy_signal_days=st(B[nm])["all"], paired_minus_spy=st(B[nm] - zs), control_paired_minus_spy_on_other_days=st(Bc[nm] - zc)["all"])
    print(nm, res[nm], flush=True)
pre = ["DIPPED-ALL", "DIPPED-FUNDS", "DIPPED-STOCKS", "ALL-14", "TOP3-OVERSOLD"]; okp = lambda v: v is not None and v[1] is not None and v[1] > 0     # noqa: E731
res["verdict"] = {nm: ("VEHICLE" if okp(res[nm]["paired_minus_spy"]["all"]) and res[nm]["paired_minus_spy"]["all"][2] >= 2.5 and okp(res[nm]["paired_minus_spy"]["2016-2021"])
                       and okp(res[nm]["paired_minus_spy"]["2022-2026"]) and okp(res[nm]["paired_minus_spy"]["without_2_best"]) else "no better than SPY") for nm in pre}
res["single names with paired t >= 3.5 (information)"] = [t for t in EQ if (res[t]["paired_minus_spy"]["all"][2] or 0) >= 3.5]
print(res["verdict"], res["single names with paired t >= 3.5 (information)"]); json.dump(res, open(os.path.join(HERE, "cycle35_results_v1.json"), "w"), indent=1)
