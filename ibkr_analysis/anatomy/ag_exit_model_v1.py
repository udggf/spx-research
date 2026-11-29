"""Intraday Exit Model for Dip-buy calls v2.0 (SPY options).

Pre-registered in PREREG_2026-11-25_antigravity-exit-model_v1.md before fitting any model.
Track 1 (Official Verdict, 100% REAL close bids): 3 model families deciding at each close using
  that day's 1-minute SPY behaviour + EOD state, LOYO 2016-2025 + 300 placebo runs.
Track 2 (Owner Addendum, ESTIMATE ONLY, never counts toward verdict): 3 matching families checking
  every 15 minutes intraday (09:45..16:00 ET), priced via prior-close real-quote IV Black-Scholes
  (real close bid at 16:00), LOYO 2016-2025 + 300 placebo runs.

Usage:
  py -3.14 -I -X utf8 ag_exit_model_v1.py
"""
import contextlib
import io
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

ANAT = r"D:\0dte\ibkr_analysis\anatomy"
OPT_PATH = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
MIN_PATH = r"D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet"
TRADES_CSV = os.path.join(ANAT, "ag_exit_trades_v1.csv")
SUMMARY_JSON = os.path.join(ANAT, "ag_exit_summary_v1.json")

SEED = 20261125
N_PLACEBO = 300
CO = 0.007

FEAT_NAMES_EOD = [
    "eod_u_now", "eod_vs_sma5", "eod_days_held",
    "intra_close_pos", "intra_last_hour", "intra_first_hour", "intra_vs_vwap", "intra_range_rel",
]
FEAT_NAMES_15M = [
    "u_now_15m", "vs_sma5_15m", "time_held_15m",
    "bar_pos_in_day", "ret_last_15m", "ret_last_60m", "fade_from_high", "vs_vwap_sofar",
]


def u10(v):
    """Log-utility of a call value ratio v = (bid - 2*CO)/paid at 10% sizing (return r = v - 1)."""
    return np.log(np.maximum(1.0 + 0.10 * (v - 1.0), 0.05))


def money_yr(rets, yrs):
    if len(rets) == 0:
        return float("nan")
    return float(np.log(np.maximum(1.0 + 0.10 * np.asarray(rets, dtype=np.float64), 1e-9)).sum() / yrs * 100.0)


def max_dd_10(rets):
    if len(rets) == 0:
        return 0.0
    eq = np.cumprod(np.maximum(1.0 + 0.10 * np.asarray(rets, dtype=np.float64), 0.0))
    pk = np.maximum.accumulate(np.maximum(eq, 1.0))
    return float((1.0 - eq / pk).max() * 100.0)


def bs_call_scalar(S, K, T, sig, r=0.02):
    if T <= 1e-9:
        return max(S - K, 0.0)
    v = sig * math.sqrt(T)
    if v <= 1e-9:
        return max(S - K * math.exp(-r * T), 0.0)
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    d2 = d1 - v
    n1 = 0.5 * (1.0 + math.erf(d1 / math.sqrt(2.0)))
    n2 = 0.5 * (1.0 + math.erf(d2 / math.sqrt(2.0)))
    return S * n1 - K * math.exp(-r * T) * n2


def invert_iv(price, S, K, T, fallback_iv, r=0.02):
    """Invert Black-Scholes IV from real close bid via 40-step bisection (zero look-ahead)."""
    if not math.isfinite(price) or T <= 1e-6:
        return fallback_iv
    intrinsic = max(S - K * math.exp(-r * T), 0.0)
    if price <= intrinsic + 0.01:
        return fallback_iv
    lo, hi = 0.03, 3.00
    if bs_call_scalar(S, K, T, lo, r) >= price:
        return lo
    if bs_call_scalar(S, K, T, hi, r) <= price:
        return hi
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if bs_call_scalar(S, K, T, mid, r) < price:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def load_be_namespace():
    """Reuse entries, build_real, sell_value, base_k verbatim from optB_partBE_exit_model_v1.py."""
    src = open(os.path.join(ANAT, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = ")[0]
    argv0 = sys.argv
    sys.argv = ["x", ANAT, OPT_PATH]
    NS = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "be", "exec"), NS)
    sys.argv = argv0
    return NS


def compute_atr20_pct(d):
    daily = pd.read_csv(os.path.join(ANAT, "optB_out_v1", "stitched_daily_now.csv"))
    daily["date"] = daily["date"].astype(str).str[:10]
    daily = daily.set_index("date").reindex(d)
    hl_pct = ((daily["high"].values - daily["low"].values) / np.maximum(daily["close"].values, 1e-6))
    return pd.Series(hl_pct).rolling(20).mean().shift(1).values


def load_minute_days(need_dates):
    tbl = ds.dataset(MIN_PATH, format="parquet").to_table(
        columns=["d", "m", "open", "high", "low", "close", "volume"],
        filter=ds.field("d").isin(sorted(need_dates)),
    )
    df = tbl.to_pandas()
    df["d"] = df["d"].astype(str).str[:10]
    df = df[(df["m"] >= 570) & (df["m"] <= 959)].sort_values(["d", "m"], kind="mergesort")
    out = {}
    for dt_str, grp in df.groupby("d", sort=False):
        out[dt_str] = (
            grp["m"].values.astype(np.int32),
            grp["open"].values.astype(np.float64),
            grp["high"].values.astype(np.float64),
            grp["low"].values.astype(np.float64),
            grp["close"].values.astype(np.float64),
            grp["volume"].values.astype(np.float64),
        )
    return out


def compute_day_intraday_feats(bars, atr20_val):
    m, o, h, l, cl, vol = bars
    m_last = int(m[-1])
    O_day = float(o[0])
    C_day = float(cl[-1])
    H_day = float(h.max())
    L_day = float(l.min())

    # First 60 minutes (09:30..10:29 -> m <= 629)
    idx_1h = np.where(m <= 629)[0]
    C_first1h = float(cl[idx_1h[-1]]) if len(idx_1h) else C_day

    # Last 60 minutes before day's close (handles half-days cleanly)
    idx_last1h = np.where(m >= max(m_last - 59, 570))[0]
    O_last1h = float(o[idx_last1h[0]]) if len(idx_last1h) else O_day

    # Day VWAP
    tp = (h + l + cl) / 3.0
    vsum = float(vol.sum())
    vwap = float((tp * vol).sum() / vsum) if vsum > 0 else C_day

    close_pos = (C_day - L_day) / max(H_day - L_day, 1e-6)
    last_hr = C_day / O_last1h - 1.0
    first_hr = C_first1h / O_day - 1.0
    vs_vwap = C_day / vwap - 1.0
    atr = atr20_val if (atr20_val is not None and math.isfinite(atr20_val) and atr20_val > 1e-4) else 0.01
    range_rel = ((H_day - L_day) / max(C_day, 1e-6)) / atr
    return np.array([close_pos, last_hr, first_hr, vs_vwap, range_rel], dtype=np.float64)


def attach_contract_meta_and_15m(NS, paths, min_by_date):
    """Match exact build_real contracts to extract (ex, K, paid, real_bids) for Track 2 15m pricing."""
    d, c, vix, skew, TR, HMAX = NS["d"], NS["c"], NS["vix"], NS["skew"], NS["TR"], NS["HMAX"]
    need = set()
    for p in paths:
        need.update(d[p["i"] : p["i"] + p["L"] + 1])
    Q = ds.dataset(OPT_PATH, format="parquet").to_table(
        columns=["date", "expiry", "strike", "right", "bid", "ask"],
        filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need)),
    ).to_pandas().drop_duplicates()
    Q["date"] = Q.date.astype(str).str[:10]
    Q["expiry"] = Q.expiry.astype(str).str[:10]
    Q = Q.set_index(["date", "expiry", "strike"]).sort_index()

    calib_abs_err = []
    calib_pct_err = []
    calib_signed_err = []

    for p in paths:
        i = p["i"]
        tg = p["tg"]
        Tcfg = TR[tg]
        day = Q.loc[d[i]]
        exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= Tcfg["md"])
        ex = exps[0]
        ch = day.loc[ex]
        ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
        K = float(ch.index.values[np.argmin(np.abs(ch.index.values - Tcfg["m"] * c[i]))])
        paid = float(np.atleast_1d(ch.loc[K, "ask"])[0])
        entry_bid = float(np.atleast_1d(ch.loc[K, "bid"])[0])
        p["ex"] = ex
        p["K"] = K
        p["paid"] = paid

        # Real bids on days 0..L (day 0 = entry bid)
        real_bids = [entry_bid]
        for t in range(1, p["L"] + 1):
            try:
                b = float(np.atleast_1d(Q.loc[(d[i + t], ex, K), "bid"])[0])
            except KeyError:
                b = float("nan")
            real_bids.append(b)
            # Assert exact identity with build_real's val[t]
            if math.isfinite(b):
                v_chk = (b - 2.0 * CO) / paid
                assert abs(v_chk - p["val"][t]) < 1e-9, f"Contract mismatch on {d[i]} t={t}"
        p["real_bids"] = real_bids

        # Build 15-minute checkpoints across holding days t = 1..L
        # Each checkpoint: (day_t, minute_m, is_close, val_b, X_8)
        ck_day = []
        ck_min = []
        ck_val = []
        ck_X = []
        ex_ts = pd.Timestamp(ex)

        for t in range(1, p["L"] + 1):
            j = i + t
            # Invert IV strictly from prior close j-1 (zero look-ahead)
            cal_prev = max((ex_ts - pd.Timestamp(d[j - 1])).days, 0)
            T_prev = max(cal_prev / 365.0, 1e-6)
            fb_iv = float(skew(c[j - 1], K, vix[j - 1]))
            iv_prev = invert_iv(real_bids[t - 1], float(c[j - 1]), K, T_prev, fb_iv)

            cal_close = max((ex_ts - pd.Timestamp(d[j])).days, 0)

            # Calibration check at close j (comparing BS with iv_prev vs actual real bid_t)
            if math.isfinite(real_bids[t]):
                bs_at_close = bs_call_scalar(float(c[j]), K, max(cal_close / 365.0, 1e-9), iv_prev)
                err = bs_at_close - real_bids[t]
                calib_abs_err.append(abs(err))
                calib_pct_err.append(abs(err) / paid * 100.0)
                calib_signed_err.append(err / paid * 100.0)

            # Aggregate 1-minute bars of day j into 15-minute checkpoints
            m, o, h, l, cl, vol = min_by_date[d[j]]
            m_last = int(m[-1])
            span_min = max(m_last - 570, 1)

            # Running cumulative high, low, VWAP up to every minute
            tp = (h + l + cl) / 3.0
            cum_pv = np.cumsum(tp * vol)
            cum_v = np.cumsum(vol)
            run_h = np.maximum.accumulate(h)
            run_l = np.minimum.accumulate(l)

            # Checkpoints: every 15 minutes (m = 584, 599, ..., <= m_last), always including m_last
            # Bucket minute index k into 15m bars via (m - 570) // 15
            bkt = (m - 570) // 15
            # Last index of each 15-minute bucket
            change = np.empty(len(m), dtype=bool)
            change[:-1] = bkt[:-1] != bkt[1:]
            change[-1] = True
            end_idxs = np.flatnonzero(change)
            start_idxs = np.r_[0, end_idxs[:-1] + 1]

            prev4_sum = float(c[j - 4] + c[j - 3] + c[j - 2] + c[j - 1])

            for bi, (si, ei) in enumerate(zip(start_idxs, end_idxs)):
                mb = int(m[ei])
                is_close = (ei == len(m) - 1)
                S_b = float(cl[ei])
                O_15 = float(o[si])
                si_60 = start_idxs[max(0, bi - 3)]
                O_60 = float(o[si_60])
                H_sf = float(run_h[ei])
                L_sf = float(run_l[ei])
                vwap_sf = float(cum_pv[ei] / cum_v[ei]) if cum_v[ei] > 0 else S_b

                if is_close:
                    # Exact real close bid whenever available (same as Track 1)
                    if math.isfinite(real_bids[t]):
                        val_b = (real_bids[t] - 2.0 * CO) / paid
                    else:
                        # Cannot sell on a close with missing real bid unless forced at L
                        val_b = float("nan")
                else:
                    frac_left = (m_last - mb) / span_min
                    T_rem = max((cal_close + frac_left) / 365.0, 1e-6)
                    bid_est = bs_call_scalar(S_b, K, T_rem, iv_prev)
                    val_b = (bid_est - 2.0 * CO) / paid

                u_b = float(u10(val_b)) if math.isfinite(val_b) else float("nan")
                live_sma5 = (prev4_sum + S_b) / 5.0
                vs_sma5_b = S_b / live_sma5 - 1.0
                time_held_b = ((t - 1) + (mb - 570) / span_min) / 10.0

                bar_pos = (S_b - L_sf) / max(H_sf - L_sf, 1e-6)
                ret_15 = S_b / O_15 - 1.0
                ret_60 = S_b / O_60 - 1.0
                fade_hi = (H_sf - S_b) / max(S_b, 1e-6)
                vs_vwap = S_b / vwap_sf - 1.0

                ck_day.append(t)
                ck_min.append(mb)
                ck_val.append(val_b)
                ck_X.append([u_b, vs_sma5_b, time_held_b, bar_pos, ret_15, ret_60, fade_hi, vs_vwap])

        # Forced exit value at last checkpoint uses sell_value(p, L) if close bid was NaN
        if not math.isfinite(ck_val[-1]):
            ck_val[-1] = float(NS["sell_value"](p, p["L"]))
            ck_X[-1][0] = float(u10(ck_val[-1]))

        p["ck_day"] = np.array(ck_day, dtype=np.int32)
        p["ck_min"] = np.array(ck_min, dtype=np.int32)
        p["ck_val"] = np.array(ck_val, dtype=np.float64)
        p["ck_u"] = u10(p["ck_val"])
        p["ck_X"] = np.array(ck_X, dtype=np.float64)

    calib = dict(
        n_closes=len(calib_abs_err),
        median_abs_usd=round(float(np.median(calib_abs_err)), 3),
        mean_abs_usd=round(float(np.mean(calib_abs_err)), 3),
        median_abs_pct_paid=round(float(np.median(calib_pct_err)), 1),
        mean_abs_pct_paid=round(float(np.mean(calib_pct_err)), 1),
        mean_signed_pct_paid=round(float(np.mean(calib_signed_err)), 1),
    )
    return calib


def build_track1_arrays(NS, paths, min_by_date, atr20_pct):
    """Build compact Track 1 per-trade arrays: X_eod (L+1, 8), val (L+1,), u (L+1,), valid (L+1,)."""
    d, ac, sma5, sell_value = NS["d"], NS["ac"], NS["sma5"], NS["sell_value"]
    for p in paths:
        i = p["i"]
        L = p["L"]
        X = np.full((L + 1, 8), np.nan, dtype=np.float64)
        valid = np.zeros(L + 1, dtype=bool)
        for t in range(1, L + 1):
            j = i + t
            vt = p["val"][t]
            if np.isfinite(vt):
                valid[t] = True
                u_t = float(u10(vt))
            else:
                u_t = float("nan")
            vs_sma5 = float(ac[j] / sma5[j] - 1.0)
            days_held = t / 10.0
            intra = compute_day_intraday_feats(min_by_date[d[j]], float(atr20_pct[j]))
            X[t, 0] = u_t
            X[t, 1] = vs_sma5
            X[t, 2] = days_held
            X[t, 3:8] = intra
        p["X_eod"] = X
        p["valid_eod"] = valid
        # Effective sell value / utility at every day t = 1..L (matching sell_value)
        sv = np.array([np.nan] + [float(sell_value(p, t)) for t in range(1, L + 1)], dtype=np.float64)
        p["sv_eod"] = sv
        p["su_eod"] = u10(sv)
        p["year"] = int(p["date"][:4])


# ==============================================================================
# FAST VECTORIZED MODEL FITTERS (PURE NUMPY) FOR BOTH TRACK 1 AND TRACK 2
# ==============================================================================

def pack_dataset(paths, track):
    """Pack all trades into flat arrays + per-trade slices for ultra-fast LOYO & 300 placebos."""
    N = len(paths)
    years = np.array([p["year"] for p in paths], dtype=np.int32)
    tgs = np.array([p["tg"] for p in paths])
    is_ab = (tgs == "A") | (tgs == "B")
    kbs = np.array([p["kb"] for p in paths], dtype=np.int32)

    # For each trade n, extract its sequence of steps q = 0 .. M_n - 1 (last step M_n - 1 is forced exit)
    slices = []
    X_list = []
    u_list = []
    val_list = []
    day_list = []
    valid_dec_list = []  # whether step q < M_n - 1 has finite bid/val (can decide SELL)
    y_logit_list = []    # binary label: 1[u_q >= mean_{s > q, valid} u_s]

    cursor = 0
    for p in paths:
        if track == "EOD":
            L = p["L"]
            # Steps t = 1..L -> length M = L
            X = p["X_eod"][1 : L + 1].copy()
            val = p["sv_eod"][1 : L + 1].copy()
            u = p["su_eod"][1 : L + 1].copy()
            days = np.arange(1, L + 1, dtype=np.int32)
            vdec = p["valid_eod"][1 : L + 1].copy()
            vdec[-1] = False  # last step is forced exit, not a decision step
        else:
            X = p["ck_X"].copy()
            val = p["ck_val"].copy()
            u = p["ck_u"].copy()
            days = p["ck_day"].copy()
            vdec = np.isfinite(val) & np.isfinite(X[:, 0])
            vdec[-1] = False

        M = len(val)
        # Precompute binary label y_logit for each q < M - 1: u[q] >= mean of future valid u[s] (s > q)
        y_bin = np.zeros(M, dtype=np.float64)
        # Valid future outcomes include all s > q with finite val (and always M-1 which is forced exit)
        fut_ok = np.isfinite(u)
        fut_ok[-1] = True
        u_clean = np.where(fut_ok, u, 0.0)
        # Suffix sums from right
        suf_sum = np.cumsum(u_clean[::-1])[::-1]
        suf_cnt = np.cumsum(fut_ok.astype(np.int32)[::-1])[::-1]
        for q in range(M - 1):
            cnt = suf_cnt[q + 1]
            mean_fut = suf_sum[q + 1] / max(cnt, 1)
            y_bin[q] = 1.0 if (np.isfinite(u[q]) and u[q] >= mean_fut) else 0.0

        slices.append((cursor, cursor + M))
        X_list.append(X)
        u_list.append(u)
        val_list.append(val)
        day_list.append(days)
        valid_dec_list.append(vdec)
        y_logit_list.append(y_bin)
        cursor += M

    X_all = np.vstack(X_list)
    u_all = np.concatenate(u_list)
    val_all = np.concatenate(val_list)
    day_all = np.concatenate(day_list)
    vdec_all = np.concatenate(valid_dec_list)
    y_logit_all = np.concatenate(y_logit_list)

    # Trade index per flat row
    trade_id = np.empty(cursor, dtype=np.int32)
    for ti, (s, e) in enumerate(slices):
        trade_id[s:e] = ti

    # Precompute baseline return per trade (real close bid at kb)
    base_rets = np.array([float(p["sv_eod"][p["kb"]] - 1.0) for p in paths], dtype=np.float64)

    return dict(
        track=track, N=N, years=years, tgs=tgs, is_ab=is_ab, kbs=kbs,
        slices=slices, X=X_all, u=u_all, val=val_all, day=day_all,
        vdec=vdec_all, y_logit=y_logit_all, trade_id=trade_id, base_rets=base_rets,
    )


def fit_predict_f1_optstop(D, X_cur, tr_trades, te_trades, lam, rounds=6):
    """Log-utility Ridge optimal stopping (Longstaff-Schwartz policy iteration)."""
    slices = D["slices"]
    u = D["u"]
    vdec = D["vdec"]
    trade_id = D["trade_id"]

    tr_mask_rows = np.isin(trade_id, tr_trades) & vdec
    X_tr = X_cur[tr_mask_rows]
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd[sd == 0.0] = 1.0

    # Pre-standardize all rows once using ONLY training mu/sd
    Z_all = (X_cur - mu) / sd
    Z_tr_mat = np.c_[np.ones(len(X_tr)), Z_all[tr_mask_rows]]
    reg = lam * np.eye(Z_tr_mat.shape[1])
    reg[0, 0] = 0.0
    # Cholesky / solve LHS is constant across all 6 rounds!
    LHS = Z_tr_mat.T @ Z_tr_mat + reg
    ZT = Z_tr_mat.T

    # Flat index positions of training decision rows
    tr_row_idxs = np.flatnonzero(tr_mask_rows)
    # Pre-group training trade slices
    tr_slices = [slices[ti] for ti in tr_trades]

    beta = None
    for _ in range(rounds):
        if beta is None:
            # Round 0: continuation = forced exit at end of each trade
            cont_u = np.empty(len(u), dtype=np.float64)
            for s, e in tr_slices:
                cont_u[s:e] = u[e - 1]
        else:
            pred = beta[0] + Z_all @ beta[1:]
            sell_flag = vdec & (u >= pred)
            cont_u = np.empty(len(u), dtype=np.float64)
            for s, e in tr_slices:
                # Backward scan: at step q, continuation is first sell step s_ > q (else e - 1)
                nxt_val = u[e - 1]
                cont_u[e - 1] = nxt_val
                for q in range(e - 2, s - 1, -1):
                    cont_u[q] = nxt_val
                    if sell_flag[q]:
                        nxt_val = u[q]

        y = cont_u[tr_row_idxs]
        beta = np.linalg.solve(LHS, ZT @ y)

    # Predict on held-out trades
    pred_all = beta[0] + Z_all @ beta[1:]
    sell_all = vdec & (u >= pred_all)
    te_exits = {}
    for ti in te_trades:
        s, e = slices[ti]
        hits = np.flatnonzero(sell_all[s : e - 1])
        te_exits[ti] = s + int(hits[0]) if len(hits) else (e - 1)
    return te_exits, beta


def fit_logistic_irls(Z, y, lam, max_iter=20):
    """L2-regularized logistic regression via Newton-IRLS (intercept unpenalized)."""
    n_obs, p = Z.shape
    beta = np.zeros(p, dtype=np.float64)
    # Initialize intercept at log-odds of base rate
    p0 = float(np.clip(y.mean(), 1e-3, 1.0 - 1e-3))
    beta[0] = math.log(p0 / (1.0 - p0))
    reg = lam * np.eye(p)
    reg[0, 0] = 0.0
    for _ in range(max_iter):
        eta = np.clip(Z @ beta, -25.0, 25.0)
        prob = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(prob * (1.0 - prob), 1e-6)
        grad = Z.T @ (prob - y) + reg @ beta
        H = (Z.T * w) @ Z + reg
        step = np.linalg.solve(H, grad)
        beta -= step
        if float(np.max(np.abs(step))) < 1e-6:
            break
    return beta


def fit_predict_f2_logit(D, X_cur, tr_trades, te_trades, lam, tau_grid):
    """Logistic 'bounce is over' classifier with threshold tau chosen strictly on training A+B."""
    slices = D["slices"]
    vdec = D["vdec"]
    trade_id = D["trade_id"]
    val = D["val"]
    is_ab = D["is_ab"]

    tr_mask_rows = np.isin(trade_id, tr_trades) & vdec
    X_tr = X_cur[tr_mask_rows]
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd[sd == 0.0] = 1.0

    Z_all = (X_cur - mu) / sd
    Z_tr_mat = np.c_[np.ones(len(X_tr)), Z_all[tr_mask_rows]]
    y_tr = D["y_logit"][tr_mask_rows]
    beta = fit_logistic_irls(Z_tr_mat, y_tr, lam=lam)

    eta_all = np.clip(beta[0] + Z_all @ beta[1:], -25.0, 25.0)
    prob_all = 1.0 / (1.0 + np.exp(-eta_all))

    # Choose tau strictly on training A+B trades
    tr_ab = [ti for ti in tr_trades if is_ab[ti]]
    base_win_tr = float((D["base_rets"][tr_ab] > 0.0).mean()) if tr_ab else 0.0
    min_win_tr = base_win_tr - 0.10

    best_tau = tau_grid[len(tau_grid) // 2]
    best_obj = -1e18
    for tau in tau_grid:
        sell_t = vdec & (prob_all >= tau)
        rets = []
        for ti in tr_ab:
            s, e = slices[ti]
            hits = np.flatnonzero(sell_t[s : e - 1])
            q = s + int(hits[0]) if len(hits) else (e - 1)
            rets.append(val[q] - 1.0)
        rets = np.asarray(rets, dtype=np.float64)
        win_r = float((rets > 0.0).mean()) if len(rets) else 0.0
        if win_r < min_win_tr:
            continue
        obj = float(np.log(np.maximum(1.0 + 0.10 * rets, 1e-9)).sum())
        if obj > best_obj:
            best_obj = obj
            best_tau = tau

    sell_final = vdec & (prob_all >= best_tau)
    te_exits = {}
    for ti in te_trades:
        s, e = slices[ti]
        hits = np.flatnonzero(sell_final[s : e - 1])
        te_exits[ti] = s + int(hits[0]) if len(hits) else (e - 1)
    return te_exits, beta, best_tau


def eval_eod_f3_rule(D, X_cur, trades_idx, q_fade, q_strong):
    """Evaluate EOD-F3 baseline-anchored intraday override rule list."""
    slices = D["slices"]
    vdec = D["vdec"]
    day = D["day"]
    kbs = D["kbs"]
    exits = {}
    for ti in trades_idx:
        s, e = slices[ti]
        kb = int(kbs[ti])
        chosen = e - 1
        for q in range(s, e - 1):
            if not vdec[q]:
                continue
            dt_t = int(day[q])
            u_now = X_cur[q, 0]
            cpos = X_cur[q, 3]
            lhr = X_cur[q, 4]
            vw = X_cur[q, 6]
            if dt_t < kb:
                # Rule 1: early profit-lock on intraday fade
                if q_fade >= 0.0 and u_now > 0.0 and cpos <= q_fade and lhr <= 0.0:
                    chosen = q
                    break
            else:
                # dt_t >= kb: Rule 2 strong-close hold extension; else Rule 3 baseline sell
                if q_strong <= 1.0 and cpos >= q_strong and vw >= 0.0:
                    continue
                chosen = q
                break
        exits[ti] = chosen
    return exits


def fit_predict_eod_f3_rules(D, X_cur, tr_trades, te_trades):
    tr_ab = [ti for ti in tr_trades if D["is_ab"][ti]]
    val = D["val"]
    # Order grid so baseline default (-0.01, 1.01) wins ties
    grid = [
        (qf, qs)
        for qf in (-0.01, 0.25, 0.35, 0.45)
        for qs in (1.01, 0.90, 0.80, 0.70)
    ]
    best_pair = (-0.01, 1.01)
    best_obj = -1e18
    for qf, qs in grid:
        ex = eval_eod_f3_rule(D, X_cur, tr_ab, qf, qs)
        rets = np.array([val[ex[ti]] - 1.0 for ti in tr_ab], dtype=np.float64)
        obj = float(np.log(np.maximum(1.0 + 0.10 * rets, 1e-9)).sum())
        if obj > best_obj + 1e-12:
            best_obj = obj
            best_pair = (qf, qs)
    te_exits = eval_eod_f3_rule(D, X_cur, te_trades, best_pair[0], best_pair[1])
    return te_exits, best_pair


def eval_15m_f3_rule(D, X_cur, trades_idx, tp_mult, q_fade):
    """Evaluate 15m-F3 intraday profit-lock / fade override rule list (ESTIMATE ONLY)."""
    slices = D["slices"]
    vdec = D["vdec"]
    day = D["day"]
    val = D["val"]
    kbs = D["kbs"]
    exits = {}
    for ti in trades_idx:
        s, e = slices[ti]
        kb = int(kbs[ti])
        chosen = e - 1
        # Pre-locate baseline close checkpoint (last valid checkpoint on or before day == kb, matching sell_value)
        kb_close = e - 1
        for q in range(s, e):
            if day[q] == kb and np.isfinite(val[q]):
                kb_close = q
        if not np.isfinite(val[kb_close]):
            # Fallback to last valid checkpoint on or before day kb (matching sell_value)
            for q in range(e - 1, s - 1, -1):
                if day[q] <= kb and np.isfinite(val[q]):
                    kb_close = q
                    break
        for q in range(s, kb_close):
            if not vdec[q]:
                continue
            if tp_mult < 50.0 and val[q] >= tp_mult and X_cur[q, 4] <= 0.0 and X_cur[q, 6] >= q_fade:
                chosen = q
                break
        else:
            chosen = kb_close
        exits[ti] = chosen
    return exits


def fit_predict_15m_f3_rules(D, X_cur, tr_trades, te_trades):
    tr_ab = [ti for ti in tr_trades if D["is_ab"][ti]]
    val = D["val"]
    grid = [(99.0, 0.002)] + [
        (tp, qf)
        for tp in (1.25, 1.50, 1.75, 2.00)
        for qf in (0.001, 0.002, 0.004)
    ]
    best_pair = (99.0, 0.002)
    best_obj = -1e18
    for tp, qf in grid:
        ex = eval_15m_f3_rule(D, X_cur, tr_ab, tp, qf)
        rets = np.array([val[ex[ti]] - 1.0 for ti in tr_ab], dtype=np.float64)
        obj = float(np.log(np.maximum(1.0 + 0.10 * rets, 1e-9)).sum())
        if obj > best_obj + 1e-12:
            best_obj = obj
            best_pair = (tp, qf)
    te_exits = eval_15m_f3_rule(D, X_cur, te_trades, best_pair[0], best_pair[1])
    return te_exits, best_pair


def run_loyo_once(D, X_cur, family):
    """Run 10-fold leave-one-year-out over 2016..2025 for a single family."""
    years = D["years"]
    uniq_yrs = sorted(set(years.tolist()))
    stitched_exits = np.empty(D["N"], dtype=np.int32)
    fold_info = []

    for y in uniq_yrs:
        tr_trades = np.flatnonzero(years != y)
        te_trades = np.flatnonzero(years == y)
        if family == "EOD-F1_optstop":
            ex, beta = fit_predict_f1_optstop(D, X_cur, tr_trades, te_trades, lam=20.0, rounds=6)
            fold_info.append(dict(year=int(y), beta=beta.tolist()))
        elif family == "EOD-F2_logit":
            ex, beta, tau = fit_predict_f2_logit(D, X_cur, tr_trades, te_trades, lam=20.0, tau_grid=(0.45, 0.50, 0.55, 0.60, 0.65))
            fold_info.append(dict(year=int(y), beta=beta.tolist(), tau=tau))
        elif family == "EOD-F3_rules":
            ex, pair = fit_predict_eod_f3_rules(D, X_cur, tr_trades, te_trades)
            fold_info.append(dict(year=int(y), q_fade=pair[0], q_strong=pair[1]))
        elif family == "15m-F1_optstop":
            ex, beta = fit_predict_f1_optstop(D, X_cur, tr_trades, te_trades, lam=50.0, rounds=6)
            fold_info.append(dict(year=int(y), beta=beta.tolist()))
        elif family == "15m-F2_logit":
            ex, beta, tau = fit_predict_f2_logit(D, X_cur, tr_trades, te_trades, lam=50.0, tau_grid=(0.55, 0.60, 0.65, 0.70, 0.75))
            fold_info.append(dict(year=int(y), beta=beta.tolist(), tau=tau))
        elif family == "15m-F3_rules":
            ex, pair = fit_predict_15m_f3_rules(D, X_cur, tr_trades, te_trades)
            fold_info.append(dict(year=int(y), tp_mult=pair[0], q_fade=pair[1]))
        else:
            raise ValueError(family)
        for ti, q in ex.items():
            stitched_exits[ti] = q

    return stitched_exits, fold_info


def summarize_exits(D, exits_arr, paths):
    """Compute complete metrics across A+B, A, B, C, A+B+C, plus A+B ex-2-best."""
    val = D["val"]
    day = D["day"]
    years = D["years"]
    tgs = D["tgs"]
    kbs = D["kbs"]
    base_rets = D["base_rets"]
    mod_rets = np.array([float(val[q] - 1.0) for q in exits_arr], dtype=np.float64)
    mod_days = np.array([int(day[q]) for q in exits_arr], dtype=np.int32)

    out = {}
    for name, sel in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",)), ("C", ("C",)), ("A+B+C", ("A", "B", "C"))):
        m = np.isin(tgs, sel)
        rb = base_rets[m]
        rm = mod_rets[m]
        yr = years[m]
        kb_s = kbs[m]
        md_s = mod_days[m]
        m1 = yr <= 2019
        m2 = yr >= 2020

        # Without 2 best trades
        if len(rm) > 2:
            rm_ex2 = np.sort(rm)[:-2]
            rb_ex2 = np.sort(rb)[:-2]
            m_ex2_money = money_yr(rm_ex2, 10.0)
            b_ex2_money = money_yr(rb_ex2, 10.0)
            m_ex2_mean = float(rm_ex2.mean() * 100.0)
            b_ex2_mean = float(rb_ex2.mean() * 100.0)
        else:
            m_ex2_money = b_ex2_money = m_ex2_mean = b_ex2_mean = float("nan")

        # For Track 2, also check intraday exit fraction (m < m_last)
        if D["track"] == "15M":
            intra_ex = 0
            for ti in np.flatnonzero(m):
                s, _ = D["slices"][ti]
                q_local = exits_arr[ti] - s
                p = paths[ti]
                # Check if next checkpoint is same day -> exited intraday before close
                if q_local + 1 < len(p["ck_day"]) and p["ck_day"][q_local + 1] == p["ck_day"][q_local]:
                    intra_ex += 1
            intra_pct = round(intra_ex / max(int(m.sum()), 1) * 100.0, 1)
        else:
            intra_pct = 0.0

        out[name] = dict(
            n=int(m.sum()),
            n_1619=int(m1.sum()),
            n_2025=int(m2.sum()),
            base_win=round(float((rb > 0).mean() * 100.0), 1),
            mod_win=round(float((rm > 0).mean() * 100.0), 1),
            base_mean=round(float(rb.mean() * 100.0), 1),
            mod_mean=round(float(rm.mean() * 100.0), 1),
            base_days=round(float(kb_s.mean()), 2),
            mod_days=round(float(md_s.mean()), 2),
            earlier_pct=round(float((md_s < kb_s).mean() * 100.0), 1),
            same_day_pct=round(float((md_s == kb_s).mean() * 100.0), 1),
            later_pct=round(float((md_s > kb_s).mean() * 100.0), 1),
            intraday_exit_pct=intra_pct,
            base_m1619=round(money_yr(rb[m1], 4.0), 2),
            mod_m1619=round(money_yr(rm[m1], 4.0), 2),
            base_m2025=round(money_yr(rb[m2], 6.0), 2),
            mod_m2025=round(money_yr(rm[m2], 6.0), 2),
            base_mall=round(money_yr(rb, 10.0), 2),
            mod_mall=round(money_yr(rm, 10.0), 2),
            base_dd10=round(max_dd_10(rb), 1),
            mod_dd10=round(max_dd_10(rm), 1),
            base_ex2_mall=round(b_ex2_money, 2),
            mod_ex2_mall=round(m_ex2_money, 2),
            base_ex2_mean=round(b_ex2_mean, 1),
            mod_ex2_mean=round(m_ex2_mean, 1),
        )
    return out


def run_placebo(D, family, real_ab_mall, seed=SEED, n_runs=N_PLACEBO):
    """Shuffle the 5 intraday columns (cols 3:8) as coherent rows across valid decision points."""
    rng = np.random.default_rng(seed)
    X_base = D["X"]
    vdec_idx = np.flatnonzero(D["vdec"])
    intra_orig = X_base[vdec_idx, 3:8].copy()
    is_ab = D["is_ab"]
    val = D["val"]

    pl_scores = np.empty(n_runs, dtype=np.float64)
    X_work = X_base.copy()
    for b in range(n_runs):
        perm = rng.permutation(len(vdec_idx))
        X_work[vdec_idx, 3:8] = intra_orig[perm]
        ex, _ = run_loyo_once(D, X_work, family)
        rets_ab = np.array([val[ex[ti]] - 1.0 for ti in np.flatnonzero(is_ab)], dtype=np.float64)
        pl_scores[b] = money_yr(rets_ab, 10.0)

    n_beat = int((real_ab_mall > pl_scores).sum())
    pct_beat = n_beat / n_runs * 100.0
    return dict(
        n_runs=n_runs,
        n_beat=n_beat,
        pct_beat=round(pct_beat, 2),
        placebo_median=round(float(np.median(pl_scores)), 2),
        placebo_p95=round(float(np.percentile(pl_scores, 95)), 2),
        placebo_p983=round(float(np.percentile(pl_scores, 98.33)), 2),
        placebo_max=round(float(pl_scores.max()), 2),
    )


def summarize_learned(family, fold_info, feat_names):
    if "rules" in family:
        return dict(fold_choices=fold_info)
    betas = np.array([f["beta"][1:] for f in fold_info], dtype=np.float64)
    intercepts = np.array([f["beta"][0] for f in fold_info], dtype=np.float64)
    mean_b = betas.mean(axis=0)
    mean_abs = np.abs(betas).mean(axis=0)
    order = np.argsort(-mean_abs)
    top3 = [(feat_names[k], round(float(mean_b[k]), 4), round(float(mean_abs[k]), 4)) for k in order[:3]]
    out = dict(
        mean_intercept=round(float(intercepts.mean()), 4),
        mean_weights={feat_names[k]: round(float(mean_b[k]), 4) for k in range(len(feat_names))},
        top3_influential=top3,
    )
    if "tau" in fold_info[0]:
        out["taus"] = [f["tau"] for f in fold_info]
    return out


def main():
    t0 = time.time()
    print("=== LOADING ENGINE & 2016-2025 REAL TRADE PATHS ===", flush=True)
    NS = load_be_namespace()
    paths, dropped = NS["build_real"]("2016-01-04", "2025-12-23")
    d = NS["d"]
    print(f"Loaded {len(paths)} trades (dropped={dropped}) over 2016-01-04..2025-12-23", flush=True)

    need_dates = sorted(set(d[p["i"] + t] for p in paths for t in range(1, p["L"] + 1)))
    min_by_date = load_minute_days(need_dates)
    atr20_pct = compute_atr20_pct(d)
    print(f"Loaded 1-minute bars for {len(min_by_date)} holding days in {time.time() - t0:.1f}s", flush=True)

    build_track1_arrays(NS, paths, min_by_date, atr20_pct)
    calib_15m = attach_contract_meta_and_15m(NS, paths, min_by_date)
    print(f"Built Track 1 (EOD) & Track 2 (15m ESTIMATE ONLY) arrays in {time.time() - t0:.1f}s", flush=True)
    print(f"Track 2 IV-pricing calibration on {calib_15m['n_closes']} real closes: "
          f"median abs err ${calib_15m['median_abs_usd']:.3f} ({calib_15m['median_abs_pct_paid']:.1f}% of paid), "
          f"mean abs err ${calib_15m['mean_abs_usd']:.3f} ({calib_15m['mean_abs_pct_paid']:.1f}% of paid), "
          f"mean bias {calib_15m['mean_signed_pct_paid']:+.1f}% of paid", flush=True)

    D_eod = pack_dataset(paths, "EOD")
    D_15m = pack_dataset(paths, "15M")
    print(f"Track 1 decision days: {int(D_eod['vdec'].sum())} | Track 2 15m checkpoints: {int(D_15m['vdec'].sum())}", flush=True)

    results = dict(
        meta=dict(
            n_trades=len(paths), dropped=dropped,
            n_eod_decision_days=int(D_eod["vdec"].sum()),
            n_15m_checkpoints=int(D_15m["vdec"].sum()),
            n_placebo=N_PLACEBO, seed=SEED,
            track2_iv_calibration=calib_15m,
        ),
        track1_real_quotes={},
        track2_15m_estimate_only={},
    )

    all_exits = {}

    # ---- TRACK 1: OFFICIAL VERDICT (REAL CLOSE BIDS ONLY) ----
    print("\n" + "=" * 72, flush=True)
    print("TRACK 1: DAILY CLOSE DECISION USING INTRADAY BEHAVIOUR (REAL CLOSE BIDS)", flush=True)
    print("=" * 72, flush=True)
    for idx_f, fam in enumerate(("EOD-F1_optstop", "EOD-F2_logit", "EOD-F3_rules")):
        tf0 = time.time()
        ex_arr, finfo = run_loyo_once(D_eod, D_eod["X"], fam)
        all_exits[fam] = ex_arr
        stats = summarize_exits(D_eod, ex_arr, paths)
        ab = stats["A+B"]
        pl = run_placebo(D_eod, fam, ab["mod_mall"], seed=SEED + idx_f, n_runs=N_PLACEBO)
        learned = summarize_learned(fam, finfo, FEAT_NAMES_EOD)

        # Fixed confirmation criteria (§5.4)
        c1 = (ab["mod_m1619"] > ab["base_m1619"]) and (ab["mod_m2025"] > ab["base_m2025"])
        c2 = ab["mod_win"] >= (ab["base_win"] - 10.0)
        c3 = pl["pct_beat"] >= 98.3
        confirmed = bool(c1 and c2 and c3)

        results["track1_real_quotes"][fam] = dict(
            stats=stats, placebo=pl, learned=learned,
            checks=dict(beats_both_halves=c1, win_within_10pp=c2, beats_98_3_placebo=c3),
            confirmed=confirmed,
        )
        print(f"\n[{fam}] ({time.time() - tf0:.1f}s) -> CONFIRMED: {confirmed}", flush=True)
        print(f"  A+B (n={ab['n']}): mean {ab['base_mean']:+.1f}% -> {ab['mod_mean']:+.1f}% | "
              f"win {ab['base_win']:.1f}% -> {ab['mod_win']:.1f}% | days {ab['base_days']} -> {ab['mod_days']} "
              f"(earlier {ab['earlier_pct']}%, later {ab['later_pct']}%)", flush=True)
        print(f"  A+B money/yr 10%: 16-19 {ab['base_m1619']:+.2f} -> {ab['mod_m1619']:+.2f} ; "
              f"20-25 {ab['base_m2025']:+.2f} -> {ab['mod_m2025']:+.2f} ; "
              f"all {ab['base_mall']:+.2f} -> {ab['mod_mall']:+.2f} | dd10 {ab['base_dd10']}% -> {ab['mod_dd10']}%", flush=True)
        print(f"  A+B ex-2-best: money/yr {ab['base_ex2_mall']:+.2f} -> {ab['mod_ex2_mall']:+.2f} | "
              f"Placebo (300): beats {pl['n_beat']}/{pl['n_runs']} ({pl['pct_beat']:.1f}%, med {pl['placebo_median']:+.2f}, p98.3 {pl['placebo_p983']:+.2f})", flush=True)
        for sub in ("A", "B", "C"):
            s = stats[sub]
            print(f"    {sub} (n={s['n']:2d}): win {s['base_win']:.0f}%->{s['mod_win']:.0f}% | "
                  f"mean {s['base_mean']:+.1f}%->{s['mod_mean']:+.1f}% | "
                  f"money/yr 16-19 {s['base_m1619']:+.2f}->{s['mod_m1619']:+.2f} ; 20-25 {s['base_m2025']:+.2f}->{s['mod_m2025']:+.2f}", flush=True)

    # ---- TRACK 2: EVERY-15-MINUTE CHECK (ESTIMATE ONLY, NEVER COUNTS TOWARD VERDICT) ----
    print("\n" + "=" * 72, flush=True)
    print("TRACK 2: EVERY-15-MINUTE INTRADAY CHECK (ESTIMATE ONLY - NOT FOR VERDICT)", flush=True)
    print("=" * 72, flush=True)
    for idx_f, fam in enumerate(("15m-F1_optstop", "15m-F2_logit", "15m-F3_rules")):
        tf0 = time.time()
        ex_arr, finfo = run_loyo_once(D_15m, D_15m["X"], fam)
        all_exits[fam] = ex_arr
        stats = summarize_exits(D_15m, ex_arr, paths)
        ab = stats["A+B"]
        pl = run_placebo(D_15m, fam, ab["mod_mall"], seed=SEED + 100 + idx_f, n_runs=N_PLACEBO)
        learned = summarize_learned(fam, finfo, FEAT_NAMES_15M)

        c1 = (ab["mod_m1619"] > ab["base_m1619"]) and (ab["mod_m2025"] > ab["base_m2025"])
        c2 = ab["mod_win"] >= (ab["base_win"] - 10.0)
        c3 = pl["pct_beat"] >= 98.3

        results["track2_15m_estimate_only"][fam] = dict(
            stats=stats, placebo=pl, learned=learned,
            checks_estimate_only=dict(beats_both_halves=c1, win_within_10pp=c2, beats_98_3_placebo=c3),
        )
        print(f"\n[{fam} - ESTIMATE ONLY] ({time.time() - tf0:.1f}s)", flush=True)
        print(f"  A+B (n={ab['n']}): mean {ab['base_mean']:+.1f}% -> {ab['mod_mean']:+.1f}% | "
              f"win {ab['base_win']:.1f}% -> {ab['mod_win']:.1f}% | days {ab['base_days']} -> {ab['mod_days']} "
              f"(intraday exits {ab['intraday_exit_pct']}%, earlier day {ab['earlier_pct']}%, later day {ab['later_pct']}%)", flush=True)
        print(f"  A+B money/yr 10%: 16-19 {ab['base_m1619']:+.2f} -> {ab['mod_m1619']:+.2f} ; "
              f"20-25 {ab['base_m2025']:+.2f} -> {ab['mod_m2025']:+.2f} ; "
              f"all {ab['base_mall']:+.2f} -> {ab['mod_mall']:+.2f} | dd10 {ab['base_dd10']}% -> {ab['mod_dd10']}%", flush=True)
        print(f"  A+B ex-2-best: money/yr {ab['base_ex2_mall']:+.2f} -> {ab['mod_ex2_mall']:+.2f} | "
              f"Placebo (300): beats {pl['n_beat']}/{pl['n_runs']} ({pl['pct_beat']:.1f}%, med {pl['placebo_median']:+.2f}, p98.3 {pl['placebo_p983']:+.2f})", flush=True)
        for sub in ("A", "B", "C"):
            s = stats[sub]
            print(f"    {sub} (n={s['n']:2d}): win {s['base_win']:.0f}%->{s['mod_win']:.0f}% | "
                  f"mean {s['base_mean']:+.1f}%->{s['mod_mean']:+.1f}% | "
                  f"money/yr 16-19 {s['base_m1619']:+.2f}->{s['mod_m1619']:+.2f} ; 20-25 {s['base_m2025']:+.2f}->{s['mod_m2025']:+.2f}", flush=True)

    # ---- WRITE PER-TRADE CSV (ag_exit_trades_v1.csv) ----
    rows = []
    for ti, p in enumerate(paths):
        i = p["i"]
        kb = p["kb"]
        row = dict(
            entry_date=p["date"],
            trigger=p["tg"],
            expiry=p["ex"],
            strike=p["K"],
            paid=round(p["paid"], 3),
            max_L=p["L"],
            base_exit_day=kb,
            base_exit_date=d[i + kb],
            base_ret_pct=round(float(D_eod["base_rets"][ti] * 100.0), 2),
        )
        for fam, short in (("EOD-F1_optstop", "eod_f1"), ("EOD-F2_logit", "eod_f2"), ("EOD-F3_rules", "eod_f3")):
            q = int(all_exits[fam][ti])
            dt_t = int(D_eod["day"][q])
            row[f"{short}_exit_day"] = dt_t
            row[f"{short}_exit_date"] = d[i + dt_t]
            row[f"{short}_ret_pct"] = round(float((D_eod["val"][q] - 1.0) * 100.0), 2)
            for fi, fname in enumerate(FEAT_NAMES_EOD):
                v_f = D_eod["X"][q, fi]
                row[f"{short}_{fname}"] = round(float(v_f), 4) if math.isfinite(v_f) else None
        for fam, short in (("15m-F1_optstop", "est15m_f1"), ("15m-F2_logit", "est15m_f2"), ("15m-F3_rules", "est15m_f3")):
            q = int(all_exits[fam][ti])
            s, _ = D_15m["slices"][ti]
            ql = q - s
            dt_t = int(p["ck_day"][ql])
            mb = int(p["ck_min"][ql])
            hh, mm = divmod(mb + 1, 60)  # bar ending minute (584 -> 09:45, 959 -> 16:00)
            row[f"{short}_exit_day"] = dt_t
            row[f"{short}_exit_time_et"] = f"{hh:02d}:{mm:02d}"
            row[f"{short}_ret_pct"] = round(float((D_15m["val"][q] - 1.0) * 100.0), 2)
        rows.append(row)

    pd.DataFrame(rows).to_csv(TRADES_CSV, index=False)
    with open(SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)

    print(f"\nALL DONE in {time.time() - t0:.1f}s. Saved {TRADES_CSV} and {SUMMARY_JSON}.", flush=True)


if __name__ == "__main__":
    main()
