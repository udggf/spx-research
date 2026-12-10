#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-put-held-to-close_v1.md: the filed busy-hour RSI-down puts held to 15:55 instead of 60 minutes. Seen data. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs_train2_v1 as V
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "rdh_result_v1.json"); SRC = ("early", "check", "build"); PERS = ("2017-18", "2019-20", "2022-23", "2024-25")


def px(job):
    inst, ds, t0s = job; X0 = {t0: (t0 + 61 if inst == "SPY" else min(t0 + 61, 955)) for t0 in t0s}; comm = C.COMM if inst == "SPY" else O.COMM; out = []
    Q = I.load(inst, ds, sorted({s for t0 in t0s for s in (t0, t0 + 1, t0 + 2, t0 + 3, X0[t0], X0[t0] + 1, X0[t0] + 2, X0[t0] + 3)} | {955, 956, 957, 958}))
    for t0 in t0s:
        r = dict(inst=inst, ds=ds, t=t0); out.append(r); lv = O.level(Q, t0)
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "P")])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if inst == "SPY":
            if abs(K - lv) >= 1.0: continue
            k = K + 2.0
        else: k = float(ks[int(np.argmin(np.abs(ks - lv * 1.005)))])
        gg = Q[(Q.cp == "P") & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if not len(e): continue
        a = float(e.ask.iloc[0]); r["ask"] = a
        for nm, m in (("h60", X0[t0]), ("eod", 955)):
            x = gg[(gg.qm >= m) & (gg.qm <= m + 3)].sort_values("qm", kind="stable")
            if not len(x): r[nm + "_at0"] = (0.0 - a - comm) / a * 100; continue
            b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0; r[nm] = (b - a - comm) / a * 100; r[nm + "_at0"] = r[nm]
    return out


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d); ok = np.isfinite(x); x, d = x[ok], d[ok]
    if not len(x): return dict(n=0)
    return dict(n=int(len(x)), days=int(len(set(d))), mean=round(float(x.mean()), 2), win=round(float((x > 0).mean() * 100)), median=round(float(np.median(x)), 1), score=round(H.score(x, d), 2) if len(x) >= 20 else None, best=round(float(x.max())), worst=round(float(x.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T.d.to_numpy(), "rsi down put to close"); tdays = set(T.d.astype(int)); close = {}; files = {}
    for p in SRC:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di.isin(tdays)]; close.update(dict(zip(zip(b.di.astype(int), b.m.astype(int)), b.close.astype(float))))
        lo, hi = S5.SPAN[p]; files.update({os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi})
    assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29" and max(O.FILES) <= "2025-11-19"; C.FILES = files
    with Pool(4) as pool: Rr = pd.DataFrame([r for rs in pool.map(px, [(inst, ds, sorted(g.t.astype(int))) for (inst, ds), g in T.groupby(["inst", "ds"])], chunksize=4) for r in rs])
    for c in ("h60", "eod", "eod_at0", "ask"):
        if c not in Rr: Rr[c] = np.nan
    M = T.merge(Rr, on=["inst", "ds", "t"], how="left", validate="1:1"); fin = np.isfinite(M.ITM); assert (np.isfinite(M.h60) == fin).all() and float(np.abs(M.h60[fin] - M.ITM[fin]).max()) < 1e-6, "parity with the filed puts failed"; print("PARITY exact on", int(fin.sum()))
    M["c1"] = [close.get((int(d), int(t) + 1), np.nan) for d, t in zip(M.d, M.t)]; M["c955"] = [close.get((int(d), 955), np.nan) for d in M.d]; M["c61"] = [close.get((int(d), int(t) + 61), np.nan) for d, t in zip(M.d, M.t)]
    M["sh_eod"] = (M.c955 / M.c1 - 1) * 68000; M["sh_after"] = (M.c955 / M.c61 - 1) * 68000; M["hi_vix"] = M.vix > 20; M = M.sort_values(["d", "t"]).reset_index(drop=True); M["first"] = ~M.duplicated("d"); P = M[fin].copy(); P["firstp"] = ~P.duplicated("d")
    def block(X):
        o = dict(to_close=st(X.eod, X.d), to_close_missing_exit_at_zero=st(X.eod_at0, X.d), at_60_min=st(X.h60, X.d), paired_close_minus_60=st(X.eod - X.h60, X.d), shares_to_close_c=round(float(X.sh_eod.mean()), 1), shares_60_min_c=round(float(X.rem.mean()), 1), shares_after_the_hour_c=round(float(X.sh_after.mean()), 1),
                 fall_continued_pct=round(float((X.sh_after[X.rem < 0] < 0).mean() * 100)) if (X.rem < 0).any() else None, rise_continued_pct=round(float((X.sh_after[X.rem >= 0] > 0).mean() * 100)) if (X.rem >= 0).any() else None)
        return o
    F = P[P.firstp]; main = block(F); per = {p: block(F[F.per == p]) for p in PERS}; c = main["to_close"]; sc = c.get("score") or 0.0; big = [p for p in PERS if per[p]["to_close"].get("n", 0) >= 10]; npos = sum(per[p]["to_close"].get("n", 0) > 0 and per[p]["to_close"]["mean"] > 0 for p in PERS)
    word = "TOO FEW" if c.get("n", 0) < 40 else "PASS" if (c["n"] >= 60 and all(per[p]["to_close"]["mean"] > 0 for p in big) and sc >= 2.0) else "LEAN" if (c["mean"] > 0 and npos >= 3 and sc >= 1.0) else "FAIL"
    pd_ = main["paired_close_minus_60"]; hold = "BETTER HOLD" if (pd_["mean"] > 0 and (pd_["score"] or 0) >= 1.5) else "NOT BETTER"; ord_ = F[(F.ds >= "2022-05-02") & (F.ds <= "2023-12-29")]
    out = dict(WORD=word, HOLD=hold, main_first_signal_of_day=main, period=per, every_signal=block(P), year={int(y): block(g) for y, g in F.groupby("y")}, slot={int(s): block(g) for s, g in F.groupby("t")}, vix={("above 20" if k else "20 or below / none"): block(g) for k, g in F.groupby("hi_vix")}, may2022_dec2023=block(ord_), every_signal_may2022_dec2023=block(P[(P.ds >= "2022-05-02") & (P.ds <= "2023-12-29")]))
    sh = lambda o: (o["to_close"].get("n"), o["to_close"].get("mean"), o["to_close"].get("score"), "| 60m", o["at_60_min"].get("mean"), o["at_60_min"].get("score"), "| diff", o["paired_close_minus_60"].get("mean"), o["paired_close_minus_60"].get("score"), "| shares c", o["shares_60_min_c"], o["shares_to_close_c"])   # noqa: E731
    print("MAIN", word, hold, json.dumps(main)); print("   period", {p: sh(v) for p, v in per.items()}); print("   every signal", sh(out["every_signal"]), json.dumps(out["every_signal"]["to_close"]))
    for k in ("year", "slot", "vix"): print("  ", k, {a: sh(v) for a, v in out[k].items()})
    print("   May 2022 - Dec 2023, first:", sh(out["may2022_dec2023"]), "| every:", sh(out["every_signal_may2022_dec2023"])); M.to_csv(os.path.join(HERE, "rdh_trades_v1.csv"), index=False); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
