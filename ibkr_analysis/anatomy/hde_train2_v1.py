#!/usr/bin/env python3
"""PREREG_2026-12-08_gap-rejection-and-month-end_v1.md: D gap rejection at 10:00, E month-end stocks against bonds. 2019-20 and 2022-23 only. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hde_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs8_train2_v1 as H
G = S.G; RES = os.path.join(HERE, "hde_result_v1.json"); MOO = os.path.join(os.path.expanduser("~"), "mm", "in", "moomoo", "1m")
SPANS = dict(check=(20190102, 20201222, "2019-01", "2020-12"), build=(20220110, 20231229, "2022-01", "2023-12")); PER = ("check", "build")


def tlt(lo, hi, m0, m1):
    fs = [f for f in sorted(glob.glob(os.path.join(MOO, "TLT", "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]; raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw.time_key.astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw.di >= lo) & (raw.di <= hi) & (raw.m >= 571) & (raw.m <= 960)].drop_duplicates(["di", "m"]); HO.refuse(raw.di.to_numpy(), "TLT bars"); assert HO.keep(raw.di.to_numpy()).all(); return raw


def period(p):
    lo, hi, m0, m1 = SPANS[p]; b = G["load_bars"](m0, m1, lo, hi); b = b[(b.di >= lo) & (b.di <= hi)]; HO.refuse(b.di.to_numpy(), "D / E bars"); assert HO.keep(b.di.to_numpy()).all() and b.di.max() <= 20231229
    days = np.sort(b.di.unique()); grid = lambda df, c: pd.DataFrame(df.pivot(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float))   # noqa: E731
    Cr = grid(b, "close").to_numpy(); C = pd.DataFrame(Cr).ffill(axis=1, limit=5).to_numpy(); O = grid(b, "open").to_numpy()[:, 0]; T = grid(tlt(lo, hi, m0, m1), "close").ffill(axis=1, limit=15).to_numpy(); k = lambda m: m - 571   # noqa: E731
    pc = np.r_[np.nan, C[:-1, 389]]; gap = O / pc - 1.0; mv = C[:, k(600)] / O - 1.0; remD = (Cr[:, k(661)] / Cr[:, k(601)] - 1.0) * 68000.0
    Dd = pd.DataFrame(dict(d=days, gap=gap, mv=mv, rem=remD)); Dd = Dd[np.isfinite(Dd.rem)].copy(); Dd["exc"] = Dd.rem - Dd.rem.mean(); Dd["p"] = p
    ym = days // 100; last_spy = pd.Series(C[:, 389], index=days).groupby(ym).last(); last_t = pd.Series(T[:, 389], index=days).groupby(ym).last(); months = np.unique(ym); prevm = {m: months[i - 1] for i, m in enumerate(months) if i > 0}
    rank_from_end = pd.Series(days).groupby(ym).transform(lambda s: np.arange(len(s))[::-1]).to_numpy(); full = pd.Series(days).groupby(ym).transform("size").to_numpy() >= 15; rows = []
    for i, dd in enumerate(days):
        for s in H.SLOTS:
            rem = (Cr[i, k(s + 61)] / Cr[i, k(s + 1)] - 1.0) * 68000.0; me = (rank_from_end[i] < 3) and full[i] and (ym[i] in prevm) and (dd // 100 % 100 != 1 or prevm[ym[i]] // 100 == dd // 10000)
            diff = (C[i, k(s)] / last_spy[prevm[ym[i]]] - 1.0) - (T[i, k(s)] / last_t[prevm[ym[i]]] - 1.0) if me and dd // 100 % 100 != 1 else np.nan
            rows.append((dd, s, rem, diff))
    E = pd.DataFrame(rows, columns=["d", "t", "rem", "diff"]); E = E[np.isfinite(E.rem)].copy(); E["exc"] = E.rem - E.groupby("t").rem.transform("mean"); E["p"] = p; return Dd, E


if __name__ == "__main__":
    assert not os.path.exists(RES), "the D / E test has been run"
    P = [period(p) for p in PER]; Dd = pd.concat([x[0] for x in P], ignore_index=True); E = pd.concat([x[1] for x in P], ignore_index=True); E = E[E.t.isin((815, 875))].reset_index(drop=True)

    def one(nm, F, m, sg, by="year"):
        m = np.asarray(m) & np.isfinite(F.exc.to_numpy()); y = F.exc.to_numpy() * sg; d = F.d.to_numpy(); n = [int((m & (F.p == p).to_numpy()).sum()) for p in PER]; o = dict(name=nm, n=n)
        o["by_year"] = {str(v): [round(float(y[m & (d // 10000 == v)].mean()), 1), int((m & (d // 10000 == v)).sum())] for v in np.unique(d[m] // 10000)}
        if "t" in F: o["by_slot"] = {str(s): [round(float(y[m & (F.t.to_numpy() == s)].mean()), 1), int((m & (F.t.to_numpy() == s)).sum())] for s in np.unique(F.t.to_numpy()[m])}
        if min(n) < 40: o["word"] = "too few rows"; o["mean"] = round(float(y[m].mean()), 1) if m.sum() else None; return o
        means = [float(y[m & (F.p == p).to_numpy()].mean()) for p in PER]; sc = H.score(y[m], d[m]); o.update(score=round(sc, 2), mean=round(float(y[m].mean()), 1), means=[round(x, 1) for x in means], word=("PASS" if sc >= 3.3 else "LEAN") if (min(means) > 0 and sc >= 2.5) else "-"); return o
    g = Dd.gap.to_numpy(); mv = Dd.mv.to_numpy(); cut = float(np.nanmedian(np.abs(g))); big = np.abs(g) > cut; df = E["diff"].to_numpy(); dcut = float(np.nanmedian(np.abs(df)))
    tries = [one("D gap up rejected -> down", Dd, big & (g > 0) & (mv < 0), -1.0), one("D gap down rejected -> up", Dd, big & (g < 0) & (mv > 0), 1.0), one("E stocks ahead of bonds, month-end -> down", E, df > 0, -1.0), one("E stocks behind bonds, month-end -> up", E, df < 0, 1.0)]
    desc = [one("D (description) gap up NOT rejected -> up", Dd, big & (g > 0) & (mv > 0), 1.0), one("D (description) gap down NOT rejected -> down", Dd, big & (g < 0) & (mv < 0), -1.0),
            one("E (description) stocks far ahead -> down", E, df > dcut, -1.0), one("E (description) stocks far behind -> up", E, df < -dcut, 1.0)]
    out = dict(days={p: int((Dd.p == p).sum()) for p in PER}, last_day=int(Dd.d.max()), gap_cut_pct=round(cut * 100, 3), month_end_rows=int(np.isfinite(df).sum()), diff_cut_pct=round(dcut * 100, 2), tries=tries, description=desc, passes=[r for r in tries if r["word"] == "PASS"], leans=[r for r in tries if r["word"] == "LEAN"])
    out["READING"] = "PASSES" if out["passes"] else "NOTHING"; json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print({k: out[k] for k in ("days", "last_day", "gap_cut_pct", "month_end_rows", "diff_cut_pct")})
    for r in tries + desc: print("  %-48s n %s score %s mean %s means %s %s | year %s | slot %s" % (r["name"][:48], r["n"], r.get("score"), r.get("mean"), r.get("means"), r["word"], r["by_year"], r.get("by_slot")))
    print("READING:", out["READING"])
