"""Real-Quote Intraday Exit Model (v2) for Dip-buy calls v2.0 (SPY options).

Pre-registered in PREREG_2026-11-25_antigravity-exit-model_v2.md (25 Nov 2026 15:18 AEST)
BEFORE fitting any model. Every sale is priced on a REAL 1-minute OPRA quote strictly >= T + 1
minute after the decision bar T.

Usage:
  py -3.14 -I -X utf8 ag_exit_model_v2.py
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
OPT_EOD = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
INTRA_OPT = os.path.join(ANAT, "optB_out_v1", "spy_intraday_calls_v2trades_v1.parquet")
PLAN_CSV = os.path.join(ANAT, "optB_out_v1", "spy_intraday_v2trades_plan_v1_trades.csv")
MIN_SPY = r"D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet"

TRADES_CSV = os.path.join(ANAT, "ag_exit_trades_v2.csv")
SUMMARY_JSON = os.path.join(ANAT, "ag_exit_summary_v2.json")

SEED = 20261125
N_PLACEBO = 300
COMM_RT = 0.014  # $0.007 each side

FEAT_NAMES = [
    "call_u_now",
    "call_giveback",
    "spy_vs_entry",
    "spy_giveback",
    "spy_vs_sma5",
    "spy_ret_30m",
    "spy_vs_vwap",
    "time_held_days",
]


def min_to_et(m_stamp):
    """Quote minute stamp m = market at END of SPY bar m (m=570 -> 09:31, m=958 -> 15:59)."""
    hh, mm = divmod(int(m_stamp) + 1, 60)
    return f"{hh:02d}:{mm:02d}"


def u10_from_ret(r):
    return np.log(np.maximum(1.0 + 0.10 * r, 0.05))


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


def load_be_namespace():
    src = open(os.path.join(ANAT, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = ")[0]
    argv0 = sys.argv
    sys.argv = ["x", ANAT, OPT_EOD]
    NS = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "be", "exec"), NS)
    sys.argv = argv0
    return NS


def load_spy_minutes(need_dates):
    tbl = ds.dataset(MIN_SPY, format="parquet").to_table(
        columns=["d", "m", "open", "high", "low", "close", "volume"],
        filter=ds.field("d").isin(sorted(need_dates)),
    )
    df = tbl.to_pandas()
    df["d"] = df["d"].astype(str).str[:10]
    df = df[(df["m"] >= 570) & (df["m"] <= 959)].sort_values(["d", "m"], kind="mergesort")
    out = {}
    for dt_s, g in df.groupby("d", sort=False):
        out[dt_s] = (
            g["m"].values.astype(np.int32),
            g["open"].values.astype(np.float64),
            g["high"].values.astype(np.float64),
            g["low"].values.astype(np.float64),
            g["close"].values.astype(np.float64),
            g["volume"].values.astype(np.float64),
        )
    return out


def build_trade_dataset(NS, plan_df, opra_df, spy_by_date):
    """Build 5-minute real-OPRA checkpoint arrays for all 85 trades with strict zero look-ahead."""
    d, c = NS["d"], NS["c"]
    paths, dropped = NS["build_real"]("2016-01-04", "2025-12-23")
    assert len(paths) == len(plan_df) == 85 and dropped == 0

    # Group OPRA quotes by (symbol, date)
    opra_df = opra_df.sort_values(["symbol", "date", "minute"], kind="mergesort")
    opra_by_sd = {}
    for (sym, dt_s), g in opra_df.groupby(["symbol", "date"], sort=False):
        opra_by_sd[(sym, dt_s)] = (
            g["minute"].values.astype(np.int32),
            g["bid"].values.astype(np.float64),
            g["ask"].values.astype(np.float64),
        )

    trades = []
    X_list = []
    r_fill_list = []
    r_fill2_list = []
    u_fill_list = []
    vdec_list = []
    y_logit_list = []
    day_list = []
    min_list = []
    fill_day_list = []
    fill_min_list = []
    fill_bid_list = []
    fill_el_list = []
    bid_T_list = []
    slices = []
    cursor = 0

    for row, p in zip(plan_df.itertuples(), paths):
        entry_dt = str(row.entry)[:10]
        assert entry_dt == p["date"] and row.trigger == p["tg"]
        sym = row.symbol
        paid = float(row.paid_ask_close)
        strike = float(row.strike)
        expiry = str(row.expiry)[:10]
        i = p["i"]
        L = p["L"]
        kb = p["kb"]
        year = int(entry_dt[:4])

        # Gather ALL OPRA quotes across holding days t = 1..L
        all_el, all_day, all_min, all_bid = [], [], [], []
        for t in range(1, L + 1):
            dt_s = d[i + t]
            qm, qb, _ = opra_by_sd[(sym, dt_s)]
            fin = np.isfinite(qb)
            if fin.any():
                qm_f = qm[fin]
                qb_f = qb[fin]
                all_el.append((t - 1) * 389 + (qm_f - 570))
                all_day.append(np.full(len(qm_f), t, dtype=np.int32))
                all_min.append(qm_f)
                all_bid.append(qb_f)

        q_el_all = np.concatenate(all_el)
        q_day_all = np.concatenate(all_day)
        q_min_all = np.concatenate(all_min)
        q_bid_all = np.concatenate(all_bid)

        pos_mask = q_bid_all > 0.0
        q_el_pos = q_el_all[pos_mask]
        q_day_pos = q_day_all[pos_mask]
        q_min_pos = q_min_all[pos_mask]
        q_bid_pos = q_bid_all[pos_mask]

        # Forced exit = last finite bid on day L (last element of q_*_all)
        forced_day = int(q_day_all[-1])
        forced_min = int(q_min_all[-1])
        forced_bid = float(q_bid_all[-1])
        forced_el = int(q_el_all[-1])
        forced_ret = (forced_bid - paid - COMM_RT) / paid

        # Baseline exit = last finite bid on day <= kb (matching Step 0.3)
        kb_mask = q_day_all <= kb
        kb_idx = int(np.flatnonzero(kb_mask)[-1])
        base_day = int(q_day_all[kb_idx])
        base_min = int(q_min_all[kb_idx])
        base_bid = float(q_bid_all[kb_idx])
        base_el = int(q_el_all[kb_idx])
        base_ret = (base_bid - paid - COMM_RT) / paid

        # Step 0.4 best bid strictly before baseline exit
        bef_mask = q_el_all < base_el
        if bef_mask.any():
            b_idx = int(np.flatnonzero(bef_mask)[np.argmax(q_bid_all[bef_mask])])
            best_bid = float(q_bid_all[b_idx])
            best_day = int(q_day_all[b_idx])
            best_min = int(q_min_all[b_idx])
        else:
            best_bid, best_day, best_min = base_bid, base_day, base_min
        best_ret = (best_bid - paid - COMM_RT) / paid

        # Build 5-minute decision checkpoints across days t = 1..L
        best_spy_sofar = -1e18
        best_bid_sofar = -1e18

        t_X, t_rf, t_rf2, t_vdec = [], [], [], []
        t_day, t_min, t_fday, t_fmin, t_fbid, t_fel, t_bidT = [], [], [], [], [], [], []

        for t in range(1, L + 1):
            j = i + t
            dt_s = d[j]
            sm, so, sh, sl, scl, svol = spy_by_date[dt_s]
            qm, qb, _ = opra_by_sd[(sym, dt_s)]
            m_last_q = int(qm[-1])

            # Running day stats on SPY 1m bars
            tp = (sh + sl + scl) / 3.0
            cum_pv = np.cumsum(tp * svol)
            cum_v = np.cumsum(svol)
            run_sh = np.maximum.accumulate(sh)
            prev4_sum = float(c[j - 4] + c[j - 3] + c[j - 2] + c[j - 1])

            # Running max finite bid within day t
            qb_clean = np.where(np.isfinite(qb), qb, -1e18)
            run_qb = np.maximum.accumulate(qb_clean)

            # 5-minute checkpoints: T = 574, 579, 584, ..., <= m_last_q - 1
            ck_Ts = list(range(574, m_last_q, 5))
            if not ck_Ts:
                ck_Ts = [m_last_q - 1]

            s_ptr = 0
            q_ptr = 0
            n_s = len(sm)
            n_q = len(qm)

            for T in ck_Ts:
                # Advance SPY pointer to last bar with sm <= T
                while s_ptr + 1 < n_s and sm[s_ptr + 1] <= T:
                    s_ptr += 1
                if sm[s_ptr] > T:
                    continue
                # Advance OPRA pointer to last quote with qm <= T
                while q_ptr + 1 < n_q and qm[q_ptr + 1] <= T:
                    q_ptr += 1

                # Update running peaks through minute T (strictly <= T)
                day_hi_T = float(run_sh[s_ptr])
                if day_hi_T > best_spy_sofar:
                    best_spy_sofar = day_hi_T

                if qm[q_ptr] <= T:
                    day_bhi_T = float(run_qb[q_ptr])
                    if day_bhi_T > best_bid_sofar:
                        best_bid_sofar = day_bhi_T
                    bid_T = float(qb[q_ptr]) if math.isfinite(qb[q_ptr]) else float("nan")
                else:
                    bid_T = float("nan")

                el_T = (t - 1) * 389 + (T - 570)

                # Fill at first positive OPRA bid with elapsed >= el_T + 1 (strictly >= T + 1!)
                fidx = int(np.searchsorted(q_el_pos, el_T + 1, side="left"))
                has_fill = (math.isfinite(bid_T) and bid_T > 0.0 and fidx < len(q_el_pos))

                if has_fill:
                    f_day = int(q_day_pos[fidx])
                    f_min = int(q_min_pos[fidx])
                    f_bid = float(q_bid_pos[fidx])
                    f_el = int(q_el_pos[fidx])
                    r_f = (f_bid - paid - COMM_RT) / paid

                    # 1-minute later fill (>= el_T + 2)
                    fidx2 = int(np.searchsorted(q_el_pos, el_T + 2, side="left"))
                    if fidx2 < len(q_el_pos):
                        r_f2 = (float(q_bid_pos[fidx2]) - paid - COMM_RT) / paid
                    else:
                        r_f2 = forced_ret
                else:
                    f_day, f_min, f_bid, f_el = forced_day, forced_min, forced_bid, forced_el
                    r_f = r_f2 = forced_ret

                # Compute the 8 inputs at bar T (all strictly <= T)
                S_T = float(scl[s_ptr])
                if math.isfinite(bid_T) and bid_T > 0.0:
                    r_T_obs = (bid_T - paid - COMM_RT) / paid
                    call_u = float(u10_from_ret(r_T_obs))
                    call_gb = (best_bid_sofar - bid_T) / max(best_bid_sofar, 1e-6)
                else:
                    call_u = float("nan")
                    call_gb = float("nan")

                spy_vs_ent = S_T / float(c[i]) - 1.0
                spy_gb = (best_spy_sofar - S_T) / max(best_spy_sofar, 1e-6)
                live_sma5 = (prev4_sum + S_T) / 5.0
                spy_vs_sma5 = S_T / live_sma5 - 1.0

                # Last 30 minutes return (open of first bar with m >= max(570, T - 29))
                idx_30 = int(np.searchsorted(sm, max(570, T - 29), side="left"))
                O_30 = float(so[min(idx_30, s_ptr)])
                spy_r30 = S_T / O_30 - 1.0

                vwap_T = float(cum_pv[s_ptr] / cum_v[s_ptr]) if cum_v[s_ptr] > 0 else S_T
                spy_vw = S_T / vwap_T - 1.0
                time_held = ((t - 1) + (T - 570) / 389.0) / 10.0

                t_X.append([call_u, call_gb, spy_vs_ent, spy_gb, spy_vs_sma5, spy_r30, spy_vw, time_held])
                t_rf.append(r_f)
                t_rf2.append(r_f2)
                t_vdec.append(has_fill)
                t_day.append(t)
                t_min.append(T)
                t_fday.append(f_day)
                t_fmin.append(f_min)
                t_fbid.append(f_bid)
                t_fel.append(f_el)
                t_bidT.append(bid_T)

            # Update end-of-day peaks after last checkpoint for next day's running peak
            day_hi_end = float(run_sh[-1])
            if day_hi_end > best_spy_sofar:
                best_spy_sofar = day_hi_end
            day_bhi_end = float(run_qb[-1])
            if day_bhi_end > best_bid_sofar:
                best_bid_sofar = day_bhi_end

        # Append final forced-exit row (index M - 1, vdec = False)
        t_X.append([float(u10_from_ret(forced_ret)), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, L / 10.0])
        t_rf.append(forced_ret)
        t_rf2.append(forced_ret)
        t_vdec.append(False)
        t_day.append(forced_day)
        t_min.append(forced_min)
        t_fday.append(forced_day)
        t_fmin.append(forced_min)
        t_fbid.append(forced_bid)
        t_fel.append(forced_el)
        t_bidT.append(forced_bid)

        M = len(t_rf)
        rf_arr = np.array(t_rf, dtype=np.float64)
        uf_arr = u10_from_ret(rf_arr)
        vdec_arr = np.array(t_vdec, dtype=bool)

        # Binary label y_logit: u_fill[q] >= mean_{s > q, valid or forced} u_fill[s]
        fut_ok = vdec_arr.copy()
        fut_ok[-1] = True
        u_clean = np.where(fut_ok, uf_arr, 0.0)
        suf_sum = np.cumsum(u_clean[::-1])[::-1]
        suf_cnt = np.cumsum(fut_ok.astype(np.int32)[::-1])[::-1]
        y_bin = np.zeros(M, dtype=np.float64)
        for q in range(M - 1):
            mean_fut = suf_sum[q + 1] / max(int(suf_cnt[q + 1]), 1)
            y_bin[q] = 1.0 if (vdec_arr[q] and uf_arr[q] >= mean_fut) else 0.0

        slices.append((cursor, cursor + M))
        X_list.append(np.array(t_X, dtype=np.float64))
        r_fill_list.append(rf_arr)
        r_fill2_list.append(np.array(t_rf2, dtype=np.float64))
        u_fill_list.append(uf_arr)
        vdec_list.append(vdec_arr)
        y_logit_list.append(y_bin)
        day_list.append(np.array(t_day, dtype=np.int32))
        min_list.append(np.array(t_min, dtype=np.int32))
        fill_day_list.append(np.array(t_fday, dtype=np.int32))
        fill_min_list.append(np.array(t_fmin, dtype=np.int32))
        fill_bid_list.append(np.array(t_fbid, dtype=np.float64))
        fill_el_list.append(np.array(t_fel, dtype=np.int32))
        bid_T_list.append(np.array(t_bidT, dtype=np.float64))
        cursor += M

        trades.append(dict(
            entry_date=entry_dt, year=year, trigger=p["tg"], symbol=sym,
            strike=strike, expiry=expiry, paid=paid, i=i, L=L, kb=kb,
            base_day=base_day, base_min=base_min, base_bid=base_bid, base_el=base_el, base_ret=base_ret,
            forced_day=forced_day, forced_min=forced_min, forced_bid=forced_bid, forced_el=forced_el, forced_ret=forced_ret,
            best_bid=best_bid, best_day=best_day, best_min=best_min, best_ret=best_ret,
            q_el_pos=q_el_pos, q_bid_pos=q_bid_pos,
        ))

    trade_id = np.empty(cursor, dtype=np.int32)
    for ti, (s, e) in enumerate(slices):
        trade_id[s:e] = ti

    return dict(
        trades=trades,
        N=len(trades),
        years=np.array([t["year"] for t in trades], dtype=np.int32),
        tgs=np.array([t["trigger"] for t in trades]),
        is_ab=np.array([t["trigger"] in ("A", "B") for t in trades], dtype=bool),
        base_rets=np.array([t["base_ret"] for t in trades], dtype=np.float64),
        base_els=np.array([t["base_el"] for t in trades], dtype=np.int32),
        slices=slices,
        trade_id=trade_id,
        X=np.vstack(X_list),
        r_fill=np.concatenate(r_fill_list),
        r_fill2=np.concatenate(r_fill2_list),
        u_fill=np.concatenate(u_fill_list),
        vdec=np.concatenate(vdec_list),
        y_logit=np.concatenate(y_logit_list),
        day=np.concatenate(day_list),
        minute=np.concatenate(min_list),
        fill_day=np.concatenate(fill_day_list),
        fill_min=np.concatenate(fill_min_list),
        fill_bid=np.concatenate(fill_bid_list),
        fill_el=np.concatenate(fill_el_list),
        bid_T=np.concatenate(bid_T_list),
    )


def fit_predict_f1_optstop(D, tr_trades, te_trades, lam=200.0, rounds=6):
    slices = D["slices"]
    u_fill = D["u_fill"]
    vdec = D["vdec"]
    X = D["X"]
    u_obs = X[:, 0]  # current observed log-utility at bar T

    tr_mask = np.isin(D["trade_id"], tr_trades) & vdec
    X_tr = X[tr_mask]
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd[sd == 0.0] = 1.0

    Z_all = (X - mu) / sd
    Z_tr = np.c_[np.ones(len(X_tr)), Z_all[tr_mask]]
    reg = lam * np.eye(Z_tr.shape[1])
    reg[0, 0] = 0.0
    LHS = Z_tr.T @ Z_tr + reg
    ZT = Z_tr.T

    tr_rows = np.flatnonzero(tr_mask)
    tr_slices = [slices[ti] for ti in tr_trades]

    beta = None
    for _ in range(rounds):
        cont_u = np.empty(len(u_fill), dtype=np.float64)
        if beta is None:
            for s, e in tr_slices:
                cont_u[s:e] = u_fill[e - 1]
        else:
            pred = beta[0] + Z_all @ beta[1:]
            sell_flag = vdec & (u_obs >= pred)
            for s, e in tr_slices:
                nxt_val = u_fill[e - 1]
                cont_u[e - 1] = nxt_val
                for q in range(e - 2, s - 1, -1):
                    cont_u[q] = nxt_val
                    if sell_flag[q]:
                        nxt_val = u_fill[q]
        beta = np.linalg.solve(LHS, ZT @ cont_u[tr_rows])

    pred_all = beta[0] + Z_all @ beta[1:]
    sell_all = vdec & (u_obs >= pred_all)
    te_exits = {}
    for ti in te_trades:
        s, e = slices[ti]
        hits = np.flatnonzero(sell_all[s : e - 1])
        te_exits[ti] = s + int(hits[0]) if len(hits) else (e - 1)
    return te_exits, beta


def fit_logistic_irls(Z, y, lam=200.0, max_iter=20):
    _, p = Z.shape
    beta = np.zeros(p, dtype=np.float64)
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


def fit_predict_f2_logit(D, tr_trades, te_trades, lam=200.0, tau_grid=(0.50, 0.55, 0.60, 0.65, 0.70, 0.75)):
    slices = D["slices"]
    vdec = D["vdec"]
    X = D["X"]
    r_fill = D["r_fill"]

    tr_mask = np.isin(D["trade_id"], tr_trades) & vdec
    X_tr = X[tr_mask]
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd[sd == 0.0] = 1.0

    Z_all = (X - mu) / sd
    Z_tr = np.c_[np.ones(len(X_tr)), Z_all[tr_mask]]
    beta = fit_logistic_irls(Z_tr, D["y_logit"][tr_mask], lam=lam)

    prob_all = 1.0 / (1.0 + np.exp(-np.clip(beta[0] + Z_all @ beta[1:], -25.0, 25.0)))

    tr_ab = [ti for ti in tr_trades if D["is_ab"][ti]]
    min_win = float((D["base_rets"][tr_ab] > 0.0).mean()) - 0.10

    best_tau = 0.60
    best_obj = -1e18
    for tau in tau_grid:
        sell_t = vdec & (prob_all >= tau)
        rets = []
        for ti in tr_ab:
            s, e = slices[ti]
            hits = np.flatnonzero(sell_t[s : e - 1])
            q = s + int(hits[0]) if len(hits) else (e - 1)
            rets.append(r_fill[q])
        rets = np.asarray(rets, dtype=np.float64)
        if float((rets > 0.0).mean()) < min_win:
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


def eval_f3_rule(D, trades_idx, X_thr, Y_thr):
    """Rule 1: strictly before baseline exit, sell if call_ret_T >= X_thr AND spy_giveback >= Y_thr. Else baseline."""
    slices = D["slices"]
    vdec = D["vdec"]
    X_mat = D["X"]
    bid_T = D["bid_T"]
    day = D["day"]
    minute = D["minute"]
    trades = D["trades"]

    exits = {}  # maps ti -> checkpoint index q OR -1 meaning exact baseline exit
    for ti in trades_idx:
        if X_thr is None:
            exits[ti] = -1
            continue
        s, e = slices[ti]
        tr_meta = trades[ti]
        paid = tr_meta["paid"]
        base_el = tr_meta["base_el"]
        chosen = -1
        for q in range(s, e - 1):
            if not vdec[q]:
                continue
            el_T = (int(day[q]) - 1) * 389 + (int(minute[q]) - 570)
            if el_T >= base_el:
                break
            call_ret_T = (bid_T[q] - paid - COMM_RT) / paid
            if call_ret_T >= X_thr and X_mat[q, 3] >= Y_thr:
                chosen = q
                break
        exits[ti] = chosen
    return exits


def fit_predict_f3_rules(D, tr_trades, te_trades):
    tr_ab = [ti for ti in tr_trades if D["is_ab"][ti]]
    r_fill = D["r_fill"]
    base_rets = D["base_rets"]

    grid = [(None, None)] + [
        (x, y)
        for x in (0.40, 0.60, 0.80, 1.00)
        for y in (0.002, 0.004, 0.006, 0.010)
    ]
    best_pair = (None, None)
    best_obj = -1e18
    for x, y in grid:
        ex = eval_f3_rule(D, tr_ab, x, y)
        rets = np.array([base_rets[ti] if ex[ti] == -1 else r_fill[ex[ti]] for ti in tr_ab], dtype=np.float64)
        obj = float(np.log(np.maximum(1.0 + 0.10 * rets, 1e-9)).sum())
        if obj > best_obj + 1e-12:
            best_obj = obj
            best_pair = (x, y)
    te_exits = eval_f3_rule(D, te_trades, best_pair[0], best_pair[1])
    return te_exits, best_pair


def run_loyo(D, family):
    years = D["years"]
    uniq_yrs = sorted(set(years.tolist()))
    exits = np.empty(D["N"], dtype=np.int32)
    fold_info = []
    for y in uniq_yrs:
        tr = np.flatnonzero(years != y)
        te = np.flatnonzero(years == y)
        if family == "F1_optstop":
            ex, beta = fit_predict_f1_optstop(D, tr, te)
            fold_info.append(dict(year=int(y), beta=beta.tolist()))
        elif family == "F2_logit":
            ex, beta, tau = fit_predict_f2_logit(D, tr, te)
            fold_info.append(dict(year=int(y), beta=beta.tolist(), tau=tau))
        elif family == "F3_rules":
            ex, pair = fit_predict_f3_rules(D, tr, te)
            fold_info.append(dict(year=int(y), X_thr=pair[0], Y_thr=pair[1]))
        else:
            raise ValueError(family)
        for ti, q in ex.items():
            exits[ti] = q
    return exits, fold_info


def unpack_trade_outcomes(D, exits):
    """Return per-trade arrays: ret, ret_1m_late, exit_day, exit_min, exit_bid, held_el, is_intraday."""
    N = D["N"]
    trades = D["trades"]
    ret = np.empty(N, dtype=np.float64)
    ret2 = np.empty(N, dtype=np.float64)
    eday = np.empty(N, dtype=np.int32)
    emin = np.empty(N, dtype=np.int32)
    ebid = np.empty(N, dtype=np.float64)
    hel = np.empty(N, dtype=np.int32)

    for ti in range(N):
        q = int(exits[ti])
        tr = trades[ti]
        if q == -1:
            ret[ti] = tr["base_ret"]
            ret2[ti] = tr["base_ret"]
            eday[ti] = tr["base_day"]
            emin[ti] = tr["base_min"]
            ebid[ti] = tr["base_bid"]
            hel[ti] = tr["base_el"]
        else:
            ret[ti] = D["r_fill"][q]
            ret2[ti] = D["r_fill2"][q]
            eday[ti] = D["fill_day"][q]
            emin[ti] = D["fill_min"][q]
            ebid[ti] = D["fill_bid"][q]
            hel[ti] = D["fill_el"][q]
    return dict(ret=ret, ret2=ret2, eday=eday, emin=emin, ebid=ebid, hel=hel)


def run_shuffled_holding_time_placebo(D, held_els_ab, real_score_all, seed, n_runs=N_PLACEBO):
    """§4.5: 300 runs shuffling the model's own holding times between the 39 A+B trades."""
    rng = np.random.default_rng(seed)
    ab_idxs = np.flatnonzero(D["is_ab"])
    ab_trades = [D["trades"][ti] for ti in ab_idxs]
    M = len(ab_trades)
    pl_scores = np.empty(n_runs, dtype=np.float64)

    for b in range(n_runs):
        perm_els = rng.permutation(held_els_ab)
        rets = np.empty(M, dtype=np.float64)
        for k, (tr, h_target) in enumerate(zip(ab_trades, perm_els)):
            q_el_pos = tr["q_el_pos"]
            idx = int(np.searchsorted(q_el_pos, int(h_target), side="left"))
            if idx < len(q_el_pos):
                bid_s = float(tr["q_bid_pos"][idx])
                rets[k] = (bid_s - tr["paid"] - COMM_RT) / tr["paid"]
            else:
                rets[k] = tr["forced_ret"]
        pl_scores[b] = money_yr(rets, 10.0)

    n_beat = int((real_score_all > pl_scores).sum())
    return dict(
        n_runs=n_runs,
        n_beat=n_beat,
        pct_beat=round(n_beat / n_runs * 100.0, 2),
        placebo_median=round(float(np.median(pl_scores)), 2),
        placebo_p95=round(float(np.percentile(pl_scores, 95)), 2),
        placebo_p983=round(float(np.percentile(pl_scores, 98.33)), 2),
        placebo_max=round(float(pl_scores.max()), 2),
    )


def summarize_family(D, out, fold_info, family):
    years = D["years"]
    tgs = D["tgs"]
    base_rets = D["base_rets"]
    base_els = D["base_els"]

    stats = {}
    for name, sel in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",)), ("C", ("C",)), ("A+B+C", ("A", "B", "C"))):
        m = np.isin(tgs, sel)
        rb = base_rets[m]
        rm = out["ret"][m]
        rm2 = out["ret2"][m]
        yr = years[m]
        hb = base_els[m]
        hm = out["hel"][m]
        em = out["emin"][m]
        ed = out["eday"][m]
        m1 = yr <= 2019
        m2 = yr >= 2020

        rm_ex2 = np.sort(rm)[:-2] if len(rm) > 2 else rm
        rb_ex2 = np.sort(rb)[:-2] if len(rb) > 2 else rb

        # Intraday time-of-day distribution (only for non-close exits, min < 955)
        n_intra = int((em < 955).sum())
        med_min_et = min_to_et(int(np.median(em))) if len(em) else "15:59"

        stats[name] = dict(
            n=int(m.sum()), n_1619=int(m1.sum()), n_2025=int(m2.sum()),
            base_win=round(float((rb > 0).mean() * 100.0), 1),
            mod_win=round(float((rm > 0).mean() * 100.0), 1),
            base_mean=round(float(rb.mean() * 100.0), 1),
            mod_mean=round(float(rm.mean() * 100.0), 1),
            base_m1619=round(money_yr(rb[m1], 4.0), 2),
            mod_m1619=round(money_yr(rm[m1], 4.0), 2),
            base_m2025=round(money_yr(rb[m2], 6.0), 2),
            mod_m2025=round(money_yr(rm[m2], 6.0), 2),
            base_mall=round(money_yr(rb, 10.0), 2),
            mod_mall=round(money_yr(rm, 10.0), 2),
            late1m_m1619=round(money_yr(rm2[m1], 4.0), 2),
            late1m_m2025=round(money_yr(rm2[m2], 6.0), 2),
            late1m_mall=round(money_yr(rm2, 10.0), 2),
            late1m_mean=round(float(rm2.mean() * 100.0), 1),
            base_dd10=round(max_dd_10(rb), 1),
            mod_dd10=round(max_dd_10(rm), 1),
            base_ex2_mall=round(money_yr(rb_ex2, 10.0), 2),
            mod_ex2_mall=round(money_yr(rm_ex2, 10.0), 2),
            base_held_mins=round(float(hb.mean()), 0),
            mod_held_mins=round(float(hm.mean()), 0),
            base_days=round(float(np.mean([D["trades"][ti]["base_day"] for ti in np.flatnonzero(m)])), 2),
            mod_days=round(float(ed.mean()), 2),
            earlier_pct=round(float((hm < hb).mean() * 100.0), 1),
            same_pct=round(float((hm == hb).mean() * 100.0), 1),
            later_pct=round(float((hm > hb).mean() * 100.0), 1),
            intraday_exit_pct=round(n_intra / max(int(m.sum()), 1) * 100.0, 1),
            median_exit_time_et=med_min_et,
        )

    # Learned summary
    if family == "F3_rules":
        learned = dict(fold_choices=fold_info)
    else:
        betas = np.array([f["beta"][1:] for f in fold_info], dtype=np.float64)
        mean_b = betas.mean(axis=0)
        mean_abs = np.abs(betas).mean(axis=0)
        order = np.argsort(-mean_abs)
        learned = dict(
            mean_weights={FEAT_NAMES[k]: round(float(mean_b[k]), 4) for k in range(len(FEAT_NAMES))},
            top3_influential=[(FEAT_NAMES[k], round(float(mean_b[k]), 4), round(float(mean_abs[k]), 4)) for k in order[:3]],
        )
        if "tau" in fold_info[0]:
            learned["taus"] = [f["tau"] for f in fold_info]

    # 1 Oct 2021 (entry 2021-09-30) trade outcome
    oct1_idx = next(ti for ti, t in enumerate(D["trades"]) if t["entry_date"] == "2021-09-30")
    tr_oct = D["trades"][oct1_idx]
    oct1_info = dict(
        entry=tr_oct["entry_date"], paid=tr_oct["paid"],
        base_day=tr_oct["base_day"], base_bid=tr_oct["base_bid"], base_ret_pct=round(tr_oct["base_ret"] * 100.0, 1),
        best_bid=tr_oct["best_bid"], best_ret_pct=round(tr_oct["best_ret"] * 100.0, 1),
        mod_day=int(out["eday"][oct1_idx]), mod_time_et=min_to_et(int(out["emin"][oct1_idx])),
        mod_bid=round(float(out["ebid"][oct1_idx]), 2), mod_ret_pct=round(float(out["ret"][oct1_idx] * 100.0), 1),
        mod_1m_late_ret_pct=round(float(out["ret2"][oct1_idx] * 100.0), 1),
    )
    return stats, learned, oct1_info


def main():
    t0 = time.time()
    print("=== LOADING REAL OPRA 1-MIN QUOTES & SPY 1-MIN BARS ===", flush=True)
    NS = load_be_namespace()
    plan_df = pd.read_csv(PLAN_CSV)
    opra_df = pd.read_parquet(INTRA_OPT)
    opra_df["date"] = opra_df["date"].astype(str).str[:10]

    need_dates = sorted(set(opra_df["date"].unique()))
    spy_by_date = load_spy_minutes(need_dates)
    D = build_trade_dataset(NS, plan_df, opra_df, spy_by_date)
    print(f"Built v2 dataset in {time.time() - t0:.1f}s: {D['N']} trades, {int(D['vdec'].sum()):,} valid 5-min checkpoints", flush=True)

    summary = dict(
        meta=dict(n_trades=D["N"], n_valid_5m_checkpoints=int(D["vdec"].sum()), n_placebo=N_PLACEBO, seed=SEED),
        families={},
    )
    outcomes_by_fam = {}

    for idx_f, fam in enumerate(("F1_optstop", "F2_logit", "F3_rules")):
        tf0 = time.time()
        exits, finfo = run_loyo(D, fam)
        out = unpack_trade_outcomes(D, exits)
        outcomes_by_fam[fam] = out
        stats, learned, oct1 = summarize_family(D, out, finfo, fam)
        ab = stats["A+B"]
        pl = run_shuffled_holding_time_placebo(D, out["hel"][D["is_ab"]], ab["mod_mall"], seed=SEED + idx_f, n_runs=N_PLACEBO)

        c1 = (ab["mod_m1619"] > ab["base_m1619"]) and (ab["mod_m2025"] > ab["base_m2025"])
        c2 = ab["mod_win"] >= (ab["base_win"] - 10.0)
        c3 = pl["pct_beat"] >= 98.3
        confirmed = bool(c1 and c2 and c3)

        summary["families"][fam] = dict(
            stats=stats, placebo=pl, learned=learned, oct1_2021=oct1,
            checks=dict(beats_both_halves=c1, win_within_10pp=c2, beats_98_3_placebo=c3),
            confirmed=confirmed,
        )

        print(f"\n[{fam}] ({time.time() - tf0:.1f}s) -> CONFIRMED: {confirmed}", flush=True)
        print(f"  A+B (n={ab['n']}): mean {ab['base_mean']:+.1f}% -> {ab['mod_mean']:+.1f}% (1m late {ab['late1m_mean']:+.1f}%) | "
              f"win {ab['base_win']:.1f}% -> {ab['mod_win']:.1f}% | mins held {ab['base_held_mins']:.0f} -> {ab['mod_held_mins']:.0f} "
              f"(days {ab['base_days']}->{ab['mod_days']}, intraday {ab['intraday_exit_pct']}%, earlier {ab['earlier_pct']}%, later {ab['later_pct']}%)", flush=True)
        print(f"  A+B money/yr 10%: 16-19 {ab['base_m1619']:+.2f} -> {ab['mod_m1619']:+.2f} (1m late {ab['late1m_m1619']:+.2f}) ; "
              f"20-25 {ab['base_m2025']:+.2f} -> {ab['mod_m2025']:+.2f} (1m late {ab['late1m_m2025']:+.2f}) ; "
              f"all {ab['base_mall']:+.2f} -> {ab['mod_mall']:+.2f} (1m late {ab['late1m_mall']:+.2f}) | dd10 {ab['base_dd10']}% -> {ab['mod_dd10']}%", flush=True)
        print(f"  A+B ex-2-best: {ab['base_ex2_mall']:+.2f} -> {ab['mod_ex2_mall']:+.2f} | "
              f"Placebo (300 shuffled holding times): beats {pl['n_beat']}/{pl['n_runs']} ({pl['pct_beat']:.1f}%, med {pl['placebo_median']:+.2f}, p98.3 {pl['placebo_p983']:+.2f})", flush=True)
        print(f"  1 Oct 2021 trade (2021-09-30, paid ${oct1['paid']:.2f}, peak ${oct1['best_bid']:.2f} {oct1['best_ret_pct']:+.1f}%, base day {oct1['base_day']} ${oct1['base_bid']:.2f} {oct1['base_ret_pct']:+.1f}%): "
              f"sold day {oct1['mod_day']} at {oct1['mod_time_et']} ET for ${oct1['mod_bid']:.2f} ({oct1['mod_ret_pct']:+.1f}%, 1m late {oct1['mod_1m_late_ret_pct']:+.1f}%)", flush=True)
        for sub in ("A", "B", "C"):
            s = stats[sub]
            print(f"    {sub} (n={s['n']:2d}): win {s['base_win']:.0f}%->{s['mod_win']:.0f}% | "
                  f"mean {s['base_mean']:+.1f}%->{s['mod_mean']:+.1f}% | "
                  f"money/yr 16-19 {s['base_m1619']:+.2f}->{s['mod_m1619']:+.2f} ; 20-25 {s['base_m2025']:+.2f}->{s['mod_m2025']:+.2f}", flush=True)

    # Write per-trade CSV (ag_exit_trades_v2.csv)
    d = NS["d"]
    rows = []
    for ti, tr in enumerate(D["trades"]):
        i = tr["i"]
        r_dict = dict(
            entry_date=tr["entry_date"], trigger=tr["trigger"], symbol=tr["symbol"],
            strike=tr["strike"], expiry=tr["expiry"], paid=round(tr["paid"], 3), max_L=tr["L"],
            best_bid_before_base=round(tr["best_bid"], 3),
            best_ret_before_base_pct=round(tr["best_ret"] * 100.0, 2),
            best_day_before_base=tr["best_day"],
            best_time_before_base_et=min_to_et(tr["best_min"]),
            base_exit_day=tr["base_day"], base_exit_date=d[i + tr["base_day"]],
            base_exit_min=tr["base_min"], base_exit_time_et=min_to_et(tr["base_min"]),
            base_exit_bid=round(tr["base_bid"], 3), base_ret_pct=round(tr["base_ret"] * 100.0, 2),
        )
        for fam, sh in (("F1_optstop", "f1"), ("F2_logit", "f2"), ("F3_rules", "f3")):
            out = outcomes_by_fam[fam]
            ed = int(out["eday"][ti])
            em = int(out["emin"][ti])
            r_dict[f"{sh}_exit_day"] = ed
            r_dict[f"{sh}_exit_date"] = d[i + ed]
            r_dict[f"{sh}_exit_min"] = em
            r_dict[f"{sh}_exit_time_et"] = min_to_et(em)
            r_dict[f"{sh}_exit_bid"] = round(float(out["ebid"][ti]), 3)
            r_dict[f"{sh}_ret_pct"] = round(float(out["ret"][ti] * 100.0), 2)
            r_dict[f"{sh}_ret_1m_late_pct"] = round(float(out["ret2"][ti] * 100.0), 2)
            r_dict[f"{sh}_held_mins"] = int(out["hel"][ti])
        rows.append(r_dict)

    pd.DataFrame(rows).to_csv(TRADES_CSV, index=False)
    with open(SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    print(f"\nALL DONE in {time.time() - t0:.1f}s. Saved {TRADES_CSV} and {SUMMARY_JSON}.", flush=True)


if __name__ == "__main__":
    main()
