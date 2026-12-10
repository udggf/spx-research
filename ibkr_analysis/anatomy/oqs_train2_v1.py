#!/usr/bin/env python3
"""PREREG_2026-12-08_option-quote-size-pressure_v1.md: option quote-size pressure -> SPY next 15 minutes. Screening periods only. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "oqs_result_v1.json"); PER = ("check", "build"); NAME = dict(check="2019-20", build="2022-23"); DEC = list(range(585, 916, 15)); COST = 9.0


def day(job):
    ds, f, cl = job; d = pd.read_parquet(f, columns=["symbol", "bid_sz_00", "ask_sz_00"]); t = d.index.tz_convert("America/New_York"); d["m"] = t.hour * 60 + t.minute; d = d[d.symbol.str[6:12] == ds[2:4] + ds[5:7] + ds[8:10]]
    d["k"] = d.symbol.str[13:].astype(int) / 1000.0; d["c"] = d.symbol.str[12] == "C"; out = []
    for m in range(566, 916):
        if m not in cl: continue
        g = d[(d.m == m) & (np.abs(d.k - cl[m]) <= 3.0)]
        if not len(g): continue
        b = g.bid_sz_00.to_numpy(float); a = g.ask_sz_00.to_numpy(float); c = g.c.to_numpy(); num = (b[c].sum() + a[~c].sum()) - (a[c].sum() + b[~c].sum()); den = a.sum() + b.sum()
        if den > 0: out.append((m, num / den))
    p = dict(out); rows = []
    for t0 in DEC:
        w = [p[m] for m in range(t0 - 4, t0 + 1) if m in p]; w0 = [p[m] for m in range(t0 - 19, t0 - 14) if m in p]
        if len(w) < 4 or t0 + 1 not in cl or t0 + 16 not in cl: continue
        rows.append((ds, t0, float(np.mean(w)), float(np.mean(w)) - float(np.mean(w0)) if len(w0) >= 4 else np.nan, (cl[t0 + 16] / cl[t0 + 1] - 1) * 68000))
    return rows


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d)
    if len(x) < 20: return dict(n=int(len(x)))
    return dict(n=int(len(x)), days=int(len(set(d))), mean=round(float(x.mean()), 2), sd=round(float(x.std()), 1), right=round(float((x > 0).mean() * 100), 1), score=round(H.score(x, d), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; out = {}; ALL = []
    for p in PER:
        lo, hi = S5.SPAN[p]; assert lo >= "2019-01-02" and hi <= "2023-12-29" and not (lo <= "2021-06-01" <= hi); b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.di >= int(lo.replace("-", ""))) & (b.di <= int(hi.replace("-", "")))]; cl = {int(k): dict(zip(g.m.astype(int), g.close.astype(float))) for k, g in b.groupby("di")}
        fs = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}; jobs = [(ds, f, cl[int(ds.replace("-", ""))]) for ds, f in sorted(fs.items()) if int(ds.replace("-", "")) in cl]
        with Pool(4) as pool: R = pd.DataFrame([r for rs in pool.map(day, jobs, chunksize=8) for r in rs], columns=["ds", "t", "level", "change", "fwd"])
        R["per"] = NAME[p]; ALL.append(R); print(NAME[p], "days", R.ds.nunique(), "decisions", len(R))
    R = pd.concat(ALL, ignore_index=True)
    for try_ in ("level", "change"):
        o = {}; X = []
        for p, g in R.groupby("per"):
            days = sorted(g.ds.unique()); g = g[np.isfinite(g[try_])]; keep = []
            for i, ds in enumerate(days):
                if i < 20: continue
                prev = g[g.ds.isin(days[i - 20:i])][try_].abs()
                if len(prev) < 100: continue
                cut = float(np.quantile(prev, 0.8)); q = g[(g.ds == ds) & (g[try_].abs() > cut)]; keep.append(q)
            q = pd.concat(keep); q = q.assign(gross=np.sign(q[try_]) * q.fwd); q["net"] = q.gross - COST; X.append(q); yrs = len(days) / 252.0 * (252.0 / max(1, len(days))) * ((pd.Timestamp(days[-1]) - pd.Timestamp(days[0])).days / 365.25)
            o[p] = dict(after_cost=st(q.net, q.ds), before_cost=st(q.gross, q.ds), trades_a_year=round(len(q) / yrs), all_decisions_fwd_sd=round(float(g.fwd.std()), 1), by_hour={int(h): (int(len(v)), round(float(v.gross.mean()), 1)) for h, v in q.groupby(q.t // 60)}, by_side={("up" if s > 0 else "down"): (int(len(v)), round(float(v.gross.mean()), 1)) for s, v in q.groupby(np.sign(q[try_]))})
        ok = all(o[n]["after_cost"].get("mean", -1) > 0 and (o[n]["after_cost"].get("score") or 0) >= 2.5 for n in NAME.values()); o["WORD"] = "PASS THE SCREEN" if ok else "NO LEAD"; out[try_] = o; print(try_, json.dumps(o))
    R.to_csv(os.path.join(HERE, "oqs_rows_v1.csv"), index=False); json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
