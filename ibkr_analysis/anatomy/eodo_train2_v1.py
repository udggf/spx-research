#!/usr/bin/env python3
"""PREREG_2026-12-07_eod-events-option-terms_v1.md: cycle 32's 34 end-of-day events on SPY daily (1993 - Nov 2025), scored on a modelled one-day at-the-money
call / put (cost = k x 0.3989 x VIX / sqrt(252), k from real SPX asks) instead of the share move. 68 cells (event x call / put), walk-forward 60 months,
lead at t >= 1.5 over the every-night control, 100 shuffles. Writes eodo_result_v1.json (one read).
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I eodo_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ecrd93_train2_v1 as R                                   # daily() applies the usual reserved-day filter
E, X, HO = R.E, R.X, R.HO
WIN, THR, MIN_N, NSH = 60, 1.5, 40, 100
PERIODS = [(1998, 2009), (2010, 2019), (2020, 2025)]


def block(g):
    """cycle32_eod_lead_persistence_v1.py's 34 events, copied; one unbroken stretch of sessions at a time."""
    g = g.reset_index(drop=True); S = pd.Series; o, h, l, c, div, vix = (g[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "div", "vix"))
    sh = lambda x, m: S(x).shift(m).to_numpy()                                      # noqa: E731
    BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731
    ret = (c + div) / sh(c, 1) - 1
    dg = np.diff(c, prepend=c[0]); up = S(np.maximum(dg, 0)).ewm(alpha=0.5, adjust=False).mean().to_numpy(); dn = S(np.maximum(-dg, 0)).ewm(alpha=0.5, adjust=False).mean().to_numpy()
    rsi2 = 100 * up / (up + dn + 1e-12); ma5, ma20, ma200 = (S(c).rolling(w).mean().to_numpy() for w in (5, 20, 200)); sd20 = S(c).rolling(20).std(ddof=0).to_numpy()
    rsd = S(ret).rolling(20).std().shift(1).to_numpy(); rg = h - l; clv = (c - l) / np.maximum(rg, 1e-9); vch = vix / sh(vix, 1) - 1; dt = pd.to_datetime(g.d.astype(str))
    ym = (dt.dt.year * 12 + dt.dt.month).to_numpy(); rem = g.groupby(ym).cumcount(ascending=False).to_numpy(); pos = g.groupby(ym).cumcount().to_numpy()
    xd = dt.shift(-1); fri3 = 1 + (4 - (xd - pd.to_timedelta(xd.dt.day - 1, unit="D")).dt.weekday) % 7 + 14
    EV = dict(
        rsi2_lo=rsi2 < 10, rsi2_hi=rsi2 > 90, rsi2sum_lo=rsi2 + sh(rsi2, 1) < 35, rsi2sum_hi=rsi2 + sh(rsi2, 1) > 165,
        bb_lo=c < ma20 - 2 * sd20, bb_hi=c > ma20 + 2 * sd20,
        streak3_dn=(ret < 0) & (sh(ret, 1) < 0) & (sh(ret, 2) < 0), streak3_up=(ret > 0) & (sh(ret, 1) > 0) & (sh(ret, 2) > 0),
        big_dn=ret <= -1.5 * rsd, big_up=ret >= 1.5 * rsd, gap_dn=(o + div) / sh(c, 1) - 1 <= -0.005, gap_up=(o + div) / sh(c, 1) - 1 >= 0.005,
        clv_lo=(rg > 0) & (clv <= 0.2), clv_hi=(rg > 0) & (clv >= 0.8), vix_up=vch >= 0.10, vix_dn=vch <= -0.10,
        ext20_lo=c <= S(c).rolling(20).min().to_numpy(), ext20_hi=c >= S(c).rolling(20).max().to_numpy(),
        ma20x_dn=(c < ma20) & (sh(c, 1) >= sh(ma20, 1)), ma20x_up=(c > ma20) & (sh(c, 1) <= sh(ma20, 1)),
        pull_dip=(c < ma5) & (c > ma200), pull_rally=(c > ma5) & (c < ma200),
        range7_nr=rg <= S(rg).rolling(7).min().to_numpy(), range7_wr=rg >= S(rg).rolling(7).max().to_numpy(),
        bar_inside=(h < sh(h, 1)) & (l > sh(l, 1)), bar_outside=(h > sh(h, 1)) & (l < sh(l, 1)),
        eom=rem <= 1, tom=(rem == 0) | (pos <= 1), opex=((xd.dt.day >= fri3 - 4) & (xd.dt.day <= fri3)).to_numpy(),
        **{f"dow{w}": (dt.dt.weekday == w).to_numpy() for w in range(5)})
    out = pd.DataFrame({k: BL(v) for k, v in EV.items()})
    out["y"] = (sh(c, -1) + sh(div, -1)) / c - 1                                    # next session, close to close, dividend added (NaN on the stretch's last night)
    out["warm"] = np.isfinite(ma200) & np.isfinite(rsd) & (ym != ym[-1])   # the stretch's last month is incomplete: month-end flags unknown there
    out["tr"] = (c > ma200).astype(int)
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean() * 100), 1))


def ct(s, c):
    """mean and night-clustered t from per-night sums and counts (cycle 32's ct)"""
    s, c = np.asarray(s, float), np.asarray(c, float); m = s.sum() / max(c.sum(), 1); return float(m), float(s.sum() / np.sqrt(max(((s - m * c) ** 2).sum(), 1e-12)))


if __name__ == "__main__":
    D, DIV, chk = R.daily(); days = D.d.to_numpy(dtype=np.int64); n = len(days); ix = {int(v): i for i, v in enumerate(days)}
    assert days.max() < HO.Y2_PURGE_FIRST and not ((days >= HO.PURGE_FIRST) & (days <= HO.PURGE_LAST)).any()
    D["div"] = [DIV.get(int(v), 0.0) for v in days]; D["vix"] = [X.VIX.get(int(v), np.nan) for v in days]
    D["seg"] = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    B = pd.concat([block(g) for _, g in D.groupby("seg", sort=True)], ignore_index=True); assert len(B) == n
    NAMES = sorted(c_ for c_ in B.columns if c_ not in ("y", "warm", "tr")); assert len(NAMES) == 34
    vix = D.vix.to_numpy(dtype=float); r_cl = B.y.to_numpy(dtype=float); plain = 0.3989 * vix / 100 / np.sqrt(252)
    ok = np.isfinite(r_cl) & np.isfinite(vix) & B.warm.to_numpy(dtype=bool) & (plain > 0)
    # the cost scale from real asks (ecrfs_train2_v1.py lines 36-42, copied): ask / forward = E1_X1555_idx / E1_X1555
    P38 = os.path.join(X.H, "mm", "conf_v1", "cycle38_sessions_v1.csv"); dts = pd.read_csv(P38, usecols=["date"]).date; assert dts.is_monotonic_increasing
    Q = pd.read_csv(P38, usecols=["date", "x", "E1_X1555", "E1_X1555_idx"], nrows=int((dts < "2025-11-20").sum())); Q["d"] = Q.date.str.replace("-", "").astype(np.int64)
    Q = Q[HO.keep(Q.d.to_numpy()) & (Q.d >= 20220502)].dropna(subset=["E1_X1555", "E1_X1555_idx"]); Q = Q[(Q.E1_X1555.abs() > 1e-9) & Q.d.isin(list(ix))].copy(); assert len(Q) >= 700 and Q.d.max() < HO.Y2_PURGE_FIRST
    qi = np.array([ix[int(v)] for v in Q.d]); xd = Q.x.str.replace("-", "").astype(np.int64).to_numpy(); Q["real_cost"] = (Q.E1_X1555_idx / Q.E1_X1555).to_numpy()
    Q = Q[(Q.real_cost > 0) & np.isfinite(plain[qi]) & np.isfinite(r_cl[qi]) & (xd == days[np.minimum(qi + 1, n - 1)]) & (xd < HO.Y2_PURGE_FIRST)].copy()
    qi = np.array([ix[int(v)] for v in Q.d]); ratio = (Q.real_cost / plain[qi]).to_numpy(); k_all = float(np.median(ratio))
    ref = json.load(open(os.path.join(HERE, "ecrfs_result_v1.json")))["cost_model"]; assert round(k_all, 3) == ref["k_all_sessions"] and len(Q) == ref["real_quote_sessions"], (k_all, len(Q))
    pv = np.r_[np.nan, vix[:-1]]; hiq = pv[qi] > 28; k_hi = float(np.median(ratio[hiq])) if int(hiq.sum()) >= 15 else float("nan"); assert round(k_hi, 3) == ref["k_after_vix_above_28"]
    EVQ = B[NAMES].to_numpy(dtype=bool); k_ev = np.array([float(np.median(ratio[EVQ[qi, e]])) if int(EVQ[qi, e].sum()) >= 15 else np.nan for e in range(34)])
    k_cell = np.where(np.isfinite(k_ev), np.maximum(k_ev, k_all), k_all)                                  # dearer of the event's own scale and the all-session one
    hi = np.nan_to_num(pv, nan=0) > 28
    # everything below is on the eligible nights only
    I = np.flatnonzero(ok); m_ = len(I); yr = days[I] // 10000; mo = yr * 12 + (days[I] // 100) % 100 - 1; mi = (mo - mo.min()).astype(int); NM = int(mi.max()) + 1
    z0 = r_cl[I] / plain[I]; EVI = EVQ[I]; KF = np.where(hi[I][:, None], np.maximum(k_cell[None, :], k_hi), k_cell[None, :]) * np.ones((m_, 1))   # nights x events
    KA = np.where(hi[I], max(k_all, k_hi), k_all)                                                           # the every-night control's scale
    CE = np.r_[np.arange(34), np.arange(34)]; CI = np.r_[np.zeros(34, int), np.ones(34, int)]; NC = 68      # cell -> event, instrument (0 call, 1 put)
    F = EVI[:, CE]; KFC = KF[:, CE]; traded = mi >= WIN
    T_ex = pd.concat([R.run_daily(D, DIV, set(), 19930101, R.READ_HI)[0], R.run_daily(D, DIV, set(), X.LO, X.HI)[0]]); assert len(T_ex) == 415
    # amendment 1.1: every night the daily-form rule signals (run_daily's conditions without its one-trade-at-a-time skip), not only the 415 trade entries
    Hh, L_, C_ = (D[k].to_numpy(dtype=float) for k in ("high", "low", "close")); segv = D.seg.to_numpy(); sma = pd.Series(C_).groupby(segv).transform(lambda s: s.rolling(200).mean()).to_numpy(); raw = np.zeros(n, bool)
    for d in range(7, n - 1):
        if not (np.isfinite(sma[d - 1]) and segv[d - 7] == segv[d] and segv[d + 1] == segv[d] and Hh[d] > L_[d]): continue
        sa = C_[d] < L_[d - 1] and C_[d] / C_[d - 1] - 1 <= -0.0075; sb = C_[d] < C_[d - 6:d].min()
        raw[d] = bool((C_[d] > sma[d - 1] or pv[d] > 28) and (C_[d] - L_[d]) / (Hh[d] - L_[d]) <= 0.15 and (sa or sb))
    ent = np.isin(days, T_ex.d.to_numpy(dtype=np.int64)); assert raw[ent].all() and ent.sum() == 415, "the 415 trade entries must all be raw signal nights"
    exh = raw[I]; exh_entries = ent[I]
    grp = yr * 10 + np.digitize(vix[I], [16, 22]) * 2 + B.tr.to_numpy()[I]
    msum = lambda A: np.vstack([np.zeros((1,) + A.shape[1:]), np.cumsum(np.array([A[mi == k].sum(0) for k in range(NM)]), axis=0)])   # noqa: E731

    def book(z, full=False):
        zz = np.stack([np.maximum(z, 0), np.maximum(-z, 0)], axis=1)                                       # nights x (call, put) pay-off in plain-cost units
        P = (zz[:, CI] / KFC - 1) * 100; CT = (zz / KA[:, None] - 1) * 100; Pm = np.where(F, P, 0.0)
        cS, cN, c2, cC = msum(Pm), msum(F.astype(float)), msum(Pm ** 2), msum(CT); cM = msum(np.ones((m_, 1)))
        tw = lambda Y: Y[WIN:NM] - Y[0:NM - WIN]                                                            # noqa: E731  months i-WIN .. i-1 for i = WIN .. NM-1
        TS, TN, T2, TC, TM = tw(cS), tw(cN), tw(c2), tw(cC), tw(cM)
        mean = TS / np.maximum(TN, 1); var = (T2 - TN * mean ** 2) / np.maximum(TN - 1, 1); cmean = (TC / np.maximum(TM, 1))[:, CI]
        t = np.where(var > 0, (mean - cmean) / np.sqrt(np.maximum(var, 1e-12) / np.maximum(TN, 1)), 0.0)
        Lm = np.zeros((NM, NC), bool); Lm[WIN:] = (TN >= MIN_N) & (t >= THR); LN = F & Lm[mi]
        cbar = CT[traded].mean(0); s = ((P - cbar[CI]) * LN).sum(1); c = LN.sum(1); lb_m, lb_t = ct(s, c)
        nc, npu = LN[:, :34].sum(1), LN[:, 34:].sum(1); dirn = np.sign(nc - npu)
        kc = np.where(LN[:, :34], KFC[:, :34], 0).max(1); kp = np.where(LN[:, 34:], KFC[:, 34:], 0).max(1); kc = kp = np.maximum(kc, kp)   # amendment 1.3: dearest k of every lead that fires, either side
        with np.errstate(divide="ignore", invalid="ignore"): pnl = np.where(dirn > 0, (zz[:, 0] / kc - 1) * 100, np.where(dirn < 0, (zz[:, 1] / kp - 1) * 100, np.nan))
        new = (dirn != 0) & ~exh; o = dict(lead_book_excess=lb_m, lead_book_t=lb_t, lead_rows=int(c.sum()), new_mean=float(np.nanmean(pnl[new])) if new.any() else float("nan"))
        if not full: return o
        yrs_traded = traded.sum() / 252.0

        def cellstats(mk):
            x = pnl[mk]; e = dict(st(x), per_year=round(float(mk.sum() / yrs_traded), 1), call_share=round(float((dirn[mk] > 0).mean() * 100), 0) if mk.any() else None,
                                  calls=st(pnl[mk & (dirn > 0)]), puts=st(pnl[mk & (dirn < 0)]), mean_unrounded=float(np.mean(x)) if len(x) else float("nan"),
                                  t_unrounded=float(np.mean(x) / (np.std(x, ddof=1) / np.sqrt(len(x)))) if len(x) > 2 else float("nan"))
            e["by_period"] = {f"{a}_{b}": st(pnl[mk & (yr >= a) & (yr <= b)]) for a, b in PERIODS}
            e["per_year_unrounded"] = float(mk.sum() / yrs_traded); e["by_period_mean_unrounded"] = [float(np.mean(pnl[mk & (yr >= a) & (yr <= b)])) if (mk & (yr >= a) & (yr <= b)).any() else float("nan") for a, b in PERIODS]; return e
        o.update(control_every_traded_night=dict(call=st(CT[traded, 0]), put=st(CT[traded, 1]), nights=int(traded.sum())),
                 lead_cells_a_month=[int(v) for v in (Lm[WIN:].sum(1).min(), np.median(Lm[WIN:].sum(1)), Lm[WIN:].sum(1).max())],
                 put_share_of_lead_rows=round(float(LN[:, 34:].sum() / max(LN.sum(), 1) * 100), 1),
                 lead_rows_from_events_leading_both_ways_pct=round(float((LN & np.tile(Lm[mi][:, :34] & Lm[mi][:, 34:], 2)).sum() / max(LN.sum(), 1) * 100), 1),
                 tradeable_not_a_trade_entry_info=cellstats((dirn != 0) & ~exh_entries),
                 lead_book_by_period={f"{a}_{b}": [round(v, 2) for v in ct(s[(yr >= a) & (yr <= b)], c[(yr >= a) & (yr <= b)])] for a, b in PERIODS},
                 leads_by_cell={f"{NAMES[CE[j]]}:{'call' if CI[j] == 0 else 'put'}": [int(LN[:, j].sum()), round(float(P[LN[:, j], j].mean()), 1), round(float(P[LN[:, j], j].mean() - cbar[CI[j]]), 1)] for j in range(NC) if LN[:, j].sum() >= 20},
                 tradeable_all=cellstats(dirn != 0), tradeable_new_nights=cellstats(new), tradeable_exhaustion_nights=cellstats((dirn != 0) & exh),
                 tradeable_new_nights_after_oct_2022=[dict(d=int(days[I][i]), side="call" if dirn[i] > 0 else "put", leads=int(max(nc[i], npu[i]))) for i in np.flatnonzero(new & (days[I] >= 20221001))])
        full_tab = {}
        for e, nm in enumerate(NAMES):
            mk = EVI[:, e]; full_tab[nm] = dict(n=int(mk.sum()), share_bp=round(float(r_cl[I][mk].mean() * 1e4), 1), call_excess=round(float(P[mk, e].mean() - CT[:, 0].mean()), 1), put_excess=round(float(P[mk, 34 + e].mean() - CT[:, 1].mean()), 1),
                                                k_event=None if not np.isfinite(k_ev[e]) else round(float(k_ev[e]), 3))
        o["full_sample_by_event_info"] = full_tab
        o["rank_corr_share_vs_call_info"] = round(float(pd.Series([v["share_bp"] for v in full_tab.values()]).rank().corr(pd.Series([v["call_excess"] for v in full_tab.values()]).rank())), 3)
        return o

    real = book(z0, full=True); rng = np.random.default_rng(20261207); sh_t, sh_m, sh_new = [], [], []
    for _ in range(NSH):
        z = z0.copy()
        for g_ in np.unique(grp):
            w = np.flatnonzero(grp == g_); z[w] = z0[w][rng.permutation(len(w))]
        b = book(z); sh_t.append(b["lead_book_t"]); sh_m.append(b["lead_book_excess"]); sh_new.append(b["new_mean"])
    p95 = float(np.percentile(sh_t, 95)); tn = real["tradeable_new_nights"]
    persist = bool(real["lead_book_excess"] > 0 and real["lead_book_t"] >= 2.5 and real["lead_book_t"] > p95)
    money = bool(tn["n"] >= 3 and tn["mean_unrounded"] >= 15 and tn["t_unrounded"] >= 2 and all(v > 0 for v in tn["by_period_mean_unrounded"]) and tn["per_year_unrounded"] >= 20)   # amendment 1.2: unrounded (NaN > 0 is False)
    out = dict(sources=chk, setup=dict(window_months=WIN, lead_t=THR, min_nights=MIN_N, shuffles=NSH, eligible_nights=int(m_), first=int(days[I][0]), last=int(days[I][-1]), traded_nights=int(traded.sum()),
                                       first_traded=int(days[I][traded][0]), exhaustion_signal_nights_among_eligible=int(exh.sum()), exhaustion_trade_entries_among_eligible=int(exh_entries.sum()), events=NAMES),
               cost_model=dict(k_all_sessions=round(k_all, 3), k_after_vix_above_28=round(k_hi, 3), real_quote_sessions=int(len(Q)), events_with_own_scale=int(np.isfinite(k_ev).sum()), events_dearer_than_all=int((np.nan_to_num(k_ev, nan=0) > k_all).sum())),
               result=real, shuffles=dict(lead_book_t_p95=round(p95, 2), lead_book_t_max=round(float(np.max(sh_t)), 2), lead_book_excess_p95=round(float(np.percentile(sh_m, 95)), 2),
                                          real_t_rank_among_101=int(1 + sum(v >= real["lead_book_t"] for v in sh_t)), new_nights_mean_p95=round(float(np.nanpercentile(sh_new, 95)), 2), new_nights_mean_median=round(float(np.nanmedian(sh_new)), 2)),
               VERDICT=dict(PERSIST=persist, MONEY=money, stage2_opens=bool(persist and money), reading="STAGE 2 OPENS" if persist and money else "CLOSED"),
               assumption="put priced like the call; modelled before May 2022; take 5 to 8 points off every modelled figure")
    s_ = json.dumps(out, indent=1, default=float)
    with open(os.path.join(HERE, "eodo_result_v1.json"), "x") as fh: fh.write(s_)
    print(json.dumps({k: v for k, v in out.items() if k != "result"} | dict(result={k: v for k, v in real.items() if k != "tradeable_new_nights_after_oct_2022"}), indent=1, default=float))
