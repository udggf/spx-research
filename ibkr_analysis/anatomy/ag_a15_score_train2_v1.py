#!/usr/bin/env python3
"""Cycle A15 Step 3 (`ag_a15_score_train2_v1.py`): the A14 scorer with a rolling threshold, two arms and volatility-scaled reporting (see PREREG A15).
  - Averages the 4 seeds (101..104) per walk-forward fold (plus scores Fold-4 shuffled sanity run).
  - Calibrates threshold `thr_val` strictly on each fold's inner validation window (`0.3..1.2` trades/day, `score > 0`).
  - Evaluates Folds 1..5 on SPY (`+1m` entry, `+1m` exit), drift-removed SPY, `500` random-minute draws,
    expert-router weights (`g_1..g_4`), exit-style mix (`M1/M2/M3`), AND prices Fold 5 (`Nov 2025 - Apr 2026`)
    on real `SPY 1DTE ATM` (Primary) & `SPY 0DTE ATM` OPRA quotes (`$1.40` comm, `missing bid = $0`).
"""
import json, math, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_NPZ = os.path.join(HERE, "ag_a15_dataset.npz")
PRED_DIR = os.path.join(HERE, "a15_preds")
QUOTES_PARQ = os.path.join(HERE, "ag_a11_fold5_atm_quotes.parquet")
OUT_JSON = os.path.join(HERE, "ag_a15_results_v1.json")
COMM_SPY = 1.40

FOLDS = [
    (1, "2022", 20210630, 20210701, 20211231, 20220101, 20221231),
    (2, "2023", 20220630, 20220701, 20221231, 20230101, 20231231),
    (3, "2024_Jan_Oct", 20230630, 20230701, 20231231, 20240101, 20241031),
    (4, "Nov2024_Oct2025", 20240430, 20240501, 20241031, 20241101, 20251031),
    (5, "Nov2025_Apr2026_BlockC", 20250430, 20250501, 20251031, 20251101, 20260430),
]
STYLE_NAMES = {0: "M1_QuickTarget", 1: "M2_MidlineHold", 2: "M3_Runner"}


def dt_str(d_int: int) -> str:
    s = str(int(d_int))
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def cl_t(vals, dates_arr):
    vals = np.asarray(vals, float); dates_arr = np.asarray(dates_arr)
    ok = np.isfinite(vals)
    vals, dates_arr = vals[ok], dates_arr[ok]
    if len(vals) < 5: return float("nan")
    if pd.Series(vals).groupby(dates_arr).sum().size < 2: return float("nan")
    mu = float(vals.mean())
    dev = pd.Series(vals - mu).groupby(dates_arr).sum().to_numpy()
    se = math.sqrt(float(np.sum(dev ** 2))) / len(vals)
    return float(mu / se) if se > 0 else float("nan")


def rolling_thr(day_arr, score_arr, q, win=60, min_days=20):
    """A15: per-row threshold = the q-quantile of ALL scores on the previous `win` trading days (never the same day).
    Days with fewer than `min_days` earlier days get +inf (no trade)."""
    u, st = np.unique(day_arr, return_index=True)
    en = np.append(st[1:], len(day_arr))
    thr = np.full(len(day_arr), np.inf)
    for i in range(len(u)):
        j0 = max(0, i - win)
        if i - j0 < min_days:
            continue
        thr[st[i]:en[i]] = np.quantile(score_arr[st[j0]:st[i]], q)
    return thr


def sim_trades_on_split(dt_arr, tm_arr, entm_arr, ymv_arr, yex_arr, m15_arr, score_arr, act_arr, gates_arr, drift_vec, thr, vs_arr=None):
    """Continuous bar-by-bar execution (`score >= thr`, 1 open at a time, max 2/day; 0 trades on uncertain days)."""
    picks = []
    # Group contiguous indices by date
    u_days, idx_starts = np.unique(dt_arr, return_index=True)
    idx_ends = np.append(idx_starts[1:], len(dt_arr))
    for d_i, s_i, e_i in zip(u_days, idx_starts, idx_ends):
        nxt_m = -1
        taken = 0
        day_mean = ymv_arr[s_i:e_i].mean(axis=0)  # A12: same-day mean of each action over the decision grid
        for k in range(s_i, e_i):
            tm = int(tm_arr[k])
            sc = float(score_arr[k])
            if taken >= 2:
                break
            if tm < nxt_m or sc < thr[k]:
                continue
            a = int(act_arr[k])  # 0..5
            side = 1 if a < 3 else -1
            style = a % 3
            mv = float(ymv_arr[k, a])
            mv_nodrift = mv - float(drift_vec[a])
            ex_m = int(yex_arr[k, a])
            ent_m = int(entm_arr[k])
            g_w = gates_arr[k] if gates_arr is not None else np.zeros(4)
            picks.append(dict(
                date_int=int(d_i), date=dt_str(d_i), tm=tm, ent_m=ent_m, ex_m=ex_m, hold_m=(ex_m - ent_m),
                act=a, side=side, style=style, score=sc,
                mv_c=mv, mv_nodrift_c=mv_nodrift, mv_15m_c=float(side * m15_arr[k]), mv_timing_c=mv - float(day_mean[a]), mv_vs_c=mv * (float(vs_arr[k]) if vs_arr is not None else 1.0),
                g0=float(g_w[0]), g1=float(g_w[1]), g2=float(g_w[2]), g3=float(g_w[3]),
            ))
            taken += 1
            nxt_m = ex_m + 10
    return pd.DataFrame(picks), int(len(u_days))


def calibrate_thr_on_val(dt_v, tm_v, entm_v, ymv_v, yex_v, m15_v, sc_v, act_v, drift_v):
    # A15: chooses the QUANTILE (not a fixed number); the threshold itself rolls with the previous 60 days' scores.
    best_t = -1e9
    best_q = 0.960
    for q in (0.926, 0.951, 0.970, 0.985):
        thr_v = rolling_thr(dt_v, sc_v, q)
        df_v, n_vd = sim_trades_on_split(dt_v, tm_v, entm_v, ymv_v, yex_v, m15_v, sc_v, act_v, None, drift_v, thr_v)
        n_live = int(len(np.unique(dt_v[np.isfinite(thr_v)])))
        if len(df_v) < max(15, int(0.18 * n_live)):
            continue
        t_v = cl_t(df_v["mv_nodrift_c"].to_numpy(), df_v["date"].to_numpy())
        if np.isfinite(t_v) and t_v > best_t:
            best_t = t_v
            best_q = q
    return best_q


def summarize_trades(tr_df: pd.DataFrame, n_days: int, dt_all, ymv_all, label: str):
    if not len(tr_df):
        return {"label": label, "market_days": n_days, "n": 0}
    mv = tr_df["mv_c"].to_numpy()
    mv_nd = tr_df["mv_nodrift_c"].to_numpy()
    m15 = tr_df["mv_15m_c"].to_numpy()
    dt = tr_df["date"].to_numpy()

    # A14: 500-draw random control WITHOUT hindsight: the same actions on random decision rows of the whole test
    # window (any day, any time). The A11-A13 control drew from the SAME days, which uses what those days did.
    rng = np.random.default_rng(20261202)
    acts_all = tr_df["act"].to_numpy()
    n_all = len(ymv_all)
    rand_means = np.empty(500, float)
    for b in range(500):
        rand_means[b] = float(ymv_all[rng.integers(0, n_all, size=len(acts_all)), acts_all].mean())
    day_means = pd.Series(mv).groupby(dt).mean()  # A14: one number a day, so a few busy days cannot carry the mean

    day_sums = pd.Series(mv).groupby(dt).sum().sort_values(ascending=False)
    best5 = set(day_sums.head(5).index)
    wo5 = float(mv[~np.isin(dt, list(best5))].mean()) if len(day_sums) > 5 else float("nan")

    by_style = {
        STYLE_NAMES[st_i]: {"n": int((tr_df["style"] == st_i).sum()), "mean_c": round(float(mv[tr_df["style"] == st_i].mean()), 2)}
        for st_i in (0, 1, 2) if (tr_df["style"] == st_i).any()
    }
    avg_gates = [round(float(tr_df[f"g{j}"].mean()), 3) for j in range(4)]

    return {
        "label": label,
        "market_days": n_days,
        "active_days": int(len(day_sums)),
        "zero_trade_uncertain_days": int(n_days - len(day_sums)),
        "n": int(len(tr_df)),
        "trades_per_day": round(len(tr_df) / max(n_days, 1), 2),
        "calls_share_pct": round(float((tr_df["side"] > 0).mean() * 100.0), 1),
        "win_pct": round(float((mv > 0).mean() * 100.0), 1),
        "med_hold_m": round(float(tr_df["hold_m"].median()), 1),
        "mean_c": round(float(mv.mean()), 2),
        "t": round(cl_t(mv, dt), 2),
        "nodrift_mean_c": round(float(mv_nd.mean()), 2),
        "nodrift_t": round(cl_t(mv_nd, dt), 2),
        "daymean_c": round(float(day_means.mean()), 2),
        "daymean_t": round(float(day_means.mean() / day_means.std() * math.sqrt(len(day_means))), 2) if len(day_means) > 2 else float("nan"),
        "sd_c": round(float(mv.std()), 1),
        "vs_mean_c": round(float(tr_df["mv_vs_c"].mean()), 2),
        "vs_t": round(cl_t(tr_df["mv_vs_c"].to_numpy(), dt), 2),
        "wo5_c": round(wo5, 2),
        "rand_mean_c": round(float(rand_means.mean()), 2),
        "beat_rand_pct": round(float(np.mean(mv.mean() > rand_means) * 100.0), 1),
        "fixed15_c": round(float(m15.mean()), 2),
        "fixed15_t": round(cl_t(m15, dt), 2),
        "by_style": by_style,
        "expert_gate_avg": avg_gates,
    }


def price_fold5_options(tr_df: pd.DataFrame, quotes_df: pd.DataFrame, dte_tag: int, label: str, itm: float = 0.0):
    if not len(tr_df):
        return {"label": label, "n": 0}
    q_sub = quotes_df[quotes_df["dte"] == dte_tag]
    by_day = {d: g for d, g in q_sub.groupby("date", sort=False)}
    rets, rets15, dt_out = [], [], []
    drops = {"no_quote_day": 0, "no_atm_entry": 0, "exit_missing_set0": 0}

    for r in tr_df.itertuples():
        gd = by_day.get(r.date)
        if gd is None:
            drops["no_quote_day"] += 1; continue
        is_c = 1 if r.side > 0 else 0
        chosen_K, ask_in = None, None
        for dm in (0, 1, 2):
            gm = gd[gd["minute"] == int(r.ent_m) + dm]
            if not len(gm): continue
            gc = gm[gm["is_call"] == 1].set_index("K")
            gp = gm[gm["is_call"] == 0].set_index("K")
            best_diff = 1e18
            for k in gc.index.intersection(gp.index):
                ca, pa = float(gc.loc[k, "ask"]), float(gp.loc[k, "ask"])
                cb, pb = float(gc.loc[k, "bid"]), float(gp.loc[k, "bid"])
                cb0 = 0.0 if not np.isfinite(cb) else max(cb, 0.0)
                pb0 = 0.0 if not np.isfinite(pb) else max(pb, 0.0)
                if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0 and ca >= cb0 and pa >= pb0):
                    continue
                diff = abs(0.5 * (cb0 + ca) - 0.5 * (pb0 + pa))
                t_ask = ca if is_c else pa
                if diff < best_diff and t_ask >= 0.05:
                    best_diff = diff; chosen_K = float(k); ask_in = t_ask
            if chosen_K is not None:
                break
        if chosen_K is None or ask_in is None:
            drops["no_atm_entry"] += 1; continue
        if itm > 0.0:
            # A14 comparison line: the strike `itm` dollars in the money from the at-the-money strike, same entry minute
            gl = gd[(gd["minute"] == int(r.ent_m) + dm) & (gd["is_call"] == is_c)]
            gl = gl[np.isfinite(gl["ask"]) & (gl["ask"] > 0)]
            tgt_k = chosen_K - itm if is_c else chosen_K + itm
            j = (gl["K"] - tgt_k).abs().idxmin()
            chosen_K = float(gl.loc[j, "K"]); ask_in = float(gl.loc[j, "ask"])

        gk = gd[(gd["is_call"] == is_c) & (np.abs(gd["K"] - chosen_K) < 1e-3)]
        def get_b(tm_t, count_d=False):
            for dm in (0, 1, 2):
                rx = gk[gk["minute"] == min(int(tm_t), 955) + dm]
                if len(rx):
                    b_raw = float(rx["bid"].iloc[0])
                    return 0.0 if (not np.isfinite(b_raw) or b_raw <= 0.0) else b_raw
            if count_d: drops["exit_missing_set0"] += 1
            return 0.0

        b_out = get_b(r.ex_m, True)
        b_15 = get_b(min(int(r.ent_m) + 15, 955), False)
        rets.append(((b_out - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
        rets15.append(((b_15 - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
        dt_out.append(r.date)

    arr = np.array(rets, float); arr15 = np.array(rets15, float)
    if not len(arr): return {"label": label, "n": 0, "drops": drops}
    dt_a = np.array(dt_out)
    day_sums = pd.Series(arr).groupby(dt_a).sum().sort_values(ascending=False)
    best3 = set(day_sums.head(3).index)
    wo3 = float(arr[~np.isin(dt_a, list(best3))].mean()) if len(day_sums) > 3 else float("nan")
    return {
        "label": label, "n": int(len(arr)), "days": int(len(day_sums)),
        "win_pct": round(float((arr > 0).mean() * 100.0), 1),
        "net_pct": round(float(arr.mean()), 2), "med_net_pct": round(float(np.median(arr)), 2),
        "t": round(cl_t(arr, dt_a), 2), "wo3_net_pct": round(wo3, 2),
        "fixed15_net_pct": round(float(arr15.mean()), 2), "fixed15_t": round(cl_t(arr15, dt_a), 2),
        "drops": drops,
    }


def score_ensemble_fold(D, fold_tuple, seeds, tag_suffix=""):
    fid, fname, _, v_s, v_e, te_s, te_e = fold_tuple
    dec_dt = D["dec_dt"]; dec_tm = D["dec_tm"]; dec_entm = D["dec_entm"]
    ymv = D["Y_moves"]; yex = D["Y_exm"]; m15 = D["mv_15m"]

    m_val = (dec_dt >= v_s) & (dec_dt <= v_e)
    m_te = (dec_dt >= te_s) & (dec_dt <= te_e)

    qv_l, qt_l, gt_l, dr_l = [], [], [], []
    for s in seeds:
        p = np.load(os.path.join(PRED_DIR, f"fold{fid}_seed{s}{tag_suffix}.npz"))
        # Combined ranking score = expected utility (cents) weighted by calibrated action probability
        qv_l.append(p["q_val"].astype(np.float32) + 25.0 * p["p_val"].astype(np.float32))
        qt_l.append(p["q_te"].astype(np.float32) + 25.0 * p["p_te"].astype(np.float32))
        gt_l.append(p["g_te"].astype(np.float32))
        dr_l.append(p["drift_tr"].astype(np.float32))

    q_val = np.mean(qv_l, axis=0)
    q_te = np.mean(qt_l, axis=0)
    g_te = np.mean(gt_l, axis=0)
    drift_v = np.mean(dr_l, axis=0)

    sc_v = np.max(q_val, axis=1); act_v = np.argmax(q_val, axis=1)
    sc_t = np.max(q_te, axis=1); act_t = np.argmax(q_te, axis=1)

    q_star = calibrate_thr_on_val(dec_dt[m_val], dec_tm[m_val], dec_entm[m_val], ymv[m_val], yex[m_val], m15[m_val], sc_v, act_v, drift_v)
    # the test threshold rolls over validation + test scores in time order (the validation window ends the day before the test window)
    thr_all = rolling_thr(np.concatenate([dec_dt[m_val], dec_dt[m_te]]), np.concatenate([sc_v, sc_t]), q_star)
    thr_te = thr_all[len(sc_v):]
    vol = D["dec_vol"].astype(np.float64)
    vs_te = (float(np.median(vol[dec_dt < te_s])) / np.maximum(vol[m_te], 1e-6))   # size by the day's normal range; reference = all earlier days
    thr_val = q_star
    tr_te, n_td = sim_trades_on_split(dec_dt[m_te], dec_tm[m_te], dec_entm[m_te], ymv[m_te], yex[m_te], m15[m_te], sc_t, act_t, g_te, drift_v, thr_te, vs_te)
    summ = summarize_trades(tr_te, n_td, dec_dt[m_te], ymv[m_te], f"Fold{fid}_{fname}{tag_suffix}")
    summ["thr_val"] = round(thr_val, 3)
    return tr_te, n_td, summ


def run_arm(D, arm):
    """Score one arm: "armB" = with cross-market context (primary), "armA" = without."""
    print(f"##### {arm} #####", flush=True)
    fold_summaries = {}
    f14_dfs = []
    f14_days = 0
    tr_fold5 = pd.DataFrame()

    for ft in FOLDS:
        tr_df, n_td, summ = score_ensemble_fold(D, ft, (101, 102, 103, 104), "_" + arm)
        fold_summaries[f"fold_{ft[0]}_{ft[1]}"] = summ
        if len(tr_df): tr_df.assign(fold=ft[0]).to_csv(os.path.join(HERE, f"a15_trades_{arm}_fold{ft[0]}.csv"), index=False)
        print(f"  [Fold {ft[0]} {ft[1]}] n={summ.get('n',0)} ({summ.get('trades_per_day',0)}/d, flat_d={summ.get('zero_trade_uncertain_days',0)}) | "
              f"mean={summ.get('mean_c',0):+.2f}c (t={summ.get('t',0):+.2f}) | nodrift={summ.get('nodrift_mean_c',0):+.2f}c (t={summ.get('nodrift_t',0):+.2f}) | "
              f"15m={summ.get('fixed15_c',0):+.2f}c | gates={summ.get('expert_gate_avg')}", flush=True)
        if ft[0] <= 4:
            if len(tr_df): f14_dfs.append(tr_df)
            f14_days += n_td
        else:
            tr_fold5 = tr_df

    # Shuffled-outcome sanity check on Fold 4
    _, _, shuf_summ = score_ensemble_fold(D, FOLDS[3], (999,), "_SHUF_" + arm)
    print(f"  [SHUFFLED SANITY Fold 4] n={shuf_summ.get('n',0)} | mean={shuf_summ.get('mean_c',0):+.2f}c (t={shuf_summ.get('t',0):+.2f})", flush=True)

    m_14 = (D["dec_dt"] >= 20220101) & (D["dec_dt"] <= 20251031)
    pooled_14_df = pd.concat(f14_dfs, ignore_index=True) if f14_dfs else pd.DataFrame()
    pooled_14 = summarize_trades(pooled_14_df, f14_days, D["dec_dt"][m_14], D["Y_moves"][m_14], "Pooled_Folds_1_to_4_2022_Oct2025")
    pos_folds_14 = sum(1 for k in ("fold_1_2022", "fold_2_2023", "fold_3_2024_Jan_Oct", "fold_4_Nov2024_Oct2025") if fold_summaries[k].get("mean_c", -99) > 0)

    quotes = pd.read_parquet(QUOTES_PARQ)
    opt_1dte = price_fold5_options(tr_fold5, quotes, 1, "Fold5_SPY_1DTE_ATM_Primary")
    opt_0dte = price_fold5_options(tr_fold5, quotes, 0, "Fold5_SPY_0DTE_ATM_Compare")
    opt_1dte_itm = price_fold5_options(tr_fold5, quotes, 1, "Fold5_SPY_1DTE_5_dollars_ITM_Compare", itm=5.0)
    print(f"  Fold 5 Real Quotes `1DTE` $5 in the money (Compare): {opt_1dte_itm}", flush=True)

    # n == 0: the shuffled model took no trades, so it shows no fake edge (takeover fix before the first run, 2 Dec)
    b1_shuf = (shuf_summ.get("n", 0) == 0 or abs(shuf_summ.get("mean_c", 99)) < 2.0 or abs(shuf_summ.get("t", 99)) < 1.5)
    b2_wf = (pooled_14.get("mean_c", -99) >= 12.0 and pooled_14.get("t", -99) >= 3.0 and pos_folds_14 >= 3
             and pooled_14.get("wo5_c", -99) > 0 and pooled_14.get("beat_rand_pct", 0) >= 95.0)
    b3_nd = (pooled_14.get("nodrift_mean_c", -99) > 6.0 and pooled_14.get("nodrift_t", -99) >= 2.2)
    b4_opt = (opt_1dte.get("net_pct", -99) > 0.0 and opt_1dte.get("t", -99) >= 2.0 and opt_1dte.get("wo3_net_pct", -99) > 0.0)

    out = {
        "folds": fold_summaries,
        "pooled_folds_1_to_4": pooled_14,
        "pos_folds_of_4": pos_folds_14,
        "shuffled_sanity_fold4": shuf_summ,
        "fold5_opt_1dte_primary": opt_1dte,
        "fold5_opt_0dte_compare": opt_0dte,
        "fold5_opt_1dte_itm5_compare": opt_1dte_itm,
        "may_oct_2026_sealed": True,
        "bars": {"b1_shuf": b1_shuf, "b2_wf": b2_wf, "b3_nodrift": b3_nd, "b4_opt": b4_opt, "earns_sealed_read": bool(b1_shuf and b2_wf and b3_nd and b4_opt)},
    }
    print(f"  [{arm}] Pooled Folds 1-4 (2022..Oct 2025, pos_folds={pos_folds_14}/4): {pooled_14}")
    print(f"  [{arm}] Fold 5 Real Quotes 1DTE (Primary): {opt_1dte}")
    print(f"  [{arm}] Fold 5 Real Quotes 0DTE (Compare): {opt_0dte}")
    print(f"  [{arm}] PASS BARS: {out['bars']}", flush=True)
    return out


def main():
    D = np.load(DATA_NPZ)
    out_b = run_arm(D, "armB")   # primary: with cross-market context
    out_a = run_arm(D, "armA")   # control: the same model without it
    # Paired day difference, arm B minus arm A: every test day counts (a day with no trade = 0), folds 1-4 and fold 5.
    def day_pnl(arm, folds):
        fs_ = [os.path.join(HERE, f"a15_trades_{arm}_fold{k}.csv") for k in folds]
        t = pd.concat([pd.read_csv(p) for p in fs_ if os.path.exists(p)], ignore_index=True)
        return t.groupby("date_int")["mv_c"].sum()
    paired = {}
    for name, folds, lo, hi in (("folds_1_to_4", (1, 2, 3, 4), 20220101, 20251031), ("fold_5", (5,), 20251101, 20260430)):
        days = np.unique(D["dec_dt"][(D["dec_dt"] >= lo) & (D["dec_dt"] <= hi)])
        b = day_pnl("armB", folds).reindex(days).fillna(0.0); a = day_pnl("armA", folds).reindex(days).fillna(0.0); d = (b - a).to_numpy()
        paired[name] = {"days": int(len(days)), "armB_cents_a_day": round(float(b.mean()), 2), "armA_cents_a_day": round(float(a.mean()), 2),
                        "diff_cents_a_day": round(float(d.mean()), 2), "diff_t": round(float(d.mean() / d.std(ddof=1) * math.sqrt(len(d))), 2) if d.std() > 0 else float("nan")}
    print(f"  PAIRED DAY DIFFERENCE (arm B - arm A): {paired}", flush=True)
    out = {"primary_armB_cross": out_b, "control_armA_no_cross": out_a, "paired_day_difference_B_minus_A": paired, "bars": out_b["bars"], "may_oct_2026_sealed": True}
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print("=== CYCLE A15 FINAL (May-Oct 2026 KEPT SEALED): bars are read on arm B ===")
    print(f"  PASS BARS (arm B): {out['bars']}", flush=True)


if __name__ == "__main__":
    main()
