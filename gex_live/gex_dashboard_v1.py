"""Live GEX Day-Trading Map + Integrated SPY/SPX Directional Strategy Dashboard.

100% READ-ONLY on recorded moomoo GEX snapshots (D:\\0dte\\gex_live), daily SPY bars
(D:\\0dte\\market_data\\moomoo\\daily\\SPY_qfq.parquet), and VIX daily CSVs
(D:\\0dte\\market_data\\vix_yahoo). Never connects to OpenD and never places orders.

Run:
    D:\\0dte\\gex_live\\venv\\Scripts\\python.exe D:\\0dte\\gex_live\\gex_dashboard_v1.py
Then open:
    http://127.0.0.1:8787
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import pathlib
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
TEST_FALLBACK = HERE / "test_2026-11-26" / "t3"
SPY_DAILY_QFQ = pathlib.Path(r"D:\0dte\market_data\moomoo\daily\SPY_qfq.parquet")
SPY_DAILY_NONE = pathlib.Path(r"D:\0dte\market_data\moomoo\daily\SPY_none.parquet")
VIX_DIR = pathlib.Path(r"D:\0dte\market_data\vix_yahoo")
JOURNAL_PATH = HERE / "paper_gex_journal.jsonl"
NY = ZoneInfo("America/New_York")
R_ = 0.04
PORT = int(os.environ.get("GEX_DASHBOARD_PORT", "8787"))


def ncdf_pdf(x: np.ndarray) -> np.ndarray:
    return np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def gamma_bs(S: float, K: np.ndarray, tau: np.ndarray, sig: np.ndarray) -> np.ndarray:
    sq = sig * np.sqrt(tau)
    d1 = (np.log(S / K) + (R_ + 0.5 * sig * sig) * tau) / sq
    return ncdf_pdf(d1) / (S * sq)


def safe_float(v, nd=None):
    try:
        x = float(v)
        if not math.isfinite(x):
            return None
        return round(x, nd) if nd is not None else x
    except Exception:
        return None


def active_data_root() -> tuple[pathlib.Path, str]:
    """Use live D:\\0dte\\gex_live if summary.csv exists; otherwise fall back to test_2026-11-26\\t3."""
    if (HERE / "summary.csv").exists() and (HERE / "raw").exists():
        return HERE, "LIVE"
    if (TEST_FALLBACK / "summary.csv").exists():
        return TEST_FALLBACK, "SNAPSHOT (test_2026-11-26)"
    return HERE, "NO DATA"


def load_summary(root: pathlib.Path) -> pd.DataFrame:
    fp = root / "summary.csv"
    if not fp.exists():
        return pd.DataFrame()
    df = pd.read_csv(fp)
    if df.empty:
        return df
    df["date"] = df["date"].astype(str)
    df["time_ny"] = df["time_ny"].astype(str)
    df["ticker"] = df["ticker"].astype(str)
    return df


def load_vix_context(root: pathlib.Path) -> dict:
    out = {"term": [], "daily": {}, "structure": "UNKNOWN"}
    vt = root / "vix_term.csv"
    if vt.exists():
        df = pd.read_csv(vt)
        if len(df):
            last_d = str(df["date"].iloc[-1])
            last_t = str(df["time_ny"].iloc[-1])
            sub = df[(df["date"].astype(str) == last_d) & (df["time_ny"].astype(str) == last_t)].sort_values("expiry")
            # Keep liquid expiries (>= 5 strikes)
            liq = sub[sub["n_strikes"] >= 5] if "n_strikes" in sub.columns else sub
            if len(liq) >= 2:
                out["structure"] = "BACKWARDATION" if liq["vix_forward"].iloc[0] > liq["vix_forward"].iloc[-1] else "CONTANGO"
            out["term"] = [
                {
                    "expiry": str(r.expiry),
                    "vix_forward": safe_float(r.vix_forward, 2),
                    "n_strikes": int(r.n_strikes),
                }
                for r in sub.itertuples(index=False)
            ]
    v3_max_date = None
    v3_fp = VIX_DIR / "VIX3M_daily.csv"
    if v3_fp.exists():
        v3_df = pd.read_csv(v3_fp)
        if len(v3_df):
            v3_max_date = str(v3_df["date"].astype(str).max())

    for name, fname in [("VIX", "VIX_daily.csv"), ("VIX9D", "VIX9D_daily.csv"), ("VIX3M", "VIX3M_daily.csv"), ("VVIX", "VVIX_daily.csv")]:
        fp = VIX_DIR / fname
        if fp.exists():
            vdf = pd.read_csv(fp)
            if len(vdf):
                vdf["date"] = vdf["date"].astype(str)
                if v3_max_date and name != "VIX3M":
                    aligned = vdf[vdf["date"] <= v3_max_date]
                    if len(aligned):
                        vdf = aligned
                last_r = vdf.iloc[-1]
                out["daily"][name] = {"date": str(last_r["date"]), "close": safe_float(last_r["close"], 2)}
    v_cur = (out["daily"].get("VIX") or {}).get("close")
    v3_cur = (out["daily"].get("VIX3M") or {}).get("close")
    if v_cur and v3_cur and v3_cur > 0:
        out["vix_vix3m_ratio"] = round(v_cur / v3_cur, 3)
        if out["structure"] == "UNKNOWN":
            out["structure"] = "BACKWARDATION" if v_cur > v3_cur else "CONTANGO"
    return out


def compute_strike_profile(root: pathlib.Path, date_s: str, ticker: str, time_ny: str | None, scope: str = "all") -> dict:
    """Compute strike-by-strike Net GEX, Call/Put GEX, Pin, Call Wall, Put Wall, Flip, Air-Pocket, and delta-GEX."""
    raw_fp = root / "raw" / date_s / f"{ticker}.csv"
    sm = load_summary(root)
    sm_t = sm[(sm["date"] == date_s) & (sm["ticker"] == ticker)].reset_index(drop=True)
    cycles = sm_t["time_ny"].tolist() if len(sm_t) else []
    if not cycles:
        return {"error": f"No summary rows for {ticker} on {date_s}"}
    sel_time = time_ny if (time_ny and time_ny in cycles) else cycles[-1]
    sel_idx = cycles.index(sel_time)
    prev_time = cycles[sel_idx - 1] if sel_idx > 0 else None
    srow = sm_t.iloc[sel_idx].to_dict()
    spot = float(srow["spot"])

    if not raw_fp.exists():
        return {"error": f"Missing raw contract file: {raw_fp}"}
    raw = pd.read_csv(raw_fp)
    raw["time_ny"] = raw["time_ny"].astype(str)

    def build_for_cycle(t_ny: str, sp: float):
        s = raw[raw["time_ny"] == t_ny].copy()
        if s.empty:
            return pd.DataFrame(), "", pd.DataFrame()
        s["exp10"] = s["strike_time"].astype(str).str[:10]
        near_exp = str(s["exp10"].min())
        if scope == "near":
            s = s[s["exp10"] == near_exp].copy()
        K = pd.to_numeric(s["option_strike_price"], errors="coerce").to_numpy(dtype=float)
        ot = s["option_type"].astype(str).str.upper()
        is_call = (ot.str.contains("CALL") | (ot == "1")).to_numpy(dtype=bool)
        mult = pd.to_numeric(s["option_contract_multiplier"], errors="coerce").fillna(100.0).to_numpy(dtype=float) if "option_contract_multiplier" in s.columns else np.full(len(s), 100.0)
        oi = pd.to_numeric(s["option_open_interest"], errors="coerce").fillna(0.0).to_numpy(dtype=float)
        iv = pd.to_numeric(s["option_implied_volatility"], errors="coerce").to_numpy(dtype=float) / 100.0
        hh, mm = map(int, t_ny.split(":"))
        nowm = hh * 60 + mm
        exp_dt = pd.to_datetime(s["exp10"])
        tau = (((exp_dt - pd.Timestamp(date_s)).dt.days.to_numpy() * 1440.0) + (960.0 - nowm)) / (365.0 * 1440.0)
        tau = np.where((exp_dt == pd.Timestamp(date_s)) & (nowm == 960), 1.0 / (365.0 * 1440.0), tau)
        ok = (oi > 0) & np.isfinite(iv) & (iv > 0.01) & (tau > 0) & np.isfinite(K)
        sg = np.where(is_call, 1.0, -1.0)
        g_now = np.where(ok, gamma_bs(sp, K, np.maximum(tau, 1e-6), np.where(ok, iv, 0.2)), 0.0)
        gex_c = np.where(is_call, g_now * oi * mult * sp * sp * 0.01, 0.0)
        gex_p = np.where(~is_call, -g_now * oi * mult * sp * sp * 0.01, 0.0)
        net_gex = gex_c + gex_p
        abs_g = np.abs(g_now * oi * mult * sp * sp * 0.01)
        s["K"] = K
        s["is_call"] = is_call
        s["gex_call"] = gex_c
        s["gex_put"] = gex_p
        s["net_gex"] = net_gex
        s["abs_gex"] = abs_g
        s["oi_num"] = oi
        grp = s.groupby("K", as_index=False).agg(
            net_gex=("net_gex", "sum"),
            call_gex=("gex_call", "sum"),
            put_gex=("gex_put", "sum"),
            abs_gex=("abs_gex", "sum"),
            call_oi=("oi_num", lambda x: float(x[s.loc[x.index, "is_call"]].sum())),
            put_oi=("oi_num", lambda x: float(x[~s.loc[x.index, "is_call"]].sum())),
        ).sort_values("K")
        return grp, near_exp, s

    cur_grp, near_exp, cur_raw = build_for_cycle(sel_time, spot)
    if cur_grp.empty:
        return {"error": f"No contract rows for {ticker} @ {sel_time}"}

    # Previous cycle for live delta-GEX (Wall Migration!)
    prev_map = {}
    if prev_time:
        prev_spot = float(sm_t.iloc[sel_idx - 1]["spot"])
        p_grp, _, _ = build_for_cycle(prev_time, prev_spot)
        if not p_grp.empty:
            prev_map = dict(zip(p_grp["K"], p_grp["net_gex"]))

    prev_vals = cur_grp["K"].map(prev_map)
    cur_grp["delta_gex"] = np.where(prev_vals.notna(), cur_grp["net_gex"] - prev_vals.fillna(0.0), 0.0)

    # Filter display strikes to +-3.5% around spot (keeps chart ultra-readable while preserving walls)
    disp = cur_grp[(cur_grp["K"] >= spot * 0.965) & (cur_grp["K"] <= spot * 1.035)].copy()
    if len(disp) < 10:
        disp = cur_grp.copy()

    # Key structural levels
    tot_net = float(cur_grp["net_gex"].sum())
    tot_call = float(cur_grp["call_gex"].sum())
    tot_put = float(cur_grp["put_gex"].sum())

    above = cur_grp[cur_grp["K"] >= spot]
    below = cur_grp[cur_grp["K"] <= spot]
    call_wall_k = float(above.loc[above["call_gex"].idxmax(), "K"]) if len(above) and above["call_gex"].max() > 0 else None
    put_wall_k = float(below.loc[below["put_gex"].idxmin(), "K"]) if len(below) and below["put_gex"].min() < 0 else None
    king_pin_k = float(cur_grp.loc[cur_grp["abs_gex"].idxmax(), "K"]) if len(cur_grp) else None

    flip_pct = safe_float(srow.get("flip_near_pct" if scope == "near" else "flip_pct"), 3)
    flip_px = round(spot * (1.0 + flip_pct / 100.0), 2) if flip_pct is not None else None

    # Detect air-pocket in negative GEX: distance to nearest major support/resistance node
    regime = "POSITIVE_GEX" if tot_net >= 0 else "NEGATIVE_GEX"
    air_pocket = None
    if regime == "NEGATIVE_GEX" and put_wall_k is not None:
        dist_put_pct = (put_wall_k / spot - 1.0) * 100.0
        if abs(dist_put_pct) >= 0.4:
            air_pocket = f"Downside air pocket: Spot {spot:.2f} -> Put Wall {put_wall_k:.2f} ({dist_put_pct:+.2f}%)"

    # Live nearest-expiry ATM / 1-OTM directional contract quotes (calls & puts)
    near_raw = cur_raw[cur_raw["exp10"] == near_exp].copy()
    contracts_preview = []
    if len(near_raw):
        uniq_k = np.sort(near_raw["K"].dropna().unique())
        idx_atm = int(np.argmin(np.abs(uniq_k - spot)))
        pick_ks = uniq_k[max(0, idx_atm - 2): min(len(uniq_k), idx_atm + 3)]
        sub_c = near_raw[near_raw["K"].isin(pick_ks)].sort_values(["K", "is_call"], ascending=[True, False])
        for r in sub_c.itertuples(index=False):
            bid = safe_float(r.bid_price, 2)
            ask = safe_float(r.ask_price, 2)
            mid = round((bid + ask) / 2.0, 2) if (bid and ask and bid > 0 and ask >= bid) else safe_float(r.last_price, 2)
            spr_pct = round((ask - bid) / mid * 100.0, 1) if (bid and ask and mid and mid > 0) else None
            contracts_preview.append({
                "strike": float(r.K),
                "type": "CALL" if r.is_call else "PUT",
                "expiry": str(r.exp10),
                "bid": bid,
                "ask": ask,
                "mid": mid,
                "spread_pct": spr_pct,
                "spread_ok": (spr_pct is not None and spr_pct <= 10.0),
                "iv": safe_float(r.option_implied_volatility, 1),
                "delta": safe_float(r.option_delta, 3),
                "oi": int(r.oi_num),
            })

    # Intraday session move for -GEX Last-30m r_ROD signal
    first_spot = float(sm_t.iloc[0]["spot"]) if len(sm_t) else spot
    session_ret_pct = round((spot / first_spot - 1.0) * 100.0, 2) if first_spot > 0 else 0.0

    # Intraday timeline from summary.csv
    timeline = [
        {
            "time_ny": str(r.time_ny),
            "spot": safe_float(r.spot, 2),
            "gex_m": safe_float(float(r.gex_near if scope == "near" else r.gex) / 1e6, 1),
            "flip_pct": safe_float(r.flip_near_pct if scope == "near" else r.flip_pct, 2),
        }
        for r in sm_t.itertuples(index=False)
    ]

    strikes_out = [
        {
            "strike": float(r.K),
            "net_gex_m": round(float(r.net_gex) / 1e6, 2),
            "call_gex_m": round(float(r.call_gex) / 1e6, 2),
            "put_gex_m": round(float(r.put_gex) / 1e6, 2),
            "abs_gex_m": round(float(r.abs_gex) / 1e6, 2),
            "delta_gex_m": round(float(r.delta_gex) / 1e6, 2),
            "call_oi": int(r.call_oi),
            "put_oi": int(r.put_oi),
        }
        for r in disp.itertuples(index=False)
    ]

    return {
        "ticker": ticker,
        "date": date_s,
        "time_ny": sel_time,
        "prev_time": prev_time,
        "cycles": cycles,
        "scope": scope,
        "near_expiry": near_exp,
        "spot": round(spot, 2),
        "spot_source": str(srow.get("spot_source", "")),
        "data_time": str(srow.get("data_time", "")),
        "delay_min": safe_float(srow.get("delay_min"), 1),
        "regime": regime,
        "net_gex_m": round(tot_net / 1e6, 1),
        "call_gex_m": round(tot_call / 1e6, 1),
        "put_gex_m": round(tot_put / 1e6, 1),
        "flip_pct": flip_pct,
        "flip_px": flip_px,
        "call_wall": call_wall_k,
        "call_wall_pct": round((call_wall_k / spot - 1.0) * 100.0, 2) if call_wall_k else None,
        "put_wall": put_wall_k,
        "put_wall_pct": round((put_wall_k / spot - 1.0) * 100.0, 2) if put_wall_k else None,
        "king_pin": king_pin_k,
        "king_pin_pct": round((king_pin_k / spot - 1.0) * 100.0, 2) if king_pin_k else None,
        "session_ret_pct": session_ret_pct,
        "air_pocket": air_pocket,
        "strikes": strikes_out,
        "timeline": timeline,
        "contracts": contracts_preview,
    }


def compute_dipbuy_v20_status(vix_ctx: dict) -> dict:
    """Exact Dip-Buy Calls v2.0 daily status matching train2 ~/fwdV/fwd_v20_tracker_v1.py."""
    if not SPY_DAILY_QFQ.exists() or not (VIX_DIR / "VIX_daily.csv").exists():
        return {"error": "SPY_qfq.parquet or VIX_daily.csv not found"}
    qfq = pd.read_parquet(SPY_DAILY_QFQ)
    qfq["date"] = pd.to_datetime(qfq["time_key"]).dt.strftime("%Y-%m-%d")
    qfq = qfq.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    unadj_map = {}
    if SPY_DAILY_NONE.exists():
        un = pd.read_parquet(SPY_DAILY_NONE)
        un["date"] = pd.to_datetime(un["time_key"]).dt.strftime("%Y-%m-%d")
        unadj_map = dict(zip(un["date"], un["close"].astype(float)))

    vdf = pd.read_csv(VIX_DIR / "VIX_daily.csv")
    vmap = dict(zip(vdf["date"].astype(str), vdf["close"].astype(float)))

    ac = qfq["close"].to_numpy(dtype=float)
    ao = qfq["open"].to_numpy(dtype=float)
    ah = qfq["high"].to_numpy(dtype=float)
    d = qfq["date"].to_numpy(dtype=str)
    vix = np.array([vmap.get(x, np.nan) for x in d], dtype=float)

    # Exact RSI(2) Wilder EMA alpha=1/2
    s = pd.Series(ac)
    dd = s.diff()
    u = dd.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
    dn = (-dd.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    r2 = (100.0 * u / (u + dn)).to_numpy()
    cum = np.r_[np.nan, r2[1:] + r2[:-1]]

    sma5 = s.rolling(5).mean().to_numpy()
    sma200 = s.rolling(200).mean().to_numpy()
    E = {L: s.ewm(span=L, adjust=False).mean().to_numpy(copy=True) for L in (20, 60, 120, 250)}
    for L in E:
        E[L][:L] = np.nan
    pc = np.r_[np.nan, ac[:-1]]
    broken_cnt = sum(((pc > np.r_[np.nan, E[L][:-1]]) & (ac < E[L])).astype(int) for L in E)
    rej = (
        ((pc < np.r_[np.nan, E[20][:-1]]) & (ah >= E[20]) & (np.maximum(ao, ac) <= E[20]))
        | ((pc < np.r_[np.nan, E[60][:-1]]) & (ah >= E[60]) & (np.maximum(ao, ac) <= E[60]))
    )
    rej6 = pd.Series(rej.astype(float)).rolling(6, min_periods=1).max().to_numpy() > 0

    rtr = ac / pc - 1.0
    sdr = pd.Series(rtr).rolling(20).std().shift(1).to_numpy()
    ma20 = s.rolling(20).mean().to_numpy()
    sd20 = s.rolling(20).std(ddof=0).to_numpy()
    bb_low = ma20 - 2.0 * sd20

    i = len(d) - 1
    last_date = str(d[i])
    close_unadj = float(unadj_map.get(last_date, ac[i]))
    v_last = float(vix[i]) if np.isfinite(vix[i]) else (vix_ctx.get("daily", {}).get("VIX", {}).get("close") or float("nan"))

    cond_rsi = bool(cum[i] < 35.0)
    cond_200 = bool(ac[i] > sma200[i])
    cond_two = bool(broken_cnt[i] >= 2)
    cond_rej6 = bool(rej6[i])
    v12 = cond_rsi and cond_200 and (not cond_two) and (not cond_rej6)
    below_bb = bool(ac[i] < bb_low[i])
    big_dn = bool(np.isfinite(sdr[i]) and rtr[i] <= -1.5 * sdr[i])
    deep = below_bb or big_dn
    hv = bool(np.isfinite(v_last) and v_last >= 30.0)

    trig_A = cond_rsi and hv
    trig_B = v12 and deep and (not hv) and np.isfinite(v_last)
    trig_C = v12 and (not deep) and (not hv) and np.isfinite(v_last)
    active = "A_FEAR" if trig_A else ("B_DEEP" if trig_B else ("C_ORDINARY" if trig_C else ("WATCH" if cum[i] < 55.0 else "IDLE")))

    # Recent 5 trading days history for quick visual context
    recent = []
    for k in range(max(0, i - 4), i + 1):
        recent.append({
            "date": str(d[k]),
            "close": round(float(unadj_map.get(str(d[k]), ac[k])), 2),
            "ret_pct": round(float(rtr[k] * 100.0), 2) if np.isfinite(rtr[k]) else None,
            "rsi2_sum": round(float(cum[k]), 1) if np.isfinite(cum[k]) else None,
            "vix": round(float(vix[k]), 2) if np.isfinite(vix[k]) else None,
            "above_sma5": bool(ac[k] > sma5[k]),
        })

    return {
        "asof_date": last_date,
        "spy_close": round(close_unadj, 2),
        "vix_close": safe_float(v_last, 2),
        "rsi2_today": safe_float(r2[i], 1),
        "rsi2_sum": safe_float(cum[i], 1),
        "above_sma5": bool(ac[i] > sma5[i]),
        "sma5": round(float(sma5[i]), 2),
        "above_sma200": cond_200,
        "sma200": round(float(sma200[i]), 2),
        "emas_broken": int(broken_cnt[i]),
        "rej6": cond_rej6,
        "below_bb": below_bb,
        "big_down_15sd": big_dn,
        "day_ret_pct": safe_float(rtr[i] * 100.0, 2),
        "sd20_pct": safe_float(sdr[i] * 100.0, 2),
        "active_trigger": active,
        "targets": {
            "A": {"strike": int(round(1.05 * close_unadj)), "min_days": "30d+ Fri", "size": "15%", "exit": "5 trading days"},
            "B": {"strike": int(round(1.02 * close_unadj)), "min_days": "7d+ weekday", "size": "10%", "exit": "Close > 5-SMA (max 10d)"},
            "C": {"strike": int(round(1.00 * close_unadj)), "min_days": "7d+ weekday", "size": "5%", "exit": "Close > 5-SMA (max 10d)"},
        },
        "recent": recent,
    }


def build_playbook_cards(prof: dict, dip: dict, vix_ctx: dict) -> list[dict]:
    """Generate directional-only (calls/puts/debit spreads) GEX + strategy status cards."""
    if "error" in prof:
        return []
    now_ny = dt.datetime.now(NY)
    dow = now_ny.weekday()
    vix_now = (vix_ctx.get("daily", {}).get("VIX") or {}).get("close") or dip.get("vix_close")
    is_neg = prof["regime"] == "NEGATIVE_GEX"
    spot = prof["spot"]
    cw, pw, pin, flip = prof["call_wall"], prof["put_wall"], prof["king_pin"], prof["flip_px"]

    cards = []
    # 1. Regime-matched GEX directional setups (NO credit spreads / condors — owner direction-only!)
    if is_neg:
        cards.append({
            "id": "GEX-NEG-BREAK",
            # 27 Nov 2026 (Claude): tested here - the GEX hedging rule (momentum if GEX < 0) was right 49% (15 min) / 48% (60 min), PREREG_2026-11-26_spy-gex-intraday_v1.md
            "badge": "TESTED HERE: FAILED FOR DIRECTION (49% / 48% right, spy-gex-intraday) · map only, use GEX for move SIZE",
            "tone": "red",
            "title": "Negative-GEX Air-Pocket / Flip Break (Directional)",
            "rule": f"Spot ({spot}) is BELOW Gamma Flip ({flip}). Dealer hedging amplifies moves (~1.4-2x move size). Trade WITH breaks below Put Wall ({pw}) using Long Puts / Put Debit Spread, or WITH reclaim above Flip ({flip}) using Long Calls. Take profit AT next major GEX bar; cut on 5m-15m close back across level.",
            "avoid": "Avoid fading breakouts or catching falling knives inside negative gamma.",
        })
        rod_ref = None
        if prof["ticker"] == "SPY" and dip.get("spy_close"):
            rod_ref = round((spot / float(dip["spy_close"]) - 1.0) * 100.0, 2)
        else:
            rod_ref = prof.get("session_ret_pct")
        rod_bias = "LONG CALLS bias" if (rod_ref is not None and rod_ref >= 0.3) else ("LONG PUTS bias" if (rod_ref is not None and rod_ref <= -0.3) else "FLAT / wait for >=0.3% move")
        cards.append({
            "id": "GEX-NEG-L30",
            # 27 Nov 2026 (Claude): late-day momentum FAILED in the Layer 3-4 tests (21 Nov, anatomy\layer3_report.txt / layer4_batch_report.txt)
            "badge": "15:30-16:00 NY · TESTED HERE: LATE-DAY MOMENTUM FAILED (21 Nov layer tests) · do not trade",
            "tone": "amber",
            "title": "Negative-GEX Last-30-Min Momentum (r_ROD -> 16:00)",
            "rule": f"Live r_ROD read: {rod_ref:+.2f}% ({rod_bias}). Baltussen et al. (JFE 2021): On GEX < 0 days only, measure rest-of-day return (prior close -> 15:30 NY). If strong directional move, follow direction 15:30 -> 15:55 with directional calls/puts (only if spread <= 10%). Skip on +GEX days." if rod_ref is not None else "Baltussen et al. (JFE 2021): On GEX < 0 days only, measure rest-of-day return (prior close -> 15:30 NY). If strong directional move, follow direction 15:30 -> 15:55 with directional calls/puts (only if spread <= 10%). Skip on +GEX days.",
            "avoid": "Do NOT fade late-day trend into the close on negative-GEX days.",
        })
    else:
        cards.append({
            "id": "GEX-POS-FADE",
            # 27 Nov 2026 (Claude): tested here - the GEX hedging rule (reversion if GEX > 0) was right 49% (15 min) / 48% (60 min), PREREG_2026-11-26_spy-gex-intraday_v1.md
            "badge": "TESTED HERE: FAILED FOR DIRECTION (49% / 48% right, spy-gex-intraday) · map only, use GEX for move SIZE",
            "tone": "green",
            "title": "Positive-GEX Call/Put Wall Rejection Fade (Directional)",
            "rule": f"Spot ({spot}) is ABOVE Gamma Flip ({flip}). Dealers dampen swings. Wait for stall/rejection at Call Wall ({cw}) -> Long Puts targeting King Pin ({pin}) or VWAP; or bounce at Put Wall ({pw}) -> Long Calls targeting Pin. Watch live dGEX: skip fade if Wall bar is SHRINKING (wall migration!).",
            "avoid": "Cut immediately if price holds cleanly outside the wall on a 5m-15m close.",
        })
        cards.append({
            "id": "GEX-POS-CHOP",
            "badge": "REGIME WARNING",
            "tone": "muted",
            "title": "Positive-GEX Breakout Caution",
            "rule": f"Range expected to compress between Put Wall ({pw}) and Call Wall ({cw}) with afternoon gravity toward Pin ({pin}). Intraday trend sleeves (R1-R4) face higher whipsaw risk.",
            "avoid": "Avoid chasing midday breakouts in high +GEX.",
        })

    # 2. Our Active Paper-Trial Intraday Sleeves (from PLAYBOOK_KIT_2026-11-26.md)
    r1_ok = vix_now is not None and 20.0 <= vix_now <= 25.0
    r2_ok = dow == 4
    r3_ok = (vix_now is not None and vix_now >= 20.0) or (dip.get("above_sma200") is False)
    cards.append({
        "id": "SLEEVES-R1-R4",
        "badge": "PAPER TRIAL SLEEVES (60d FORWARD)",
        "tone": "blue",
        "title": "Our Intraday Paper Sleeves + Live GEX Alignment",
        "rule": (
            f"• R1 (VIX 20-25 @ 12:00 15m RSI>60/<40 -> 15:55): {'ELIGIBLE' if r1_ok else 'OFF'} (VIX={vix_now})  |  "
            f"• R2 (Fri 11:00-14:00 stacked 15m EMAs 60m): {'ELIGIBLE (Fri)' if r2_ok else 'OFF (not Fri)'}  |  "
            f"• R3 (Stress VIX>=20 or <200-EMA @ 12:00 5m EMAs -> 15:55): {'ELIGIBLE' if r3_ok else 'OFF'}  |  "
            f"• R4 (08:29->09:29 pre-open >=10bp -> 15:55): CHECK AT 09:30 NY. "
            f"GEX size note: {'-GEX favors wider trend follow-through for R1-R4.' if is_neg else '+GEX suppresses range — expect tighter target / faster fade.'}"
        ),
        "avoid": "Reminder: Intraday sleeves failed unseen 2025-26 replay (-$2 to -$34); paper-track only until 60-day forward read.",
    })
    return cards


def build_state_payload(ticker: str | None, date_s: str | None, time_ny: str | None, scope: str) -> dict:
    root, mode = active_data_root()
    sm = load_summary(root)
    vix_ctx = load_vix_context(root)
    dip = compute_dipbuy_v20_status(vix_ctx)

    if sm.empty:
        return {"mode": mode, "error": "No GEX summary.csv found yet. Run start_gex_recorder.bat first.", "dip": dip, "vix": vix_ctx}

    dates = sorted(sm["date"].unique().tolist())
    sel_date = date_s if (date_s and date_s in dates) else dates[-1]
    sm_d = sm[sm["date"] == sel_date]
    tickers = [t for t in ["SPX", "SPY", "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"] if t in set(sm_d["ticker"])]
    if not tickers:
        tickers = sorted(sm_d["ticker"].unique().tolist())
    sel_ticker = ticker if (ticker and ticker in tickers) else ("SPX" if "SPX" in tickers else tickers[0])

    # Ticker strip summaries (latest cycle for sel_date)
    strip = []
    for tk in tickers:
        sub = sm_d[sm_d["ticker"] == tk]
        r = sub.iloc[-1]
        g_val = float(r["gex_near"] if scope == "near" else r["gex"])
        strip.append({
            "ticker": tk,
            "spot": safe_float(r["spot"], 2),
            "gex_m": round(g_val / 1e6, 1),
            "pos": g_val >= 0,
            "pin": safe_float(r["pin_strike"], 2),
        })

    prof = compute_strike_profile(root, sel_date, sel_ticker, time_ny, scope)
    cards = build_playbook_cards(prof, dip, vix_ctx)

    # Read recent journal entries
    journal = []
    if JOURNAL_PATH.exists():
        lines = JOURNAL_PATH.read_text(encoding="utf-8").strip().splitlines()
        for ln in lines[-12:][::-1]:
            try:
                journal.append(json.loads(ln))
            except Exception:
                pass

    return {
        "mode": mode,
        "root": str(root),
        "now_ny": dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M:%S NY"),
        "dates": dates,
        "selected_date": sel_date,
        "tickers": strip,
        "profile": prof,
        "vix": vix_ctx,
        "dip": dip,
        "playbooks": cards,
        "journal": journal,
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Live GEX Map + SPY/SPX Strategy Command</title>
<style>
  :root {
    --bg: #0b0f17; --card: #121826; --card2: #182032; --border: #243047;
    --text: #e6edf7; --muted: #8b9bb4; --green: #22c55e; --red: #ef4444;
    --amber: #f59e0b; --blue: #38bdf8; --purple: #a855f7;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif; background: var(--bg); color: var(--text); font-size: 13px; }
  header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 16px; background: var(--card); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 10; }
  .brand { font-weight: 700; font-size: 15px; letter-spacing: 0.2px; display: flex; align-items: center; gap: 8px; }
  .pill { padding: 3px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; border: 1px solid var(--border); background: var(--card2); color: var(--muted); }
  .pill.live { color: var(--green); border-color: rgba(34,197,94,.4); background: rgba(34,197,94,.12); }
  .pill.snap { color: var(--amber); border-color: rgba(245,158,11,.4); background: rgba(245,158,11,.12); }
  .pill.pos { color: var(--green); border-color: rgba(34,197,94,.5); background: rgba(34,197,94,.14); }
  .pill.neg { color: var(--red); border-color: rgba(239,68,68,.5); background: rgba(239,68,68,.14); }
  .controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  select, button, input { background: var(--card2); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 5px 9px; font-size: 12px; }
  button { cursor: pointer; }
  button:hover { border-color: var(--blue); }
  button.active { background: rgba(56,189,248,.18); border-color: var(--blue); color: #fff; font-weight: 600; }
  .strip { display: flex; gap: 6px; padding: 8px 16px; overflow-x: auto; background: #0e1420; border-bottom: 1px solid var(--border); }
  .tk-btn { display: flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 7px; border: 1px solid var(--border); background: var(--card); cursor: pointer; white-space: nowrap; }
  .tk-btn.active { border-color: var(--blue); background: rgba(56,189,248,.14); }
  .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
  .dot.g { background: var(--green); } .dot.r { background: var(--red); }
  .main { display: grid; grid-template-columns: minmax(520px, 1.45fr) minmax(380px, 1fr); gap: 12px; padding: 12px 16px; }
  @media (max-width: 1080px) { .main { grid-template-columns: 1fr; } }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 12px; margin-bottom: 12px; }
  .card h3 { margin: 0 0 8px 0; font-size: 13px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--muted); display: flex; justify-content: space-between; align-items: center; }
  .kpis { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; margin-bottom: 12px; }
  @media (max-width: 900px) { .kpis { grid-template-columns: repeat(3, 1fr); } }
  .kpi { background: var(--card2); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; }
  .kpi .lbl { font-size: 10px; text-transform: uppercase; color: var(--muted); letter-spacing: 0.5px; }
  .kpi .val { font-size: 16px; font-weight: 700; margin-top: 2px; }
  .kpi .sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
  .g-txt { color: var(--green); } .r-txt { color: var(--red); } .a-txt { color: var(--amber); } .b-txt { color: var(--blue); } .p-txt { color: var(--purple); }
  .banner { padding: 10px 12px; border-radius: 8px; margin-bottom: 10px; font-weight: 600; display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
  .banner.pos { background: rgba(34,197,94,.12); border: 1px solid rgba(34,197,94,.45); color: #86efac; }
  .banner.neg { background: rgba(239,68,68,.12); border: 1px solid rgba(239,68,68,.45); color: #fca5a5; }
  .strike-table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
  .strike-table th { text-align: left; font-size: 10px; text-transform: uppercase; color: var(--muted); padding: 4px 6px; border-bottom: 1px solid var(--border); }
  .strike-table td { padding: 3px 6px; border-bottom: 1px solid rgba(36,48,71,.45); font-size: 12px; }
  .strike-table tr.spot-row { background: rgba(56,189,248,.16); font-weight: 700; }
  .strike-table tr.cw-row { background: rgba(34,197,94,.10); }
  .strike-table tr.pw-row { background: rgba(239,68,68,.10); }
  .strike-table tr.pin-row { outline: 1px solid rgba(168,85,247,.65); }
  .bar-wrap { position: relative; height: 15px; width: 100%; min-width: 180px; background: rgba(255,255,255,.03); border-radius: 3px; overflow: hidden; }
  .bar-zero { position: absolute; left: 50%; top: 0; bottom: 0; width: 1px; background: rgba(255,255,255,.22); }
  .bar-fill { position: absolute; top: 2px; bottom: 2px; border-radius: 2px; }
  .tag { display: inline-block; padding: 1px 5px; border-radius: 4px; font-size: 10px; font-weight: 700; margin-left: 4px; }
  .tag.cw { background: rgba(34,197,94,.22); color: #86efac; }
  .tag.pw { background: rgba(239,68,68,.22); color: #fca5a5; }
  .tag.pin { background: rgba(168,85,247,.25); color: #d8b4fe; }
  .tag.flip { background: rgba(245,158,11,.25); color: #fcd34d; }
  .pb { border-left: 3px solid var(--border); padding: 8px 10px; background: var(--card2); border-radius: 0 7px 7px 0; margin-bottom: 8px; }
  .pb.green { border-left-color: var(--green); }
  .pb.red { border-left-color: var(--red); }
  .pb.amber { border-left-color: var(--amber); }
  .pb.blue { border-left-color: var(--blue); }
  .pb-title { font-weight: 700; font-size: 13px; margin: 3px 0; }
  .pb-rule { color: #cbd5e1; line-height: 1.45; font-size: 12px; }
  .pb-avoid { color: #fca5a5; font-size: 11px; margin-top: 4px; }
  .dip-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 8px 0; }
  .dip-box { background: var(--card2); border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; }
  .mini-tbl { width: 100%; border-collapse: collapse; font-size: 11px; font-variant-numeric: tabular-nums; }
  .mini-tbl th, .mini-tbl td { padding: 4px 5px; border-bottom: 1px solid rgba(36,48,71,.45); text-align: right; }
  .mini-tbl th:first-child, .mini-tbl td:first-child { text-align: left; }
  .j-form { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; margin-top: 6px; }
  .j-form input, .j-form select { width: 100%; }
  .footer-note { font-size: 11px; color: var(--muted); padding: 4px 16px 14px; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span>GEX Live Map + Directional Strategy Command</span>
    <span id="modePill" class="pill">LOADING</span>
    <span id="clockPill" class="pill">--</span>
  </div>
  <div class="controls">
    <select id="dateSel"></select>
    <select id="timeSel"></select>
    <button id="scopeAll" class="active">All ≤7 DTE</button>
    <button id="scopeNear">Nearest / 0DTE</button>
    <button id="refreshBtn">Refresh</button>
  </div>
</header>

<div id="tickerStrip" class="strip"></div>

<div class="main">
  <!-- LEFT: LIVE GEX PROFILE + CONTRACTS -->
  <div>
    <div id="regimeBanner" class="banner pos">Loading GEX regime...</div>

    <div class="kpis" id="kpiRow"></div>

    <div class="card">
      <h3>
        <span>Strike-by-Strike Net GEX Profile (<span id="profTitle">--</span>)</span>
        <span style="font-weight:400;text-transform:none;">Green = +GEX (dampen/pin) · Red = −GEX (amplify) · ΔGEX = Wall Migration vs prior cycle</span>
      </h3>
      <div style="max-height: 560px; overflow-y: auto;">
        <table class="strike-table">
          <thead>
            <tr>
              <th>Strike</th>
              <th style="width:42%;">Net GEX ($M / 1%)</th>
              <th style="text-align:right;">Net ($M)</th>
              <th style="text-align:right;">ΔGEX ($M)</th>
              <th style="text-align:right;">Call OI</th>
              <th style="text-align:right;">Put OI</th>
            </tr>
          </thead>
          <tbody id="strikeBody"></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h3>
        <span>Nearest-Expiry ATM / Near-ATM Directional Contracts (<span id="nearExpLbl">--</span>)</span>
        <span style="font-weight:400;text-transform:none;">Card spread gate: ≤ 10% of mid</span>
      </h3>
      <table class="mini-tbl">
        <thead>
          <tr><th>Strike</th><th>Type</th><th>Bid</th><th>Ask</th><th>Mid</th><th>Spr%</th><th>IV%</th><th>Delta</th><th>OI</th></tr>
        </thead>
        <tbody id="contractBody"></tbody>
      </table>
    </div>
  </div>

  <!-- RIGHT: OUR STRATEGIES + VIX TERM + PAPER JOURNAL -->
  <div>
    <div class="card">
      <h3>
        <span>1. Verified Core — Dip-Buy Calls v2.0 (Daily Close)</span>
        <span id="dipBadge" class="pill">--</span>
      </h3>
      <div id="dipSummary"></div>
      <table class="mini-tbl" style="margin-top:8px;">
        <thead><tr><th>Date</th><th>SPY Close</th><th>Day%</th><th>2d RSI Sum</th><th>VIX</th><th>&gt;5-SMA</th></tr></thead>
        <tbody id="dipRecent"></tbody>
      </table>
    </div>

    <div class="card">
      <h3>
        <span>2. Live Directional Playbooks (GEX + Paper Sleeves)</span>
        <span style="font-weight:400;text-transform:none;">Direction only · No credit spreads</span>
      </h3>
      <div id="playbookBox"></div>
    </div>

    <div class="card">
      <h3>
        <span>3. VIX Spot &amp; Forward Curve</span>
        <span id="vixStruct" class="pill">--</span>
      </h3>
      <div id="vixBox"></div>
    </div>

    <div class="card">
      <h3>
        <span>4. Local Paper-Trade GEX Journal (Read-Only · Zero Orders)</span>
        <span style="font-weight:400;text-transform:none;">Logs to paper_gex_journal.jsonl</span>
      </h3>
      <div class="j-form">
        <select id="jSetup">
          <option value="GEX-POS-FADE">GEX +Wall Fade</option>
          <option value="GEX-NEG-BREAK">GEX -Flip/Wall Break</option>
          <option value="GEX-NEG-L30">GEX -Last 30m Mom</option>
          <option value="DIP-V20">Dip-Buy Calls v2.0</option>
          <option value="SLEEVE-R1-R4">Paper Sleeve R1-R4</option>
        </select>
        <select id="jDir"><option value="LONG_CALL">LONG CALL</option><option value="LONG_PUT">LONG PUT</option></select>
        <input id="jStrike" placeholder="Strike / Contract (e.g. 720C)"/>
        <input id="jPx" placeholder="Entry Mid/Ask"/>
        <input id="jNote" style="grid-column: span 2;" placeholder="Note (e.g. Call wall shrinking, break above flip)"/>
      </div>
      <div style="margin-top:6px;display:flex;justify-content:flex-end;">
        <button id="jLogBtn">Log Paper Trade</button>
      </div>
      <div id="journalList" style="margin-top:8px;max-height:170px;overflow-y:auto;"></div>
    </div>
  </div>
</div>

<div class="footer-note">
  Read-only research dashboard. Reads D:\0dte\gex_live (auto-refresh 15s) + SPY_qfq.parquet + vix_yahoo. Never connects to broker trade context or places orders.
</div>

<script>
let state = { ticker: "SPX", date: "", time_ny: "", scope: "all", data: null };

function fmtM(x) {
  if (x === null || x === undefined) return "--";
  if (Math.abs(x) >= 1000) return (x >= 0 ? "+" : "") + (x / 1000).toFixed(2) + "B";
  return (x >= 0 ? "+" : "") + x.toFixed(1) + "M";
}

async function fetchState() {
  const q = new URLSearchParams({
    ticker: state.ticker,
    date: state.date,
    time_ny: state.time_ny,
    scope: state.scope
  });
  const res = await fetch("/api/state?" + q.toString());
  const d = await res.json();
  state.data = d;
  if (d.profile && !d.profile.error) {
    state.ticker = d.profile.ticker;
    state.date = d.profile.date;
    state.time_ny = d.profile.time_ny;
  }
  render(d);
}

function render(d) {
  const mp = document.getElementById("modePill");
  mp.textContent = d.mode || "UNKNOWN";
  mp.className = "pill " + (d.mode === "LIVE" ? "live" : "snap");
  document.getElementById("clockPill").textContent = d.now_ny || "--";

  // Date & cycle selectors
  const ds = document.getElementById("dateSel");
  ds.innerHTML = (d.dates || []).map(x => `<option value="${x}" ${x===d.selected_date?'selected':''}>${x}</option>`).join("");
  const ts = document.getElementById("timeSel");
  const cycles = (d.profile && d.profile.cycles) || [];
  ts.innerHTML = cycles.map(x => `<option value="${x}" ${x===d.profile.time_ny?'selected':''}>${x} NY</option>`).join("");

  // Ticker strip
  document.getElementById("tickerStrip").innerHTML = (d.tickers || []).map(t => `
    <div class="tk-btn ${t.ticker===state.ticker?'active':''}" onclick="pickTicker('${t.ticker}')">
      <span class="dot ${t.pos?'g':'r'}"></span>
      <strong>${t.ticker}</strong>
      <span>${t.spot ?? '--'}</span>
      <span class="${t.pos?'g-txt':'r-txt'}" style="font-size:11px;">${fmtM(t.gex_m)}</span>
    </div>`).join("");

  const p = d.profile || {};
  if (p.error) {
    document.getElementById("regimeBanner").textContent = p.error;
    return;
  }

  // Banner
  const isPos = p.regime === "POSITIVE_GEX";
  const ban = document.getElementById("regimeBanner");
  ban.className = "banner " + (isPos ? "pos" : "neg");
  ban.innerHTML = `
    <span>${p.ticker} · ${isPos ? "POSITIVE GAMMA (+GEX): Expect Mean-Reversion / Pinning — Fade Wall Rejections" : "NEGATIVE GAMMA (−GEX): Expect Wide Swings / Air Pockets — Trade With Breaks"}</span>
    <span style="font-size:11px;font-weight:500;">Data: ${p.data_time || '--'} (delay ${p.delay_min ?? '--'}m) ${p.air_pocket ? ' · ⚠ ' + p.air_pocket : ''}</span>
  `;

  // KPIs
  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi"><div class="lbl">Spot (${p.spot_source})</div><div class="val b-txt">${p.spot}</div><div class="sub">${p.date} ${p.time_ny} NY</div></div>
    <div class="kpi"><div class="lbl">Net GEX</div><div class="val ${isPos?'g-txt':'r-txt'}">${fmtM(p.net_gex_m)}</div><div class="sub">C ${fmtM(p.call_gex_m)} / P ${fmtM(p.put_gex_m)}</div></div>
    <div class="kpi"><div class="lbl">Gamma Flip</div><div class="val a-txt">${p.flip_px ?? 'n/a'}</div><div class="sub">${p.flip_pct !== null ? (p.flip_pct>=0?'+':'')+p.flip_pct+'%' : 'outside ±3%'}</div></div>
    <div class="kpi"><div class="lbl">Call Wall</div><div class="val g-txt">${p.call_wall ?? '--'}</div><div class="sub">${p.call_wall_pct !== null ? '+'+p.call_wall_pct+'%' : ''}</div></div>
    <div class="kpi"><div class="lbl">Put Wall</div><div class="val r-txt">${p.put_wall ?? '--'}</div><div class="sub">${p.put_wall_pct !== null ? p.put_wall_pct+'%' : ''}</div></div>
    <div class="kpi"><div class="lbl">King Pin (Max Γ)</div><div class="val p-txt">${p.king_pin ?? '--'}</div><div class="sub">${p.king_pin_pct !== null ? (p.king_pin_pct>=0?'+':'')+p.king_pin_pct+'%' : ''}</div></div>
  `;

  // Strike table (descending strike like an orderbook / GEX ladder!)
  document.getElementById("profTitle").textContent = `${p.ticker} · ${p.scope==='near'?'Nearest '+p.near_expiry:'All ≤7 DTE'}`;
  const strikes = [...(p.strikes || [])].reverse();
  const maxAbs = Math.max(1, ...strikes.map(s => Math.abs(s.net_gex_m)));
  let nearestK = null, minDist = 1e9;
  for (const s of strikes) {
    const dist = Math.abs(s.strike - p.spot);
    if (dist < minDist) { minDist = dist; nearestK = s.strike; }
  }
  document.getElementById("strikeBody").innerHTML = strikes.map(s => {
    const pct = Math.min(49, (Math.abs(s.net_gex_m) / maxAbs) * 49);
    const pos = s.net_gex_m >= 0;
    const style = pos ? `left:50%;width:${pct}%;background:var(--green);` : `right:50%;width:${pct}%;background:var(--red);`;
    let cls = [];
    let tags = "";
    if (s.strike === nearestK) { cls.push("spot-row"); tags += `<span class="tag flip">SPOT</span>`; }
    if (s.strike === p.call_wall) { cls.push("cw-row"); tags += `<span class="tag cw">CALL WALL</span>`; }
    if (s.strike === p.put_wall) { cls.push("pw-row"); tags += `<span class="tag pw">PUT WALL</span>`; }
    if (s.strike === p.king_pin) { cls.push("pin-row"); tags += `<span class="tag pin">PIN</span>`; }
    if (p.flip_px && Math.abs(s.strike - p.flip_px) <= (p.ticker==='SPX'?5:0.6)) tags += `<span class="tag flip">FLIP</span>`;
    const dStr = p.prev_time ? (s.delta_gex_m === 0 ? "0.0" : (s.delta_gex_m > 0 ? "+" : "") + s.delta_gex_m.toFixed(1)) : "—";
    const dCls = s.delta_gex_m > 0 ? "g-txt" : (s.delta_gex_m < 0 ? "r-txt" : "");
    return `<tr class="${cls.join(' ')}">
      <td>${s.strike}${tags}</td>
      <td><div class="bar-wrap"><div class="bar-zero"></div><div class="bar-fill" style="${style}"></div></div></td>
      <td style="text-align:right;" class="${pos?'g-txt':'r-txt'}">${s.net_gex_m>=0?'+':''}${s.net_gex_m.toFixed(1)}</td>
      <td style="text-align:right;" class="${dCls}">${dStr}</td>
      <td style="text-align:right;">${s.call_oi.toLocaleString()}</td>
      <td style="text-align:right;">${s.put_oi.toLocaleString()}</td>
    </tr>`;
  }).join("");

  // Contracts preview
  document.getElementById("nearExpLbl").textContent = p.near_expiry;
  document.getElementById("contractBody").innerHTML = (p.contracts || []).map(c => `
    <tr>
      <td>${c.strike}</td>
      <td class="${c.type==='CALL'?'g-txt':'r-txt'}">${c.type}</td>
      <td>${c.bid ?? '--'}</td><td>${c.ask ?? '--'}</td><td><strong>${c.mid ?? '--'}</strong></td>
      <td class="${c.spread_ok?'g-txt':'r-txt'}">${c.spread_pct !== null ? c.spread_pct+'%' : '--'}</td>
      <td>${c.iv ?? '--'}</td><td>${c.delta ?? '--'}</td><td>${c.oi.toLocaleString()}</td>
    </tr>`).join("");

  // Dip-Buy Calls v2.0
  const dip = d.dip || {};
  const db = document.getElementById("dipBadge");
  db.textContent = dip.active_trigger || "ERROR";
  db.className = "pill " + (String(dip.active_trigger).startsWith("A")||String(dip.active_trigger).startsWith("B")||String(dip.active_trigger).startsWith("C") ? "live" : (dip.active_trigger==="WATCH"?"snap":""));
  if (dip.error) {
    document.getElementById("dipSummary").textContent = dip.error;
  } else {
    document.getElementById("dipSummary").innerHTML = `
      <div class="dip-grid">
        <div class="dip-box"><div class="lbl">2d RSI(2) Sum (&lt;35)</div><div class="val ${dip.rsi2_sum<35?'g-txt':''}">${dip.rsi2_sum}</div><div class="sub">Today RSI(2): ${dip.rsi2_today}</div></div>
        <div class="dip-box"><div class="lbl">VIX (&gt;=30 Fear)</div><div class="val ${dip.vix_close>=30?'r-txt':'b-txt'}">${dip.vix_close}</div><div class="sub">As of ${dip.asof_date}</div></div>
        <div class="dip-box"><div class="lbl">Trend / Filters</div><div class="val ${dip.above_sma200?'g-txt':'r-txt'}">${dip.above_sma200?'&gt;200SMA':'&lt;200SMA'}</div><div class="sub">Brk:${dip.emas_broken} Rej6:${dip.rej6?'Y':'N'}</div></div>
      </div>
      <div style="font-size:11px;color:var(--muted);line-height:1.5;">
        <strong>Targets (if triggered at 15:55 NY):</strong>
        A Fear: <b>${dip.targets.A.strike}C</b> (${dip.targets.A.min_days}, 15%) ·
        B Deep: <b>${dip.targets.B.strike}C</b> (${dip.targets.B.min_days}, 10%) ·
        C Ord: <b>${dip.targets.C.strike}C</b> (${dip.targets.C.min_days}, 5%) ·
        Exit gauge: Close vs 5-SMA (${dip.sma5}) = <b>${dip.above_sma5?'ABOVE (exit)':'BELOW (hold)'}</b>
      </div>`;
    document.getElementById("dipRecent").innerHTML = (dip.recent || []).reverse().map(r => `
      <tr>
        <td>${r.date}</td><td>${r.close}</td>
        <td class="${r.ret_pct>=0?'g-txt':'r-txt'}">${r.ret_pct>=0?'+':''}${r.ret_pct}%</td>
        <td class="${r.rsi2_sum<35?'g-txt':''}">${r.rsi2_sum}</td>
        <td>${r.vix ?? '--'}</td><td>${r.above_sma5?'YES':'NO'}</td>
      </tr>`).join("");
  }

  // Playbook cards
  document.getElementById("playbookBox").innerHTML = (d.playbooks || []).map(c => `
    <div class="pb ${c.tone}">
      <span class="pill" style="font-size:10px;">${c.badge}</span>
      <div class="pb-title">${c.title}</div>
      <div class="pb-rule">${c.rule}</div>
      <div class="pb-avoid">${c.avoid}</div>
    </div>`).join("");

  // VIX box
  const vx = d.vix || {};
  const vs = document.getElementById("vixStruct");
  vs.textContent = vx.structure || "--";
  vs.className = "pill " + (vx.structure === "BACKWARDATION" ? "neg" : "pos");
  const dailyStr = Object.entries(vx.daily || {}).map(([k, v]) => `<span><b>${k}:</b> ${v.close} <span style="color:var(--muted);">(${v.date})</span></span>`).join(" &nbsp;|&nbsp; ");
  const termRows = (vx.term || []).map(t => `<tr><td>${t.expiry}</td><td>${t.vix_forward}</td><td>${t.n_strikes}</td></tr>`).join("");
  document.getElementById("vixBox").innerHTML = `
    <div style="font-size:11px;margin-bottom:6px;line-height:1.6;">${dailyStr} ${vx.vix_vix3m_ratio ? ' | <b>VIX/VIX3M:</b> ' + vx.vix_vix3m_ratio : ''}</div>
    ${termRows ? `<table class="mini-tbl"><thead><tr><th>VIX Option Expiry</th><th>Parity Forward</th><th>Strikes</th></tr></thead><tbody>${termRows}</tbody></table>` : '<div style="color:var(--muted);font-size:11px;">No vix_term.csv rows yet.</div>'}
  `;

  // Journal
  document.getElementById("journalList").innerHTML = (d.journal || []).length ? (d.journal || []).map(j => `
    <div style="padding:4px 0;border-bottom:1px solid rgba(36,48,71,.5);font-size:11px;">
      <b>${j.ts_ny}</b> · <span class="b-txt">${j.ticker}</span> · <b>${j.setup}</b> (${j.direction} ${j.strike} @ ${j.px}) ·
      <span class="${j.net_gex_m>=0?'g-txt':'r-txt'}">GEX ${fmtM(j.net_gex_m)}</span> · ${j.note || ''}
    </div>`).join("") : `<div style="color:var(--muted);font-size:11px;">No paper entries logged yet.</div>`;
}

function pickTicker(tk) { state.ticker = tk; state.time_ny = ""; fetchState(); }
document.getElementById("dateSel").onchange = e => { state.date = e.target.value; state.time_ny = ""; fetchState(); };
document.getElementById("timeSel").onchange = e => { state.time_ny = e.target.value; fetchState(); };
document.getElementById("scopeAll").onclick = () => { state.scope = "all"; document.getElementById("scopeAll").classList.add("active"); document.getElementById("scopeNear").classList.remove("active"); fetchState(); };
document.getElementById("scopeNear").onclick = () => { state.scope = "near"; document.getElementById("scopeNear").classList.add("active"); document.getElementById("scopeAll").classList.remove("active"); fetchState(); };
document.getElementById("refreshBtn").onclick = fetchState;

document.getElementById("jLogBtn").onclick = async () => {
  const p = (state.data && state.data.profile) || {};
  const payload = {
    ticker: p.ticker || state.ticker,
    spot: p.spot,
    regime: p.regime,
    net_gex_m: p.net_gex_m,
    flip_px: p.flip_px,
    call_wall: p.call_wall,
    put_wall: p.put_wall,
    setup: document.getElementById("jSetup").value,
    direction: document.getElementById("jDir").value,
    strike: document.getElementById("jStrike").value,
    px: document.getElementById("jPx").value,
    note: document.getElementById("jNote").value,
  };
  await fetch("/api/journal", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload) });
  document.getElementById("jStrike").value = "";
  document.getElementById("jPx").value = "";
  document.getElementById("jNote").value = "";
  fetchState();
};

fetchState();
setInterval(fetchState, 15000);
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send(200, HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
            return
        if parsed.path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            tk = (qs.get("ticker") or [None])[0]
            ds = (qs.get("date") or [None])[0]
            tn = (qs.get("time_ny") or [None])[0]
            sc = (qs.get("scope") or ["all"])[0]
            try:
                data = build_state_payload(tk, ds, tn, sc)
                self._send(200, json.dumps(data).encode("utf-8"), "application/json")
            except Exception as e:
                self._send(500, json.dumps({"error": repr(e)}).encode("utf-8"), "application/json")
            return
        self._send(404, b"Not Found", "text/plain")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/journal":
            n = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(n)
            try:
                obj = json.loads(raw.decode("utf-8"))
                obj["ts_ny"] = dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M NY")
                with JOURNAL_PATH.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(obj) + "\n")
                self._send(200, b'{"ok":true}', "application/json")
            except Exception as e:
                self._send(400, json.dumps({"error": repr(e)}).encode("utf-8"), "application/json")
            return
        self._send(404, b"Not Found", "text/plain")


def main():
    if "--selftest" in sys.argv[1:]:
        d = build_state_payload("SPX", None, None, "all")
        p = d["profile"]
        print(f"SELFTEST OK | mode={d['mode']} | {p['ticker']} spot={p['spot']} regime={p['regime']} net={p['net_gex_m']}M flip={p['flip_px']} cw={p['call_wall']} pw={p['put_wall']} pin={p['king_pin']} strikes={len(p['strikes'])} contracts={len(p['contracts'])}")
        d2 = build_state_payload("SPY", None, None, "near")
        p2 = d2["profile"]
        print(f"SELFTEST OK | {p2['ticker']} (near {p2['near_expiry']}) spot={p2['spot']} regime={p2['regime']} net={p2['net_gex_m']}M flip={p2['flip_px']} cw={p2['call_wall']} pw={p2['put_wall']} pin={p2['king_pin']}")
        dip = d["dip"]
        print(f"DIP v2.0    | asof={dip['asof_date']} spy={dip['spy_close']} vix={dip['vix_close']} rsi2_sum={dip['rsi2_sum']} trigger={dip['active_trigger']}")
        return

    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"GEX + Strategy Dashboard running at http://127.0.0.1:{PORT} (read-only; Ctrl+C to stop)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
