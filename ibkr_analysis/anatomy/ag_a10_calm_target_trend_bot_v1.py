#!/usr/bin/env python3
"""Cycle A10 Step 2 (`Calm-TT-Bot v1`): Single-Thread Calm-Replay-Only Imitation + Forward Block C Test.
  - ZERO `moomoo` or `IBKR` real trades loaded anywhere; ZERO future outcome weights in training!
  - Trains strictly on `< 2025-11-01` calm non-emotional Replay / Playback (`excluded != true`) / SPX (`s000..044`) / Teachback.
  - Evaluates:
      1) 3-fold chronological OOF on `2018-12-03 .. 2025-10-31` (`1,734` market days + pre-Nov-2025 calm copy scores)
      2) Pure Forward Test on `Block C` (`2025-11-03 .. 2026-04-30`, `123` market days + `160` unseen forward calm events)
         on SPY (`Target+Trend` vs `Fixed 15m`), `SPY 1DTE ATM` (Primary) & `SPY 0DTE ATM` real OPRA quotes (`$1.40` comm),
         and Forward Calm-Replay Copy Fidelity beside two 1-line baselines.
  - `May-Oct 2026` (`>= 2026-05-01`) is NOT loaded or opened. Prints and saves TOTALS ONLY (`ag_a10_results_v1.json`).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json, math, re, time, zipfile
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

AN = os.path.dirname(os.path.abspath(__file__))
ZIP_PATH = r"C:\Users\ZheZheng Xin\.gemini\antigravity\brain\becf5863-da5d-48e2-9bd1-4c15afb9dd13\.user_uploaded\media_1796127966813_1791ec39.zip"
FEATS_PARQ = os.path.join(AN, "ag_a10_spy_market_tt.parquet")
QUOTES_PARQ = os.path.join(AN, "ag_a10_blockc_atm_quotes.parquet")
OUT_JSON = os.path.join(AN, "ag_a10_results_v1.json")

CUTOFF_FWD = "2025-11-01"
CUTOFF_SEALED = "2026-05-01"
COMM_SPY = 1.40
FORBIDDEN_PAT = re.compile(r"(s0(?:4[5-9]|[5-7][0-9])\.json|trading_strategy_v1|STRATEGY_V3_SPX|spx_v3_bots)", re.I)
EXIT_NAMES = {0: "EOD", 1: "STRUCT_BREAK", 2: "MULTI_PUSH_MID_LOST", 3: "HIT_TARGET", 4: "OVERSTRETCH_5M15M_TP", 5: "RUN_5M_BREAK", 6: "RUN_15M_BREAK"}


def cl_t(vals, dates_arr):
    vals = np.asarray(vals, dtype=float)
    dates_arr = np.asarray(dates_arr)
    ok = np.isfinite(vals)
    vals, dates_arr = vals[ok], dates_arr[ok]
    if len(vals) < 5:
        return float("nan")
    if pd.Series(vals).groupby(dates_arr).sum().size < 2:
        return float("nan")
    mu = float(vals.mean())
    dev = pd.Series(vals - mu).groupby(dates_arr).sum().to_numpy()
    se = math.sqrt(float(np.sum(dev ** 2))) / len(vals)
    return float(mu / se) if se > 0 else float("nan")


def calc_auc(s_pos, s_neg):
    s1, s0 = np.asarray(s_pos, float), np.asarray(s_neg, float)
    if len(s1) == 0 or len(s0) == 0:
        return float("nan")
    return float(np.mean(s1[:, None] > s0[None, :]) + 0.5 * np.mean(s1[:, None] == s0[None, :]))


def calc_ap(scores, y_true):
    scores, y_true = np.asarray(scores, float), np.asarray(y_true, float)
    if y_true.sum() == 0:
        return float("nan")
    y = y_true[np.argsort(-scores)]
    tp = np.cumsum(y)
    return float(np.sum((tp / np.arange(1, len(y) + 1))[y == 1]) / y.sum())


def load_calm_labels_pre_sealed():
    """Load ONLY calm, non-emotional Replay / Playback / SPX(s000-044) / Teachback labels strictly `< 2026-05-01`.
    ZERO `moomoo` or `IBKR` real trades; ZERO outcome weights (`w` depends ONLY on observable metadata at `t`).
    """
    events = []
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        for nm in zf.namelist():
            assert not FORBIDDEN_PAT.search(nm), f"FORBIDDEN: {nm}"
        pkey = json.loads(zf.read("keys_answered_charts_only/playback_key_LOCAL_ONLY.json").decode("utf-8"))
        skey = json.loads(zf.read("keys_answered_charts_only/spx_desk_key_LOCAL_ONLY.json").decode("utf-8"))
        rkey = json.loads(zf.read("keys_answered_charts_only/replay_desk_key_v1.json").decode("utf-8"))
        tkey = json.loads(zf.read("keys_answered_charts_only/teachback_key_LOCAL_ONLY.json").decode("utf-8"))

        for pf in sorted(n for n in zf.namelist() if n.startswith("playback_db_LOCAL_ONLY/p") and n.endswith(".json")):
            mid = pf.split("/")[-1][:-5]
            d = json.loads(zf.read(pf).decode("utf-8"))
            if d.get("excluded") or mid == "p008" or int(d.get("watched") or 0) < 15:
                continue
            dt_s = pkey.get(mid, {}).get("date")
            if not dt_s or dt_s < "2018-12-03" or dt_s >= CUTOFF_SEALED:
                continue
            trs = [tr for tr in (d.get("trades") or []) if not tr.get("excluded") and not tr.get("practice") and not tr.get("accidental") and tr.get("m") != tr.get("exit_m")]
            trs = sorted(trs, key=lambda x: int(x["m"]))
            open_iv = [(int(tr["m"]), int(tr["exit_m"])) for tr in trs if tr.get("m") and tr.get("exit_m")]
            for idx, tr in enumerate(trs):
                events.append(dict(date=dt_s, t=int(tr["m"]), act=int(tr["side"]), w=(3.0 if idx == 0 else 2.0), src=("pb_1st" if idx == 0 else "pb_later")))
            for ev in d.get("log") or []:
                if isinstance(ev, list) and len(ev) >= 3 and ev[0] == "skip":
                    sm, step = int(ev[1]), int(ev[2])
                    if not any(a - 2 <= sm <= b for a, b in open_iv):
                        events.append(dict(date=dt_s, t=sm, act=0, w=(2.5 if step <= 5 else 1.5), src="pb_skip"))
            if not trs and d.get("t0") and d.get("end_m"):
                for sm in range(int(d["t0"]), int(d["end_m"]), 15):
                    events.append(dict(date=dt_s, t=sm, act=0, w=2.0, src="pb_zerotrade"))

        for i in range(120):
            d = json.loads(zf.read(f"replay_desk_answers/m{i:03d}.json").decode("utf-8"))
            info = rkey.get(d["mid"])
            if not info or not ("2018-12-03" <= info["date"] < CUTOFF_SEALED):
                continue
            tfs = set(d.get("tfs") or [])
            if d["dir"] == "hold":
                events.append(dict(date=info["date"], t=int(info["t"]), act=0, w=2.5, src="replay_hold"))
            else:
                has_htf = (240 in tfs or 390 in tfs)
                events.append(dict(date=info["date"], t=int(info["t"]), act=(1 if d["dir"] == "buy" else -1), w=(3.0 if has_htf else 1.5), src=("replay_htf" if has_htf else "replay_nohtf")))

        for i in range(45):
            raw = json.loads(zf.read(f"spx_desk_answers/s{i:03d}.json").decode("utf-8"))
            d = raw.get("data", raw)
            info = skey.get(d["mid"])
            if not info or not ("2018-12-03" <= info["date"] < CUTOFF_SEALED):
                continue
            act = 0 if d["dir"] == "hold" else (1 if d["dir"] == "buy" else -1)
            events.append(dict(date=info["date"], t=int(info["t"]), act=act, w=2.5, src="spx_desk"))

        for i in range(30):
            d = json.loads(zf.read(f"teachback_answers/t{i:03d}.json").decode("utf-8"))
            info = tkey.get(d["mid"])
            if not info or not ("2018-12-03" <= info["date"] < CUTOFF_SEALED):
                continue
            own = d.get("own")
            act = 0 if own == "hold" else (1 if own == "buy" else -1)
            events.append(dict(date=info["date"], t=int(info["t"]), act=act, w=2.0, src="teachback"))

    return pd.DataFrame(events)


def build_dir_matrix(df: pd.DataFrame, side: np.ndarray):
    """Soft directionalized features + exhaustive R/T partition (only 3 physical safety vetoes; zero 1m-20MA lag gate!)."""
    s = side.astype(np.float32)
    is_up = (s > 0)

    b1_dir = s * df["b1p"].to_numpy()
    b5_dir = s * df["b5p"].to_numpy()
    flush1_5 = np.where(is_up, -df["b1_min5"].to_numpy(), df["b1_max5"].to_numpy())
    flush5_6 = np.where(is_up, -df["b5_min6"].to_numpy(), df["b5_max6"].to_numpy())
    stop_adv = np.where(is_up, df["stop_ll"].to_numpy(), df["stop_hh"].to_numpy())
    wick_fav = np.where(is_up, df["wbull3"].to_numpy(), df["wbear3"].to_numpy())
    wick_adv = np.where(is_up, df["wbear3"].to_numpy(), df["wbull3"].to_numpy())
    rec1_fav = s * df["rec1"].to_numpy()
    rec5_fav = s * df["rec5"].to_numpy()
    body1_fav = s * df["body1_sgn"].to_numpy()
    body2_fav = s * df["body2_sgn"].to_numpy()
    body1_rel = df["body1_rel"].to_numpy()
    chop_x = df["chop_x"].to_numpy()
    bw5_r = df["bw5_r"].to_numpy()
    dir30_fav = s * df["dir30_atr"].to_numpy()

    b15_dir = s * df["b15p"].to_numpy()
    b60_dir = s * df["b60p"].to_numpy()
    b240_dir = s * df["b240p"].to_numpy()
    bd_dir = s * df["bdp"].to_numpy()
    htf_against = np.where(is_up, df["htf_dn"].to_numpy(), df["htf_up"].to_numpy())
    htf_with = np.where(is_up, df["htf_up"].to_numpy(), df["htf_dn"].to_numpy())
    d_stack_fav = s * df["d_stack"].to_numpy()
    h1_slp_fav = s * df["h1_slp"].to_numpy()
    h1_vs_ma_fav = s * df["h1_vs_ma"].to_numpy()

    d_push_fav = s * df["d_push"].to_numpy()
    d_tail_fav = np.where(is_up, df["d_ltail"].to_numpy(), df["d_utail"].to_numpy())
    d_tail_adv = np.where(is_up, df["d_utail"].to_numpy(), df["d_ltail"].to_numpy())
    h4_push_fav = s * df["h4_push"].to_numpy()
    h4_tail_fav = np.where(is_up, df["h4_ltail"].to_numpy(), df["h4_utail"].to_numpy())
    h1_flip_fav = s * df["h1_flip"].to_numpy()
    n0_1h_osc = np.where(is_up, 50.0 - df["n0_1h"].to_numpy(), df["n0_1h"].to_numpy() - 50.0)
    n0_4h_osc = np.where(is_up, 50.0 - df["n0_4h"].to_numpy(), df["n0_4h"].to_numpy() - 50.0)
    n0_pit_fav = np.where(is_up, df["n0_1h_pit"].to_numpy(), df["n0_1h_pk"].to_numpy())

    dist_wall_ahead = np.where(is_up, df["dist_res15"].to_numpy(), df["dist_sup15"].to_numpy())
    dist_floor_behind = np.where(is_up, df["dist_sup15"].to_numpy(), df["dist_res15"].to_numpy())
    gap_fav = s * df["gap_pct"].to_numpy()
    tod = df["tod"].to_numpy()

    # Owner's candlestick, midline-hold, failed-multi-push & top-down cascade interactions:
    pat1_fav = np.where(is_up, df["pat1_b"].to_numpy(), df["pat1_s"].to_numpy())
    pat15_fav = np.where(is_up, df["pat15_b"].to_numpy(), df["pat15_s"].to_numpy())
    pat60_fav = np.where(is_up, df["pat60_b"].to_numpy(), df["pat60_s"].to_numpy())
    fail_adv_pushes = np.where(is_up, df["fail_dn15"].to_numpy(), df["fail_up15"].to_numpy())  # failed pushes lower -> bullish!
    fail_fav_pushes = np.where(is_up, df["fail_up15"].to_numpy(), df["fail_dn15"].to_numpy())  # failed pushes higher -> exhausted!
    mid_hold1_fav = s * df["mid_hold1"].to_numpy()
    mid_hold5_fav = s * df["mid_hold5"].to_numpy()

    # Top-Down Thesis x Lower-TF Confirmation & Overstretch Penalty:
    not_5m_overstretched = np.clip(0.85 - b5_dir, 0.0, 2.0)
    m1_support = np.maximum(pat1_fav, np.maximum(mid_hold1_fav, rec1_fav))
    # 1) D/4h oversold thesis -> 15m/1h sign -> 1m support (while 5m not overstretched)
    d4h_thesis = np.maximum(0.0, -np.minimum(b240_dir, bd_dir)) + 0.5 * d_tail_fav
    h1_m15_sign = np.maximum(pat15_fav, np.maximum(pat60_fav, h1_flip_fav))
    cascade_d4h = d4h_thesis * (0.5 + h1_m15_sign) * (0.3 + np.maximum(0.0, m1_support)) * not_5m_overstretched
    # 2) 15m reversal thesis -> 1m support (while 5m not overstretched)
    m15_thesis = np.maximum(0.0, -b15_dir) + 0.5 * pat15_fav
    cascade_15m = m15_thesis * (0.3 + np.maximum(0.0, m1_support)) * not_5m_overstretched

    X = np.column_stack([
        s, b1_dir, b5_dir, flush1_5, flush5_6, stop_adv, wick_fav, wick_adv,
        rec1_fav, rec5_fav, body1_fav, body2_fav, body1_rel, chop_x, bw5_r, dir30_fav,
        pat1_fav, pat15_fav, pat60_fav, fail_adv_pushes, fail_fav_pushes, mid_hold1_fav, mid_hold5_fav,
        cascade_d4h, cascade_15m,
        b15_dir, b60_dir, b240_dir, bd_dir, htf_against, htf_with,
        d_stack_fav, h1_slp_fav, h1_vs_ma_fav, d_push_fav, d_tail_fav, d_tail_adv,
        h4_push_fav, h4_tail_fav, h1_flip_fav, n0_1h_osc, n0_4h_osc, n0_pit_fav,
        dist_wall_ahead, dist_floor_behind, gap_fav, tod,
    ]).astype(np.float32)

    # Physical safety + overstretch veto ("if 1m is keeping going, is 5m/15m already overstretched?"):
    safety_ok = (~((b1_dir >= 0.90) & (b5_dir >= 0.85))) & (~((b5_dir >= 0.90) & (b15_dir >= 0.80))) & (htf_with < 4.0) & (dist_wall_ahead > 0.15)
    min_htf = np.minimum(np.minimum(b15_dir, b60_dir), np.minimum(b240_dir, bd_dir))
    dom_R = safety_ok & ((min_htf <= -0.35) | (flush1_5 >= 0.70))
    dom_T = safety_ok & (~dom_R)
    return X, dom_R, dom_T


def build_calm_train_set(feats_df: pd.DataFrame, ev_df: pd.DataFrame, train_dates: set):
    f_tr = feats_df[feats_df["date"].isin(train_dates)].copy()
    f_idx = f_tr.set_index(["date", "t"], drop=False)
    ev_tr = ev_df[ev_df["date"].isin(train_dates)].copy()

    pos_times = {}
    for r in ev_tr[ev_tr["act"] != 0].itertuples():
        pos_times.setdefault(r.date, []).append(int(r.t))

    rows_l, sides_l, y_l, w_l = [], [], [], []
    for r in ev_tr.itertuples():
        k = (r.date, int(r.t))
        if k not in f_idx.index:
            # Match nearest available minute on that day (within 2m for pre-2023 3m/5m bars)
            gd = f_tr[f_tr["date"] == r.date]
            if not len(gd):
                continue
            idx_near = (gd["t"] - int(r.t)).abs().idxmin()
            if abs(int(gd.loc[idx_near, "t"]) - int(r.t)) > 3:
                continue
            frow = gd.loc[idx_near]
        else:
            frow = f_idx.loc[k]
            if isinstance(frow, pd.DataFrame):
                frow = frow.iloc[0]

        if r.act != 0:
            # 100% causal weight (NO outcome peeking!)
            rows_l.append(frow); sides_l.append(r.act); y_l.append(1); w_l.append(float(r.w))
            rows_l.append(frow); sides_l.append(-r.act); y_l.append(0); w_l.append(2.0)
        else:
            for sgn in (1, -1):
                rows_l.append(frow); sides_l.append(sgn); y_l.append(0); w_l.append(float(r.w))

    df_lbl = pd.DataFrame(rows_l).reset_index(drop=True)

    # Background 15m grid Waits across training days so action prior reflects calm ~1% session rate
    grid_bg = f_tr[(f_tr["t"] >= 585) & (f_tr["t"] <= 930) & (f_tr["t"] % 15 == 0)].copy()
    if len(grid_bg):
        g_d = grid_bg["date"].to_numpy(); g_t = grid_bg["t"].to_numpy()
        keep = np.array([not any(abs(int(g_t[i]) - pt) <= 10 for pt in pos_times.get(g_d[i], ())) for i in range(len(grid_bg))], dtype=bool)
        grid_bg = grid_bg[keep].reset_index(drop=True)
        n_g = len(grid_bg)
        df_out = pd.concat([df_lbl, grid_bg, grid_bg], ignore_index=True)
        s_out = np.concatenate([np.array(sides_l, np.float32), np.ones(n_g, np.float32), -np.ones(n_g, np.float32)])
        y_out = np.concatenate([np.array(y_l, np.int32), np.zeros(2 * n_g, np.int32)])
        w_out = np.concatenate([np.array(w_l, np.float64), np.full(2 * n_g, 0.25, np.float64)])
    else:
        df_out, s_out, y_out, w_out = df_lbl, np.array(sides_l, np.float32), np.array(y_l, np.int32), np.array(w_l, np.float64)

    return df_out, s_out, y_out, w_out


def fit_soft_two_playbook(df_tr, s_tr, y_tr, w_tr):
    X, dom_R, dom_T = build_dir_matrix(df_tr, s_tr)
    models = {}
    for tag, m_dom in (("R", dom_R), ("T", dom_T)):
        idx = np.nonzero(m_dom)[0]
        if len(idx) < 40 or y_tr[idx].sum() < 6:
            models[tag] = None; continue
        clf = HistGradientBoostingClassifier(
            max_depth=3, min_samples_leaf=20, max_iter=70, learning_rate=0.05,
            l2_regularization=8.0, random_state=42
        )
        clf.fit(X[idx], y_tr[idx], sample_weight=w_tr[idx])
        models[tag] = clf
    return models


def score_bars(models: dict, df_sub: pd.DataFrame):
    g = df_sub[(df_sub["t"] >= 580) & (df_sub["t"] <= 940)].copy().reset_index(drop=True)
    for tag_s, s_val in (("up", 1), ("dn", -1)):
        X, dom_R, dom_T = build_dir_matrix(g, np.full(len(g), s_val, np.float32))
        p = np.zeros(len(g), np.float64)
        pb = np.zeros(len(g), np.int8)
        if models.get("R") is not None and np.any(dom_R):
            p[dom_R] = models["R"].predict_proba(X[dom_R])[:, 1]; pb[dom_R] = 1
        if models.get("T") is not None and np.any(dom_T):
            p[dom_T] = models["T"].predict_proba(X[dom_T])[:, 1]; pb[dom_T] = 2
        g[f"p_{tag_s}"] = p; g[f"pb_{tag_s}"] = pb
    choose_up = g["p_up"].to_numpy() >= g["p_dn"].to_numpy()
    g["side"] = np.where(choose_up, 1, -1)
    g["score"] = np.where(choose_up, g["p_up"].to_numpy(), g["p_dn"].to_numpy())
    g["pb"] = np.where(choose_up, g["pb_up"].to_numpy(), g["pb_dn"].to_numpy())
    return g


def execute_certainty_bot(scored_df: pd.DataFrame, thr: float):
    """Continuous bar-by-bar execution: uncertain (`score < thr`) -> WAIT; max 2 trades/day, 1 open at a time."""
    picks = []
    for d, g in scored_df.groupby("date", sort=True):
        g = g.sort_values("t")
        nxt_m = -1
        taken = 0
        for r in g.itertuples():
            if taken >= 2:
                break
            if r.t < nxt_m or r.score <= 0.0 or r.score < thr:
                continue
            ex_m = int(r.ex_tt_up if r.side > 0 else r.ex_tt_dn)
            picks.append(r)
            taken += 1
            nxt_m = ex_m + 10
    return pd.DataFrame(picks) if picks else pd.DataFrame()


def eval_spy_trades(tr_df: pd.DataFrame, scored_df: pd.DataFrame, n_market_days: int, label: str):
    if not len(tr_df):
        return {"label": label, "n": 0, "market_days": n_market_days}
    s = tr_df["side"].to_numpy()
    dt = tr_df["date"].to_numpy()
    mv_tt = np.where(s > 0, tr_df["mv_tt_up"].to_numpy(), tr_df["mv_tt_dn"].to_numpy())
    ex_m = np.where(s > 0, tr_df["ex_tt_up"].to_numpy(), tr_df["ex_tt_dn"].to_numpy())
    cd_arr = np.where(s > 0, tr_df["cd_up"].to_numpy(), tr_df["cd_dn"].to_numpy())
    hold_m = ex_m - tr_df["ent_m"].to_numpy()
    mv_15 = s * tr_df["mv_15m_c"].to_numpy()

    # Random-timing control (500 draws on exact same days & sides)
    rng = np.random.default_rng(20261202)
    by_d = {d: x for d, x in scored_df.groupby("date", sort=False)}
    by_d_tr = [(d, x["side"].to_numpy()) for d, x in tr_df.groupby("date", sort=True)]
    rand_means = np.empty(500, float)
    for b in range(500):
        tot, cnt = 0.0, 0
        for d, s_a in by_d_tr:
            gd = by_d[d]
            k = min(len(s_a), len(gd))
            idx = rng.choice(len(gd), size=k, replace=False)
            tot += float(np.sum(np.where(s_a[:k] > 0, gd["mv_tt_up"].to_numpy()[idx], gd["mv_tt_dn"].to_numpy()[idx])))
            cnt += k
        rand_means[b] = tot / max(cnt, 1)

    day_sums = pd.Series(mv_tt).groupby(dt).sum().sort_values(ascending=False)
    best5 = set(day_sums.head(5).index)
    wo5 = float(mv_tt[~np.isin(dt, list(best5))].mean()) if len(day_sums) > 5 else float("nan")
    zero_trade_days = n_market_days - len(day_sums)

    by_exit = {}
    for c_id, c_nm in EXIT_NAMES.items():
        m_c = (cd_arr == c_id)
        if np.any(m_c):
            by_exit[c_nm] = {"n": int(m_c.sum()), "mean_c": round(float(mv_tt[m_c].mean()), 2), "med_hold_m": round(float(np.median(hold_m[m_c])), 1)}

    return {
        "label": label,
        "market_days": n_market_days,
        "active_days": int(len(day_sums)),
        "zero_trade_uncertain_days": int(zero_trade_days),
        "n": int(len(tr_df)),
        "trades_per_day": round(len(tr_df) / max(n_market_days, 1), 2),
        "win_tt_pct": round(float((mv_tt > 0).mean() * 100.0), 1),
        "med_hold_m": round(float(np.median(hold_m)), 1),
        "p75_hold_m": round(float(np.percentile(hold_m, 75)), 1),
        "tt_c": round(float(mv_tt.mean()), 2),
        "tt_t": round(cl_t(mv_tt, dt), 2),
        "tt_wo5_c": round(wo5, 2),
        "rand_mean_c": round(float(rand_means.mean()), 2),
        "beat_rand_pct": round(float(np.mean(mv_tt.mean() > rand_means) * 100.0), 1),
        "fixed15_c": round(float(mv_15.mean()), 2),
        "fixed15_t": round(cl_t(mv_15, dt), 2),
        "pb_R": {"n": int((tr_df["pb"] == 1).sum()), "tt_c": round(float(mv_tt[tr_df["pb"] == 1].mean()), 2) if (tr_df["pb"] == 1).any() else 0.0},
        "pb_T": {"n": int((tr_df["pb"] == 2).sum()), "tt_c": round(float(mv_tt[tr_df["pb"] == 2].mean()), 2) if (tr_df["pb"] == 2).any() else 0.0},
        "by_exit": by_exit,
    }


def eval_copy_vs_baselines(scored_df: pd.DataFrame, ev_sub: pd.DataFrame, thr: float, label: str):
    """Score calm-replay copy fidelity + recall within +-3m + two 1-line baselines (per independent review)."""
    by_d = {d: g for d, g in scored_df.groupby("date", sort=False)}
    rows = []
    near3_hits = 0
    n_acts_1m = 0
    for r in ev_sub.itertuples():
        gd = by_d.get(r.date)
        if gd is None or not len(gd):
            continue
        idx_near = (gd["t"] - int(r.t)).abs().idxmin()
        if abs(int(gd.loc[idx_near, "t"]) - int(r.t)) > 3:
            continue
        fr = gd.loc[idx_near]
        pu, pdn = float(fr["p_up"]), float(fr["p_dn"])
        s_model = pu / max(pu + pdn, 1e-9) if (pu + pdn) > 0 else 0.5
        # Baseline 1 (mean-reversion 1-liner: buy below 1m 20MA, sell above -> score = -b1p)
        b1_rev = float(-fr["b1p"])
        # Baseline 2 (1h trend 1-liner: buy above 1h 20MA, sell below -> score = +h1_vs_ma)
        b2_trd = float(fr["h1_vs_ma"])

        if r.act != 0:
            n_acts_1m += 1
            w3 = gd[(gd["t"] >= int(r.t) - 3) & (gd["t"] <= int(r.t) + 3)]
            if (w3["score"] >= thr).any():
                near3_hits += 1
        rows.append((int(r.act), max(pu, pdn), s_model, b1_rev, b2_trd))

    if not rows:
        return {"label": label, "n_events": 0}
    arr = np.array(rows, float)
    act = arr[:, 0]
    p_act = arr[:, 1]
    acts_m = (act != 0)
    y_up = (act[acts_m] > 0)

    return {
        "label": label,
        "n_events": int(len(arr)),
        "n_acts": int(acts_m.sum()),
        "n_waits": int((~acts_m).sum()),
        "side_auc_model": round(calc_auc(arr[acts_m, 2][y_up], arr[acts_m, 2][~y_up]), 3),
        "side_auc_baseline_rev_1m20ma": round(calc_auc(arr[acts_m, 3][y_up], arr[acts_m, 3][~y_up]), 3),
        "side_auc_baseline_trend_1h20ma": round(calc_auc(arr[acts_m, 4][y_up], arr[acts_m, 4][~y_up]), 3),
        "timing_auc_act_vs_calm_wait": round(calc_auc(p_act[acts_m], p_act[~acts_m]), 3),
        "timing_ap": round(calc_ap(p_act, acts_m.astype(float)), 3),
        "timing_base": round(float(acts_m.mean()), 3),
        "recall_pm3m_at_thr_pct": round(near3_hits / max(n_acts_1m, 1) * 100.0, 1),
    }


def price_options(tr_df: pd.DataFrame, quotes_df: pd.DataFrame, dte_tag: int, label: str):
    if not len(tr_df):
        return {"label": label, "n": 0}
    q_sub = quotes_df[quotes_df["dte"] == dte_tag]
    by_day = {d: g for d, g in q_sub.groupby("date", sort=False)}
    rets_tt, rets_15, dt_out = [], [], []
    drops = {"no_quote_day": 0, "no_atm_entry": 0, "exit_missing_set0": 0}

    for r in tr_df.itertuples():
        gd = by_day.get(r.date)
        if gd is None:
            drops["no_quote_day"] += 1; continue
        ent_m = int(r.ent_m)
        ex_m = int(r.ex_tt_up if r.side > 0 else r.ex_tt_dn)
        is_c = 1 if r.side > 0 else 0

        chosen_K, ask_in = None, None
        for dm in (0, 1, 2):
            gm = gd[gd["minute"] == ent_m + dm]
            if not len(gm):
                continue
            gc = gm[gm["is_call"] == 1].set_index("K")
            gp = gm[gm["is_call"] == 0].set_index("K")
            best_diff = 1e18
            for k in gc.index.intersection(gp.index):
                ca, pa = float(gc.loc[k, "ask"]), float(gp.loc[k, "ask"])
                cb, pb_v = float(gc.loc[k, "bid"]), float(gp.loc[k, "bid"])
                cb0 = 0.0 if not np.isfinite(cb) else max(cb, 0.0)
                pb0 = 0.0 if not np.isfinite(pb_v) else max(pb_v, 0.0)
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

        gk = gd[(gd["is_call"] == is_c) & (np.abs(gd["K"] - chosen_K) < 1e-3)]
        def get_b(tm_target, count_d=False):
            for dm in (0, 1, 2):
                rx = gk[gk["minute"] == min(tm_target, 955) + dm]
                if len(rx):
                    b_raw = float(rx["bid"].iloc[0])
                    return 0.0 if (not np.isfinite(b_raw) or b_raw <= 0.0) else b_raw
            if count_d:
                drops["exit_missing_set0"] += 1
            return 0.0

        b_tt = get_b(ex_m, True)
        b_15 = get_b(min(ent_m + 15, 955), False)
        rets_tt.append(((b_tt - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
        rets_15.append(((b_15 - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
        dt_out.append(r.date)

    arr = np.array(rets_tt, float)
    arr15 = np.array(rets_15, float)
    if not len(arr):
        return {"label": label, "n": 0, "drops": drops}
    dt_a = np.array(dt_out)
    day_sums = pd.Series(arr).groupby(dt_a).sum().sort_values(ascending=False)
    best3 = set(day_sums.head(3).index)
    wo3 = float(arr[~np.isin(dt_a, list(best3))].mean()) if len(day_sums) > 3 else float("nan")
    return {
        "label": label,
        "n": int(len(arr)),
        "days": int(len(day_sums)),
        "win_pct": round(float((arr > 0).mean() * 100.0), 1),
        "tt_net_pct": round(float(arr.mean()), 2),
        "tt_med_net_pct": round(float(np.median(arr)), 2),
        "tt_t": round(cl_t(arr, dt_a), 2),
        "tt_wo3_net_pct": round(wo3, 2),
        "fixed15_net_pct": round(float(arr15.mean()), 2),
        "fixed15_t": round(cl_t(arr15, dt_a), 2),
        "drops": drops,
    }


def main():
    t0 = time.time()
    print("=== CYCLE A10 (`Calm-TT-Bot v1`): CALM-REPLAY-ONLY IMITATION + TARGET/TREND EXIT ===", flush=True)
    feats = pd.read_parquet(FEATS_PARQ)
    ev = load_calm_labels_pre_sealed()
    ev_pre = ev[ev["date"] < CUTOFF_FWD].copy()
    ev_fwd = ev[ev["date"] >= CUTOFF_FWD].copy()
    print(f"Loaded market rows: {len(feats):,} ({feats['date'].min()}..{feats['date'].max()}) | "
          f"Calm events <2025-11: {len(ev_pre)} (acts={(ev_pre['act']!=0).sum()}) | "
          f"Unseen Forward Calm events 2025-11..2026-04: {len(ev_fwd)} (acts={(ev_fwd['act']!=0).sum()}) [{time.time()-t0:.1f}s]", flush=True)

    # 1) 3-Fold Chronological OOF strictly on `< 2025-11-01`
    pre_feats = feats[feats["date"] < CUTOFF_FWD].copy()
    pre_days = sorted(pre_feats["date"].unique())
    folds = np.array_split(pre_days, 3)
    all_pre_set = set(pre_days)

    oof_scored = []
    for fi, val_arr in enumerate(folds):
        vset = set(val_arr)
        df_tr, s_tr, y_tr, w_tr = build_calm_train_set(pre_feats, ev_pre, all_pre_set - vset)
        mods = fit_soft_two_playbook(df_tr, s_tr, y_tr, w_tr)
        g_val = score_bars(mods, pre_feats[pre_feats["date"].isin(vset)])
        oof_scored.append(g_val)
        print(f"  OOF Fold {fi+1}/3 ({val_arr[0]}..{val_arr[-1]}, {len(vset)}d): trained on {len(df_tr):,} rows (calm_pos={int(y_tr.sum())}) [{time.time()-t0:.1f}s]", flush=True)

    oof_df = pd.concat(oof_scored, ignore_index=True)

    # Calibrate certainty threshold `thr` on `< 2025-11-01` OOF to ~0.8 trades/day (uncertain days -> 0 trades!)
    q_cert = max(0.50, 1.0 - (1.05 * len(pre_days)) / max(len(oof_df), 1))
    thr_oof = float(np.quantile(oof_df["score"].to_numpy(), q_cert))
    tr_oof = execute_certainty_bot(oof_df, thr_oof)
    spy_oof = eval_spy_trades(tr_oof, oof_df, len(pre_days), "OOF_PreNov2025_1734d")
    copy_oof = eval_copy_vs_baselines(oof_df, ev_pre, thr_oof, "OOF_Calm_Copy_PreNov2025")
    print(f"  [OOF <2025-11] thr={thr_oof:.4f} | SPY={spy_oof['tt_c']:+.2f}c (t={spy_oof['tt_t']:+.2f}, fixed15={spy_oof['fixed15_c']:+.2f}c) | Copy={copy_oof}", flush=True)

    # 2) Freeze `< 2025-11-01` model & score Pure Forward Block C (`2025-11-03 .. 2026-04-30`) ONCE!
    df_tr_all, s_tr_all, y_tr_all, w_tr_all = build_calm_train_set(pre_feats, ev_pre, all_pre_set)
    frozen_mods = fit_soft_two_playbook(df_tr_all, s_tr_all, y_tr_all, w_tr_all)
    in_pre_scored = score_bars(frozen_mods, pre_feats)
    thr_frozen = float(np.quantile(in_pre_scored["score"].to_numpy(), q_cert))

    fwd_feats = feats[feats["date"] >= CUTOFF_FWD].copy()
    fwd_days = sorted(fwd_feats["date"].unique())
    fwd_scored = score_bars(frozen_mods, fwd_feats)
    tr_fwd = execute_certainty_bot(fwd_scored, thr_frozen)
    spy_fwd = eval_spy_trades(tr_fwd, fwd_scored, len(fwd_days), "FWD_BlockC_Nov2025_Apr2026")
    copy_fwd = eval_copy_vs_baselines(fwd_scored, ev_fwd, thr_frozen, "FWD_Calm_Copy_Nov2025_Apr2026")

    quotes = pd.read_parquet(QUOTES_PARQ)
    opt_1dte = price_options(tr_fwd, quotes, dte_tag=1, label="FWD_SPY_1DTE_ATM_Primary")
    opt_0dte = price_options(tr_fwd, quotes, dte_tag=0, label="FWD_SPY_0DTE_ATM_Compare")

    b1_copy = (
        copy_fwd.get("side_auc_model", 0) >= 0.60
        and copy_fwd.get("side_auc_model", 0) > copy_fwd.get("side_auc_baseline_rev_1m20ma", 1)
        and copy_fwd.get("side_auc_model", 0) > copy_fwd.get("side_auc_baseline_trend_1h20ma", 1)
        and copy_fwd.get("timing_auc_act_vs_calm_wait", 0) > 0.55
    )
    b2_oof = (spy_oof.get("tt_c", -99) >= 10.0 and spy_oof.get("tt_t", -99) >= 2.5 and spy_oof.get("tt_wo5_c", -99) > 0)
    b3_opt = (opt_1dte.get("tt_net_pct", -99) > 0.0 and opt_1dte.get("tt_t", -99) >= 2.0 and opt_1dte.get("tt_wo3_net_pct", -99) > 0.0)

    out = {
        "note": "Calm non-emotional Replay/Playback/SPX(s000-044)/Teachback ONLY; ZERO moomoo/IBKR real trades; ZERO outcome weights; May-Oct 2026 UNREAD.",
        "thr_oof": round(thr_oof, 5),
        "thr_frozen": round(thr_frozen, 5),
        "oof_pre_nov2025_spy": spy_oof,
        "oof_pre_nov2025_copy": copy_oof,
        "forward_blockC_spy": spy_fwd,
        "forward_blockC_copy": copy_fwd,
        "forward_blockC_opt_1dte_primary": opt_1dte,
        "forward_blockC_opt_0dte_compare": opt_0dte,
        "may_oct_2026_sealed": True,
        "bars": {"b1_copy": b1_copy, "b2_oof": b2_oof, "b3_opt": b3_opt, "earns_sealed_read": bool(b1_copy and b2_oof and b3_opt)},
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)

    print("\n=== PURE FORWARD BLOCK C (`2025-11-03 .. 2026-04-30`, May-Oct 2026 UNREAD) ===")
    print(f"  Forward Calm Copy (160 unseen events): {copy_fwd}")
    print(f"  Forward SPY (`Target+Trend` vs `15m`): {spy_fwd}")
    print(f"  Forward Real Quotes `1DTE` (Primary):  {opt_1dte}")
    print(f"  Forward Real Quotes `0DTE` (Compare):  {opt_0dte}")
    print(f"  PASS BARS: {out['bars']} [{time.time()-t0:.1f}s]", flush=True)


if __name__ == "__main__":
    main()
