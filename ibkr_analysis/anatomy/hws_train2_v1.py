#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-wide-screen_v1.md: every column of the per-minute layer tables as an hourly vote, 2019-20 and 10 Jan 2022 - 29 Dec 2023 only. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hws_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs8_train2_v1 as H                                                       # reviewed: score(), SLOTS
G = S.G; RES = os.path.join(HERE, "hws_result_v1.json"); HOME = os.path.expanduser("~")
SETS = [(k, os.path.join(HOME, "mm", "out", "full", k)) for k in ("base", "L1", "L2", "L3a", "L3b", "L3c", "L4", "L4s")] + [(k, os.path.join(HOME, "mm", "antigravity_replay", k)) for k in ("wave1b_v1", "wave1b_extra_v1")]
SPANS = dict(check=(20190102, 20201222, "2019-01", "2020-12", (2019, 2020)), build=(20220110, 20231229, "2022-01", "2023-12", (2022, 2023))); PER = ("check", "build")
BAD = ("target", "fwd", "future", "next", "outcome", "o30", "o60"); KEYS = ("date", "minute", "t", "asof"); PASS, LEAN = 4.5, 4.0


def rows_of(p):
    lo, hi, m0, m1, _ = SPANS[p]; b = G["load_bars"](m0, m1, lo, hi); b = b[(b.di >= lo) & (b.di <= hi)]; HO.refuse(b.di.to_numpy(), "wide screen bars"); assert HO.keep(b.di.to_numpy()).all() and b.di.max() <= 20231229
    px = b.drop_duplicates(["di", "m"]).set_index(["di", "m"])["close"].astype(float); days = np.sort(b.di.unique()); d = np.repeat(days, len(H.SLOTS)); t = np.tile(np.array(H.SLOTS), len(days)); at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([d, mm])).to_numpy()   # noqa: E731
    D = pd.DataFrame(dict(d=d, t=t, rem=(at(t + 61) / at(t + 1) - 1.0) * 68000.0, c=at(t))); D = D[np.isfinite(D.rem)].reset_index(drop=True); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p; return D


def table(folder, years):
    fs = [os.path.join(folder, "%d.parquet" % y) for y in years]
    if not all(os.path.exists(f) for f in fs): return None, "no year files"
    sch = [pq.read_schema(f) for f in fs]
    if not all("date" in s.names and "minute" in s.names for s in sch): return None, "no date / minute keys"
    T = pd.concat([pq.read_table(f, filters=[("minute", "in", [int(x) - 1 for x in H.SLOTS])]).to_pandas() for f in fs], ignore_index=True); ts = pd.to_datetime(T["date"].astype(str))
    T["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); T["t"] = T["minute"].astype(np.int64) + 1; return T.drop_duplicates(["di", "t"]).set_index(["di", "t"]), "ok"


if __name__ == "__main__":
    assert not os.path.exists(RES), "the wide screen has been run"
    D = pd.concat([rows_of(p) for p in PER], ignore_index=True); idx = pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()]); yrs = [y for p in PER for y in SPANS[p][4]]
    EXC = set(pd.read_csv(os.path.join(HOME, "mm", "LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv"))["column"].astype(str)); cols, X, note, nottried = [], [], {}, []
    for k, folder in SETS:
        T, why = table(folder, yrs); note[k] = why
        if T is None: continue
        T = T.reindex(idx)
        if k == "base":                                                          # parity before anything is scored
            ok = np.abs(T["B_close"].to_numpy(float) - D.c.to_numpy()) <= 0.02; par = float(ok[np.isfinite(D.c.to_numpy())].mean()); print("parity: table B_close at minute t-1 equals the bar close at t on %.2f%% of rows; asof sample %s" % (par * 100, T["asof"].dropna().iloc[:2].tolist()))
            assert par >= 0.99, "parity failed: stop before any score"
        for c in T.columns:
            if c in KEYS or c in ("di",): continue
            if c in EXC or any(b in c.lower() for b in BAD) or not (pd.api.types.is_numeric_dtype(T[c]) or pd.api.types.is_bool_dtype(T[c])): nottried.append("%s|%s" % (k, c)); continue
            cols.append("%s|%s" % (k, c)); X.append(T[c].to_numpy(dtype=np.float64, na_value=np.nan) if hasattr(T[c], "to_numpy") else np.asarray(T[c], float))
    X = np.column_stack(X); d = D.d.to_numpy(); t = D.t.to_numpy(); exc = D.exc.to_numpy(); per = D.p.to_numpy(); code = np.unique(d, return_inverse=True)[1]; pm = {p: per == p for p in PER}
    prev = np.r_[False, (d[1:] == d[:-1]) & (t[1:] - t[:-1] == 60)]

    def score(m):
        x = exc[m]; n = len(x); mu = x.mean(); s = np.bincount(code[m], x - mu); return float(mu / (np.sqrt((s ** 2).sum()) / n))
    m0 = prev & (t == 695); assert abs(score(m0) - H.score(exc[m0], d[m0])) < 1e-9
    rows, few = [], 0
    for j, nm in enumerate(cols):
        v = X[:, j]; fin = np.isfinite(v); u = np.unique(v[fin])
        if len(u) < 2: nottried.append(nm + " (constant)"); continue
        if len(u) <= 6: states = [("ON", fin & (v > 0))]
        else:
            lo = np.full(len(v), np.nan); hi = np.full(len(v), np.nan)
            for s in H.SLOTS:
                k = (t == s) & fin
                if k.sum() >= 30: q = np.quantile(v[k], [1 / 3, 2 / 3]); lo[t == s], hi[t == s] = q
            states = [("HIGH", v > hi), ("LOW", v < lo)]
        for sn, st in states:
            for form, m in (("is", st), ("turns", st & prev & ~np.r_[False, st[:-1]])):
                n = [int((m & pm[p]).sum()) for p in PER]
                if min(n) < 40: few += 1; continue
                means = [float(exc[m & pm[p]].mean()) for p in PER]; sc = score(m); same = (means[0] > 0) == (means[1] > 0)
                rows.append(dict(col=nm, state="%s %s" % (form, sn), score=round(sc, 2), mean=round(float(exc[m].mean()), 1), means=[round(x, 1) for x in means], n=n, same_sign=bool(same),
                                 word=("PASS" if abs(sc) >= PASS else "LEAN") if (same and abs(sc) >= LEAN) else "-",
                                 by_slot={str(s): [round(float(exc[m & (t == s)].mean()), 1) if (m & (t == s)).sum() else None, int((m & (t == s)).sum())] for s in H.SLOTS} if abs(sc) >= 3.3 else None))
    R = pd.DataFrame(rows); R["set"] = R.col.str.split("|").str[0]; R["a"] = R.score.abs()
    fam = {k: dict(tries=int(len(g)), largest=float(g.a.max()), same_sign_33=int(((g.a >= 3.3) & g.same_sign).sum())) for k, g in R.groupby("set")}
    out = dict(rows={p: int(pm[p].sum()) for p in PER}, days={p: int(len(np.unique(d[pm[p]]))) for p in PER}, last_day=int(d.max()), sets=note, columns_tried=len(cols), not_tried=len(nottried), not_tried_list=nottried, tries=len(rows), too_few_rows=few,
               bars=dict(PASS=PASS, LEAN=LEAN), passes=[r for r in rows if r["word"] == "PASS"], leans=[r for r in rows if r["word"] == "LEAN"], top30=sorted(rows, key=lambda r: -abs(r["score"]))[:30], by_set=fam,
               score_spread=dict(sd=round(float(R.score.std()), 2), over_2=int((R.a >= 2).sum()), over_3=int((R.a >= 3).sum()), over_33_same=int(((R.a >= 3.3) & R.same_sign).sum())), all=[{k: r[k] for k in ("col", "state", "score", "means", "n", "same_sign")} for r in rows])
    out["READING"] = "WIDE SCREEN FINDS A VOTE" if out["passes"] else "NOTHING NEW"
    json.dump(out, open(RES, "w"), indent=0, default=float); os.chmod(RES, 0o444)
    print("rows", out["rows"], "days", out["days"], "last day", out["last_day"], "| sets", note); print("columns tried", len(cols), "not tried", len(nottried), "| tries", len(rows), "too few rows", few, "| spread", out["score_spread"])
    for r in out["top30"]: print("  %-52s %-10s score %+5.2f means %s n %s %s%s" % (r["col"][:52], r["state"], r["score"], r["means"], r["n"], r["word"], " same" if r["same_sign"] else ""))
    print("by set:", fam); print("PASS", len(out["passes"]), "LEAN", len(out["leans"])); print("READING:", out["READING"])
    for r in out["passes"] + out["leans"]: print("  slots %-50s %-10s %s" % (r["col"][:50], r["state"], r["by_slot"]))
