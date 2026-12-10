#!/usr/bin/env python3
"""PREREG_2026-12-07_carbon-idea-5-1000-releases_v1.md: SPY after a fast six minutes on heavy volume at a 10:00 data release. Writes cid/cid5_result_v1.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
import css_train2_v1 as CS
from scipy import stats
OUT = os.path.join(HERE, "cid"); os.makedirs(OUT, exist_ok=True); LO, HI, JOIN = 20160104, 20251119, 20181120
ix = lambda hhmm: (hhmm // 100) * 60 + hhmm % 100 - 571                                              # noqa: E731  end-labelled bar index of a clock time


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 3),
                                    median=round(float(np.median(a)), 2), without_best_3=round(float(np.sort(a)[:-3].mean()), 2) if len(a) > 5 else None)


def release_days():
    cal = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); jol = {int(x.replace("-", "")) for x in cal["jolts"]}
    ses = pd.Series(S.SES); ym = ses // 100; rank = ses.groupby(ym).cumcount(); notjan = (ses // 100 % 100) != 1
    mfg = set(ses[(rank == 0) & notjan].astype(int)); svc = set(ses[(rank == 2) & notjan].astype(int))
    return jol, mfg, svc


def read_at(C, V, seg, t):
    """Signal pieces for a reading at clock time t (hhmm): six-minute move ending t, five-bar volume ending t against its previous 20 sessions, outcome from t+1 minute to 15:55."""
    i = ix(t); r6 = C[:, i] / C[:, i - 6] - 1; v = V[:, i - 4:i + 1].sum(1)
    p80 = pd.Series(v).groupby(seg).transform(lambda s: s.shift(1).rolling(20).quantile(0.8)).to_numpy()
    side = np.sign(r6); y = side * (C[:, ix(1555)] / C[:, i + 1] - 1) * 1e4; y_at = side * (C[:, ix(1555)] / C[:, i] - 1) * 1e4
    return r6, v, p80, side, y, y_at


if __name__ == "__main__":
    d, _, _, _, C, V = CS.load_min_v("SPY"); d = d.astype(np.int64); assert HO.keep(d).all()
    gap = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(d).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    seg = pd.Series(gap + 1000 * (d >= JOIN))                                                           # the volume history never mixes the two SPY minute sources
    jol, mfg, svc = release_days(); isj = np.isin(d, list(jol)); ism = np.isin(d, list(mfg)); iss = np.isin(d, list(svc)); rel = isj | ism | iss
    win = (d >= LO) & (d <= HI)
    r6, v, p80, side, y, y_at = read_at(C, V, seg, 1005)
    base = win & np.isfinite(p80) & (side != 0); gate = (np.abs(r6) >= 0.0025) & (v > p80)
    sig = base & rel & gate; ca = base & ~rel & gate; cb = base & rel & ~gate
    yrs = (win & np.isfinite(p80)).sum() / 252.0
    out = dict(first_day=int(d[win & np.isfinite(p80)][0]), last_day=int(d[win & np.isfinite(p80)][-1]), years=round(float(yrs), 2),
               release_days_in_window=dict(all=int((rel & win & np.isfinite(p80)).sum()), jolts=int((isj & win & np.isfinite(p80)).sum()), ism_mfg=int((ism & win & np.isfinite(p80)).sum()), ism_svc=int((iss & win & np.isfinite(p80)).sum())),
               signal=st(y[sig]), per_year=round(float(sig.sum() / yrs), 1), control_A_non_release=st(y[ca]), control_B_release_no_gate=st(y[cb]),
               y2022_2025=st(y[sig & (d >= 20220101)]), entry_1005_info=st(y_at[sig]), up=st(y[sig & (side > 0)]), down=st(y[sig & (side < 0)]),
               by_release=dict(jolts=st(y[sig & isj]), ism_mfg=st(y[sig & ism]), ism_svc=st(y[sig & iss])),
               by_year={str(k): [int(q.sum()), round(float(np.mean(y[q])), 1)] for k in range(2016, 2026) for q in [sig & (d // 10000 == k)] if q.sum()})
    a_, b_ = y[sig][np.isfinite(y[sig])], y[ca][np.isfinite(y[ca])]
    if len(a_) >= 3 and len(b_) >= 3:
        w = stats.ttest_ind(a_, b_, equal_var=False); out["signal_minus_A"] = dict(diff=round(float(a_.mean() - b_.mean()), 2), t=round(float(w.statistic), 2), p=round(float(w.pvalue), 4))
        late = y[sig & (d >= 20220101)]
        core = bool(a_.mean() >= 21 and a_.mean() / (a_.std(ddof=1) / np.sqrt(len(a_))) >= 2.3 and len(late) > 0 and np.mean(late) > 0 and w.statistic >= 2)
    else:
        out["signal_minus_A"] = None; core = False
    out["PASS"] = bool(core and sig.sum() / yrs >= 18); out["REAL_BUT_TOO_RARE"] = bool(core and not out["PASS"])
    prof = {}
    for t in (1005, 1035, 1105, 1135, 1205, 1305, 1405):                                              # control C: the same reading at other clock times, all sessions
        r6t, vt, p80t, sidet, yt, _ = read_at(C, V, seg, t); q = win & np.isfinite(p80t) & (sidet != 0) & (np.abs(r6t) >= 0.0025) & (vt > p80t)
        prof[str(t)] = dict(all_sessions=st(yt[q]), non_release=st(yt[q & ~rel]))
    out["clock_profile"] = prof
    out["trade_list"] = [dict(d=int(a), r6_bp=round(float(b) * 1e4, 1), ret=round(float(c_), 1), kind="J" * int(j) + "M" * int(m_) + "S" * int(s_))
                         for a, b, c_, j, m_, s_ in zip(d[sig], r6[sig], y[sig], isj[sig], ism[sig], iss[sig])]
    json.dump(out, open(os.path.join(OUT, "cid5_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v_ for k, v_ in out.items() if k != "trade_list"}, indent=1, default=float))
