"""Cycle 45 (design: CYCLE_LOG_0dte_v1.md, "Cycle 45 design"; committed to git BEFORE the first run). Pure market data, train2, free.
More days for the one lead that holds? Signal day = at least 5 of 14 large equity names fire their OWN dip-buy v2.0 signal (triggers
A / B / C of ~/fwdV/fwd_v20_tracker_v1.signals, unchanged) and SPY's own rule does NOT. Span 2 Jan 2013 - 25 Nov 2026.
Names (fixed in cycle 34): QQQ DIA IWM SMH XLE XLF XLK AAPL AMZN GOOGL META MSFT NVDA TSLA. Daily bars: ~/mm/conf_v1/c34/data.
Outcome: SPY close to next close, dividends included, in %, minus SPY's average daily move over the span; the overnight part beside it.
LEAD only if ALL hold: mean >= +0.20%; t >= 2.0 with signal days closer than 4 sessions counted as one episode; above zero in both halves
(2013-2019, 2020-2026); above zero without the 2 best days; above the 95th percentile of 500 shuffles of SPY's outcomes within
year x VIX range x trend. Only the threshold 5 is judged; 3 to 8 are printed for information.
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle45_breadth_signal_days_v1.py      (C45_SMOKE=<seed>: SPY's outcomes shuffled across days first,
so every figure must be near zero)"""
import json, os, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, "mm", "conf_v1", "c34", "data"); SMOKE = os.environ.get("C45_SMOKE")
sys.path.insert(0, f"{H}/fwdV"); sys.path.insert(0, f"{H}/fwdD")
NAMES = ["QQQ", "DIA", "IWM", "SMH", "XLE", "XLF", "XLK", "AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]; START, END, THR = "2013-01-02", "2026-11-25", 5
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731


def load(t, vmap, trk):
    px = pd.read_csv(os.path.join(DD, f"{t}_daily.csv")); px["date"] = px.date.astype(str).str[:10]; px = px[px.date <= END].drop_duplicates("date").reset_index(drop=True)
    dv = pd.read_csv(os.path.join(DD, f"{t}_div.csv")); vix = np.array([vmap.get(x, np.nan) for x in px.date.values], float); G = trk.signals(px, dv, vix)
    sig = (BL(G["A"]) | BL(G["B"]) | BL(G["C"])) & (np.arange(G["n"]) >= 260); return px, G, vix, sig


def epi_t(v, pos):
    """mean and t with signal days closer than 4 sessions counted as one episode (sums and counts per episode)"""
    if len(v) < 3: return None, None
    ep = np.cumsum(np.r_[1, (np.diff(pos) >= 4).astype(int)]); sd = np.bincount(ep, weights=v)[1:]; nd = np.bincount(ep)[1:].astype(float); m = v.mean()
    return float(m), float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12)))


def main():
    import fwd_v20_tracker_v1 as trk
    vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vmap = dict(zip(vx.date.astype(str).str[:10], vx.close))
    px, G, vix, sspy = load("SPY", vmap, trk); ac = G["ac"]; f = ac / px.close.to_numpy(float); d = px.date.values
    y = (sh(ac, -1) / ac - 1) * 100; on = (sh(px.open.to_numpy(float) * f, -1) / ac - 1) * 100
    cnt = np.zeros(len(d), int); avail = np.zeros(len(d), int); holes = {}
    for t in NAMES:
        p2, G2, _, s2 = load(t, vmap, trk); m = dict(zip(p2.date.values, s2)); first = p2.date.values[260] if len(p2) > 260 else "9999"
        cnt += np.array([bool(m.get(x, False)) for x in d], int); avail += (d >= first).astype(int); holes[t] = int(sum((x not in m) for x in d[d >= max(first, START)]))
    ok = (d >= START) & np.isfinite(y) & np.isfinite(vix) & (avail == len(NAMES)); pos_all = np.arange(len(d))
    if SMOKE:
        w = np.flatnonzero(ok); pm = np.random.default_rng(int(SMOKE)).permutation(w); y, on = y.copy(), on.copy(); y[w], on[w] = y[pm], on[pm]
    ex = y - y[ok].mean(); exon = on - on[ok].mean(); yrs = (pd.Timestamp(d[ok][-1]) - pd.Timestamp(d[ok][0])).days / 365.25
    grp = np.array([int(x[:4]) for x in d]) * 10 + np.digitize(np.nan_to_num(vix, nan=0), [16, 22]) * 2 + (ac > S(ac).rolling(200).mean().to_numpy()).astype(int)

    def book(sig):
        m = sig & ok
        if m.sum() < 3: return dict(n=int(m.sum()))
        mean, t = epi_t(ex[m], pos_all[m]); h1, h2 = m & (d < "2020-01-01"), m & (d >= "2020-01-01"); late = m & (d >= "2022-05-02"); v = np.sort(ex[m])
        return dict(n=int(m.sum()), per_year=round(m.sum() / yrs, 1), next_day_pct=round(mean, 3), t_episode=round(t, 2), overnight_pct=round(float(exon[m].mean()), 3),
                    first_half=[int(h1.sum()), round(float(ex[h1].mean()), 3) if h1.sum() else None], second_half=[int(h2.sum()), round(float(ex[h2].mean()), 3) if h2.sum() else None],
                    without_2_best=round(float(v[:-2].mean()), 3) if len(v) > 4 else None, since_may_2022=[int(late.sum()), round(float(ex[late].mean()), 3) if late.sum() else None],
                    winners_pct=round(float((y[m] > 0).mean() * 100), 1))
    sig5 = (cnt >= THR) & ~sspy; b = book(sig5); m = sig5 & ok; rng = np.random.default_rng(20261202); idx = np.flatnonzero(ok); null = np.empty(500)
    for j in range(500):                                                        # SPY's outcomes shuffled within year x VIX range x trend
        e2 = ex.copy()
        for g_ in np.unique(grp[idx]):
            w = idx[grp[idx] == g_]; e2[w] = ex[w[rng.permutation(len(w))]]
        null[j] = e2[m].mean()
    b["shuffle_95th_pct"] = round(float(np.percentile(null, 95)), 3); b["above_pct_of_shuffles"] = round(float((null < b.get("next_day_pct", -9)).mean() * 100), 1)
    lead = False
    if m.sum() >= 5:                                                             # the verdict uses the unrounded figures
        mean5, t5 = epi_t(ex[m], pos_all[m]); h1, h2 = m & (d < "2020-01-01"), m & (d >= "2020-01-01"); v = np.sort(ex[m])
        lead = bool(mean5 >= 0.20 and t5 >= 2.0 and h1.sum() and h2.sum() and ex[h1].mean() > 0 and ex[h2].mean() > 0 and v[:-2].mean() > 0 and mean5 > np.percentile(null, 95))
    res = dict(setup=dict(span=[str(d[ok][0]), str(d[ok][-1])], years=round(yrs, 1), days=int(ok.sum()), smoke=SMOKE, spy_avg_daily_move_pct=round(float(y[ok].mean()), 4), spy_dates_missing_in_a_name=holes),
               signal_day_at_least_5_not_spy=b, verdict="LEAD" if lead else "NO LEAD",
               information=dict(spy_own_signal_days=book(sspy), at_least_5_including_spy_days=book(cnt >= THR), spy_days_among_at_least_5_pct=round(float((sspy & ok & (cnt >= THR)).sum() / max((ok & (cnt >= THR)).sum(), 1) * 100), 1),
                                other_thresholds_not_spy={k: book((cnt >= k) & ~sspy) for k in (3, 4, 6, 7, 8)},
                                per_year={str(yv): int((m & (np.array([x[:4] for x in d]) == str(yv))).sum()) for yv in range(2013, 2027)}))
    print(json.dumps(res, indent=1))
    if not SMOKE:
        json.dump(res, open(os.path.join(HERE, "cycle45_results_v1.json"), "w"), indent=1); pd.DataFrame(dict(date=d[m], names_firing=cnt[m], next_day_pct=np.round(y[m], 3))).to_csv(os.path.join(HERE, "cycle45_signal_days_v1.csv"), index=False)


if __name__ == "__main__":
    main()
