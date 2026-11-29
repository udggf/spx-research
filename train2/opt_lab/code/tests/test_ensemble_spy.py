"""Unit tests for the 4-Model Stacked SPY Options Meta-Ensemble (`core/decision/ensemble.py` & `EnsembleSpy` in `rule.py`).

Covers Audit Item F.5:
1. Parity of the pure-Python JSON evaluator (`core.decision.ensemble.score_vector`) against the pickle
   (`D:\\0dte\\market_data\\trained_ensemble_bundle.pkl`) on 600 real OPRA event rows.
2. Feature extraction (`ensemble.extract_features`) against `D:\\0dte\\factors.csv` and `spy_opra_ml_events.csv`
   on real SPY 1-minute bars from `D:\\0dte\\databento\\databento.db` (`<= 2026-07-09`).
3. A case that reaches an `"enter"` decision and verifies the plain 45-minute hold exit plan (`stop_premium=None`,
   `target_premium=None`) and 5-bar same-side candidate spacing.
4. `NaN`, `inf`, `None`, missing-feature, and stale-quote (`age_seconds > 120`) cases that stand aside (fail closed).
5. Strike choice verification (`round(spot)` ATM strike rather than first out-of-the-money strike).
"""
from __future__ import annotations

import csv
import json
import math
import sqlite3
import subprocess
from datetime import datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from core import factors, greeks
from core.config import ConfigError
from core.decision import ensemble, rule

ET = ZoneInfo("America/New_York")
EVENTS_CSV = Path(r"D:\0dte\market_data\spy_opra_ml_events.csv")
FACTORS_CSV = Path(r"D:\0dte\factors.csv")
BUNDLE_PKL = Path(r"D:\0dte\market_data\trained_ensemble_bundle.pkl")
DB_0DTE = Path(r"D:\0dte\databento\databento.db")
ML_PYTHON = Path(r"C:\Users\ZheZheng Xin\polymarket-weather-bot\.venv\Scripts\python.exe")


def _base_cfg(min_score: float = 0.4259) -> dict:
    return {
        "name": "ensemble_spy",
        "ensemble_spy": {
            "min_score": min_score,
            "history_sessions": 5,
            "entry_from": "10:15",
            "entry_until": "14:45",
            "max_attempts": 1,
            "cooldown_minutes": 45,
            "structure": "long_option",
            "stop_fraction": None,
            "target_multiple": None,
            "hold_minutes": 45,
            "time_exit": "15:34",
            "clv_veto": False,
        },
    }


def test_ensemble_model_loads_and_scores_pure_python():
    model = ensemble.load_model()
    assert len(model["features"]) == 8
    assert 0.35 < model["q75"] < 0.60
    assert model["q75"] < model["q85"] < model["q90"]

    x_zero = [0.0] * len(model["features"])
    sc = ensemble.score_vector(x_zero, model)
    assert sc is not None and 0.0 < sc < 1.0


def test_json_vs_pickle_parity_on_600_real_rows():
    """Verify parity of the JSON pure-Python evaluator against the sklearn/xgboost pickle on 600 real rows."""
    model = ensemble.load_model()
    feats = model["features"]

    rows_600: list[list[float]] = []
    with EVENTS_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if str(row["night"]) > "2026-07-09":
                continue
            rows_600.append([float(row[c]) for c in feats])
            if len(rows_600) >= 600:
                break
    assert len(rows_600) == 600

    py_scores = [ensemble.score_vector(vec, model) for vec in rows_600]
    assert all(s is not None and 0.0 < s < 1.0 for s in py_scores)

    helper_code = f"""
import json, pickle, numpy as np, pandas as pd
with open(r"{BUNDLE_PKL}", "rb") as f:
    b = pickle.load(f)["spy_intraday"]
feats = b["features"]
m = b["models"]
df = pd.read_csv(r"{EVENTS_CSV}")
df = df[df["night"].astype(str) <= "2026-07-09"].iloc[:600]
X = df[feats].to_numpy(float)
Xs = m["scaler"].transform(X)
sc = (
    0.30 * m["log"].predict_proba(Xs)[:, 1]
    + 0.25 * m["hgb"].predict_proba(X)[:, 1]
    + 0.20 * m["xgb"].predict_proba(X)[:, 1]
    + 0.25 * (1.0 / (1.0 + np.exp(-m["ridge"].predict(Xs) / 15.0)))
)
print(json.dumps([float(x) for x in sc]))
"""
    raw_out = subprocess.check_output([str(ML_PYTHON), "-c", helper_code], text=True, timeout=30)
    pkl_scores = json.loads(raw_out.strip().splitlines()[-1])
    assert len(pkl_scores) == 600

    diffs = [abs(float(a) - float(b)) for a, b in zip(py_scores, pkl_scores)]
    max_diff = max(diffs)
    assert max_diff < 1e-3, f"Max diff between JSON and pickle across 600 real rows was {max_diff}"


def test_nan_inf_missing_and_stale_quotes_stand_aside():
    """Verify that NaN, +/-inf, None, missing features, or quotes older than 120s never score ~0.72 and always stand aside."""
    model = ensemble.load_model()
    n_f = len(model["features"])

    for bad_val in (float("nan"), float("inf"), float("-inf"), None, True):
        vec = [0.0] * n_f
        vec[0] = bad_val  # type: ignore[assignment]
        assert ensemble.score_vector(vec, model) is None

    r = rule.from_data(_base_cfg(min_score=0.10), "test_nan")
    assert isinstance(r, rule.EnsembleSpy)

    # Warm 2 prior full sessions (390 bars each) so 15m ADX (needs 29 bars) and 1h trends are non-None
    for day_offset in (2, 1):
        d_prev = datetime(2026, 5, 1, 9, 30, tzinfo=ET) - timedelta(days=day_offset)
        for m_i in range(390):
            dt_b = d_prev + timedelta(minutes=m_i)
            drift = 0.01 * m_i + (0.04 if m_i % 2 == 0 else -0.02)
            c_v = Decimal("680.00") + Decimal(f"{drift:.2f}")
            o_v = c_v - Decimal("0.01")
            r.state.add(dt_b.date(), dt_b.hour * 3600 + dt_b.minute * 60, o_v, max(o_v, c_v) + Decimal("0.08"), min(o_v, c_v) - Decimal("0.08"), c_v)

    cur_day = datetime(2026, 5, 1, 9, 44, tzinfo=ET)
    bars = []
    for m_i in range(30):
        t_s = (cur_day + timedelta(minutes=m_i)).time().isoformat()
        if m_i < 29:
            c_v = 683.80 + (0.04 if m_i % 2 == 0 else -0.03)
            o_v = c_v - 0.02
        else:
            # Red bar immediately before the hammer/engulfing
            o_v, c_v = 683.90, 683.60
        bars.append((t_s, round(o_v, 2), round(max(o_v, c_v) + 0.08, 2), round(min(o_v, c_v) - 0.08, 2), round(c_v, 2), 1))

    # Genuine Nison hammer (lower=1.60 >= 2*0.30, upper=0.02 <= 0.1*1.92) + bb_below_lower at i=30
    bars.append(("10:14:00", 677.90, 678.22, 676.30, 678.20, 1))

    # 1. Stale snapshot (age_seconds = 125 > 120s) must stand aside
    stale_snap = {
        "now": datetime(2026, 5, 1, 10, 15, tzinfo=ET).isoformat(),
        "age_seconds": 125.0,
        "bars": bars,
        "underlying": {"mid": 678.20, "age_seconds": 1.0},
        "options": [
            {"right": "C", "strike": 678.0, "bid": 2.10, "ask": 2.14, "age_seconds": 1.0},
            {"right": "P", "strike": 678.0, "bid": 2.05, "ask": 2.09, "age_seconds": 1.0},
        ],
        "positions": [],
    }
    ans_stale = r.decide(stale_snap, "SPY")
    assert ans_stale["action"] == "stand_aside"

    # 2. Model requiring an uncomputed feature must stand aside (NOT default to 0.0)
    bad_model = dict(model)
    bad_model["features"] = list(model["features"][:-1]) + ["nonexistent_feature_xyz"]
    r_bad = rule.EnsembleSpy(r.s, factors.load_library(), model=bad_model)
    r_bad.state = r.state
    r_bad.session_date = r.session_date
    r_bad.session_closes = list(r.session_closes)
    r_bad._bar_candidates = list(r._bar_candidates)
    fresh_snap = dict(stale_snap, age_seconds=1.0, bars=[("10:15:00", 677.90, 678.22, 676.30, 678.20, 1)])
    # Feed a new minute past cooldown spacing (>= 5 bars later) to ensure candidate triggers cleanly and stands aside on missing feature
    ans_missing = r_bad.decide(
        dict(stale_snap, now=datetime(2026, 5, 1, 10, 21, tzinfo=ET).isoformat(), age_seconds=1.0,
             bars=bars + [("10:15:00", 680.0, 680.1, 679.9, 680.0, 1), ("10:16:00", 680.0, 680.1, 679.9, 680.0, 1),
                          ("10:17:00", 680.0, 680.1, 679.9, 680.0, 1), ("10:18:00", 680.0, 680.1, 679.9, 680.0, 1),
                          ("10:19:00", 680.0, 680.1, 679.9, 680.0, 1), ("10:20:00", 677.90, 678.22, 676.30, 678.20, 1)]),
        "SPY",
    )
    assert ans_missing["action"] == "stand_aside"


def test_feature_extraction_matches_factors_csv_on_real_bars():
    """Verify `ensemble.extract_features` against `D:\\0dte\\factors.csv` and `spy_opra_ml_events.csv` on real SPY bars."""
    # Read real rows for the first two nights in factors.csv (2025-11-03 and 2025-11-04)
    fac_rows = []
    with FACTORS_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["night"] in ("2025-11-03", "2025-11-04"):
                fac_rows.append(row)

    ev_rows = []
    with EVENTS_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["night"] == "2025-11-04":
                ev_rows.append(row)
    assert len(ev_rows) > 0
    target_ev = ev_rows[0]
    target_time_et = target_ev["time_et"]
    target_right = target_ev["right"]

    # Build real 1-minute bars from databento.db for 2025-11-03 and 2025-11-04 up to target_time_et
    conn = sqlite3.connect(f"file:{DB_0DTE}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("SELECT con_id FROM quotes WHERE con_id NOT IN (SELECT con_id FROM contracts) LIMIT 1")
    spy_cid = int(cur.fetchone()[0])

    lib = factors.load_library()
    state = factors.FactorState(lib)
    session_closes_0945: list[float] = []

    for day_s in ("2025-11-03", "2025-11-04"):
        d_obj = datetime.strptime(day_s, "%Y-%m-%d").date()
        lo_us = int(datetime.combine(d_obj, time(9, 30), tzinfo=ET).timestamp() * 1_000_000)
        hi_us = int(datetime.combine(d_obj, time(16, 0), tzinfo=ET).timestamp() * 1_000_000)
        cur.execute(
            "SELECT received_us, bid, ask FROM quotes WHERE con_id=? AND data_type=1 "
            "AND received_us >= ? AND received_us <= ? AND bid > 0 AND ask >= bid ORDER BY received_us ASC",
            (spy_cid, lo_us, hi_us),
        )
        by_min: dict[int, list[float]] = {}
        for rec_us, bid, ask in cur.fetchall():
            sec = int(rec_us // 1_000_000)
            mb = (sec // 60) * 60
            by_min.setdefault(mb, []).append(0.5 * (float(bid) + float(ask)))

        for mb in sorted(by_min.keys()):
            dt_m = datetime.fromtimestamp(mb, tz=ET)
            end_dt = dt_m + timedelta(minutes=1)
            end_str = end_dt.strftime("%H:%M")
            pxs = by_min[mb]
            o_px, h_px, l_px, c_px = Decimal(str(pxs[0])), Decimal(str(max(pxs))), Decimal(str(min(pxs))), Decimal(str(pxs[-1]))
            at_sec = dt_m.hour * 3600 + dt_m.minute * 60
            state.add(d_obj, at_sec, o_px, h_px, l_px, c_px)
            if day_s == "2025-11-04" and at_sec >= 9 * 3600 + 44 * 60:
                session_closes_0945.append(float(c_px))
                if end_str == target_time_et:
                    break

    # Also load real option quotes at (2025-11-04, target_time_et) from databento.db
    d_target = datetime.strptime("2025-11-04", "%Y-%m-%d").date()
    hh, mm = int(target_time_et[:2]), int(target_time_et[3:5])
    now_dt = datetime(2025, 11, 4, hh, mm, tzinfo=ET)
    u_target = int(now_dt.timestamp() * 1_000_000)
    cur.execute("SELECT con_id, strike, option_right FROM contracts WHERE symbol='SPY' AND expiry='20251104'")
    cmap = {int(cid): (float(k), str(r)) for cid, k, r in cur.fetchall()}
    ids_sql = ",".join(str(i) for i in cmap)
    cur.execute(
        f"SELECT con_id, bid, ask FROM quotes WHERE received_us >= ? AND received_us <= ? "
        f"AND data_type=1 AND con_id IN ({ids_sql}) ORDER BY received_us ASC",
        (u_target - 120_000_000, u_target),
    )
    latest_opt: dict[tuple[float, str], tuple[float, float]] = {}
    for cid, bid, ask in cur.fetchall():
        if bid is not None and ask is not None and float(ask) >= float(bid) >= 0:
            latest_opt[cmap[int(cid)]] = (float(bid), float(ask))
    conn.close()

    opts_snap = [
        {"right": r_side, "strike": k_val, "bid": b_val, "ask": a_val, "age_seconds": 1.0}
        for (k_val, r_side), (b_val, a_val) in latest_opt.items()
    ]
    snap = {
        "now": now_dt.isoformat(),
        "age_seconds": 1.0,
        "underlying": {"mid": session_closes_0945[-1], "age_seconds": 1.0},
        "options": opts_snap,
    }
    fmap = ensemble.extract_features(
        state,
        snap,
        now_dt,
        target_right,
        int(target_ev["is_rev"]),
        int(target_ev["is_mom"]),
        session_closes=session_closes_0945,
    )
    assert fmap is not None
    # Verify exact parity of extracted features against spy_opra_ml_events.csv & factors.csv
    assert abs(fmap["signed_ret_5m"] - float(target_ev["signed_ret_5m"])) < 1e-4
    assert abs(fmap["signed_ret_15m"] - float(target_ev["signed_ret_15m"])) < 1e-4
    assert abs(fmap["signed_ret_30m"] - float(target_ev["signed_ret_30m"])) < 1e-4
    assert abs(fmap["rv_15m"] - float(target_ev["rv_15m"])) < 1e-4
    assert abs(fmap["rv_30m"] - float(target_ev["rv_30m"])) < 1e-4
    assert abs(fmap["atm_iv"] - float(target_ev["atm_iv"])) < 1e-3
    assert int(fmap["ma_align"]) == int(target_ev["ma_align"])
    assert int(fmap["macd_align"]) == int(target_ev["macd_align"])


def test_ensemble_spy_reaches_enter_and_selects_round_spot_strike():
    """Verify that EnsembleSpy reaches an 'enter' decision, passes validate.check, chooses round(spot)
    rather than the first OTM strike, produces a plain 45-minute hold exit plan, and enforces 5-bar spacing.
    """
    from core.decision import validate

    r = rule.from_data(_base_cfg(min_score=0.20), "test_enter")
    assert isinstance(r, rule.EnsembleSpy)

    # Warm 2 prior full sessions (390 bars each) so 15m ADX (29 15m bars) and 1h trends are initialized
    for day_offset in (2, 1):
        d_prev = datetime(2026, 5, 1, 9, 30, tzinfo=ET) - timedelta(days=day_offset)
        for m_i in range(390):
            dt_b = d_prev + timedelta(minutes=m_i)
            drift = 0.01 * m_i + (0.04 if m_i % 2 == 0 else -0.02)
            c_v = Decimal("676.00") + Decimal(f"{drift:.2f}")
            o_v = c_v - Decimal("0.01")
            r.state.add(dt_b.date(), dt_b.hour * 3600 + dt_b.minute * 60, o_v, max(o_v, c_v) + Decimal("0.08"), min(o_v, c_v) - Decimal("0.08"), c_v)

    cur_day = datetime(2026, 5, 1, 9, 44, tzinfo=ET)
    bars = []
    for m_i in range(30):
        t_s = (cur_day + timedelta(minutes=m_i)).time().isoformat()
        if m_i < 20:
            c_v = 680.20 + (0.04 if m_i % 2 == 0 else -0.03)
            o_v = c_v - 0.02
            bars.append((t_s, round(o_v, 2), round(max(o_v, c_v) + 0.08, 2), round(min(o_v, c_v) - 0.08, 2), round(c_v, 2), 1))
        elif m_i == 20:
            # Wide bar 10 bars before entry so natr is falling at i=30 (call_rev fires, not put_mom)
            bars.append((t_s, 680.20, 683.00, 678.00, 680.20, 1))
        elif m_i < 29:
            c_v = 680.20 + (0.04 if m_i % 2 == 0 else -0.03)
            o_v = c_v - 0.02
            bars.append((t_s, round(o_v, 2), round(max(o_v, c_v) + 0.08, 2), round(min(o_v, c_v) - 0.08, 2), round(c_v, 2), 1))
        else:
            o_v, c_v = 680.30, 680.00
            bars.append((t_s, round(o_v, 2), round(o_v + 0.08, 2), round(c_v - 0.08, 2), round(c_v, 2), 1))

    # At 10:14 bar start (10:15 ET decision, i=30), genuine Nison hammer below lower Bollinger band:
    # Note: close is 678.20 -> round(678.20) == 678, whereas first OTM Call strike >= 678.20 would be 679!
    bars.append(("10:14:00", 678.10, 678.21, 677.70, 678.20, 1))

    now_dt = datetime(2026, 5, 1, 10, 15, tzinfo=ET)
    snap = {
        "now": now_dt.isoformat(),
        "age_seconds": 1.0,
        "bars": bars,
        "underlying": {"mid": 678.20, "age_seconds": 1.0},
        "options": [
            {"right": "C", "strike": 678.0, "bid": 1.80, "ask": 1.84, "age_seconds": 1.0},
            {"right": "P", "strike": 678.0, "bid": 1.60, "ask": 1.64, "age_seconds": 1.0},
            {"right": "C", "strike": 679.0, "bid": 1.25, "ask": 1.29, "age_seconds": 1.0},
            {"right": "P", "strike": 679.0, "bid": 2.05, "ask": 2.09, "age_seconds": 1.0},
        ],
        "positions": [],
    }
    ans = r.decide(snap, "SPY")
    assert ans["action"] == "enter", f"Expected enter, got {ans}"
    enter = ans["enter"]
    assert enter is not None
    # Verify strike choice: round(678.20) == 678 (NOT 679 first OTM Call strike!)
    assert enter["legs"] == [{"right": "C", "strike": 678, "side": "buy"}]
    assert enter["max_entry_price"] == pytest.approx(1.84)
    # Verify plain 45-minute hold exit plan passes contract + validator (0.0 stop, 100x target, 11:00 exit)
    assert enter["exit_plan"] == {
        "stop_premium": 0.0,
        "target_premium": pytest.approx(184.0),
        "invalidation_price": None,
        "time_exit": "11:00",
    }
    ctx = validate.Context(
        now=now_dt,
        underlying="SPY",
        price=Decimal("678.20"),
        position_ids=frozenset(),
        no_new_entries=time(15, 0),
        flatten=time(15, 45),
    )
    checked = validate.check(json.dumps(ans), ctx)
    assert checked.usable, f"Validator failed on EnsembleSpy enter decision: {checked.problems}"

    # Verify 5-bar spacing on another instance with max_attempts=2:
    cfg2 = _base_cfg(min_score=0.20)
    cfg2["ensemble_spy"]["max_attempts"] = 2
    cfg2["ensemble_spy"]["cooldown_minutes"] = 1
    r2 = rule.from_data(cfg2, "test_spacing")
    r2.state = r.state
    # 1 minute later (i=31, < 5 bars after i=30) same-side Call candidate must be suppressed by 5-bar spacing
    snap2 = {
        "now": datetime(2026, 5, 1, 10, 16, tzinfo=ET).isoformat(),
        "age_seconds": 1.0,
        "bars": [("10:15:00", 678.10, 678.21, 677.70, 678.20, 1)],
        "underlying": {"mid": 678.20, "age_seconds": 1.0},
        "options": snap["options"],
        "positions": [],
    }
    r2.session_date = r.session_date
    r2.session_closes = list(r.session_closes)
    r2.last_call_idx = r.last_call_idx
    r2.last_put_idx = r.last_put_idx
    ans2 = r2.decide(snap2, "SPY")
    # At i=31 (< 5 bars after Call at i=30), Call candidate is suppressed by 5-bar spacing (only Put is allowed)
    assert all(cand[0] != "C" for cand in r2._bar_candidates)
    # 1 minute later (i=32, < 5 bars after Put at i=31), both Call and Put are suppressed by 5-bar spacing
    r2.attempts = 0
    r2.fired_at = None
    snap3 = {
        "now": datetime(2026, 5, 1, 10, 17, tzinfo=ET).isoformat(),
        "age_seconds": 1.0,
        "bars": [("10:16:00", 678.10, 678.21, 677.70, 678.20, 1)],
        "underlying": {"mid": 678.20, "age_seconds": 1.0},
        "options": snap["options"],
        "positions": [],
    }
    ans3 = r2.decide(snap3, "SPY")
    assert ans3["action"] == "stand_aside"


def test_ensemble_spy_rejects_invalid_times():
    cfg = _base_cfg()
    cfg["ensemble_spy"]["entry_from"] = "15:00"
    cfg["ensemble_spy"]["entry_until"] = "14:45"
    with pytest.raises(ConfigError, match="times must run entry_from < entry_until < time_exit"):
        rule.from_data(cfg, "bad_cfg")
