#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, section 2: the LW feature store (B0 / B1 / B2) and the mirror map.
NO outcome is computed here. One row per symbol x kept day x 5m close at end minutes 590..925 (from the 23rd kept session of
each era). Causal: only 1-minute bars labelled <= m; 15m / 1h bars closed only after their scheduled end; daily data from days
before the moment's day; VIX prior day. Output: lw_out/feat_<SYM>.parquet, lw_out/lw_mirror_map.json, lw_out/lw_columns.json.
Usage (train2): nice -n 10 ~/mm/venv/bin/python lw_features_train2_v1.py [SYM ...]   (trunc mode: imported by the truncation test)"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import wm_lib as W
OUT = os.path.join(HERE, "lw_out"); os.makedirs(OUT, exist_ok=True)
SYMS = ["SPY", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK", "GLD", "TLT"]
DEC = np.arange(590, 926, 5); NM = 390
FOMC = {int(x.strip().replace("-", "")) for x in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if x.strip()}
VIX = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); VIX.columns = [c.lower() for c in VIX.columns]
VIX["di"] = pd.to_datetime(VIX[VIX.columns[0]]).dt.strftime("%Y%m%d").astype(np.int64); VIX = VIX.sort_values("di")[["di", "close"]].reset_index(drop=True)
MIR = {}                                                                                  # column -> (partner, sign)


def ema_seeded(x, k):
    """EMA seeded with the mean of the first k values; NaN before index k-1; NaN inputs carry the previous value"""
    out = np.full(len(x), np.nan); a = 2.0 / (k + 1); vals = x[np.isfinite(x)]
    if len(vals) < k: return out
    idx = np.where(np.isfinite(x))[0]; start = idx[k - 1]; e = float(np.mean(x[idx[:k]])); out[start] = e
    for i in range(start + 1, len(x)):
        if np.isfinite(x[i]): e = e + a * (x[i] - e)
        out[i] = e
    return out


def per_era(df, fn):
    return pd.concat([fn(g) for _, g in df.groupby("era", sort=False)]).reindex(df.index)


def bars_tf(r, k):
    """bars of k minutes on the 09:30 grid, one row per scheduled bar (day x slot), NaN where empty; adds era / day / slot"""
    g = r.copy(); g["slot"] = (g["m"] - 571) // k
    a = g.groupby(["di", "slot"]).agg(era=("era", "first"), o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"))
    days = np.sort(g["di"].unique()); ns = int(np.ceil(NM / k))
    full = pd.MultiIndex.from_product([days, range(ns)], names=["di", "slot"]); a = a.reindex(full).reset_index()
    a["era"] = np.where(a["di"] <= 20201222, 1, 2); return a


def add(F, name, val, partner=None, sign=1):
    v = np.asarray(val, dtype=np.float64); v = np.where(np.isfinite(v), v, np.nan)                   # a zero denominator gives NaN, never inf
    F[name] = v.astype(np.float32); MIR[name] = (partner or name, sign)


def build(sym, r=None, daily=None, vix=None, with_seq=False, closes_only=False):
    """features for one symbol; r / daily / vix may be passed already cut (truncation test)"""
    if r is None: r = W.load(sym)[0]
    if daily is None: daily = pd.read_parquet(os.path.join(OUT, f"daily_{sym}.parquet"))
    if closes_only:                                                                    # audit F3: rebuilt highs and lows
        r = r.copy(); r["high"] = r[["open", "close"]].max(axis=1); r["low"] = r[["open", "close"]].min(axis=1)
        daily = daily.copy(); daily["h"] = daily["h_co"]; daily["l"] = daily["l_co"]
    if vix is None: vix = VIX
    days = np.sort(r["di"].unique()); nd = len(days); drow = {d: i for i, d in enumerate(days)}
    era_d = np.where(days <= 20201222, 1, 2)
    M = {c: np.full((nd, NM), np.nan) for c in ("open", "high", "low", "close", "volume")}
    ii = r["di"].map(drow).to_numpy(); jj = r["m"].to_numpy() - 571
    for c in M: M[c][ii, jj] = r[c].to_numpy(float)
    O1, H1, L1, C1, V1 = M["open"], M["high"], M["low"], M["close"], M["volume"]
    # ---------- 1m rolling (within era, across sessions) ----------
    rng1 = (H1 - L1).reshape(-1); eraflat = np.repeat(era_d, NM)
    atr1 = pd.Series(rng1).groupby(eraflat).transform(lambda x: x.rolling(20, min_periods=20).mean()).to_numpy().reshape(nd, NM)
    def clock_med(X, w=20):                                                            # same clock minute, previous 20 kept sessions in era
        out = np.full_like(X, np.nan)
        for e in (1, 2):
            ix = np.where(era_d == e)[0]
            if len(ix): out[ix] = pd.DataFrame(X[ix]).rolling(w, min_periods=w).median().shift(1).to_numpy()
        return out
    vmed1 = clock_med(V1); cumv = np.nancumsum(np.nan_to_num(V1), axis=1); cumv_med = clock_med(cumv)
    # ---------- bars on 5m / 15m / 1h ----------
    TF = {}
    for nm, k in (("5", 5), ("15", 15), ("60", 60)):
        b = bars_tf(r, k); b["rng"] = b["h"] - b["l"]
        b["atr"] = per_era(b, lambda g: g["rng"].rolling(20, min_periods=20).mean())
        b["sma"] = per_era(b, lambda g: g["c"].rolling(20, min_periods=20).mean()); b["sd"] = per_era(b, lambda g: g["c"].rolling(20, min_periods=20).std(ddof=0))
        dc = per_era(b, lambda g: g["c"].ffill().diff()); up = dc.clip(lower=0); dn = (-dc).clip(lower=0)
        au = per_era(pd.DataFrame({"x": up, "era": b["era"]}), lambda g: g["x"].ewm(alpha=1 / 14, adjust=False, min_periods=14).mean())
        ad = per_era(pd.DataFrame({"x": dn, "era": b["era"]}), lambda g: g["x"].ewm(alpha=1 / 14, adjust=False, min_periods=14).mean())
        b["rsi_c"] = 100 * au / (au + ad) - 50
        for kk in (8, 20, 60, 120, 250):
            b[f"ema{kk}"] = pd.concat([pd.Series(ema_seeded(g["c"].to_numpy(float), kk), index=g.index) for _, g in b.groupby("era", sort=False)]).reindex(b.index)
        ns = int(np.ceil(NM / k)); b["vmed"] = clock_med(b["v"].to_numpy().reshape(nd, ns)).reshape(-1)
        TF[nm] = (b, ns, k)
    b5, ns5, _ = TF["5"]; b15, ns15, _ = TF["15"]; b60, ns60, _ = TF["60"]
    # ---------- decision rows ----------
    sess = pd.Series(days).groupby(era_d).rank(method="dense").to_numpy()
    R = pd.DataFrame([(d, m) for d in days for m in DEC], columns=["di", "m"]); R = R[R["di"].map(dict(zip(days, sess))) >= 23].reset_index(drop=True)
    di_i = R["di"].map(drow).to_numpy(); m = R["m"].to_numpy(); j = m - 571; F = pd.DataFrame({"di": R["di"], "m": m, "era": era_d[di_i], "sym": sym})
    c_t = C1[di_i, j]
    def g5(col, lag=0):                                                                 # 5m bar closed at m, minus lag bars (same session: NaN if before the session)
        bidx = (m - 570) // 5 - 1 - lag; ok = bidx >= 0
        flat = di_i * ns5 + np.where(ok, bidx, 0); v = b5[col].to_numpy()[flat]; return np.where(ok, v, np.nan)
    def gtf(b, ns, k, col, lag=0):                                                       # last CLOSED bar of 15m / 1h (scheduled end <= m), across sessions in era
        last = (m - 570) // k - 1 - lag; flat = di_i * ns + last
        v = np.full(len(m), np.nan); ok = (flat >= 0)
        v[ok] = b[col].to_numpy()[flat[ok]]; era_ok = np.zeros(len(m), bool); era_ok[ok] = b["era"].to_numpy()[flat[ok]] == F["era"].to_numpy()[ok]
        return np.where(era_ok, v, np.nan)
    A5 = g5("atr"); A15 = gtf(b15, ns15, 15, "atr"); A60 = gtf(b60, ns60, 60, "atr"); A1 = atr1[di_i, j]
    # daily table (continuous adjusted); k = daily close / 1m close on the previous kept day (constant within era)
    dly = daily.sort_values("di").reset_index(drop=True); dly["drng"] = dly["h"] - dly["l"]
    nr = dly[np.isfinite(dly["drng"])].copy(); assert not nr["reserved"].fillna(False).astype(bool).any(); nr["datr"] = nr["drng"].rolling(20, min_periods=20).mean(); nr["vm20"] = nr["v"].rolling(20, min_periods=20).mean()
    for kk in (8, 20, 60, 120, 250): dly[f"dema{kk}"] = ema_seeded(dly["c"].to_numpy(float), kk)
    dpos = {d: i for i, d in enumerate(dly["di"].to_numpy())}
    prev_i = np.searchsorted(dly["di"].to_numpy(), R["di"].to_numpy()) - 1        # previous trading day in the daily table (kept or not; works on a cut table)
    assert not dly["reserved"].fillna(False).astype(bool).to_numpy()[np.maximum(prev_i, 0)].any()
    last1m = {d: C1[i][np.isfinite(C1[i])][-1] for i, d in enumerate(days)}
    pk = np.full(len(R), np.nan)
    for idx, d in enumerate(R["di"].to_numpy()):
        pi_ = drow[d] - 1
        if pi_ >= 0 and era_d[pi_] == era_d[drow[d]]: pdk = days[pi_]; pk[idx] = dly["c"].iloc[dpos[pdk]] / last1m[pdk]
    dk = pk
    # ======================= B0 =======================
    for k_ in (1, 5, 15, 30, 60):
        jb = j - k_; ok = jb >= 0; add(F, f"b0_ret{k_}", np.where(ok, (c_t - C1[di_i, np.maximum(jb, 0)]) / A5, np.nan), sign=-1)
    o_day = O1[di_i, 0]; add(F, "b0_ret_open", (c_t - o_day) / A5, sign=-1)
    pdc = dly["c"].to_numpy()[prev_i] / dk; add(F, "b0_gap", (o_day - pdc) / A5, sign=-1)
    add(F, "b0_z5", (c_t - g5("sma")) / g5("sd"), sign=-1); add(F, "b0_rsi5", g5("rsi_c"), sign=-1)
    for nm, (b, ns, k) in (("15", TF["15"]), ("60", TF["60"])):
        add(F, f"b0_z{nm}", (c_t - gtf(b, ns, k, "sma")) / gtf(b, ns, k, "sd"), sign=-1); add(F, f"b0_rsi{nm}", gtf(b, ns, k, "rsi_c"), sign=-1)
    lows = np.column_stack([g5("l", q) for q in range(1, 7)]); highs = np.column_stack([g5("h", q) for q in range(1, 7)])
    n_before = np.sum(np.isfinite(lows), axis=1)
    add(F, "b0_uprun", np.where(n_before >= 3, (c_t - np.nanmin(lows, 1)) / A5, np.nan), partner="b0_dnrun")
    add(F, "b0_dnrun", np.where(n_before >= 3, (np.nanmax(highs, 1) - c_t) / A5, np.nan), partner="b0_uprun")
    h6 = np.column_stack([g5("h", q) for q in range(0, 6)]); l6 = np.column_stack([g5("l", q) for q in range(0, 6)])
    add(F, "b0_dist_hi", np.where(n_before >= 3, (np.nanmax(h6, 1) - c_t) / A5, np.nan), partner="b0_dist_lo")
    add(F, "b0_dist_lo", np.where(n_before >= 3, (c_t - np.nanmin(l6, 1)) / A5, np.nan), partner="b0_dist_hi")
    add(F, "b0_atr1_5", A1 * np.sqrt(5) / A5); add(F, "b0_atr5_15", A5 / A15); add(F, "b0_atr15_60", A15 / A60)
    vreg = W.vol_regime(r).set_index(["di", "m"])["v"]; add(F, "b0_v", vreg.reindex(pd.MultiIndex.from_arrays([R["di"], R["m"]])).to_numpy())
    dhi = np.fmax.accumulate(np.nan_to_num(H1, nan=-np.inf), axis=1)[di_i, j]; dlo = np.fmin.accumulate(np.nan_to_num(L1, nan=np.inf), axis=1)[di_i, j]
    nr_pos = {d: i for i, d in enumerate(nr["di"].to_numpy())}
    def nr_before(d):                                                                       # index in the non-reserved table of the last day before d
        return int(np.searchsorted(nr["di"].to_numpy(), d) - 1)
    nrb = np.array([nr_before(d) for d in R["di"]]); datr = nr["datr"].to_numpy()[nrb] / dk
    add(F, "b0_dayrange", (dhi - dlo) / datr)
    d1 = np.diff(C1, axis=1, prepend=np.nan); pe_num = np.full(len(m), np.nan); pe_den = np.full(len(m), np.nan)
    cs_d = np.nancumsum(np.nan_to_num(d1), axis=1); cs_a = np.nancumsum(np.abs(np.nan_to_num(d1)), axis=1)
    jb = j - 20; ok = jb >= 0; pe_num = np.where(ok, cs_d[di_i, j] - cs_d[di_i, np.maximum(jb, 0)], np.nan); pe_den = np.where(ok, cs_a[di_i, j] - cs_a[di_i, np.maximum(jb, 0)], np.nan)
    add(F, "b0_patheff", pe_num / np.where(pe_den > 0, pe_den, np.nan), sign=-1)
    bw = (b5["sd"] / b5["c"]).to_numpy(); bwm = pd.Series(bw).groupby(b5["era"].to_numpy()).transform(lambda x: x.rolling(100, min_periods=100).median()).to_numpy()
    b5["bwr"] = bw / bwm; add(F, "b0_bwr", g5("bwr"))
    add(F, "b0_vol5", g5("v") / g5("vmed")); add(F, "b0_volday", cumv[di_i, j] / cumv_med[di_i, j])
    cvv = np.nancumsum(np.nan_to_num(V1), axis=1); V60 = np.full_like(V1, np.nan); V60[:, 59] = cvv[:, 59]; V60[:, 60:] = cvv[:, 60:] - cvv[:, :-60]   # audit F5
    add(F, "b0_vol60", V60[di_i, j] / clock_med(V60)[di_i, j])
    add(F, "b0_clock", (m - 570) / 390.0); add(F, "b0_fomc", np.isin(R["di"], list(FOMC)) & (m >= 835) & (m <= 930)); add(F, "b0_slot10", (m >= 600) & (m <= 630))
    vx = vix[vix["di"] <= 20251031].reset_index(drop=True); vpos = np.searchsorted(vx["di"].to_numpy(), R["di"].to_numpy()) - 1
    vc = np.where(vpos >= 0, vx["close"].to_numpy()[np.maximum(vpos, 0)], np.nan); vc5 = np.where(vpos >= 5, vx["close"].to_numpy()[np.maximum(vpos - 5, 0)], np.nan)
    stale = R["di"].to_numpy() > 20251031; add(F, "b0_vix", np.where(stale, np.nan, vc)); add(F, "b0_vix5", np.where(stale, np.nan, vc - vc5))
    for kk in (8, 20, 60, 120, 250):
        add(F, f"b0_e5_{kk}", (c_t - g5(f"ema{kk}")) / A5, sign=-1)
        add(F, f"b0_e15_{kk}", (c_t - gtf(b15, ns15, 15, f"ema{kk}")) / A15, sign=-1); add(F, f"b0_e60_{kk}", (c_t - gtf(b60, ns60, 60, f"ema{kk}")) / A60, sign=-1)
        add(F, f"b0_ed_{kk}", (c_t - dly[f"dema{kk}"].to_numpy()[prev_i] / dk) / datr, sign=-1)
    for kk in (20, 60):
        add(F, f"b0_s5_{kk}", (g5(f"ema{kk}") - g5(f"ema{kk}", 5)) / A5, sign=-1)
        add(F, f"b0_s15_{kk}", (gtf(b15, ns15, 15, f"ema{kk}") - gtf(b15, ns15, 15, f"ema{kk}", 5)) / A15, sign=-1)
    def stack(E):
        ok = np.all(np.isfinite(E), 1); rk = np.argsort(np.argsort(E, 1), 1).astype(float); sp = np.arange(5, dtype=float)
        rc = 1 - 6 * ((rk - sp) ** 2).sum(1) / (5 * 24); return np.where(ok, rc, np.nan)
    add(F, "b0_stack5", stack(np.column_stack([g5(f"ema{kk}") for kk in (8, 20, 60, 120, 250)])), sign=-1)
    add(F, "b0_stackd", stack(np.column_stack([dly[f"dema{kk}"].to_numpy()[prev_i] for kk in (8, 20, 60, 120, 250)])), sign=-1)
    pdh = dly["h"].to_numpy()[prev_i] / dk; pdl = dly["l"].to_numpy()[prev_i] / dk
    orh = np.where(m >= 600, np.nanmax(H1[di_i, :30], 1), np.nan); orl = np.where(m >= 600, np.nanmin(L1[di_i, :30], 1), np.nan)
    LV = np.column_stack([pdh, pdl, pdc, o_day, orh, orl])
    above = np.where(LV > c_t[:, None], LV, np.inf); below = np.where(LV <= c_t[:, None], LV, -np.inf)
    Lup = np.min(above, 1); Ldn = np.max(below, 1); Lup = np.where(np.isfinite(Lup), Lup, np.nan); Ldn = np.where(np.isfinite(Ldn), Ldn, np.nan)
    for q in range(4):
        cq = g5("c", q); add(F, f"b0_lup{q}", (cq - Lup) / A5, partner=f"b0_ldn{q}", sign=-1); add(F, f"b0_ldn{q}", (cq - Ldn) / A5, partner=f"b0_lup{q}", sign=-1)
    add(F, "b0_dayhi", (c_t - dhi) / A5, partner="b0_daylo", sign=-1); add(F, "b0_daylo", (c_t - dlo) / A5, partner="b0_dayhi", sign=-1)
    tp = (H1 + L1 + C1) / 3; cpv = np.nancumsum(np.nan_to_num(tp * V1), 1); cv_ = np.nancumsum(np.nan_to_num(V1), 1)
    add(F, "b0_vwap", (c_t - cpv[di_i, j] / np.where(cv_[di_i, j] > 0, cv_[di_i, j], np.nan)) / A5, sign=-1)
    # ======================= B1 / B2: per closed bar =======================
    def bar_feats(tag, o, h, l, c, cprev, v, vm, atr, first):
        ret = np.where(first, c - o, c - cprev)
        add(F, f"b1_{tag}_ret", ret / atr, sign=-1); add(F, f"b1_{tag}_body", (c - o) / atr, sign=-1); add(F, f"b1_{tag}_rng", (h - l) / atr); add(F, f"b1_{tag}_rv", v / vm)
        add(F, f"b2_{tag}_uw", (h - np.maximum(o, c)) / atr, partner=f"b2_{tag}_lw"); add(F, f"b2_{tag}_lw", (np.minimum(o, c) - l) / atr, partner=f"b2_{tag}_uw")
    for q in range(8):                                                                       # 1m, same session
        jq = j - q; ok = jq >= 0; jq0 = np.maximum(jq, 0); jp = np.maximum(jq - 1, 0)
        gv = lambda X: np.where(ok, X[di_i, jq0], np.nan)  # noqa: E731
        bar_feats(f"m1_{q}", gv(O1), gv(H1), gv(L1), gv(C1), np.where(jq >= 1, C1[di_i, jp], np.nan), gv(V1), np.where(ok, vmed1[di_i, jq0], np.nan), A1, jq == 0)
    for q in range(8):                                                                       # 5m, same session
        bq = (m - 570) // 5 - 1 - q
        bar_feats(f"m5_{q}", g5("o", q), g5("h", q), g5("l", q), g5("c", q), g5("c", q + 1), g5("v", q), g5("vmed", q), A5, bq == 0)
    for nm, (b, ns, k), nlag in (("m15", TF["15"], 6), ("h1", TF["60"], 4)):
        A_ = A15 if nm == "m15" else A60
        for q in range(nlag):
            bar_feats(f"{nm}_{q}", gtf(b, ns, k, "o", q), gtf(b, ns, k, "h", q), gtf(b, ns, k, "l", q), gtf(b, ns, k, "c", q), gtf(b, ns, k, "c", q + 1),
                      gtf(b, ns, k, "v", q), gtf(b, ns, k, "vmed", q), A_, gtf(b, ns, k, "slot", q) == 0)
    for q in range(3):                                                                       # daily, previous non-reserved days
        ix = nrb - q; ok = ix >= 0; ix0 = np.maximum(ix, 0); ixp = np.maximum(ix - 1, 0)
        gn = lambda col, I=ix0: np.where(ok, nr[col].to_numpy()[I] / (dk if col in ("o", "h", "l", "c") else 1), np.nan)  # noqa: E731
        bar_feats(f"d_{q}", gn("o"), gn("h"), gn("l"), gn("c"), np.where(ix >= 1, nr["c"].to_numpy()[ixp] / dk, np.nan), gn("v"), gn("vm20"), datr, np.zeros(len(m), bool))
    # forming bars: 15m, 1h (scheduled grid), rolling 60 (same session), daily
    def forming(tag, start_j, atr):
        ok = start_j <= j; s0 = np.clip(start_j, 0, NM - 1)
        hh = np.array([np.nanmax(H1[d_, s:e + 1]) if (ok_ and e >= s) else np.nan for d_, s, e, ok_ in zip(di_i, s0, j, ok)])
        ll = np.array([np.nanmin(L1[d_, s:e + 1]) if (ok_ and e >= s) else np.nan for d_, s, e, ok_ in zip(di_i, s0, j, ok)])
        oo = O1[di_i, s0]; empty = ~ok
        add(F, f"b1_f{tag}_move", np.where(empty, 0, (c_t - oo) / atr), sign=-1); add(F, f"b1_f{tag}_rng", np.where(empty, 0, (hh - ll) / atr))
        add(F, f"b1_f{tag}_el", np.where(empty, 0, (j - s0 + 1) / {"15": 15, "60": 60, "r60": 60, "d": 390}[tag]))
        add(F, f"b2_f{tag}_uw", np.where(empty, 0, (hh - np.maximum(oo, c_t)) / atr), partner=f"b2_f{tag}_lw")
        add(F, f"b2_f{tag}_lw", np.where(empty, 0, (np.minimum(oo, c_t) - ll) / atr), partner=f"b2_f{tag}_uw")
    forming("15", ((m - 570) // 15) * 15, A15); forming("60", ((m - 570) // 60) * 60, A60); forming("r60", np.maximum(0, j - 59), A60); forming("d", np.zeros(len(m), int), datr)
    b0s = [g5("c", q) - g5("o", q) for q in range(3)]; rgs = [g5("h", q) - g5("l", q) for q in range(3)]
    add(F, "b1_thrust3", np.sum(b0s, 0) / np.sum(rgs, 0), sign=-1)
    # ---- B2 extras ----
    for tfn, (getter, A_) in (("5", (lambda col, q: g5(col, q), A5)), ("15", (lambda col, q: gtf(b15, ns15, 15, col, q), A15))):
        for q in range(3):
            hq, lq = getter("h", q), getter("l", q)
            for kk in (8, 20, 60):
                e = getter(f"ema{kk}", q)
                add(F, f"b2_{tfn}_{q}_he{kk}", (hq - e) / A_, partner=f"b2_{tfn}_{q}_le{kk}", sign=-1); add(F, f"b2_{tfn}_{q}_le{kk}", (lq - e) / A_, partner=f"b2_{tfn}_{q}_he{kk}", sign=-1)
            add(F, f"b2_{tfn}_{q}_hup", (hq - Lup) / A_, partner=f"b2_{tfn}_{q}_ldn", sign=-1); add(F, f"b2_{tfn}_{q}_ldn", (lq - Ldn) / A_, partner=f"b2_{tfn}_{q}_hup", sign=-1)
            add(F, f"b2_{tfn}_{q}_lup", (lq - Lup) / A_, partner=f"b2_{tfn}_{q}_hdn", sign=-1); add(F, f"b2_{tfn}_{q}_hdn", (hq - Ldn) / A_, partner=f"b2_{tfn}_{q}_lup", sign=-1)
    uw = lambda q: (g5("h", q) - np.maximum(g5("o", q), g5("c", q))) / A5  # noqa: E731
    lw = lambda q: (np.minimum(g5("o", q), g5("c", q)) - g5("l", q)) / A5  # noqa: E731
    bd = lambda q: (g5("c", q) - g5("o", q)) / A5  # noqa: E731
    add(F, "b2_cp_uw_run", uw(0) / np.maximum(F["b0_uprun"].to_numpy(), 0.25), partner="b2_cp_lw_run"); add(F, "b2_cp_lw_run", lw(0) / np.maximum(F["b0_dnrun"].to_numpy(), 0.25), partner="b2_cp_uw_run")
    add(F, "b2_cp_duw", (uw(0) - uw(2)) - (bd(0) - bd(2)), partner="b2_cp_dlw"); add(F, "b2_cp_dlw", (lw(0) - lw(2)) + (bd(0) - bd(2)), partner="b2_cp_duw")
    rv = lambda q: g5("v", q) / g5("vmed", q)  # noqa: E731
    add(F, "b2_cp_vw", rv(0) * (lw(0) - uw(0)) + rv(1) * (lw(1) - uw(1)), sign=-1)
    for q in range(2):                                                                       # inside the last two closed 5m bars
        bq = (m - 570) // 5 - 1 - q; ok = bq >= 0; s = np.where(ok, bq * 5, 0)
        o5, h5, l5, c5 = g5("o", q), g5("h", q), g5("l", q), g5("c", q)
        sub = lambda X: np.stack([X[di_i, s + t] for t in range(5)], 1)  # noqa: E731
        Hs, Ls, Vs, Cs = sub(H1), sub(L1), sub(V1), sub(C1)
        th = np.nanargmax(np.nan_to_num(Hs, nan=-np.inf), 1); tl = np.nanargmin(np.nan_to_num(Ls, nan=np.inf), 1)
        add(F, f"b2_in{q}_hl", np.where(ok, (th - tl) / 4.0, np.nan), sign=-1)
        mid = (Hs + Ls) / 2; vt = np.nansum(Vs, 1); top = np.maximum(o5, c5)[:, None]; bot = np.minimum(o5, c5)[:, None]
        add(F, f"b2_in{q}_vup", np.where(ok & (vt > 0), np.nansum(np.where(mid > top, Vs, 0), 1) / vt, np.nan), partner=f"b2_in{q}_vdn")
        add(F, f"b2_in{q}_vdn", np.where(ok & (vt > 0), np.nansum(np.where(mid < bot, Vs, 0), 1) / vt, np.nan), partner=f"b2_in{q}_vup")
        vwtp = np.nansum(((Hs + Ls + Cs) / 3) * Vs, 1) / np.where(vt > 0, vt, np.nan)
        add(F, f"b2_in{q}_cvw", np.where(ok, (c5 - vwtp) / (h5 - l5), np.nan), sign=-1)
    assert not ((F["di"] >= 20201223) & (F["di"] <= 20220107)).any() and F["di"].max() <= 20251119
    if not with_seq: return F
    # ---------- sequences for the networks: channels gap, body, upper wick, lower wick, close location - 0.5, log relative volume, session start ----------
    n = len(m); row_era = F["era"].to_numpy()
    def chans(o, h, l, c, cp, v, vm, first, atr, valid):
        a = atr[:, None]; rg = h - l
        X = np.stack([(o - cp) / a, (c - o) / a, (h - np.maximum(o, c)) / a, (np.minimum(o, c) - l) / a,
                      np.where(rg > 0, (c - l) / np.where(rg > 0, rg, 1) - 0.5, 0.0), np.log1p(np.clip(v / vm, 0, 50)), first.astype(float)], -1)
        X = np.where(np.isfinite(X), X, 0.0); X[~valid] = 0.0; return X
    def gather(flat_o, flat_h, flat_l, flat_c, flat_v, flat_vm, flat_first, flat_era, idx, atr):
        ok = (idx >= 0) & (idx < len(flat_c)); i0 = np.where(ok, idx, 0); ok &= flat_era[i0] == row_era[:, None]; ok &= np.isfinite(flat_c[i0])
        ip = np.maximum(i0 - 1, 0); cp = np.where(flat_first[i0] | (idx <= 0), flat_o[i0], flat_c[ip])
        return chans(flat_o[i0], flat_h[i0], flat_l[i0], flat_c[i0], cp, flat_v[i0], flat_vm[i0], flat_first[i0], atr, ok)
    eflat = np.repeat(era_d, NM); f1 = np.tile(np.arange(NM) == 0, nd)
    idx1 = (di_i * NM + j)[:, None] - np.arange(29, -1, -1)[None, :]
    S1 = gather(O1.reshape(-1), H1.reshape(-1), L1.reshape(-1), C1.reshape(-1), V1.reshape(-1), vmed1.reshape(-1), f1, eflat, idx1, A1)
    seqs = [S1]
    for (b, ns, k), L_, A_ in ((TF["5"], 24, A5), (TF["15"], 16, A15), (TF["60"], 14, A60)):
        last = (m - 570) // k - 1; idx = (di_i * ns + last)[:, None] - np.arange(L_ - 1, -1, -1)[None, :]
        first = (b["slot"].to_numpy() == 0)
        seqs.append(gather(b["o"].to_numpy(), b["h"].to_numpy(), b["l"].to_numpy(), b["c"].to_numpy(), b["v"].to_numpy(), b["vmed"].to_numpy(), first, b["era"].to_numpy(), idx, A_))
        if k > 5:                                                                                   # forming bar appended as the last step
            tag = "15" if k == 15 else "60"; mv = F[f"b1_f{tag}_move"].to_numpy(); rg = F[f"b1_f{tag}_rng"].to_numpy(); uw_ = F[f"b2_f{tag}_uw"].to_numpy(); lw_ = F[f"b2_f{tag}_lw"].to_numpy()
            clv = np.where(rg > 0, (np.maximum(mv, 0) + lw_) / np.where(rg > 0, rg, 1) - 0.5, 0.0)
            fb = np.stack([np.zeros(n), mv, uw_, lw_, clv, np.zeros(n), np.zeros(n)], -1)[:, None, :]; seqs.append(np.where(np.isfinite(fb), fb, 0.0))
    ix = nrb[:, None] - np.arange(9, -1, -1)[None, :]; okd = ix >= 0; i0 = np.maximum(ix, 0)
    dg = lambda col: nr[col].to_numpy()[i0] / (dk[:, None] if col in ("o", "h", "l", "c") else 1)  # noqa: E731
    cpd = np.where(ix >= 1, nr["c"].to_numpy()[np.maximum(i0 - 1, 0)] / dk[:, None], np.nan)
    SD = chans(dg("o"), dg("h"), dg("l"), dg("c"), cpd, dg("v"), dg("vm20"), np.zeros_like(ix, bool), datr, okd & np.isfinite(dg("c")))
    mv = F["b1_fd_move"].to_numpy(); rg = F["b1_fd_rng"].to_numpy(); uw_ = F["b2_fd_uw"].to_numpy(); lw_ = F["b2_fd_lw"].to_numpy()
    clv = np.where(rg > 0, (np.maximum(mv, 0) + lw_) / np.where(rg > 0, rg, 1) - 0.5, 0.0)
    fb = np.stack([F["b0_gap"].to_numpy() * 0, mv, uw_, lw_, clv, np.zeros(n), np.zeros(n)], -1)[:, None, :]
    seqs += [SD, np.where(np.isfinite(fb), fb, 0.0)]
    return F, np.clip(np.concatenate(seqs, 1), -6, 6).astype(np.float16)                       # steps: 30 + 24 + 17 + 15 + 11 = 97


def mirror_check(F, cols):
    X = F[cols].sample(min(1000, len(F)), random_state=20261204)
    def mirror(D): return pd.DataFrame({c: D[MIR[c][0]].to_numpy() * MIR[c][1] for c in cols}, index=D.index)
    ok = np.allclose(np.nan_to_num(mirror(mirror(X)).to_numpy(), nan=1e9), np.nan_to_num(X.to_numpy(), nan=1e9))
    sym_ok = all(MIR[MIR[c][0]][0] == c and MIR[MIR[c][0]][1] == MIR[c][1] for c in cols); return bool(ok and sym_ok)


CO = "--co" in sys.argv
if CO: sys.argv.remove("--co")
OUTW = os.path.join(HERE, "lw_out_co") if CO else OUT; os.makedirs(OUTW, exist_ok=True)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--seq":
    for sym in (sys.argv[2:] or SYMS):
        F, S = build(sym, with_seq=True, closes_only=CO); G = pd.read_parquet(os.path.join(OUTW, f"feat_{sym}.parquet"), columns=["di", "m"])
        assert (G["di"].to_numpy() == F["di"].to_numpy()).all() and (G["m"].to_numpy() == F["m"].to_numpy()).all()
        np.save(os.path.join(OUTW, f"seq_{sym}.npy"), S); print(sym, S.shape, flush=True)
    print("LW_SEQ_END"); sys.exit(0)
if __name__ == "__main__":
    syms = sys.argv[1:] or SYMS; rep = {}
    for sym in syms:
        F = build(sym, closes_only=CO); F.to_parquet(os.path.join(OUTW, f"feat_{sym}.parquet"), index=False)
        cols = [c for c in F.columns if c[:3] in ("b0_", "b1_", "b2_")]
        rep[sym] = {"rows": int(len(F)), "cols": len(cols), "nan_share_top": F[cols].isna().mean().sort_values(ascending=False).head(8).round(3).to_dict()}
        print(sym, rep[sym]["rows"], rep[sym]["cols"], flush=True)
    cols = [c for c in F.columns if c[:3] in ("b0_", "b1_", "b2_")]
    json.dump({c: list(MIR[c]) for c in cols}, open(os.path.join(OUTW, "lw_mirror_map.json"), "w"), indent=0)
    json.dump({"B0": [c for c in cols if c.startswith("b0_")], "B1": [c for c in cols if c.startswith("b1_")], "B2": [c for c in cols if c.startswith("b2_")]}, open(os.path.join(OUTW, "lw_columns.json"), "w"), indent=0)
    rep["mirror_check"] = mirror_check(F, cols); json.dump(rep, open(os.path.join(OUTW, "feat_report.json"), "w"), indent=1, default=str)
    print("MIRROR_CHECK", rep["mirror_check"]); print("LW_FEAT_END")
