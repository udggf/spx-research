#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md: the reviewer's three checks on the busy-hour RSI-down puts. Description on seen data. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hbc_train2_v1 as B
import hbr_train2_v1 as R
RES = os.path.join(HERE, "rdpc_result_v1.json"); SRC = ("early", "check", "build"); N2 = "N2 RSI 1-hour turns low"; PERS = ("2017-18", "2019-20", "2022-23", "2024-25")
per_of = lambda d: np.where(d < 20190101, "2017-18", np.where(d < 20210101, "2019-20", np.where(d < 20240101, "2022-23", "2024-25")))   # noqa: E731


def px(job):
    inst, ds, t0s = job; X0 = {t0: (t0 + 61 if inst == "SPY" else min(t0 + 61, 955)) for t0 in t0s}; comm = C.COMM if inst == "SPY" else O.COMM; out = []
    Q = I.load(inst, ds, sorted({s for t0 in t0s for s in (t0, t0 + 1, t0 + 2, t0 + 3, X0[t0], X0[t0] + 1, X0[t0] + 2, X0[t0] + 3)}))
    for t0 in t0s:
        r = dict(inst=inst, ds=ds, t=t0); out.append(r); lv = O.level(Q, t0); r["lv"] = lv; r["lvx"] = O.level(Q, X0[t0])
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "P")])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))]); rules = {}
        if inst == "SPY" and abs(K - lv) < 1.0: rules["K2"] = K + 2.0
        rules["P05"] = float(ks[int(np.argmin(np.abs(ks - lv * 1.005)))])
        for rn, k in rules.items():
            gg = Q[(Q.cp == "P") & (Q.K == k)]; x = gg[(gg.qm >= X0[t0]) & (gg.qm <= X0[t0] + 3)].sort_values("qm", kind="stable"); xv = O.valid(x); r[rn + "_K"] = k; r[rn + "_first_exit_invalid"] = bool(len(x) and not len(O.valid(x.iloc[:1])))
            for en, e in (("", O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")), ("_t2", O.valid(gg[gg.qm == t0 + 2]))):
                if not len(e): continue
                a = float(e.ask.iloc[0])
                for xn, xx in (("", x), ("_strict", xv)):
                    key = rn + en + xn
                    if not len(xx): r[key + "_at0"] = (0.0 - a - comm) / a * 100; continue
                    b = float(xx.bid.iloc[0]); b = b if b > 0 else 0.0; r[key] = (b - a - comm) / a * 100; r[key + "_at0"] = r[key]; r[key + "_usd"] = (b - a - comm) * 100
    return out


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d); ok = np.isfinite(x); x, d = x[ok], d[ok]
    if not len(x): return dict(n=0)
    return dict(n=int(len(x)), days=int(len(set(d))), mean=round(float(x.mean()), 2), win=round(float((x > 0).mean() * 100)), score=round(H.score(x, d), 2) if len(x) >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    sp = pd.read_csv(os.path.join(R.IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(R.IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); parts = []; close = {}
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); tdays = set(T.d.astype(int))
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); D["sig"] = np.asarray(Vd[N2]).astype(int) == -1; D = D[np.isfinite(D.rem)].reset_index(drop=True); D["rv60"] = B.rv60_of(p, D); D = D[D.rv60 > D.t.map(lambda s: B.CUT[s][1])].reset_index(drop=True); D["p"] = p; parts.append(D)
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di.isin(tdays)]; close.update(dict(zip(zip(b.di.astype(int), b.m.astype(int)), b.close.astype(float))))
    A = pd.concat(parts, ignore_index=True); HO.refuse(A.d.to_numpy(), "rsi down puts checks"); assert int(A.sig.sum()) == 441, int(A.sig.sum()); A["per"] = per_of(A.d.to_numpy()); A["y"] = -A.rem
    A["rel"] = R.prior_flag(A.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()); A["vix"] = R.prior_flag(A.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); A.loc[A.d > int(vx.di.max()) + 5, "vix"] = np.nan
    A["REG"] = np.where(A.d > 20231229, "2024-25 (trend not labelled)", np.where(~np.isfinite(A.rel), "none", np.where(A.rel > 1, "above 200d", "below 200d"))) + np.where(~np.isfinite(A.vix), "", np.where(A.vix > 20, ", VIX > 20", ", VIX <= 20")); out = {}
    # ---- check 1
    base = A[~A.sig].groupby(["per", "REG", "t"]).y.agg(["mean", "size"]).rename(columns=dict(mean="base", size="base_n")).reset_index(); S = A[A.sig].merge(base, on=["per", "REG", "t"], how="left"); S["x"] = S.y - S.base; ok = S[np.isfinite(S.x) & (S.base_n >= 5)]
    c1 = dict(vote_hours=int(len(S)), with_a_base_of_5=int(len(ok)), extra_fall_c=st(ok.x, ok.d), by_period={p: st(ok.x[ok.per == p], ok.d[ok.per == p]) for p in PERS}, raw={p: dict(vote=(int((A.sig & (A.per == p)).sum()), round(float(A.y[A.sig & (A.per == p)].mean()), 1)), no_vote=(int((~A.sig & (A.per == p)).sum()), round(float(A.y[~A.sig & (A.per == p)].mean()), 1))) for p in PERS},
              by_regime={r: dict(vote=(int(len(g[g.sig])), round(float(g.y[g.sig].mean()), 1) if g.sig.any() else None), no_vote=(int(len(g[~g.sig])), round(float(g.y[~g.sig].mean()), 1) if (~g.sig).any() else None)) for r, g in A.groupby("REG")})
    e = c1["extra_fall_c"]; c1["TAG"] = "ADDS" if (e["mean"] > 0 and (e["score"] or 0) >= 2.0 and sum((c1["by_period"][p].get("mean") or 0) > 0 for p in PERS) >= 3) else "DOES NOT ADD"; out["check1"] = c1
    print("CHECK 1", c1["TAG"], json.dumps(e), "| period", {p: (v.get("n"), v.get("mean"), v.get("score")) for p, v in c1["by_period"].items()}); print("   raw fall c (vote | no vote)", c1["raw"]); print("   regime", c1["by_regime"])
    # ---- check 3 pricing (needed for the notional line of check 2)
    files = {}
    for p in SRC:
        lo, hi = S5.SPAN[p]; files.update({os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi})
    assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29" and max(O.FILES) <= "2025-11-19"; C.FILES = files
    Ts, Tx = T[T.inst == "SPY"], T[T.inst == "SPX"]; both = Ts[(Ts.ds >= "2022-05-02") & Ts.ds.isin(set(O.FILES) - O.HALF)]
    jobs = [("SPY", ds, sorted(g.t.astype(int))) for ds, g in Ts.groupby("ds")] + [("SPX", ds, sorted(g.t.astype(int))) for ds, g in pd.concat([Tx, both]).groupby("ds")]
    with Pool(4) as pool: Rr = pd.DataFrame([r for rs in pool.map(px, jobs, chunksize=4) for r in rs])
    for c in ("K2", "K2_strict", "K2_t2", "K2_t2_strict", "P05", "P05_strict", "P05_t2", "P05_t2_strict"):
        for sfx in ("", "_at0", "_usd"):
            if c + sfx not in Rr: Rr[c + sfx] = np.nan
    M = T.merge(Rr, on=["inst", "ds", "t"], how="left", validate="1:1"); M["mine"] = np.where(M.inst == "SPY", M.K2, M.P05); fin = np.isfinite(M.ITM)
    assert (np.isfinite(M.mine) == fin).all() and float(np.abs(M.mine[fin] - M.ITM[fin]).max()) < 1e-6, "parity with the filed puts failed"; print("PARITY with the filed puts: exact on", int(fin.sum()))
    def var(X, pre):
        return {nm: st(X[pre + k], X.d) for nm, k in (("filed", ""), ("valid exit only", "_strict"), ("valid exit, none = sold at zero", "_strict_at0"), ("entry at t+2", "_t2"), ("both", "_t2_strict"), ("both, none = sold at zero", "_t2_strict_at0"))}
    P = M[fin].copy(); P["usd_strict_t2"] = np.where(P.inst == "SPY", P.K2_t2_strict_at0, P.P05_t2_strict_at0); P["a"] = np.where(P.inst == "SPY", P.K2_strict_at0, P.P05_strict_at0)
    c3 = dict(SPY=var(P[P.inst == "SPY"], "K2"), SPX=var(P[P.inst == "SPX"], "P05"), pooled={"filed": st(P.ITM, P.d), "valid exit, none = sold at zero": st(P.a, P.d), "both, none = sold at zero": st(P.usd_strict_t2, P.d)},
              first_exit_row_not_a_valid_quote=dict(SPY=int(P.K2_first_exit_invalid[P.inst == "SPY"].fillna(False).astype(bool).sum()), SPX=int(P.P05_first_exit_invalid[P.inst == "SPX"].fillna(False).astype(bool).sum())))
    X = both.merge(Rr[Rr.inst == "SPY"][["ds", "t", "P05"]].rename(columns=dict(P05="spy_p05")), on=["ds", "t"], how="left").merge(Rr[Rr.inst == "SPX"][["ds", "t", "P05"]].rename(columns=dict(P05="spx_p05")), on=["ds", "t"], how="left"); Xb = X[np.isfinite(X.ITM) & np.isfinite(X.spx_p05)]
    c3["same_signals_2022_23_both"] = dict(signals=int(len(both)), both_priced=int(len(Xb)), spy_2_strikes_in=st(Xb.ITM, Xb.d), spy_half_pct_in=st(Xb.spy_p05, Xb.d), spx_half_pct_in=st(Xb.spx_p05, Xb.d), corr_spy2_spx=round(float(np.corrcoef(Xb.ITM, Xb.spx_p05)[0, 1]), 3) if len(Xb) > 2 else None, mean_diff_spx_minus_spy2=round(float((Xb.spx_p05 - Xb.ITM).mean()), 2) if len(Xb) else None)
    al = {}
    for inst, pname in (("SPY", "2017-18"), ("SPY", "2019-20"), ("SPY", "2022-23"), ("SPX", "2024-25")):
        g = M[(M.inst == inst) & (M.per == pname) & np.isfinite(M.lv.astype(float))]; o = {}
        for off in (-1, 0, 1):
            c0 = np.array([close.get((int(d), int(t) + off), np.nan) for d, t in zip(g.d, g.t)]); cx = np.array([close.get((int(d), min(int(t) + 61, 955 if inst == "SPX" else 9999) + off), np.nan) for d, t in zip(g.d, g.t)]); lv = g.lv.to_numpy(float); lx = g.lvx.to_numpy(float)
            o["bar %+d" % off] = round(float(np.nanmean(np.abs(lv - c0)) * 100), 1) if inst == "SPY" else round(float(np.nanmean(np.abs((lv / c0) / (lx / cx) - 1)) * 1e4), 2)
        al["%s %s (%s)" % (inst, pname, "cents" if inst == "SPY" else "bp")] = o
    c3["alignment_gap_by_bar_offset"] = al; b3 = c3["pooled"]["both, none = sold at zero"]; c3["TAG"] = "SURVIVES" if (b3["mean"] > 0 and (b3["score"] or 0) >= 1.5 and c3["SPX"]["valid exit, none = sold at zero"]["mean"] >= 0.5 * c3["SPX"]["filed"]["mean"]) else "PRICING-DEPENDENT"
    sigs = A[A.sig].merge(T[["d", "t", "ITM"]].assign(onq=1), on=["d", "t"], how="left"); sigs["grp"] = np.where(np.isfinite(sigs.ITM), "priced", np.where(sigs.onq == 1, "quote day, not priced", "no quote day"))
    c3["coverage"] = {p: {gname: (int(len(g)), round(float(g.rem.mean()), 1)) for gname, g in sigs[sigs.per == p].groupby("grp")} for p in PERS}
    fd = pd.DataFrame(dict(ds=sorted(files))); fd["y"] = fd.ds.str[:4]; fd["wd"] = pd.to_datetime(fd.ds).dt.day_name().str[:3]; c3["spy_quote_files_by_year_weekday"] = {y: g.wd.value_counts().reindex(["Mon", "Tue", "Wed", "Thu", "Fri"]).fillna(0).astype(int).to_dict() for y, g in fd.groupby("y")}; out["check3"] = c3
    print("CHECK 3", c3["TAG"]); [print("   %s |" % k, {a: (v.get("n"), v.get("mean"), v.get("score")) for a, v in c3[k].items()}) for k in ("SPY", "SPX", "pooled")]; print("   first exit row not a valid quote", c3["first_exit_row_not_a_valid_quote"]); print("   same signals both", json.dumps(c3["same_signals_2022_23_both"]))
    print("   alignment", al); print("   coverage (n, next-hour move c)", c3["coverage"]); print("   files by weekday", c3["spy_quote_files_by_year_weekday"])
    # ---- check 2
    x = P.ITM.to_numpy(float); d = P.d.to_numpy(); days = np.unique(d); loo = [(H.score(x[d != dd], d[d != dd]), int(dd)) for dd in days]; lo = min(loo); ym = d // 100; rng = np.random.default_rng(1)
    byday = pd.Series(x).groupby(d).agg(["sum", "size"]); s_, n_ = byday["sum"].to_numpy(), byday["size"].to_numpy(); idx = rng.integers(0, len(days), size=(10000, len(days))); bm = s_[idx].sum(1) / n_[idx].sum(1)
    P["bp"] = np.where(P.inst == "SPY", P.K2_usd, P.P05_usd) / (100 * P.lv.astype(float)) * 1e4
    c2 = dict(days=int(len(days)), pooled=st(x, d), lowest_leave_one_day_out=dict(score=round(lo[0], 2), day=lo[1]), without_april_2025=st(x[ym != 202504], d[ym != 202504]), without_2025=st(x[d < 20250101], d[d < 20250101]), spy_only=st(x[(P.inst == "SPY").to_numpy()], d[(P.inst == "SPY").to_numpy()]), spx_only=st(x[(P.inst == "SPX").to_numpy()], d[(P.inst == "SPX").to_numpy()]),
              bootstrap=dict(chance_mean_zero_or_less_pct=round(float((bm <= 0).mean() * 100), 2), p5=round(float(np.quantile(bm, 0.05)), 2), p95=round(float(np.quantile(bm, 0.95)), 2)), per_notional_bp=st(P.bp, P.d), per_notional_bp_by_period={p: st(P.bp[P.per == p], P.d[P.per == p]) for p in PERS})
    w = c2["without_2025"]; c2["TAG"] = "FRAGILE" if (w["mean"] <= 0 or (w["score"] or 0) < 1.0 or lo[0] < 1.5) else "STURDY ENOUGH"; out["check2"] = c2
    print("CHECK 2", c2["TAG"], "| days", c2["days"], "| pooled", json.dumps(c2["pooled"]), "| lowest leave-one-day-out", c2["lowest_leave_one_day_out"]); [print("   %s |" % k, json.dumps(c2[k])) for k in ("without_april_2025", "without_2025", "spy_only", "spx_only", "bootstrap", "per_notional_bp")]; print("   per notional bp by period", {p: (v.get("n"), v.get("mean"), v.get("score")) for p, v in c2["per_notional_bp_by_period"].items()})
    M.to_csv(os.path.join(HERE, "rdpc_trades_v1.csv"), index=False); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
