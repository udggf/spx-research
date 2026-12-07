#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-put-and-pair_v1.md: direction, or size of move? The same nights, eligibility and cost model as ecrfs_train2_v1.py (reviewed;
lines up to the era loop are a copy of it): the modelled one-day at-the-money CALL, PUT and the call + put PAIR, held to the next close, against every
eligible night. Put cost = call cost (same strike at the forward); pair cost = twice it. Writes ecrpp_result_v1.json.
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrpp_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ecrd93_train2_v1 as R                                   # sets ecr21's import guard; daily() applies the usual reserved-day filter
from scipy import stats
E, X, HO = R.E, R.X, R.HO
ERAS = [(1993, 1999), (2000, 2007), (2008, 2015), (2016, 2025), (1993, 2007), (2008, 2025), (1993, 2025)]


def label(a, ctl):
    a = np.asarray(a, float); ctl = np.asarray(ctl, float)
    if len(a) < 10: return "too few"
    m = a.mean(); t = m / (a.std(ddof=1) / np.sqrt(len(a))); w = stats.ttest_ind(a, ctl, equal_var=False).statistic
    if m >= 10 and t >= 2 and m > ctl.mean() and w >= 2: return "PAYS"
    if m > 0 and m > ctl.mean(): return "LEAN"
    return "DOES NOT PAY"


if __name__ == "__main__":
    D, DIV, chk = R.daily(); days = D.d.to_numpy(dtype=np.int64); O, C = D.open.to_numpy(dtype=float), D.close.to_numpy(dtype=float); n = len(days); ix = {int(v): i for i, v in enumerate(days)}
    assert days.max() < HO.Y2_PURGE_FIRST and not ((days >= HO.PURGE_FIRST) & (days <= HO.PURGE_LAST)).any()
    Tp, _ = R.run_daily(D, DIV, set(), 19930101, R.READ_HI); T0, _ = R.run_daily(D, DIV, set(), X.LO, X.HI); assert len(Tp) == 319 and len(T0) == 96, (len(Tp), len(T0))
    T = pd.concat([Tp, T0], ignore_index=True); assert T.d.is_unique
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    sma = pd.Series(C).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    vix = np.array([X.VIX.get(int(v), np.nan) for v in days], float); dv = np.array([DIV.get(int(v), 0.0) for v in days], float)
    ok = np.zeros(n, bool); ok[7:n - 6] = [bool(np.isfinite(sma[d - 1]) and seg[d - 7] == seg[d] and seg[d + 1] == seg[d] and np.isfinite(vix[d])) for d in range(7, n - 6)]   # run_daily's eligible nights with a next session
    r_on = np.full(n, np.nan); r_cl = np.full(n, np.nan); r_on[:-1] = (O[1:] + dv[1:]) / C[:-1] - 1; r_cl[:-1] = (C[1:] + dv[1:]) / C[:-1] - 1
    plain = 0.3989 * vix / 100 / np.sqrt(252)                                                           # the formula's cost as a fraction of price, before k
    # k from real asks: ask / forward = E1_X1555_idx / E1_X1555 (both are (bid - ask - fee) over F and over the ask)
    P38 = os.path.join(X.H, "mm", "conf_v1", "cycle38_sessions_v1.csv"); dts = pd.read_csv(P38, usecols=["date"]).date; assert dts.is_monotonic_increasing
    Q = pd.read_csv(P38, usecols=["date", "x", "E1_X0936", "E1_X1555", "E1_X1555_idx"], nrows=int((dts < "2025-11-20").sum())); Q["d"] = Q.date.str.replace("-", "").astype(np.int64)   # review 2: reserved rows are not parsed
    Q = Q[HO.keep(Q.d.to_numpy()) & (Q.d >= 20220502)].dropna(subset=["E1_X1555", "E1_X1555_idx"]); Q = Q[(Q.E1_X1555.abs() > 1e-9) & Q.d.isin(list(ix))].copy(); assert len(Q) >= 700 and Q.d.max() < HO.Y2_PURGE_FIRST
    qi = np.array([ix[int(v)] for v in Q.d]); xd = Q.x.str.replace("-", "").astype(np.int64).to_numpy(); Q["real_cost"] = (Q.E1_X1555_idx / Q.E1_X1555).to_numpy()
    Q = Q[(Q.real_cost > 0) & np.isfinite(plain[qi]) & np.isfinite(r_cl[qi]) & (xd == days[np.minimum(qi + 1, n - 1)]) & (xd < HO.Y2_PURGE_FIRST)].copy()      # review 1: the option's exit session must be the next session here
    qi = np.array([ix[int(v)] for v in Q.d]); assert len(Q) >= 700 and Q.d.max() < days[-1]
    Q["ratio"] = Q.real_cost / plain[qi]; sigq = Q.d.isin(T.d); k_all = float(Q.ratio.median()); k_sig = float(Q.ratio[sigq].median()) if int(sigq.sum()) >= 15 else float("nan")
    k = max(k_all, k_sig) if np.isfinite(k_sig) else k_all; k_source = "all sessions" if not np.isfinite(k_sig) else "dearer of two"
    hiq = vix[qi - 1] > 28; k_hi = float(Q.ratio[hiq].median()) if int(hiq.sum()) >= 15 else float("nan")        # amendment 1: nights after a VIX close above 28 pay the dearer of k and k_hi
    kk = np.full(n, k); kk[1:] = np.where((vix[:-1] > 28) & np.isfinite(k_hi), max(k, k_hi) if np.isfinite(k_hi) else k, k)
    cost = kk * plain; pnl = (np.maximum(r_cl, 0) / cost - 1) * 100                                   # modelled call held to the next close, % of the price paid
    cr = float(np.corrcoef(Q.E1_X1555, pnl[qi])[0, 1])
    Q["model"] = pnl[qi]; Qs = Q[sigq]
    out = dict(sources=chk, signals=dict(n_1993_2015=len(Tp), n_2016_2025=len(T0)),
               cost_model=dict(real_quote_sessions=int(len(Q)), signal_nights_with_quotes=int(sigq.sum()), k_all_sessions=round(k_all, 3), k_signal_nights=None if not np.isfinite(k_sig) else round(k_sig, 3), k_used=round(k, 3), k_source=k_source, quote_sessions_after_vix_above_28=int(hiq.sum()), k_after_vix_above_28=None if not np.isfinite(k_hi) else round(k_hi, 3), k_after_vix_at_or_under_28=round(float(Q.ratio[~hiq].median()), 3),
                               ratio_quartiles_all=[round(float(v), 3) for v in Q.ratio.quantile([0.25, 0.5, 0.75])], real_cost_pct_of_price_median=round(float(Q.real_cost.median()) * 100, 3)),
               model_check_on_real_sessions=dict(real_1555_mean=round(float(Q.E1_X1555.mean()), 2), model_mean=round(float(Q.model.mean()), 2), correlation=round(cr, 3), model_reliable=bool(cr >= 0.8)),
               real_quotes_on_signal_nights_info=dict(exit_0936=X.st(Qs.E1_X0936.dropna()), exit_1555=X.st(Qs.E1_X1555), model_same_nights=X.st(Qs.model), every_session_exit_1555=X.st(Q.E1_X1555),
                                                      every_session_exit_0936=X.st(Q.E1_X0936.dropna())))
    si = np.array([ix[int(v)] for v in T.d]); assert ok[si].sum() >= len(T) - 3, "signal nights not eligible"; out["signals"]["dropped_no_vix"] = int((~ok[si]).sum()); T = T[ok[si]].copy(); si = np.array([ix[int(v)] for v in T.d]); yr = days // 10000
    INS = dict(call=pnl, put=(np.maximum(-r_cl, 0) / cost - 1) * 100, pair=(np.abs(r_cl) / (2 * cost) - 1) * 100)      # % of the price paid, held to the next close
    ref = json.load(open(os.path.join(HERE, "ecrfs_result_v1.json")))
    for a, b in ERAS:
        e = {}; cm = ok & (yr >= a) & (yr <= b)
        for nm, sel in (("ordinary_leg", T.above.to_numpy(dtype=bool)), ("vix28_leg", ~T.above.to_numpy(dtype=bool))):
            j = si[sel & (yr[si] >= a) & (yr[si] <= b)]; e[nm] = dict(n=int(len(j)))
            for ins, v in INS.items():
                p, ctl = v[j], v[cm]; e[nm][ins] = X.st(p) | dict(label=label(p, ctl), above_control=bool(len(p) > 0 and p.mean() > ctl.mean()), mean_unrounded=float(p.mean()) if len(p) else None)
                if len(j) >= 3: e[nm][ins]["vs_control"] = dict(diff=round(float(p.mean() - ctl.mean()), 1), welch_t=round(float(stats.ttest_ind(p, ctl, equal_var=False).statistic), 2))
            assert e[nm]["call"].get("mean") == ref[f"era_{a}_{b}"][nm]["call"].get("mean") and e[nm]["n"] == ref[f"era_{a}_{b}"][nm]["n"], "the call figures of the first-session test are not reproduced"
            c_, p_, s_ = (e[nm][k_] for k_ in ("call", "put", "pair")); up = lambda z: z["above_control"]     # noqa: E731
            e[nm]["reading"] = ("too few" if len(j) < 10 else "SIZE OF MOVE" if (s_["label"] in ("LEAN", "PAYS") and up(p_)) else "DIRECTION" if (up(c_) and not up(p_)) else "UNCLEAR")
        e["control_every_night"] = dict(n=int(cm.sum()), **{ins: X.st(v[cm]) for ins, v in INS.items()})
        out[f"era_{a}_{b}"] = e
    for k_ in ("real_quotes_on_signal_nights_info",): out.pop(k_, None)
    o1, o2 = out["era_2008_2025"]["ordinary_leg"], out["era_1993_2025"]["vix28_leg"]
    out["VERDICT"] = dict(ordinary_leg_2008_2025=o1["reading"], vix28_leg_all_years=o2["reading"],
                          real_put_quotes_read_opens=bool(o1["reading"] == "SIZE OF MOVE" and (o1["pair"]["mean_unrounded"] or -1e9) >= 10))
    assert out["cost_model"] == ref["cost_model"], "the cost model of the first-session test is not reproduced"
    out["assumption"] = "put priced like the call (same forward strike, mid); pair = twice one option; real put asks are not in the calibration file"
    s = json.dumps(out, indent=1, default=float)
    with open(os.path.join(HERE, "ecrpp_result_v1.json"), "x") as fh: fh.write(s)
    print(s)
