"""v2 copy of a100_features_v1.py (v1 is archived unchanged). Only change: Kontoyiannis estimator form.
A100 stage 2 inputs: what the market looks like on EVERY timeframe at the signal minute (PREREG_2026-11-22_a100-search-v1.md,
stage 2). Completed bars only (last bar of each timeframe whose close is at or before the signal), plus the FORMING 1h / 4h / daily
bar built from 1m data up to the signal minute. build_features(P, vix, E) -> DataFrame aligned with E (columns setup, tf, bar, dir)."""
import numpy as np
import pandas as pd

np.seterr(all="ignore")
TFS = ("5m", "15m", "1h", "4h", "daily")
FORM = {"1h": [59, 119, 179, 239, 299, 359, 389], "4h": [239, 389], "daily": [389]}


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def wilder(x, p):
    return pd.Series(x).ewm(alpha=1 / p, adjust=False).mean().values


_ERF = np.frompyfunc(__import__("math").erf, 1, 1)
DESIGN = ("2016", "2017", "2018", "2019")


def _ffd_weights(d, thres=1e-4):
    """AFML 5.4 fixed-width window weights, written out explicitly (erratum: getWeights_FFD)."""
    w = [1.0]; k = 1
    while True:
        w_ = -w[-1] * (d - k + 1) / k
        if abs(w_) < thres:
            break
        w.append(w_); k += 1
    return np.array(w)


def _adf_t(y):
    """ADF t of b in dy_t = a + b*y_{t-1} + c*dy_{t-1} + e (lag 1), numpy only."""
    y = y[np.isfinite(y)]
    if len(y) < 50:
        return np.nan
    dy = np.diff(y); Y = dy[1:]; X = np.column_stack([np.ones(len(Y)), y[1:-1], dy[:-1]])
    beta, *_ = np.linalg.lstsq(X, Y, rcond=None); res = Y - X @ beta
    s2 = res @ res / (len(Y) - 3); cov = s2 * np.linalg.inv(X.T @ X)
    return beta[1] / np.sqrt(cov[1, 1])


def _ffd(x, d):
    w = _ffd_weights(d); out = np.full(len(x), np.nan)
    if len(x) > len(w):
        out[len(w) - 1:] = np.convolve(x, w, mode="valid")          # out[t] = sum_k w_k x_{t-k}
    return out


def _kontoyiannis(codes, w=50):
    """AFML 18.4: entropy rate (bits) from longest-match lengths, message = last 2w codes."""
    msg = bytes(codes.astype(np.uint8)); Ls = []
    for i in range(w, len(msg)):
        L = 1
        while i + L <= len(msg) and msg[i:i + L] in msg[i - w:i + L - 1]:
            L += 1
        Ls.append(L)
    # v2 fix (Antigravity 22 Nov): Kontoyiannis (1998) / AFML eq. 18.4 form H = log2(w) / mean(L), not mean(log2(w) / L)
    return np.log2(w) / np.mean(Ls) if Ls else np.nan


def afml_bar(B):
    """AFML ch. 17-19 inputs on completed bars (A100 addendum 1). Fits (FFD d, entropy bins) use 2016-19 bars only."""
    h, l, c, v, n, yr = B["h"], B["l"], B["c"], B["v"].astype(float), B["n"], B["yr"]
    des = np.isin(yr, DESIGN); roll = lambda x, k=20: pd.Series(x).rolling(k, min_periods=k).mean().values
    lh = np.log(h / l); b2 = lh ** 2 + shift(lh, 1) ** 2
    g2 = np.log(np.maximum(h, shift(h, 1)) / np.minimum(l, shift(l, 1))) ** 2
    k_ = 3 - 2 * np.sqrt(2); al = (np.sqrt(2 * b2) - np.sqrt(b2)) / k_ - np.sqrt(g2 / k_)
    cs = np.clip(2 * (np.exp(al) - 1) / (1 + np.exp(al)), 0, None)
    dc = np.diff(c, prepend=np.nan)
    cov = pd.Series(dc).rolling(20).cov(pd.Series(shift(dc, 1))).values
    rollspr = 2 * np.sqrt(np.clip(-cov, 0, None)) / c
    r = np.diff(np.log(c), prepend=np.nan); dv = c * v
    ami = roll(np.where(dv > 0, np.abs(r) / dv, np.nan)) * 1e9
    sd = pd.Series(dc).rolling(50, min_periods=50).std().values
    z = np.where(sd > 0, dc / sd, np.nan); buy = 0.5 * (1 + _ERF(np.nan_to_num(z) / np.sqrt(2)).astype(float))
    imb = pd.Series(np.abs(2 * buy - 1) * v).rolling(20).sum().values; vpin = imb / pd.Series(v).rolling(20).sum().values
    lc = np.log(c); dstar = 1.0
    for d in np.round(np.arange(0.1, 1.01, 0.1), 1):
        if _adf_t(_ffd(lc, d)[des]) < -2.86:
            dstar = d; break
    ffd = _ffd(lc, dstar)
    edges = np.nanquantile(r[des], np.linspace(0.1, 0.9, 9)) if des.any() else np.nanquantile(r, np.linspace(0.1, 0.9, 9))
    codes = np.searchsorted(edges, np.nan_to_num(r)); ent = np.full(n, np.nan)
    for t in range(100, n):
        ent[t] = _kontoyiannis(codes[t - 99:t + 1]) / np.log2(10)
    return {"a_cs_bp": roll(cs) * 1e4, "a_roll_bp": rollspr * 1e4, "a_amihud": ami, "a_vpin": vpin,
            "a_ffd": ffd, "a_entropy": ent}, dstar


def per_bar(B):
    o, h, l, c, atr, n = B["o"], B["h"], B["l"], B["c"], B["atr"], B["n"]
    s = pd.Series(c); ema = s.ewm(span=20, adjust=False).mean().values
    ma = lambda k: s.rolling(k).mean().values
    m3, m10, m21 = ma(3), ma(10), ma(21)
    macd = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean(); hist = (macd - macd.ewm(span=9, adjust=False).mean()).values
    d = np.diff(c, prepend=np.nan); up, dn = wilder(np.nan_to_num(np.clip(d, 0, None)), 14), wilder(np.nan_to_num(np.clip(-d, 0, None)), 14)
    sd20 = s.rolling(20).std(ddof=0).values; rg = h - l
    lastH, lastL, lastK = np.full(n, np.nan), np.full(n, np.nan), np.full(n, -1.0)
    for known, i, kind, p in sorted(B["piv"]):
        (lastH if kind == "H" else lastL)[known:] = p; lastK[known:] = known
    sig = c * s.pct_change().ewm(span=36, adjust=False).std().values
    ew = {}
    for f_, sl_, sc in ((2, 8, 10.6), (4, 16, 7.5), (8, 32, 5.3), (16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)):
        ew[f_] = np.clip(sc * (s.ewm(span=f_, adjust=False).mean() - s.ewm(span=sl_, adjust=False).mean()).values / sig, -20, 20)
    nr = lambda k: rg <= pd.Series(rg).rolling(k).min().values
    return {
        "st": B["st"].astype(float), "dHi": (c - lastH) / atr, "dLo": (c - lastL) / atr, "since_piv": np.arange(n) - lastK,
        "ema_pos": (c - ema) / atr, "ema_slope": (ema - shift(ema, 5)) / atr,
        "ma_align": np.where((m3 > m10) & (m10 > m21), 1.0, np.where((m3 < m10) & (m10 < m21), -1.0, 0.0)),
        "macd_h": hist / atr, "rsi": 100 * up / (up + dn), "bb_z": (c - ma(20)) / sd20,
        "atr_bp": atr / c * 1e4, "atr_ratio": atr / pd.Series(atr).rolling(100, min_periods=20).median().values, "rv": B["rv"],
        "clv": (c - l) / rg, "body": np.abs(c - o) / rg, "r3": (c - shift(c, 3)) / atr, "r10": (c - shift(c, 10)) / atr,
        "nr4": nr(4).astype(float), "nr7": nr(7).astype(float), "inside": ((h < shift(h, 1)) & (l > shift(l, 1))).astype(float),
        "ew4": ew[4], "ewc": np.clip(1.3 * np.mean([ew[k] for k in ew], 0), -20, 20)}


FFD_D = {}                                                            # fitted d per timeframe (2016-19 bars), for the export log


def build_features(P, vix, E):
    G = P.G; Om, Hm, Lm, Cm, Vm = G["open"], G["high"], G["low"], G["close"], G["volume"]
    SB = {tf: P.bars(tf) for tf in set(E.tf)}
    sday = np.empty(len(E), np.int64); sm = np.empty(len(E), np.int64)
    for tf, B in SB.items():
        msk = (E.tf == tf).values; k = E.bar.values[msk]; sday[msk] = B["day"][k]; sm[msk] = B["endm"][k]
    key = sday * 1000 + sm; out = {}
    agree, n_up, n_dn = np.zeros(len(E)), np.zeros(len(E)), np.zeros(len(E))
    dirv = E.dir.values.astype(float)
    for tf in TFS:
        B = P.bars(tf); F = per_bar(B); FA, dstar = afml_bar(B); F.update(FA); FFD_D[tf] = dstar
        j = np.searchsorted(B["key"], key, side="right") - 1; ok = j >= 0; jj = np.clip(j, 0, None)
        for name, arr in F.items():
            out[f"{tf}_{name}"] = np.where(ok, arr[jj], np.nan)
        stv = np.where(ok, B["st"][jj], 0); n_up += stv > 0; n_dn += stv < 0; agree += np.sign(stv) == dirv
        if tf == "15m":
            atr15 = np.where(ok, B["atr"][jj], np.nan)
        if tf in FORM:
            ends = np.array(FORM[tf]); e_end = ends[np.searchsorted(ends, sm)]; idx = np.searchsorted(ends, sm)
            start = np.where(idx > 0, ends[np.clip(idx - 1, 0, None)] + 1, 0)
            fo, fh, fl, fc = (np.empty(len(E)) for _ in range(4))
            for q in range(len(E)):
                d_, a_, b_ = sday[q], start[q], sm[q]
                fo[q] = Om[d_, a_]; fh[q] = Hm[d_, a_:b_ + 1].max(); fl[q] = Lm[d_, a_:b_ + 1].min(); fc[q] = Cm[d_, b_]
            atr_t = np.where(ok, B["atr"][jj], np.nan); fr = fh - fl
            out[f"{tf}_form_ret"] = (fc - fo) / atr_t; out[f"{tf}_form_pos"] = np.where(fr > 0, (fc - fl) / fr, 0.5)
            out[f"{tf}_form_rng"] = fr / atr_t; out[f"{tf}_form_done"] = (b_arr := sm - start + 1) / (e_end - start + 1)
    out["x_n_up"], out["x_n_dn"], out["x_agree"] = n_up, n_dn, agree
    # session and levels (prices in 15m ATR)
    px = Cm[sday, sm]; prev = np.clip(sday - 1, 0, None)
    pdh, pdl, pdc = Hm[prev].max(1), Lm[prev].min(1), Cm[prev, -1]
    out["s_minute"] = sm.astype(float); out["s_weekday"] = pd.to_datetime(P.DAYS[sday]).dayofweek.values.astype(float)
    out["s_gap_bp"] = np.where(sday > 0, (Om[sday, 0] / pdc - 1) * 1e4, np.nan)
    for nm, lv in (("pdh", pdh), ("pdl", pdl), ("pdc", pdc)):
        out[f"s_d_{nm}"] = np.where(sday > 0, (px - lv) / atr15, np.nan)
    orh, orl = Hm[:, :30].max(1)[sday], Lm[:, :30].min(1)[sday]; okor = sm >= 29
    out["s_d_orh"], out["s_d_orl"] = np.where(okor, (px - orh) / atr15, np.nan), np.where(okor, (px - orl) / atr15, np.nan)
    tp = (Hm + Lm + Cm) / 3; cv, cpv = np.cumsum(Vm, 1), np.cumsum(tp * Vm, 1)
    vw = cpv[sday, sm] / np.where(cv[sday, sm] > 0, cv[sday, sm], np.nan); out["s_vwap"] = (px - vw) / atr15
    DL = P.day_levels(); above, below = np.full(len(E), np.nan), np.full(len(E), np.nan)
    for q in range(len(E)):
        dl = DL.get(int(sday[q]))
        if dl is None:
            continue
        act = dl[dl[:, 1] <= sm[q], 0]; dd = (act - px[q]) / atr15[q]
        if (dd > 0).any():
            above[q] = dd[dd > 0].min()
        if (dd <= 0).any():
            below[q] = dd[dd <= 0].max()
    out["s_lvl_above"], out["s_lvl_below"] = above, below
    vc = vix.CLOSE.reindex(P.DAYS).values; vprev = np.r_[np.nan, vc[:-1]]                  # prior session's VIX close only
    vpct = pd.Series(vprev).rolling(252, min_periods=60).rank(pct=True).values
    out["v_vix"], out["v_vix_chg"], out["v_vix_pct"] = vprev[sday], (vprev - np.r_[np.nan, vprev[:-1]])[sday], vpct[sday]
    # the signal itself
    so, sh_, sl_, sc_ = (np.empty(len(E)) for _ in range(4)); satr = np.empty(len(E))
    for tf, B in SB.items():
        msk = (E.tf == tf).values; k = E.bar.values[msk]
        so[msk], sh_[msk], sl_[msk], sc_[msk], satr[msk] = B["o"][k], B["h"][k], B["l"][k], B["c"][k], B["atr"][k]
    rg = sh_ - sl_
    out["g_dir"] = dirv; out["g_tf"] = E.tf.map({"15m": 15, "1h": 60, "4h": 240, "daily": 390}).values.astype(float)
    out["g_clv"], out["g_body"], out["g_rng"] = np.where(rg > 0, (sc_ - sl_) / rg, 0.5), np.where(rg > 0, np.abs(sc_ - so) / rg, 0), rg / satr
    X = pd.DataFrame(out)
    # ---- confluence (owner 22 Nov): every indicator on every timeframe votes up / down / neutral; count how many agree with the trade
    sg = lambda a: np.sign(np.nan_to_num(a))
    V = {}
    for tf in TFS:
        q = lambda n_: X[f"{tf}_{n_}"].values
        V.update({f"{tf}_st": sg(q("st")), f"{tf}_ema": sg(q("ema_pos")), f"{tf}_slope": sg(q("ema_slope")), f"{tf}_ma": sg(q("ma_align")),
                  f"{tf}_macd": sg(q("macd_h")), f"{tf}_rsi": sg(q("rsi") - 50), f"{tf}_bb": sg(q("bb_z")), f"{tf}_r3": sg(q("r3")),
                  f"{tf}_r10": sg(q("r10")), f"{tf}_clv": sg(q("clv") - 0.5), f"{tf}_ew4": sg(q("ew4")), f"{tf}_ewc": sg(q("ewc")),
                  f"{tf}_swing": np.where(q("dHi") > 0, 1.0, np.where(q("dLo") < 0, -1.0, 0.0))})
        if tf in FORM:
            V[f"{tf}_form"] = sg(q("form_ret"))
    V.update({"s_vwap": sg(X.s_vwap.values), "s_pdc": sg(X.s_d_pdc.values), "s_gap": sg(X.s_gap_bp.values),
              "s_or": np.where(X.s_d_orh.values > 0, 1.0, np.where(X.s_d_orl.values < 0, -1.0, 0.0))})
    VM = np.column_stack(list(V.values())) * dirv[:, None]          # +1 = agrees with the trade, -1 = against
    cf = {"cf_n": np.full(len(E), VM.shape[1], float), "cf_agree": (VM > 0).sum(1).astype(float), "cf_against": (VM < 0).sum(1).astype(float)}
    cf["cf_share"] = cf["cf_agree"] / VM.shape[1]; cf["cf_net"] = (cf["cf_agree"] - cf["cf_against"]) / VM.shape[1]
    names = list(V)
    for tf in TFS:                                                   # per timeframe: all its indicators together
        m = [i for i, n_ in enumerate(names) if n_.startswith(tf + "_")]; cf[f"cf_tf_{tf}"] = VM[:, m].mean(1)
    for fam in ("st", "ema", "slope", "ma", "macd", "rsi", "bb", "r3", "r10", "clv", "ew4", "ewc", "swing"):   # per indicator: all timeframes
        m = [i for i, n_ in enumerate(names) if n_.endswith("_" + fam)]; cf[f"cf_ind_{fam}"] = VM[:, m].mean(1)
    X = pd.concat([X, pd.DataFrame(cf)], axis=1)
    return X.astype("float32")
