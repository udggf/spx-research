#!/usr/bin/env python3
"""PREREG_2026-12-09_gamma-gate-money-test_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore gmt_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1
RES = os.path.join(HERE, "gmt_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build"); OQ = os.path.expanduser("~/mm/in/opra_0dte")
TRAIN = ["2016", "2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]


def signals(D):
    """The rb2 rule, unchanged: returns list of (date, T, side, close)."""
    vix = {}
    for y in R1.YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["date"] = b.date.astype(str).str[:10]; b["v"] = v.L4_vix_prev.values; b = b[HO.keep(b.date.str.replace("-", "").astype(np.int64).to_numpy())]
        vix.update(b.dropna().groupby("date").v.first().to_dict())
    G = pd.read_csv(os.path.expanduser("~/mm/in/squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); G["di"] = G.date.str.replace("-", "").astype(np.int64)
    G = G[HO.keep(G.di.to_numpy())].sort_values("date").reset_index(drop=True); gd = G.date.to_numpy(); gv = G.gex.to_numpy(float)
    dv, lr = {}, {}
    for day in D:
        a = day["a"]; dv[day["date"]] = float(np.nansum(a[4] * a[3])); last = a[3][np.isfinite(a[3])][-1]
        lr[day["date"]] = float(np.log(last / day["pc"])) if np.isfinite(day["pc"]) else np.nan
    dates = [d["date"] for d in D]; gn_hist = []; out = []
    for j, day in enumerate(D):
        d = day["date"]; a = day["a"]; last_dec = 750 if day["half"] else 930
        prev = dates[max(0, j - 20):j]; adv = np.mean([dv[x] for x in prev]) if len(prev) == 20 else np.nan
        k = np.searchsorted(gd, d) - 1; gex = gv[k] if k >= 0 else np.nan
        gn = gex / adv if np.isfinite(adv) and adv > 0 else np.nan
        med = np.median(gn_hist[-126:]) if len([x for x in gn_hist[-126:] if np.isfinite(x)]) == 126 else np.nan
        rets = [lr[x] for x in prev if np.isfinite(lr[x])]; rv = np.std(rets, ddof=1) * np.sqrt(252) if len(rets) == 20 else np.nan
        v = vix.get(d, np.nan); sh = min(v / 100, 1.15 * rv) / np.sqrt(252) if np.isfinite(v) and np.isfinite(rv) else np.nan
        A = np.isfinite(gn) and np.isfinite(med) and gn <= med
        for T in range(630, last_dec + 1, 60):
            c = R1.close_at(a, T)
            if A and np.isfinite(sh) and np.isfinite(c) and np.isfinite(day["pc"]):
                f = 0.5 + 0.5 * (T - 570) / 390; mv = c / day["pc"] - 1
                if abs(mv) >= 0.75 * np.sqrt(f) * sh and mv != 0: out.append((d, T, 1 if mv > 0 else -1, float(c), day["half"]))
        if np.isfinite(gn): gn_hist.append(gn)
    return out


def quote(Q, sym, ts):
    q = Q.get(sym)
    if q is None: return None
    w = q[(q.index <= ts) & (q.index > ts - pd.Timedelta(minutes=3))]
    return w.iloc[-1] if len(w) else None


def cellstat(X):
    if len(X) == 0: return dict(n=0)
    g = X.groupby("date").pnl.agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); Dn = len(g)
    se = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / g["size"].sum() if Dn > 1 else np.nan
    return dict(n=int(len(X)), days=Dn, mean_pct=round(float(m) * 100, 2), t=round(float(m / se), 2) if se and se > 0 else None,
                median_pct=round(float(X.pnl.median()) * 100, 2), win_pct=round(float((X.pnl > 0).mean()) * 100, 1))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); S = signals(D)
    files = {f[:10] for f in os.listdir(OQ) if f.endswith(".parquet") and f[:4].isdigit()}
    S = [s for s in S if s[0] in files]; HO.refuse(np.array([int(s[0].replace("-", "")) for s in S] or [20160101]), "gmt")
    rows, miss = [], {"no_strike": 0, "no_entry": 0, "no_exit": 0}
    cur = None
    for d, T, side, c, half in S:
        if cur != d:
            q = pd.read_parquet(os.path.join(OQ, f"{d}.parquet"), columns=["symbol", "bid_px_00", "ask_px_00"])
            q.index = pd.to_datetime(q.index); q = q.sort_index(); yymmdd = d[2:4] + d[5:7] + d[8:10]
            Q = {s: g for s, g in q.groupby("symbol") if str(s)[6:12] == yymmdd}; cur = d                # same-day expiry only
            strikes = {}
            for s in Q:
                strikes.setdefault(s[12], []).append((int(s[13:21]) / 1000, s))
        tz = pd.Timestamp(d + " 00:00", tz="America/New_York")
        t_in = (tz + pd.Timedelta(minutes=T)).tz_convert("UTC"); t_out = (tz + pd.Timedelta(minutes=min(T + 60, 775 if half else 955))).tz_convert("UTC")
        for leg, sd in (("signal", side), ("always_call", 1)):
            right = "C" if sd > 0 else "P"; ks = sorted(strikes.get(right, []))
            if not ks: miss["no_strike"] += 1; continue
            for form in ("ATM", "ITM1"):
                if form == "ATM": k, sym = min(ks, key=lambda x: abs(x[0] - c))
                else:
                    cand = [x for x in ks if x[0] <= c - 1] if right == "C" else [x for x in ks if x[0] >= c + 1]
                    if not cand: miss["no_strike"] += 1; continue
                    k, sym = (max(cand) if right == "C" else min(cand))
                e = quote(Q, sym, t_in); x = quote(Q, sym, t_out)
                if e is None or not (e.ask_px_00 > 0): miss["no_entry"] += 1; continue
                if x is None or not np.isfinite(x.bid_px_00): miss["no_exit"] += 1; continue
                rows.append(dict(date=d, y=d[:4], T=T, side=side, leg=leg, form=form, strike=k, ask=float(e.ask_px_00), bid_out=float(x.bid_px_00),
                                 pnl=float(x.bid_px_00) / float(e.ask_px_00) - 1))
    P = pd.DataFrame(rows); out = dict(signals_on_expiry_days=len(S), missing=miss, cells={})
    for form in ("ATM", "ITM1"):
        sig = P[(P.leg == "signal") & (P.form == form)]; base = P[(P.leg == "always_call") & (P.form == form)]
        cj, bj = cellstat(sig[sig.y.isin(JUDGED)]), cellstat(base[base.y.isin(JUDGED)])
        yrs = {y: cellstat(sig[sig.y == y]) for y in JUDGED}
        word = ("PASS" if cj.get("n") and cj["mean_pct"] > 0 and (cj["t"] or 0) >= 2.0 and all(v.get("n", 0) >= 20 and v["mean_pct"] > 0 for v in yrs.values()) and cj["mean_pct"] > bj.get("mean_pct", 9e9)
                else "LEAN" if cj.get("n") and cj["mean_pct"] > 0 and cj["mean_pct"] > bj.get("mean_pct", 9e9) and (cj["t"] or 0) >= 1.0 else "FAIL")
        out["cells"][form] = dict(WORD=word if form == "ATM" else f"(shown) {word}", judged=cj, judged_always_call=bj, judged_years=yrs,
                                  train=cellstat(sig[sig.y.isin(TRAIN)]), train_always_call=cellstat(base[base.y.isin(TRAIN)]),
                                  judged_by_side={s_: cellstat(sig[sig.y.isin(JUDGED) & (sig.side == s_)]) for s_ in (1, -1)},
                                  judged_by_hour={int(T_): cellstat(g) for T_, g in sig[sig.y.isin(JUDGED)].groupby("T")},
                                  judged_median_ask=round(float(sig[sig.y.isin(JUDGED)].ask.median()), 3) if len(sig) else None)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
