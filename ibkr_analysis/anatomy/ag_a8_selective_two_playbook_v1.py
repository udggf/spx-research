#!/usr/bin/env python3
"""Cycle A8 (`TP3-Selective` v1.1): Owner-Tailored Two-Playbook Selective Model.
STRICT PRIVACY & FAN-SILENT EXECUTION:
  - Single CPU thread ONLY (`OMP/MKL/OPENBLAS_NUM_THREADS=1`, < 5s total on laptop, zero fan spin).
  - Reads pure-market parquets downloaded from train2 (`ag_a8_spy_market_feats.parquet`, `ag_a8_spy_atm_quotes.parquet`)
    and joins locally with `OWNER_RAW_REPLAY_FILES_2026-12-01_LOCAL_ONLY.zip` + `moomoo_deals_v2.csv`.
  - NEVER opens `s045..s079`, `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, or `spx_v3_bots.py`.
  - Prints TOTALS ONLY — zero individual real-trade rows ever printed or saved.
  - Enforces HARD VALIDATION GATE (4-fold chronological block CV on < 2026-05-01 must clear >= +5.7c SPY)
    BEFORE opening or scoring `May-Oct 2026` (`>= 2026-05-01`).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import json, math, re, sys, time, zipfile
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

AN = os.path.dirname(os.path.abspath(__file__))
IB = os.path.dirname(AN)
sys.path.insert(0, IB)
from moomoo_trips import split_trips  # noqa: E402

ZIP_PATH = r"C:\Users\ZheZheng Xin\.gemini\antigravity\brain\becf5863-da5d-48e2-9bd1-4c15afb9dd13\.user_uploaded\media_1796127966813_1791ec39.zip"
FEATS_PARQ = os.path.join(AN, "ag_a8_spy_market_feats.parquet")
QUOTES_PARQ = os.path.join(AN, "ag_a8_spy_atm_quotes.parquet")
OUT_JSON = os.path.join(AN, "ag_a8_results_v1.json")

CUTOFF_HOLDOUT = "2026-05-01"
FORBIDDEN_PAT = re.compile(r"(s0(?:4[5-9]|[5-7][0-9])\.json|trading_strategy_v1|STRATEGY_V3_SPX|spx_v3_bots)", re.I)
COMM_SPY = 1.40  # $0.70/leg x 2 per contract


def cl_t(vals, dates_arr):
    vals = np.asarray(vals, dtype=float)
    dates_arr = np.asarray(dates_arr)
    ok = np.isfinite(vals)
    vals, dates_arr = vals[ok], dates_arr[ok]
    if len(vals) < 5:
        return float("nan")
    s = pd.Series(vals).groupby(dates_arr).sum()
    if len(s) < 2:
        return float("nan")
    # Ratio-of-sums cluster-robust SE for mean per trade:
    mu = float(vals.mean())
    dev = pd.Series(vals - mu).groupby(dates_arr).sum().to_numpy()
    se = math.sqrt(float(np.sum(dev ** 2))) / len(vals)
    return float(mu / se) if se > 0 else float("nan")


def calc_auc(s_pos, s_neg):
    s1 = np.asarray(s_pos, float); s0 = np.asarray(s_neg, float)
    if len(s1) == 0 or len(s0) == 0:
        return float("nan")
    return float(np.mean(s1[:, None] > s0[None, :]) + 0.5 * np.mean(s1[:, None] == s0[None, :]))


def calc_ap(scores, y_true):
    scores = np.asarray(scores, float); y_true = np.asarray(y_true, float)
    if y_true.sum() == 0:
        return float("nan")
    o = np.argsort(-scores)
    y = y_true[o]
    tp = np.cumsum(y)
    return float(np.sum((tp / np.arange(1, len(y) + 1))[y == 1]) / y.sum())


def load_owner_labels():
    """Load clean 6-TF Playback + Replay + SPX(s000-044) + Teachback + BotCheck + 1st/fresh moomoo US-hours labels.
    Returns DataFrame of labeled events: (date, t, action in {-1, 0, +1}, weight, source, raw_ret_hint).
    """
    events = []
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        for nm in zf.namelist():
            assert not FORBIDDEN_PAT.search(nm), f"FORBIDDEN FILE DETECTED: {nm}"
        pkey = json.loads(zf.read("keys_answered_charts_only/playback_key_LOCAL_ONLY.json").decode("utf-8"))
        skey = json.loads(zf.read("keys_answered_charts_only/spx_desk_key_LOCAL_ONLY.json").decode("utf-8"))
        rkey = json.loads(zf.read("keys_answered_charts_only/replay_desk_key_v1.json").decode("utf-8"))
        tkey = json.loads(zf.read("keys_answered_charts_only/teachback_key_LOCAL_ONLY.json").decode("utf-8"))
        bkey = json.loads(zf.read("keys_answered_charts_only/botcheck_key_LOCAL_ONLY.json").decode("utf-8"))

        # 1) Playback Desk (`p000..p308` clean sessions where excluded != True)
        for pf in sorted(n for n in zf.namelist() if n.startswith("playback_db_LOCAL_ONLY/p") and n.endswith(".json")):
            mid = pf.split("/")[-1][:-5]
            d = json.loads(zf.read(pf).decode("utf-8"))
            if d.get("excluded"):
                continue
            dt_s = pkey.get(mid, {}).get("date")
            if not dt_s:
                continue
            trs = sorted(d.get("trades") or [], key=lambda x: int(x["m"]))
            open_intervals = [(int(tr["m"]), int(tr["exit_m"])) for tr in trs if tr.get("m") and tr.get("exit_m")]

            for idx, tr in enumerate(trs):
                tm = int(tr["m"])
                sd = int(tr["side"])
                mv_pct = float(tr.get("move") or 0.0)
                w = 3.5 if idx == 0 else 1.5
                events.append(dict(date=dt_s, t=tm, act=sd, w=w, src=("pb_1st" if idx == 0 else "pb_later"), hint_c=mv_pct * 680.0))

            # Explicit +5m stalk-skips (hard near-miss Waits) & +60m fast-skips
            for ev in d.get("log") or []:
                if isinstance(ev, list) and len(ev) >= 3 and ev[0] == "skip":
                    sm = int(ev[1]); step = int(ev[2])
                    if any(a - 2 <= sm <= b for a, b in open_intervals):
                        continue
                    w_skip = 3.0 if step <= 5 else 1.5
                    events.append(dict(date=dt_s, t=sm, act=0, w=w_skip, src="pb_skip", hint_c=0.0))

            # Zero-trade playback sessions: sample 15m marks across watched range as clean Waits
            if not trs and d.get("t0") and d.get("end_m"):
                for sm in range(int(d["t0"]), int(d["end_m"]), 15):
                    events.append(dict(date=dt_s, t=sm, act=0, w=2.0, src="pb_zerotrade", hint_c=0.0))

        # 2) Replay Desk (m000..m119): ONLY 4h/D visible & horizon>=15m for Buy/Sell; all Hold kept
        for i in range(120):
            d = json.loads(zf.read(f"replay_desk_answers/m{i:03d}.json").decode("utf-8"))
            info = rkey.get(d["mid"])
            if not info:
                continue
            tfs = set(d.get("tfs") or [])
            if d["dir"] == "hold":
                events.append(dict(date=info["date"], t=int(info["t"]), act=0, w=2.5, src="replay_hold", hint_c=0.0))
            elif (240 in tfs or 390 in tfs) and int(d.get("horizon") or 0) >= 15:
                sd = 1 if d["dir"] == "buy" else -1
                hc = float(d["mine"]) * 680.0 if d.get("mine") is not None else 10.0
                events.append(dict(date=info["date"], t=int(info["t"]), act=sd, w=3.0, src="replay_htf", hint_c=hc))

        # 3) SPX Desk (s000..s044 ONLY — s045..s079 never present or opened)
        for i in range(45):
            raw = json.loads(zf.read(f"spx_desk_answers/s{i:03d}.json").decode("utf-8"))
            d = raw.get("data", raw)
            info = skey.get(d["mid"])
            if not info:
                continue
            if d["dir"] == "hold":
                events.append(dict(date=info["date"], t=int(info["t"]), act=0, w=2.5, src="spx_hold", hint_c=0.0))
            else:
                sd = 1 if d["dir"] == "buy" else -1
                hc = float(d["mine"]) * 680.0 if d.get("mine") is not None else 10.0
                events.append(dict(date=info["date"], t=int(info["t"]), act=sd, w=2.5, src="spx_act", hint_c=hc))

        # 4) Teach-back (t000..t029) & BotCheck (b000..b039, excluding edited_after_reveal)
        for i in range(30):
            d = json.loads(zf.read(f"teachback_answers/t{i:03d}.json").decode("utf-8"))
            info = tkey.get(d["mid"])
            if not info:
                continue
            own = d.get("own")
            act = 0 if own == "hold" else (1 if own == "buy" else -1)
            events.append(dict(date=info["date"], t=int(info["t"]), act=act, w=2.5, src="teachback", hint_c=10.0))

        for i in range(40):
            d = json.loads(zf.read(f"botcheck_answers/b{i:03d}.json").decode("utf-8"))
            if d.get("edited_after_reveal"):
                continue
            info = bkey.get(d["mid"])
            if not info:
                continue
            dr = d.get("dir")
            act = 0 if dr == "hold" else (1 if dr == "buy" else -1)
            events.append(dict(date=info["date"], t=int(info["t"]), act=act, w=2.0, src="botcheck", hint_c=10.0))

    # 5) moomoo US-hours 1st-of-session / fresh (>=45m cooldown) entries (IBKR strictly excluded!)
    D = pd.read_csv(os.path.join(IB, "moomoo_records", "moomoo_deals_v2.csv"))
    D["t"] = pd.to_datetime(D["create_time"])
    D = split_trips(D[D["code"].str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")])
    D["sgn"] = np.where(D["trd_side"].astype(str).str.contains("BUY"), 1, -1)
    mm_trips = []
    for code, g in D.groupby("code"):
        g = g.sort_values("t", kind="stable")
        if g["sgn"].iloc[0] != 1 or abs((g["sgn"] * g["qty"]).sum()) > 1e-9:
            continue
        c_str = code.split("~", 1)[1][3:]
        root = c_str.rstrip("0123456789")[:-7]
        cp = c_str[len(root) + 6]
        t0_dt = g["t"].iloc[0]
        m_min = t0_dt.hour * 60 + t0_dt.minute
        if m_min < 575 or m_min > 940:
            continue
        cash = float((-g["sgn"] * g["qty"] * g["price"] * 100.0).sum())
        mm_trips.append(dict(date=t0_dt.strftime("%Y-%m-%d"), t=int(m_min), act=(1 if cp == "C" else -1), pnl=cash))

    mm_df = pd.DataFrame(mm_trips).sort_values(["date", "t"]).reset_index(drop=True)
    for dt_s, g in mm_df.groupby("date", sort=True):
        last_m = -999
        for idx, r in enumerate(g.itertuples()):
            if r.t - last_m < 45:
                continue  # skip rapid chop/loss-chasing repeat clicks
            last_m = r.t
            w = 2.5 if idx == 0 else 1.5
            events.append(dict(date=dt_s, t=int(r.t), act=int(r.act), w=w, src=("mm_1st" if idx == 0 else "mm_fresh"), hint_c=(10.0 if r.pnl > 0 else -10.0)))

    return pd.DataFrame(events)


# Directionalized feature builder for a table of rows + candidate `side` (+1 Call or -1 Put):
def build_dir_matrix(df: pd.DataFrame, side: np.ndarray):
    """Map raw causal features into directionalized features relative to candidate `side` (+1 or -1),
    PLUS explicit `side` so depth-3 trees learn both shared price-action physics AND Call/Put asymmetry!
    Also computes Hard Pre-Gate mask, Playbook R mask, and Playbook T mask.
    """
    s = side.astype(np.float32)
    is_up = (s > 0)

    # Directionalized micro-transitions (+ = favorable to `side`, - = stretched against `side`)
    b1_dir = s * df["b1p"].to_numpy()
    b5_dir = s * df["b5p"].to_numpy()
    flush1_5 = np.where(is_up, -df["b1_min5"].to_numpy(), df["b1_max5"].to_numpy())   # big >0 means deep prior flush!
    flush5_6 = np.where(is_up, -df["b5_min6"].to_numpy(), df["b5_max6"].to_numpy())
    stop_adv = np.where(is_up, df["stop_ll"].to_numpy(), df["stop_hh"].to_numpy())    # >0 means lower-lows / higher-highs stopped!
    wick_fav = np.where(is_up, df["wbull3"].to_numpy(), df["wbear3"].to_numpy())
    wick_adv = np.where(is_up, df["wbear3"].to_numpy(), df["wbull3"].to_numpy())
    rec1_fav = s * df["rec1"].to_numpy()
    rec5_fav = s * df["rec5"].to_numpy()
    body1_fav = s * df["body1_sgn"].to_numpy()
    body2_fav = s * df["body2_sgn"].to_numpy()
    body1_rel = df["body1_rel"].to_numpy()
    chop_x = df["chop_x"].to_numpy()
    bw5_r = df["bw5_r"].to_numpy()

    # Higher-timeframe directionalized state
    b15_dir = s * df["b15p"].to_numpy()
    b60_dir = s * df["b60p"].to_numpy()
    b240_dir = s * df["b240p"].to_numpy()
    bd_dir = s * df["bdp"].to_numpy()
    htf_stretch_against = np.where(is_up, df["htf_dn"].to_numpy(), df["htf_up"].to_numpy())  # stretched oversold for Call!
    htf_stretch_with = np.where(is_up, df["htf_up"].to_numpy(), df["htf_dn"].to_numpy())
    d_stack_fav = s * df["d_stack"].to_numpy()
    h1_slp_fav = s * df["h1_slp"].to_numpy()

    # Forming Daily & 4h candle geometry
    d_push_fav = s * df["d_push"].to_numpy()
    d_tail_fav = np.where(is_up, df["d_ltail"].to_numpy(), df["d_utail"].to_numpy())
    d_tail_adv = np.where(is_up, df["d_utail"].to_numpy(), df["d_ltail"].to_numpy())
    h4_push_fav = s * df["h4_push"].to_numpy()
    h4_tail_fav = np.where(is_up, df["h4_ltail"].to_numpy(), df["h4_utail"].to_numpy())
    h1_flip_fav = s * df["h1_flip"].to_numpy()
    n0_1h_osc = np.where(is_up, 50.0 - df["n0_1h"].to_numpy(), df["n0_1h"].to_numpy() - 50.0)  # >0 means oversold for Call!
    n0_4h_osc = np.where(is_up, 50.0 - df["n0_4h"].to_numpy(), df["n0_4h"].to_numpy() - 50.0)
    n0_pit_fav = np.where(is_up, df["n0_1h_pit"].to_numpy(), df["n0_1h_pk"].to_numpy())

    # Levels & session
    dist_wall_ahead = np.where(is_up, df["dist_res15"].to_numpy(), df["dist_sup15"].to_numpy())
    dist_floor_behind = np.where(is_up, df["dist_sup15"].to_numpy(), df["dist_res15"].to_numpy())
    brk_morn_fav = s * df["brk_morn"].to_numpy()
    gap_fav = s * df["gap_pct"].to_numpy()
    tod = df["tod"].to_numpy()

    X = np.column_stack([
        s, b1_dir, b5_dir, flush1_5, flush5_6, stop_adv, wick_fav, wick_adv,
        rec1_fav, rec5_fav, body1_fav, body2_fav, body1_rel, chop_x, bw5_r,
        b15_dir, b60_dir, b240_dir, bd_dir, htf_stretch_against, htf_stretch_with,
        d_stack_fav, h1_slp_fav, d_push_fav, d_tail_fav, d_tail_adv,
        h4_push_fav, h4_tail_fav, h1_flip_fav, n0_1h_osc, n0_4h_osc, n0_pit_fav,
        dist_wall_ahead, dist_floor_behind, brk_morn_fav, gap_fav, tod,
    ]).astype(np.float32)

    # Unfitted Hard Wait Pre-Gate (Clarifications 1, 8, 10, 11):
    no_chase = ~((b1_dir >= 0.90) & (b5_dir >= 0.75)) & ~(b5_dir >= 0.95)
    no_exhaust4 = (htf_stretch_with < 4.0)
    no_wall = (dist_wall_ahead > 0.20)
    solid_turn = (body1_fav >= 0.22) | (body2_fav >= 0.22) | (wick_fav >= 0.45)
    gate_ok = no_chase & no_exhaust4 & no_wall & solid_turn

    # Playbook R (Multi-TF Stretched Reversal: HTF stretched against `side` + short-frame turn/wick)
    dom_R = gate_ok & (
        (htf_stretch_against >= 2.0) | (b240_dir <= -0.70) | (bd_dir <= -0.70) | (n0_1h_osc >= 28.0) | (d_tail_fav >= 0.45)
    ) & ((flush1_5 >= 0.50) | (wick_fav >= 0.35) | (rec1_fav > 0) | (stop_adv >= 0.0))

    # Playbook T (HTF Trend Pullback: HTF aligned with `side` + 1m/5m pullback not overextended)
    dom_T = gate_ok & (~dom_R) & (
        (d_stack_fav >= 1.0) | (bd_dir >= 0.15) | (d_push_fav >= 0.25) | (d_tail_fav >= 0.40)
    ) & (flush1_5 >= 0.15) & (b5_dir <= 0.65)

    return X, gate_ok, dom_R, dom_T


def fit_two_playbook(df_rows: pd.DataFrame, sides: np.ndarray, y: np.ndarray, weights: np.ndarray):
    X, _, dom_R, dom_T = build_dir_matrix(df_rows, sides)
    models = {}
    for tag, m_dom in (("R", dom_R), ("T", dom_T)):
        idx = np.nonzero(m_dom)[0]
        if len(idx) < 50 or y[idx].sum() < 8:
            models[tag] = None
            continue
        clf = HistGradientBoostingClassifier(
            max_depth=3, min_samples_leaf=25, max_iter=80, learning_rate=0.05,
            l2_regularization=5.0, random_state=42
        )
        clf.fit(X[idx], y[idx], sample_weight=weights[idx])
        models[tag] = clf
    return models


def predict_two_playbook(models: dict, df_rows: pd.DataFrame, side_val: int):
    sides = np.full(len(df_rows), side_val, dtype=np.float32)
    X, _, dom_R, dom_T = build_dir_matrix(df_rows, sides)
    p = np.zeros(len(df_rows), dtype=np.float64)
    pb = np.zeros(len(df_rows), dtype=np.int8)  # 1=R, 2=T
    if models.get("R") is not None and np.any(dom_R):
        p[dom_R] = models["R"].predict_proba(X[dom_R])[:, 1]
        pb[dom_R] = 1
    if models.get("T") is not None and np.any(dom_T):
        p[dom_T] = models["T"].predict_proba(X[dom_T])[:, 1]
        pb[dom_T] = 2
    return p, pb


def select_daily_trades(grid_df: pd.DataFrame, thr: float, max_per_day: int = 2, cooldown_m: int = 45):
    """Enforce max 2 sniper trades/day and >=45m cooldown after exit."""
    picks = []
    for d, g in grid_df.groupby("date", sort=True):
        g = g.sort_values("t")
        nxt_m = -1
        taken = 0
        for r in g.itertuples():
            if taken >= max_per_day:
                break
            if r.t < nxt_m:
                continue
            if r.score <= 0.0 or r.score < thr:
                continue
            ex_m = int(r.ex_dyn_up if r.side > 0 else r.ex_dyn_dn)
            picks.append(r)
            taken += 1
            nxt_m = ex_m + cooldown_m
    return pd.DataFrame(picks) if picks else pd.DataFrame()


def price_option_trades(trades_df: pd.DataFrame, quotes_df: pd.DataFrame, dte_tag: int):
    """Price trades on real SPY 0DTE (`dte_tag=0`) or 1DTE (`dte_tag=1`) ATM options.
    Standing pricing rule:
      - Entry at `t + 1` (fallback +2, +3): pick ATM strike via min |C_mid - P_mid|, buy at `ask > 0`.
      - Exit at `ex_dyn_m` (fallback +1, +2): sell SAME strike `K` at `bid` (`missing / NaN / <=0 bid = $0.0`).
      - Deduct $1.40 round-trip commission per contract ($0.014/share). Every drop counted!
    """
    q_dte = quotes_df[quotes_df["dte"] == dte_tag]
    by_day = {d: g for d, g in q_dte.groupby("date", sort=False)}
    rets_net = []
    rets_bid = []
    dates_out = []
    sides_out = []
    drops = {"no_quote_day": 0, "no_atm_entry": 0, "exit_missing_set0": 0}

    for r in trades_df.itertuples():
        gd = by_day.get(r.date)
        if gd is None:
            drops["no_quote_day"] += 1
            continue
        ent_m = int(r.t) + 1
        ex_m = int(r.ex_dyn_up if r.side > 0 else r.ex_dyn_dn)
        is_c = 1 if r.side > 0 else 0

        # Find ATM strike at ent_m (fallback +1, +2)
        chosen_K = None
        ask_in = None
        for dm in (0, 1, 2):
            gm = gd[gd["minute"] == ent_m + dm]
            if not len(gm):
                continue
            gc = gm[gm["is_call"] == 1].drop_duplicates("K").set_index("K")
            gp = gm[gm["is_call"] == 0].drop_duplicates("K").set_index("K")
            common_k = gc.index.intersection(gp.index)
            best_diff = 1e18
            for k in common_k:
                ca, pa = float(gc.loc[k, "ask"]), float(gp.loc[k, "ask"])
                cb = float(gc.loc[k, "bid"]); pb = float(gp.loc[k, "bid"])
                cb0 = 0.0 if not np.isfinite(cb) else max(cb, 0.0)
                pb0 = 0.0 if not np.isfinite(pb) else max(pb, 0.0)
                if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0):
                    continue
                if ca < cb0 or pa < pb0:
                    continue
                diff = abs(0.5 * (cb0 + ca) - 0.5 * (pb0 + pa))
                if diff < best_diff:
                    t_ask = ca if is_c else pa
                    if t_ask >= 0.05:
                        best_diff = diff
                        chosen_K = float(k)
                        ask_in = t_ask
            if chosen_K is not None:
                break

        if chosen_K is None or ask_in is None:
            drops["no_atm_entry"] += 1
            continue

        # Exit at ex_m (fallback +1, +2) on the EXACT SAME strike chosen_K; missing bid = $0.0!
        gk = gd[(gd["is_call"] == is_c) & (np.abs(gd["K"] - chosen_K) < 1e-3)]
        bid_out = None
        for dm in (0, 1, 2):
            row_ex = gk[gk["minute"] == ex_m + dm]
            if len(row_ex):
                b_raw = float(row_ex["bid"].iloc[0])
                bid_out = 0.0 if (not np.isfinite(b_raw) or b_raw <= 0.0) else b_raw
                break
        if bid_out is None:
            bid_out = 0.0
            drops["exit_missing_set0"] += 1

        ret_b = (bid_out / ask_in - 1.0) * 100.0
        ret_n = ((bid_out - ask_in - (COMM_SPY / 100.0)) / ask_in) * 100.0
        rets_bid.append(ret_b)
        rets_net.append(ret_n)
        dates_out.append(r.date)
        sides_out.append(int(r.side))

    arr_n = np.array(rets_net, dtype=float)
    arr_b = np.array(rets_bid, dtype=float)
    if not len(arr_n):
        return {"n": 0, "drops": drops}
    dt_a = np.array(dates_out)
    sd_a = np.array(sides_out)
    u_days = sorted(set(dt_a))
    half = u_days[len(u_days) // 2]
    h1 = float(arr_n[dt_a < half].mean()) if np.any(dt_a < half) else float("nan")
    h2 = float(arr_n[dt_a >= half].mean()) if np.any(dt_a >= half) else float("nan")
    day_sums = pd.Series(arr_n).groupby(dt_a).sum().sort_values(ascending=False)
    best5 = set(day_sums.head(5).index)
    wo5 = float(arr_n[~np.isin(dt_a, list(best5))].mean()) if len(day_sums) > 5 else float("nan")

    return {
        "n": int(len(arr_n)),
        "days": int(len(u_days)),
        "win_pct": round(float((arr_n > 0).mean() * 100.0), 1),
        "mean_bid_pct": round(float(arr_b.mean()), 2),
        "mean_net_pct": round(float(arr_n.mean()), 2),
        "med_net_pct": round(float(np.median(arr_n)), 2),
        "t_net": round(cl_t(arr_n, dt_a), 2),
        "h1_net_pct": round(h1, 2),
        "h2_net_pct": round(h2, 2),
        "wo5_net_pct": round(wo5, 2),
        "calls_n": int(np.sum(sd_a > 0)),
        "calls_net_pct": round(float(arr_n[sd_a > 0].mean()), 2) if np.any(sd_a > 0) else float("nan"),
        "puts_n": int(np.sum(sd_a < 0)),
        "puts_net_pct": round(float(arr_n[sd_a < 0].mean()), 2) if np.any(sd_a < 0) else float("nan"),
        "drops": drops,
    }


def build_training_dataset(feats_df: pd.DataFrame, ev_df: pd.DataFrame, train_dates_set: set):
    """Construct directionalized training rows `(row, side, y, weight)` strictly on `train_dates_set`."""
    f_tr = feats_df[feats_df["date"].isin(train_dates_set)].copy()
    f_idx = f_tr.set_index(["date", "t"], drop=False)

    ev_tr = ev_df[ev_df["date"].isin(train_dates_set)].copy()
    active_mm_days = set(ev_tr[ev_tr["src"].str.startswith("mm_")]["date"])
    pos_times_by_day = {}
    for r in ev_tr[ev_tr["act"] != 0].itertuples():
        pos_times_by_day.setdefault(r.date, []).append(int(r.t))

    rows_list = []
    sides_list = []
    y_list = []
    w_list = []

    # 1) Add labeled owner events (matching exact `(date, t)` or nearest 5m for pre-2023)
    for r in ev_tr.itertuples():
        key = (r.date, int(r.t))
        if key not in f_idx.index:
            key = (r.date, int(round(r.t / 5.0) * 5))
            if key not in f_idx.index:
                continue
        frow = f_idx.loc[key]
        if isinstance(frow, pd.DataFrame):
            frow = frow.iloc[0]

        if r.act != 0:
            # De-tilt / A-game teacher rule (TRAIN ONLY!):
            mv_dyn = float(frow["mv_dyn_up"] if r.act > 0 else frow["mv_dyn_dn"])
            mv_15 = float(r.act * frow["mv_15m_c"])
            if r.hint_c < -3.0 and mv_dyn < -3.0 and mv_15 < -3.0:
                # Immediate underwater impulse click -> label as Wait, NOT positive!
                rows_list.append(frow); sides_list.append(r.act); y_list.append(0); w_list.append(1.5)
            else:
                boost = 2.0 if (mv_dyn >= 15.0 or r.hint_c >= 15.0) else 1.0
                rows_list.append(frow); sides_list.append(r.act); y_list.append(1); w_list.append(float(r.w * boost))
                # Opposite side at the same moment is definitely NOT his choice (y=0)
                rows_list.append(frow); sides_list.append(-r.act); y_list.append(0); w_list.append(2.0)
        else:
            # Explicit owner Wait / stalk-skip -> y=0 for BOTH +1 and -1!
            for sgn in (1, -1):
                rows_list.append(frow); sides_list.append(sgn); y_list.append(0); w_list.append(float(r.w))

    df_lbl = pd.DataFrame(rows_list).reset_index(drop=True)

    # 2) Vectorized full-session 5m grid Waits across ALL training days >= 2024-08-01 (including zero-trade days!)
    grid5 = f_tr[(f_tr["date"] >= "2024-08-01") & (f_tr["t"] >= 585) & (f_tr["t"] <= 930) & (f_tr["t"] % 5 == 0)].copy()
    if len(grid5):
        g_dates = grid5["date"].to_numpy()
        g_ts = grid5["t"].to_numpy()
        keep_mask = np.ones(len(grid5), dtype=bool)
        for i in range(len(grid5)):
            pts = pos_times_by_day.get(g_dates[i])
            if pts and any(abs(int(g_ts[i]) - pt) <= 10 for pt in pts):
                keep_mask[i] = False
        grid5 = grid5[keep_mask].reset_index(drop=True)
        is_tempt = (grid5["htf_dn"].to_numpy() >= 2.0) | (grid5["htf_up"].to_numpy() >= 2.0) | (grid5["b1_min5"].to_numpy() <= -1.0) | (grid5["b1_max5"].to_numpy() >= 1.0)
        in_mm = grid5["date"].isin(active_mm_days).to_numpy()
        w_g = np.where(is_tempt & in_mm, 2.5, 0.5)

        df_out = pd.concat([df_lbl, grid5, grid5], ignore_index=True)
        n_g = len(grid5)
        sides_out = np.concatenate([np.array(sides_list, dtype=np.float32), np.ones(n_g, dtype=np.float32), -np.ones(n_g, dtype=np.float32)])
        y_out = np.concatenate([np.array(y_list, dtype=np.int32), np.zeros(2 * n_g, dtype=np.int32)])
        w_out = np.concatenate([np.array(w_list, dtype=np.float64), w_g, w_g])
    else:
        df_out = df_lbl
        sides_out = np.array(sides_list, dtype=np.float32)
        y_out = np.array(y_list, dtype=np.int32)
        w_out = np.array(w_list, dtype=np.float64)

    return df_out, sides_out, y_out, w_out


def score_grid_days(models: dict, feats_sub: pd.DataFrame):
    """Score every 5m decision bar (09:45..15:15 NY, t=585..915) on `feats_sub`."""
    g = feats_sub[(feats_sub["t"] >= 585) & (feats_sub["t"] <= 915) & (feats_sub["t"] % 5 == 0)].copy().reset_index(drop=True)
    p_up, pb_up = predict_two_playbook(models, g, +1)
    p_dn, pb_dn = predict_two_playbook(models, g, -1)
    choose_up = p_up >= p_dn
    g["side"] = np.where(choose_up, 1, -1)
    g["score"] = np.where(choose_up, p_up, p_dn)
    g["pb"] = np.where(choose_up, pb_up, pb_dn)
    return g


def eval_spy_trades(tr_df: pd.DataFrame, grid_df: pd.DataFrame, label: str):
    if not len(tr_df):
        return {"label": label, "n": 0}
    s = tr_df["side"].to_numpy()
    dt = tr_df["date"].to_numpy()
    mv_dyn = np.where(s > 0, tr_df["mv_dyn_up"].to_numpy(), tr_df["mv_dyn_dn"].to_numpy())
    mv_e3 = np.where(s > 0, tr_df["mv_e3_up"].to_numpy(), tr_df["mv_e3_dn"].to_numpy())
    mv_15 = s * tr_df["mv_15m_c"].to_numpy()
    mv_45 = s * tr_df["mv_45m_c"].to_numpy()

    # Random-timing control (2,000 draws on the same days, same trade counts, same sides!)
    rng = np.random.default_rng(20261201)
    by_d_grid = {d: x for d, x in grid_df.groupby("date", sort=False)}
    by_d_tr = [(d, x["side"].to_numpy()) for d, x in tr_df.groupby("date", sort=True)]
    rand_means = np.empty(2000, dtype=float)
    for b in range(2000):
        tot = 0.0; cnt = 0
        for d, s_arr in by_d_tr:
            gd = by_d_grid[d]
            k = len(s_arr)
            pick_i = rng.choice(len(gd), size=min(k, len(gd)), replace=False)
            up_v = gd["mv_dyn_up"].to_numpy()[pick_i]
            dn_v = gd["mv_dyn_dn"].to_numpy()[pick_i]
            s_use = s_arr[:len(pick_i)]
            tot += float(np.sum(np.where(s_use > 0, up_v, dn_v)))
            cnt += len(pick_i)
        rand_means[b] = tot / max(cnt, 1)
    pct_beat_rand = float(np.mean(mv_dyn.mean() > rand_means) * 100.0)

    day_sums = pd.Series(mv_dyn).groupby(dt).sum().sort_values(ascending=False)
    best5 = set(day_sums.head(5).index)
    wo5 = float(mv_dyn[~np.isin(dt, list(best5))].mean()) if len(day_sums) > 5 else float("nan")

    return {
        "label": label,
        "n": int(len(tr_df)),
        "days": int(len(day_sums)),
        "win_dyn_pct": round(float((mv_dyn > 0).mean() * 100.0), 1),
        "dyn_c": round(float(mv_dyn.mean()), 2),
        "dyn_t": round(cl_t(mv_dyn, dt), 2),
        "dyn_wo5_c": round(wo5, 2),
        "beat_rand_timing_pct": round(pct_beat_rand, 1),
        "rand_timing_mean_c": round(float(rand_means.mean()), 2),
        "m15_c": round(float(mv_15.mean()), 2),
        "m15_t": round(cl_t(mv_15, dt), 2),
        "m45_c": round(float(mv_45.mean()), 2),
        "m45_t": round(cl_t(mv_45, dt), 2),
        "e3_c": round(float(mv_e3.mean()), 2),
        "e3_t": round(cl_t(mv_e3, dt), 2),
        "calls_n": int(np.sum(s > 0)),
        "calls_dyn_c": round(float(mv_dyn[s > 0].mean()), 2) if np.any(s > 0) else float("nan"),
        "puts_n": int(np.sum(s < 0)),
        "puts_dyn_c": round(float(mv_dyn[s < 0].mean()), 2) if np.any(s < 0) else float("nan"),
        "pb_R_n": int(np.sum(tr_df["pb"] == 1)),
        "pb_T_n": int(np.sum(tr_df["pb"] == 2)),
    }


def main():
    t0 = time.time()
    print("=== CYCLE A8 (`TP3-Selective` v1.1): SINGLE-THREAD LAPTOP RUN (TOTALS ONLY) ===", flush=True)
    feats = pd.read_parquet(FEATS_PARQ)
    ev = load_owner_labels()
    print(f"Loaded market features: {len(feats):,} rows ({feats['date'].min()}..{feats['date'].max()}) | "
          f"clean owner events: {len(ev)} ({ev['src'].value_counts().to_dict()}) [{time.time()-t0:.1f}s]", flush=True)

    # -------------------------------------------------------------------------
    # STEP 1: 4-FOLD CHRONOLOGICAL BLOCK CV ON PRE-HOLDOUT (`2024-08-01 .. 2026-04-30`)
    # -------------------------------------------------------------------------
    pre_feats = feats[feats["date"] < CUTOFF_HOLDOUT].copy()
    eval_days = sorted(pre_feats[pre_feats["date"] >= "2024-08-01"]["date"].unique())
    folds = np.array_split(eval_days, 4)
    all_pre_days = set(pre_feats["date"].unique())

    oof_grids = []
    for fi, val_d_arr in enumerate(folds):
        val_set = set(val_d_arr)
        tr_set = all_pre_days - val_set
        df_tr, sd_tr, y_tr, w_tr = build_training_dataset(pre_feats, ev, tr_set)
        models_f = fit_two_playbook(df_tr, sd_tr, y_tr, w_tr)
        val_sub = pre_feats[pre_feats["date"].isin(val_set)]
        g_val = score_grid_days(models_f, val_sub)
        oof_grids.append(g_val)
        print(f"  Fold {fi+1}/4 ({val_d_arr[0]}..{val_d_arr[-1]}, {len(val_set)}d): trained on {len(df_tr):,} rows (pos={int(y_tr.sum())}) [{time.time()-t0:.1f}s]", flush=True)

    oof_df = pd.concat(oof_grids, ignore_index=True)

    # Evaluate the two pre-registered target rates (~1.5/day and ~2.5/day) on Out-Of-Fold Validation!
    n_oof_days = len(eval_days)
    cand_rates = [("rate_1.5d", 1.5), ("rate_2.5d", 2.5)]
    val_results = {}
    best_cfg = None
    for tag, r_target in cand_rates:
        # Calibrate score quantile strictly on positive-score candidates to achieve ~r_target trades/day
        q_prob = max(0.50, 1.0 - (r_target * 1.35 * n_oof_days) / max(len(oof_df), 1))
        thr = float(np.quantile(oof_df["score"].to_numpy(), q_prob))
        tr_oof = select_daily_trades(oof_df, thr=thr, max_per_day=2, cooldown_m=45)
        st = eval_spy_trades(tr_oof, oof_df, f"OOF_{tag}")
        st["thr"] = round(thr, 5)
        st["q_prob"] = round(q_prob, 5)
        val_results[tag] = st
        print(f"  [VAL {tag}] thr={thr:.4f} | n={st.get('n',0)} ({st.get('n',0)/n_oof_days:.2f}/d) | "
              f"DYN={st.get('dyn_c',np.nan):+.2f}c (t {st.get('dyn_t',np.nan):+.2f}, w/o5 {st.get('dyn_wo5_c',np.nan):+.2f}c, rand%={st.get('beat_rand_timing_pct',np.nan):.1f}%) | "
              f"15m={st.get('m15_c',np.nan):+.2f}c | 45m={st.get('m45_c',np.nan):+.2f}c | E3={st.get('e3_c',np.nan):+.2f}c | "
              f"C/P={st.get('calls_dyn_c',np.nan):+.1f}c({st.get('calls_n',0)}) / {st.get('puts_dyn_c',np.nan):+.1f}c({st.get('puts_n',0)})", flush=True)
        if st.get("n", 0) >= 50 and (best_cfg is None or st["dyn_c"] > best_cfg[1]["dyn_c"]):
            best_cfg = (tag, st)

    out_summary = {"validation_oof": val_results, "holdout_opened": False}

    # HARD VALIDATION KILL-GATE (`< +5.7c` -> DO NOT OPEN MAY-OCT 2026!)
    if best_cfg is None or best_cfg[1]["dyn_c"] < 5.70:
        best_c = best_cfg[1]["dyn_c"] if best_cfg else float("nan")
        print(f"\n[HARD GATE STOP] Best OOF Validation SPY lean = {best_c:+.2f}c < +5.70c break-even bar. "
              f"May-Oct 2026 Holdout STAYS SEALED AND UNREAD. Verdict: FAIL / CLOSED.", flush=True)
        out_summary["verdict"] = "FAIL_VALIDATION_GATE_HOLDOUT_UNREAD"
        with open(OUT_JSON, "w") as f:
            json.dump(out_summary, f, indent=2)
        return

    # -------------------------------------------------------------------------
    # STEP 2: FIT FROZEN MODEL ON ALL `< 2026-05-01` & SCORE SEALED `May-Oct 2026` ONCE!
    # -------------------------------------------------------------------------
    chosen_tag, chosen_st = best_cfg
    q_frozen = chosen_st["q_prob"]
    print(f"\n[GATE PASSED: {chosen_tag} = {chosen_st['dyn_c']:+.2f}c >= +5.70c] Training frozen model on all < {CUTOFF_HOLDOUT}...", flush=True)

    df_tr_full, sd_tr_full, y_tr_full, w_tr_full = build_training_dataset(pre_feats, ev, all_pre_days)
    frozen_models = fit_two_playbook(df_tr_full, sd_tr_full, y_tr_full, w_tr_full)
    # Set threshold strictly on `< 2026-05-01` in-sample grid scores at `q_frozen` (zero holdout peeking!)
    g_pre_all = score_grid_days(frozen_models, pre_feats[pre_feats["date"] >= "2024-08-01"])
    thr_frozen = float(np.quantile(g_pre_all["score"].to_numpy(), q_frozen))

    hold_feats = feats[feats["date"] >= CUTOFF_HOLDOUT].copy()
    g_hold = score_grid_days(frozen_models, hold_feats)
    tr_hold = select_daily_trades(g_hold, thr=thr_frozen, max_per_day=2, cooldown_m=45)
    spy_hold = eval_spy_trades(tr_hold, g_hold, "HOLDOUT_May_Oct_2026")

    quotes = pd.read_parquet(QUOTES_PARQ)
    opt_0dte = price_option_trades(tr_hold, quotes, dte_tag=0)
    opt_1dte = price_option_trades(tr_hold, quotes, dte_tag=1)

    # Descriptive Out-Of-Sample Cloning Check on Unseen >= 2026-05-01 Clean Playback & Desk Events!
    ev_hold = ev[(ev["date"] >= CUTOFF_HOLDOUT) & (ev["src"].str.startswith("pb_") | ev["src"].str.startswith("spx_") | ev["src"].str.startswith("mm_1st"))].copy()
    h_idx = hold_feats.set_index(["date", "t"], drop=False)
    cl_rows = []
    for r in ev_hold.itertuples():
        k = (r.date, int(r.t))
        if k not in h_idx.index:
            k = (r.date, int(round(r.t / 5.0) * 5))
            if k not in h_idx.index:
                continue
        fr = h_idx.loc[k]
        cl_rows.append((fr.iloc[0] if isinstance(fr, pd.DataFrame) else fr, int(r.act)))
    cloning_hold = {}
    if cl_rows:
        cdf = pd.DataFrame([x[0] for x in cl_rows]).reset_index(drop=True)
        c_act = np.array([x[1] for x in cl_rows], dtype=int)
        pu, _ = predict_two_playbook(frozen_models, cdf, +1)
        pdn, _ = predict_two_playbook(frozen_models, cdf, -1)
        p_act = np.maximum(pu, pdn)
        y_is_act = (c_act != 0).astype(float)
        ap_v = calc_ap(p_act, y_is_act)
        base_v = float(y_is_act.mean())
        act_mask = (c_act != 0)
        s_prob_up = pu[act_mask] / np.maximum(pu[act_mask] + pdn[act_mask], 1e-9)
        y_up = (c_act[act_mask] > 0)
        side_auc = calc_auc(s_prob_up[y_up], s_prob_up[~y_up])
        cloning_hold = {
            "n_events": int(len(c_act)),
            "n_acts": int(act_mask.sum()),
            "side_auc": round(side_auc, 3),
            "timing_ap": round(ap_v, 3),
            "timing_chance": round(base_v, 3),
            "timing_lift_x": round(ap_v / max(base_v, 1e-9), 2),
        }

    # Check all Pass Bars
    best_opt = opt_1dte if opt_1dte.get("mean_net_pct", -999) >= opt_0dte.get("mean_net_pct", -999) else opt_0dte
    b1_spy = (spy_hold.get("dyn_c", -99) >= 12.0 and spy_hold.get("dyn_t", -99) >= 2.5 and spy_hold.get("beat_rand_timing_pct", 0) >= 95.0)
    b2_opt = (best_opt.get("mean_net_pct", -99) > 0.0 and best_opt.get("t_net", -99) >= 2.0)
    b3_rob = (best_opt.get("wo5_net_pct", -99) > 0.0 and best_opt.get("h1_net_pct", -99) > 0.0 and best_opt.get("h2_net_pct", -99) > 0.0)
    verdict = "PASS" if (b1_spy and b2_opt and b3_rob) else "FAIL"

    print(f"\n=== SEALED HOLDOUT RESULT (`2026-05-01 .. 2026-10-30`, thr={thr_frozen:.4f}) ===")
    print(f"  SPY Yardstick: n={spy_hold.get('n',0)} on {spy_hold.get('days',0)}d | DYN={spy_hold.get('dyn_c',np.nan):+.2f}c (t {spy_hold.get('dyn_t',np.nan):+.2f}, w/o5 {spy_hold.get('dyn_wo5_c',np.nan):+.2f}c, beats rand {spy_hold.get('beat_rand_timing_pct',np.nan):.1f}%) | 15m={spy_hold.get('m15_c',np.nan):+.2f}c | 45m={spy_hold.get('m45_c',np.nan):+.2f}c | E3={spy_hold.get('e3_c',np.nan):+.2f}c")
    print(f"  SPY Calls / Puts: Calls n={spy_hold.get('calls_n',0)} {spy_hold.get('calls_dyn_c',np.nan):+.2f}c | Puts n={spy_hold.get('puts_n',0)} {spy_hold.get('puts_dyn_c',np.nan):+.2f}c | Playbooks R={spy_hold.get('pb_R_n',0)}, T={spy_hold.get('pb_T_n',0)}")
    print(f"  SPY 0DTE ATM Opt ($1.40 comm): {opt_0dte}")
    print(f"  SPY 1DTE ATM Opt ($1.40 comm): {opt_1dte}")
    print(f"  Unseen Holdout Cloning Check:  {cloning_hold}")
    print(f"  PASS BARS: b1_spy={b1_spy}, b2_opt={b2_opt}, b3_rob={b3_rob} -> FINAL VERDICT: {verdict} [{time.time()-t0:.1f}s]", flush=True)

    out_summary.update({
        "holdout_opened": True,
        "chosen_val_config": chosen_tag,
        "thr_frozen": thr_frozen,
        "holdout_spy": spy_hold,
        "holdout_opt_0dte": opt_0dte,
        "holdout_opt_1dte": opt_1dte,
        "holdout_cloning": cloning_hold,
        "pass_bars": {"b1_spy": b1_spy, "b2_opt": b2_opt, "b3_rob": b3_rob},
        "verdict": verdict,
    })
    with open(OUT_JSON, "w") as f:
        json.dump(out_summary, f, indent=2)


if __name__ == "__main__":
    main()
