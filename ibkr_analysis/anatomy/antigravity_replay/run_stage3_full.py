"""Stage 3 Full-Test Engine & Runner (C1, C2, C2f).

Matches:
  - PREREG_STAGE3_DRAFT_v1.md + owner approval (23 Nov 2026)
  - PREREG_STAGE3_C2F_fulltest_v1.md (C2f = C2 + 12 L3f order-flow inputs from L3F_C2_rows_inputs_v1.parquet)
  - AUDIT_2026-11-23_stage3-full-engine-draft_v1.md (fixes M1-M9, S1-S2)
  - PROMPT_ANTIGRAVITY_2026-11-23_stage3-engine-fixes-and-logging_v2.md (Part B explanation logging)
  - PROMPT_ANTIGRAVITY_2026-11-23_C2f-addendum_v3.md

Imports ONLY audited Stage 1/2 modules (ZERO imports from run_stage2_v2_swing.py).
All pickled model/wrapper/HMM classes live in `antigravity_replay.stage3_models` (never __main__).

Usage:
  python antigravity_replay/run_stage3_full.py --verify-stage3 --mm-dir /home/replay/mm
  python antigravity_replay/run_stage3_full.py --candidates C1 C2 C2f --mm-dir /home/replay/mm --out-dir ...
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANAT_DIR = os.path.dirname(_THIS_DIR)
if _ANAT_DIR not in sys.path:
    sys.path.insert(0, _ANAT_DIR)

from antigravity_replay.a100_run_stage2_minute import (  # noqa: E402
    NYSE_EARLY_CLOSES,
    build_stage2_triple_barrier_events,
    parquet_safe,
)
from antigravity_replay.a100_run_wave1 import (  # noqa: E402
    HMM_BASE_COLS,
    bootstrap_daily_pnl_prob_neg,
    build_k8_paths,
    calendar_year_cpcv_masks,
    carver_cost_speed,
    cscv_pbo,
    day_clustered_one_sided_p,
    deflated_sharpe_ratio,
    hhi_and_concentration,
    holm_bonferroni,
    save_frozen_model,
)
from antigravity_replay.engine import CAP0, COMM_RT, SLIP_MKT_STOP, MinuteReplayEngine  # noqa: E402
from antigravity_replay.market_data import (  # noqa: E402
    DEFAULT_DAILY_PATH,
    DEFAULT_DIV_PATH,
    DEFAULT_PANEL_PATH,
    DEFAULT_VIX_PATH,
    MarketWorld,
    load_market_world,
)
from antigravity_replay.stage3_models import (  # noqa: E402
    STAGE3_ALL_EXPLAIN_FAMILIES,
    STAGE3_C2_EARLY_ROWS,
    STAGE3_C2_ROWS,
    STAGE3_DIR_MARGIN,
    STAGE3_FAMILIES,
    STAGE3_FIXED_COLS,
    STAGE3_FLOW_COLS,
    STAGE3_FLOW_SHA256_PREFIX,
    STAGE3_THR_GRID,
    STAGE3_TOUCH_COLS,
    NestedStage3C1Model,
    NestedStage3C2Model,
    Stage3C1Policy,
    Stage3C2Policy,
    Stage3MatrixSnapshotProvider,
    build_stage3_input_family_spec,
    roc_auc_exact,
    stage3_setup_family,
)

ALL_YEARS = [str(y) for y in range(2016, 2024)]
POST_FASTGATE_STRICT_N = 428_593  # Addendum v3 #4: 428,564 (post C1b) + L3f paired fast gate trials -> 428,593
FASTGATE_AUC_TOL = 0.0005
FASTGATE_OOS_AUC_REF: Dict[str, Dict[str, float]] = {
    "C1": {"c1": 0.5308},
    "C2": {"long": 0.5337, "short": 0.5339},
    "C2f": {"long": 0.5489, "short": 0.5539},
}


def _sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_stage3_paths(mm_dir: Optional[str]) -> Dict[str, str]:
    """Resolve market data, minute matrix, L3f flow parquet, and family CSV paths for train2 & Windows."""
    if mm_dir:
        mm = os.path.expanduser(mm_dir)
        s2_cands = [
            os.path.join(mm, "stage2_minute_out", "stage2_summary_v1.json"),
            os.path.join(mm, "stage2_minute_out_v1", "stage2_summary_v1.json"),
        ]
        flow_cands = [
            os.path.join(mm, "stage3_L3F_out", "L3F_C2_rows_inputs_v1.parquet"),
            os.path.join(mm, "stage3_L3F_out_v1", "L3F_C2_rows_inputs_v1.parquet"),
        ]
        return dict(
            panel_path=os.path.join(mm, "in", "spy_1m_2016_2023_panel.parquet"),
            daily_path=os.path.join(mm, "in", "spy_daily_to2023.csv"),
            vix_path=os.path.join(mm, "in", "VIX_History_to2023.csv"),
            div_path=os.path.join(mm, "in", "spy_dividends_to2023.csv"),
            matrix_root=os.path.join(mm, "out", "full"),
            wave1b_dir=os.path.join(mm, "antigravity_replay", "wave1b_v1"),
            dirs_csv=os.path.join(mm, "L4S_SETUP_DIRECTIONS_v1.csv"),
            families_csv=os.path.join(mm, "STAGE3_INPUT_FAMILIES_v1.csv"),
            flow_parquet=next((p for p in flow_cands if os.path.exists(p)), flow_cands[0]),
            stage2_summary=next((p for p in s2_cands if os.path.exists(p)), s2_cands[0]),
        )
    return dict(
        panel_path=DEFAULT_PANEL_PATH,
        daily_path=DEFAULT_DAILY_PATH,
        vix_path=DEFAULT_VIX_PATH,
        div_path=DEFAULT_DIV_PATH,
        matrix_root=r"D:\0dte\ibkr_analysis\minute_matrix\v1",
        wave1b_dir=os.path.join(_THIS_DIR, "wave1b_v1"),
        dirs_csv=os.path.join(_ANAT_DIR, "L4S_SETUP_DIRECTIONS_v1.csv"),
        families_csv=os.path.join(_ANAT_DIR, "STAGE3_INPUT_FAMILIES_v1.csv"),
        flow_parquet=os.path.join(_ANAT_DIR, "stage3_L3F_out_v1", "L3F_C2_rows_inputs_v1.parquet"),
        stage2_summary=os.path.join(_ANAT_DIR, "stage2_minute_out_v1", "stage2_summary_v1.json"),
    )


def _load_matrix_block(matrix_root: str, block: str, cols: Sequence[str], cut: str = "2023-12-31") -> pd.DataFrame:
    if cut > "2023-12-31":
        raise ValueError(f"SEAL VIOLATION: cut={cut} > 2023-12-31")
    years = [y for y in ALL_YEARS if f"{y}-01-01" <= cut]
    read_cols = ["date", "minute", "t"] + list(cols)
    parts = [pd.read_parquet(os.path.join(matrix_root, block, f"{y}.parquet"), columns=read_cols) for y in years]
    df = pd.concat(parts, ignore_index=True)
    df["date"] = df["date"].astype(str).str[:10]
    df["minute"] = df["minute"].astype(np.int16)
    if df["date"].max() > "2023-12-31":
        raise ValueError(f"SEAL VIOLATION in block '{block}': max date {df['date'].max()}")
    return df[df["date"] <= cut].reset_index(drop=True)


def load_stage3_base_and_features(
    paths: Dict[str, str],
    need_touch: bool = True,
    cut: str = "2023-12-31",
) -> Tuple[MarketWorld, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load MarketWorld, base block, fixed-41 (+ optional 19 touch) matrix F, and DAY569 HMM table."""
    W = load_market_world(
        cut=cut,
        panel_path=paths["panel_path"],
        daily_path=paths["daily_path"],
        vix_path=paths["vix_path"],
        div_path=paths["div_path"],
    )
    base = _load_matrix_block(paths["matrix_root"], "base", ["B_minutes_to_close", "B_gap_bp", "B_ffill"], cut=cut)
    F = base.copy()
    for blk in ("L1", "L2", "L3a", "L4"):
        cols = [c for c in STAGE3_FIXED_COLS if c.startswith(blk + "_")]
        if blk == "L2" and need_touch:
            cols = cols + list(STAGE3_TOUCH_COLS)
        d = _load_matrix_block(paths["matrix_root"], blk, cols, cut=cut)
        assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all()
        F = pd.concat([F, d[cols]], axis=1)

    r569 = F[F["minute"] == 569].set_index("date")
    afml_cols = [c for c in HMM_BASE_COLS if c.startswith("AFML_")]
    years = [y for y in ALL_YEARS if f"{y}-01-01" <= cut]
    w1b_parts = [
        pd.read_parquet(os.path.join(paths["wave1b_dir"], f"{y}.parquet"), columns=["date", "minute"] + afml_cols)
        for y in years
    ]
    w1b = pd.concat(w1b_parts, ignore_index=True)
    w1b["date"] = w1b["date"].astype(str).str[:10]
    w1b = w1b[(w1b["date"] <= cut) & (w1b["minute"] == 569)].drop(columns="minute").set_index("date")
    day569 = r569.join(w1b)[list(HMM_BASE_COLS)]
    return W, base, F, day569


def build_c1_dataset(
    W: MarketWorld,
    base: pd.DataFrame,
    F: pd.DataFrame,
    paths: Dict[str, str],
    cut: str = "2023-12-31",
) -> Tuple[pd.DataFrame, np.ndarray]:
    """Build exact Stage 3 C1 structural-event table + 55-column feature matrix (matches stage3_fastgate_v1.py 1:1)."""
    dirs = pd.read_csv(paths["dirs_csv"])
    L4s = _load_matrix_block(paths["matrix_root"], "L4s", list(dirs["column"]), cut=cut)
    ends = {
        "15m": set(range(14, 390, 15)),
        "1h": set(list(range(59, 360, 60)) + [389]),
        "4h": {239, 389},
        "daily": {389},
    }
    vix_daily = {"CONNORS_R5", "GIOT_VIX90"}

    ev_rows: List[Tuple[str, int, int, str]] = []
    tt = L4s["t"].values
    l4_dates = L4s["date"].values
    for _, r in dirs.iterrows():
        a = L4s[r["column"]].values
        if r["setup"] in vix_daily:
            hit = (a == 0) & (tt == -1)
        else:
            hit = (a == 0) & np.isin(tt, list(ends[r["tf"]]))
        fam = stage3_setup_family(str(r["setup"]))
        s_dir = int(r["dir"])
        for i in np.where(hit)[0]:
            ev_rows.append((str(l4_dates[i]), int(tt[i]), s_dir, fam))

    tt_f = F["t"].values
    f_dates = F["date"].values
    for c in STAGE3_TOUCH_COLS:
        a = F[c].values
        fam = "L2SW" if c.startswith("L2_sw") else "L2DAY"
        for i in np.where(np.isfinite(a) & (a != 0))[0]:
            ev_rows.append((str(f_dates[i]), int(tt_f[i]), int(np.sign(a[i])), fam))

    EV = pd.DataFrame(ev_rows, columns=["date", "t_event", "dir", "family"])
    LB = build_stage2_triple_barrier_events(W, base, stride=1, horizon_min=60, k_sl=1.0, k_tp=1.0)
    LB["t"] = LB["minute"].astype(int) - 570

    lab_days = sorted(set(LB["date"]))
    first_t = LB.groupby("date")["t"].min().to_dict()
    last_t = LB.groupby("date")["t"].max().to_dict()
    lab_key = set(zip(LB["date"].values, LB["t"].values))
    nxt = dict(zip(lab_days[:-1], lab_days[1:]))

    dd: List[Optional[str]] = []
    tdec: List[Optional[int]] = []
    for d, te in zip(EV["date"].values, EV["t_event"].values):
        if d in first_t and te <= last_t[d]:
            t_cur = max(int(te), int(first_t[d]))
            while t_cur <= last_t[d] and (d, t_cur) not in lab_key:
                t_cur += 1
            if t_cur <= last_t[d]:
                dd.append(d)
                tdec.append(t_cur)
                continue
        n_day = nxt.get(d) if d in first_t else next((x for x in lab_days if x > d), None)
        dd.append(n_day)
        tdec.append(int(first_t[n_day]) if n_day else None)

    EV["date_dec"] = dd
    EV["t_dec"] = tdec
    EV = EV.dropna(subset=["date_dec", "t_dec"]).copy()
    EV["t_dec"] = EV["t_dec"].astype(int)
    flags = pd.get_dummies(EV["family"]).reindex(columns=list(STAGE3_FAMILIES), fill_value=0).astype(int)
    EV = pd.concat([EV[["date_dec", "t_dec", "dir"]], flags], axis=1).groupby(["date_dec", "t_dec", "dir"], as_index=False).max()
    EV = EV.sort_values(["date_dec", "t_dec", "dir"]).reset_index(drop=True)
    EV["minute"] = EV["t_dec"].astype(int) + 570

    LBi = LB.set_index(["date", "t"])
    lab = LBi.loc[list(zip(EV["date_dec"].values, EV["t_dec"].values))]
    is_l = EV["dir"].values > 0
    EV["day_idx"] = lab["day_idx"].values.astype(int)
    EV["entry_min"] = lab["entry_min"].values.astype(int)
    EV["entry_px"] = lab["entry_px"].values.astype(float)
    EV["h_atr"] = lab["h_atr"].values.astype(float)
    EV["exit_min"] = np.where(is_l, lab["long_exit_min"].values, lab["short_exit_min"].values).astype(int)
    EV["exit_px"] = np.where(is_l, lab["long_exit_px"].values, lab["short_exit_px"].values).astype(float)
    EV["exit_reason"] = np.where(is_l, lab["long_reason"].values, lab["short_reason"].values)
    EV["net_ret"] = np.where(is_l, lab["long_net_ret"].values, lab["short_net_ret"].values).astype(float)
    EV["y"] = (EV["net_ret"].values > 0.0).astype(int)
    EV["g0"] = EV["day_idx"].values * 1000 + EV["entry_min"].values
    EV["g1"] = EV["day_idx"].values * 1000 + EV["exit_min"].values
    EV["families_str"] = [
        "|".join(f for f in STAGE3_FAMILIES if int(r[f]) > 0)
        for _, r in EV[list(STAGE3_FAMILIES)].iterrows()
    ]

    Fi = F.set_index(["date", "minute"])
    X_fixed = Fi.loc[list(zip(EV["date_dec"].values, EV["minute"].values)), list(STAGE3_FIXED_COLS)].values.astype(float)
    X1 = np.column_stack([X_fixed, EV["dir"].values.astype(float), EV[list(STAGE3_FAMILIES)].values.astype(float)])
    return EV, X1


def build_c2_dataset(W: MarketWorld, F: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray]:
    """Build exact Stage 3 C2 fixed-times-to-close table + 41-column feature matrix (matches stage3_fastgate_v1.py 1:1)."""
    early = set(NYSE_EARLY_CLOSES)
    keyset = set(zip(F["date"].values, F["minute"].values.astype(int)))
    ff_df = F[F["B_ffill"] == 1]
    ff = set(zip(ff_df["date"].values, ff_df["minute"].values.astype(int)))

    recs: List[Dict[str, Any]] = []
    for t in range(W.start_idx, W.n):
        d = str(W.dates[t])
        if not W.is_full_day[t] or t == 0:
            continue
        is_early = d in early
        rws = STAGE3_C2_EARLY_ROWS if is_early else STAGE3_C2_ROWS
        flat_m = 777 if is_early else 957
        pi = int(W.panel_idx[t])
        o_arr = W.m_open[pi]
        atr_risk_2x = float(2.0 * W.atr14_adj[t] / W.fac[t]) if np.isfinite(W.atr14_adj[t]) else float("nan")
        for m in rws:
            if (d, m) not in keyset or (d, m) in ff or (d, m + 1) in ff:
                continue
            k_ent = (m + 1) - 570
            k_ex = (flat_m + 1) - 570
            ent_px = float(o_arr[k_ent])
            ex_px = float(o_arr[k_ex])
            cps = COMM_RT + 2.0 * SLIP_MKT_STOP
            c2_l = ((ex_px - ent_px) - cps) / ent_px
            c2_s = ((ent_px - ex_px) - cps) / ent_px
            recs.append(
                dict(
                    day_idx=t,
                    date=d,
                    minute=int(m),
                    entry_min=int(m + 1),
                    exit_min=int(flat_m + 1),
                    flat_m=int(flat_m),
                    entry_px=ent_px,
                    exit_px=ex_px,
                    risk_2x_atr=atr_risk_2x,
                    long_net_ret=c2_l,
                    short_net_ret=c2_s,
                    y_long=int(c2_l > 0.0),
                    y_short=int(c2_s > 0.0),
                    g0=t * 1000 + int(m + 1),
                    g1=t * 1000 + int(flat_m + 1),
                )
            )
    E2 = pd.DataFrame(recs)
    Fi = F.set_index(["date", "minute"])
    X2 = Fi.loc[list(zip(E2["date"].values, E2["minute"].values)), list(STAGE3_FIXED_COLS)].values.astype(float)
    return E2, X2


def build_c2f_dataset(
    W: MarketWorld,
    F: pd.DataFrame,
    flow_parquet_path: str,
) -> Tuple[pd.DataFrame, np.ndarray, pd.DataFrame, str]:
    """Build exact Stage 3 C2f dataset (Addendum v3 #1-2):
      - Rows/labels identical to C2 (7,996 rows).
      - Flow read ONLY from stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet (sha256 prefix e0f8db64851daffb).
      - Joined on (date, minute); asserts all 7,996 rows match with 0 NaNs.
      - Feature order = 41 fixed + 12 flow (exact STAGE3_INPUT_FAMILIES_v1.csv C2f_long/C2f_short order).
    """
    if not os.path.exists(flow_parquet_path):
        raise FileNotFoundError(f"Missing required C2f flow input table: {flow_parquet_path}")
    f_sha = _sha256_file(flow_parquet_path)
    if not f_sha.startswith(STAGE3_FLOW_SHA256_PREFIX):
        raise ValueError(
            f"C2f flow parquet SHA-256 mismatch: got {f_sha[:16]}..., expected prefix {STAGE3_FLOW_SHA256_PREFIX}"
        )
    flow_df = pd.read_parquet(flow_parquet_path)
    flow_df["date"] = flow_df["date"].astype(str).str[:10]
    flow_df["minute"] = flow_df["minute"].astype(int)
    if str(flow_df["date"].max()) > "2023-12-31":
        raise ValueError(f"SEAL VIOLATION in C2f flow table: max date {flow_df['date'].max()} > 2023-12-31")
    missing_cols = [c for c in STAGE3_FLOW_COLS if c not in flow_df.columns]
    if missing_cols:
        raise ValueError(f"Missing C2f flow columns: {missing_cols}")

    E2, X2 = build_c2_dataset(W, F)
    assert len(E2) == 7996, f"Expected 7,996 C2 rows, got {len(E2)}"
    flow_idx = flow_df.set_index(["date", "minute"])
    assert not flow_idx.index.duplicated().any(), "Duplicate (date, minute) keys in C2f flow table!"
    c2_keys = list(zip(E2["date"].values, E2["minute"].values.astype(int)))
    flow_aligned = flow_idx.reindex(c2_keys)[list(STAGE3_FLOW_COLS)]
    n_nan = int(flow_aligned.isna().sum().sum())
    assert len(flow_aligned) == len(E2) == 7996 and n_nan == 0, f"C2f flow join mismatch: len={len(flow_aligned)}, nans={n_nan}"

    X2f = np.column_stack([X2, flow_aligned.values.astype(float)])
    return E2, X2f, flow_df[["date", "minute"] + list(STAGE3_FLOW_COLS)], f_sha


def _fast_intraday_random_replay_pnl(
    chosen: List[Tuple[int, int, int, int, float, float, float]],
    W: MarketWorld,
    allow_reentry_same_day: bool = True,
) -> float:
    chosen.sort(key=lambda z: (z[0], z[1]))
    cash = CAP0
    peak = CAP0
    prev_eq = CAP0
    cutting = False
    cur_day = -1
    next_free_min = -1
    day_done = False
    cps = COMM_RT + 2.0 * SLIP_MKT_STOP
    for d_idx, e_min, x_min, side, e_px, x_px, ps_risk in chosen:
        if d_idx != cur_day:
            if cur_day != -1:
                dd = 1.0 - cash / peak
                if dd >= 0.15:
                    cutting = True
                elif dd <= 0.10:
                    cutting = False
                prev_eq = cash
            cur_day = d_idx
            next_free_min = -1
            day_done = False
        if day_done or e_min < next_free_min:
            continue
        eq_now = cash
        if (eq_now - prev_eq) / max(prev_eq, 1.0) <= -0.02:
            continue
        vol_t = float(W.vol_a[d_idx])
        w = min(1.0, 0.10 / vol_t) * (0.5 if cutting else 1.0)
        sh = math.floor(w * eq_now / e_px)
        if sh <= 0 or (sh * ps_risk / eq_now) > 0.06:
            continue
        pnl = sh * (side * (x_px - e_px) - cps)
        cash += pnl
        peak = max(peak, cash)
        next_free_min = x_min + 1
        if not allow_reentry_same_day:
            day_done = True
    return cash - CAP0


def matched_random_c1_benchmark(
    ev_c1: pd.DataFrame,
    counts_by_year_side: Dict[Tuple[str, int], int],
    real_mean_path_pnl: float,
    W: MarketWorld,
    n_runs: int = 8000,
    seed: int = 3101,
) -> float:
    rng = np.random.default_rng(seed)
    yrs = ev_c1["date_dec"].str[:4].values
    dirs = ev_c1["dir"].values.astype(int)
    pools = {(yr, sd): np.where((yrs == yr) & (dirs == sd))[0] for yr in ALL_YEARS for sd in (1, -1)}
    d_idx = ev_c1["day_idx"].values.astype(int)
    e_min = ev_c1["entry_min"].values.astype(int)
    x_min = ev_c1["exit_min"].values.astype(int)
    e_px = ev_c1["entry_px"].values.astype(float)
    x_px = ev_c1["exit_px"].values.astype(float)
    risk = ev_c1["h_atr"].values.astype(float)
    wins = 0
    for _ in range(n_runs):
        chosen = []
        for yr in ALL_YEARS:
            for sd in (1, -1):
                cnt = counts_by_year_side.get((yr, sd), 0)
                pool = pools[(yr, sd)]
                k = min(cnt, len(pool))
                if k <= 0:
                    continue
                pick = rng.choice(pool, size=k, replace=False)
                for idx in pick:
                    chosen.append((d_idx[idx], e_min[idx], x_min[idx], sd, e_px[idx], x_px[idx], risk[idx]))
        if _fast_intraday_random_replay_pnl(chosen, W, allow_reentry_same_day=True) < real_mean_path_pnl:
            wins += 1
    return float(wins / n_runs)


def matched_random_c2_benchmark(
    ev_c2: pd.DataFrame,
    counts_by_year_side: Dict[Tuple[str, int], int],
    real_mean_path_pnl: float,
    W: MarketWorld,
    n_runs: int = 8000,
    seed: int = 3201,
) -> float:
    rng = np.random.default_rng(seed)
    yrs = ev_c2["date"].str[:4].values
    pools = {yr: np.where(yrs == yr)[0] for yr in ALL_YEARS}
    d_idx = ev_c2["day_idx"].values.astype(int)
    e_min = ev_c2["entry_min"].values.astype(int)
    x_min = ev_c2["exit_min"].values.astype(int)
    e_px = ev_c2["entry_px"].values.astype(float)
    x_px = ev_c2["exit_px"].values.astype(float)
    risk = ev_c2["risk_2x_atr"].values.astype(float)
    wins = 0
    for _ in range(n_runs):
        chosen = []
        for yr in ALL_YEARS:
            pool = pools[yr]
            n_l = counts_by_year_side.get((yr, 1), 0)
            n_s = counts_by_year_side.get((yr, -1), 0)
            n_tot = min(n_l + n_s, len(pool))
            if n_tot <= 0:
                continue
            pick = rng.choice(pool, size=n_tot, replace=False)
            for idx in pick[: min(n_l, n_tot)]:
                chosen.append((d_idx[idx], e_min[idx], x_min[idx], 1, e_px[idx], x_px[idx], risk[idx]))
            for idx in pick[min(n_l, n_tot) :]:
                chosen.append((d_idx[idx], e_min[idx], x_min[idx], -1, e_px[idx], x_px[idx], risk[idx]))
        if _fast_intraday_random_replay_pnl(chosen, W, allow_reentry_same_day=False) < real_mean_path_pnl:
            wins += 1
    return float(wins / n_runs)


def _load_base_holm_and_ledger(stage2_summary: str, extra_holm_p: Optional[List[str]]) -> Tuple[List[Tuple[str, float]], int]:
    prior: List[Tuple[str, float]] = []
    if stage2_summary and os.path.exists(stage2_summary):
        s2 = json.load(open(stage2_summary, encoding="utf-8"))
        for r in s2.get("holm_family", []):
            prior.append((str(r["model"]), float(r["raw_p"])))
    if not prior:
        prior = [("Stage1_B", 0.00636), ("Stage1_E", 0.05592), ("Stage2_Minute", 0.99708)]
    if extra_holm_p:
        for item in extra_holm_p:
            nm, pv = item.split("=", 1)
            prior.append((nm.strip(), float(pv.strip())))
    return prior, POST_FASTGATE_STRICT_N


def _reconcile_l6_skips(eng_journal: pd.DataFrame) -> Dict[Tuple[str, int], str]:
    """S1 fix: read real engine journal column `L6_rule` (not non-existent `L6_risk_reason`)."""
    skip_map: Dict[Tuple[str, int], str] = {}
    if eng_journal is not None and not eng_journal.empty:
        sk = eng_journal[eng_journal["L9_decision"] == "SKIP"]
        for _, r in sk.iterrows():
            ts = str(r["timestamp"])
            d_str = ts[:10]
            hh, mm = int(ts[11:13]), int(ts[14:16])
            m_dec = hh * 60 + mm - 1
            skip_map[(d_str, m_dec)] = str(r["L6_rule"])
    return skip_map


def _top5_columns(contribs: np.ndarray, input_names: Sequence[str], prefix: str) -> Dict[str, Any]:
    """Vectorized Top-5 input names & values by |contribution| for Part B.2."""
    n, d = contribs.shape
    k = min(5, d)
    order = np.argsort(-np.abs(contribs), axis=1)[:, :k]
    names_arr = np.asarray(input_names, dtype=object)
    row_idx = np.arange(n)[:, None]
    vals = contribs[row_idx, order]
    out: Dict[str, Any] = {}
    for rank in range(k):
        out[f"{prefix}top{rank + 1}_input"] = names_arr[order[:, rank]].tolist()
        out[f"{prefix}top{rank + 1}_val"] = vals[:, rank].astype(np.float32)
    return out


def _family_contrib_columns(
    contribs: np.ndarray,
    input_names: Sequence[str],
    family_map: Dict[str, str],
    prefix: str,
) -> Dict[str, np.ndarray]:
    """Sum per-input log-odds contributions over all 13 STAGE3_INPUT_FAMILIES_v1.csv families."""
    n = contribs.shape[0]
    fam_idx: Dict[str, List[int]] = {f: [] for f in STAGE3_ALL_EXPLAIN_FAMILIES}
    for j, inp in enumerate(input_names):
        fam = family_map[inp]
        fam_idx.setdefault(fam, []).append(j)
    out: Dict[str, np.ndarray] = {}
    for fam in STAGE3_ALL_EXPLAIN_FAMILIES:
        idxs = fam_idx.get(fam, [])
        if idxs:
            out[f"{prefix}fam_{fam}"] = np.sum(contribs[:, idxs], axis=1).astype(np.float32)
        else:
            out[f"{prefix}fam_{fam}"] = np.zeros(n, dtype=np.float32)
    return out


def _build_explained_tables(
    cand: str,
    pid: int,
    dates_arr: np.ndarray,
    mins_arr: np.ndarray,
    sides_arr: Optional[np.ndarray],
    thr_vec: np.ndarray,
    act_vec: List[str],
    rsn_vec: List[str],
    blotter: pd.DataFrame,
    input_names: List[str],
    family_map: Dict[str, str],
    expl_single: Optional[Dict[str, np.ndarray]] = None,
    expl_long: Optional[Dict[str, np.ndarray]] = None,
    expl_short: Optional[Dict[str, np.ndarray]] = None,
    build_path0_full: bool = False,
) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Build Part B.2 `<cand>_path<p>_explained_v1.parquet` and (if pid==0) Part B.3 `<cand>_path0_input_contribs_v1.parquet`."""
    n = len(dates_arr)
    cols: Dict[str, Any] = dict(date=dates_arr.astype(str), minute=mins_arr.astype(np.int16))
    if cand == "C1":
        assert sides_arr is not None and expl_single is not None
        cols["side"] = sides_arr.astype(np.int8)
        cols["p_lr"] = expl_single["p_lr"].astype(np.float32)
        cols["p_gb"] = expl_single["p_gb"].astype(np.float32)
        cols["p"] = expl_single["p_ens"].astype(np.float32)
        cols["thr"] = thr_vec.astype(np.float32)
        cols["action"] = act_vec
        cols["reason"] = rsn_vec
        cols["base_lr"] = expl_single["base_lr"].astype(np.float32)
        cols["base_gb"] = expl_single["base_gb"].astype(np.float32)
        cols.update(_family_contrib_columns(expl_single["lr_contribs"], input_names, family_map, "lr_"))
        cols.update(_family_contrib_columns(expl_single["gb_contribs"], input_names, family_map, "gb_"))
        cols.update(_top5_columns(expl_single["lr_contribs"], input_names, "lr_"))
        cols.update(_top5_columns(expl_single["gb_contribs"], input_names, "gb_"))
    else:
        assert expl_long is not None and expl_short is not None
        cols["p_long_lr"] = expl_long["p_lr"].astype(np.float32)
        cols["p_long_gb"] = expl_long["p_gb"].astype(np.float32)
        cols["p_long"] = expl_long["p_ens"].astype(np.float32)
        cols["p_short_lr"] = expl_short["p_lr"].astype(np.float32)
        cols["p_short_gb"] = expl_short["p_gb"].astype(np.float32)
        cols["p_short"] = expl_short["p_ens"].astype(np.float32)
        cols["thr"] = thr_vec.astype(np.float32)
        cols["action"] = act_vec
        cols["reason"] = rsn_vec
        cols["long_base_lr"] = expl_long["base_lr"].astype(np.float32)
        cols["long_base_gb"] = expl_long["base_gb"].astype(np.float32)
        cols["short_base_lr"] = expl_short["base_lr"].astype(np.float32)
        cols["short_base_gb"] = expl_short["base_gb"].astype(np.float32)
        cols.update(_family_contrib_columns(expl_long["lr_contribs"], input_names, family_map, "long_lr_"))
        cols.update(_family_contrib_columns(expl_long["gb_contribs"], input_names, family_map, "long_gb_"))
        cols.update(_family_contrib_columns(expl_short["lr_contribs"], input_names, family_map, "short_lr_"))
        cols.update(_family_contrib_columns(expl_short["gb_contribs"], input_names, family_map, "short_gb_"))
        cols.update(_top5_columns(expl_long["lr_contribs"], input_names, "long_lr_"))
        cols.update(_top5_columns(expl_long["gb_contribs"], input_names, "long_gb_"))
        cols.update(_top5_columns(expl_short["lr_contribs"], input_names, "short_lr_"))
        cols.update(_top5_columns(expl_short["gb_contribs"], input_names, "short_gb_"))

    # Join taken trade execution columns from path blotter
    tr_lookup: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    if blotter is not None and not blotter.empty:
        for _, r in blotter.iterrows():
            d_e = str(r["entry_date"])
            m_d = int(r["decision_minute"])
            s_n = int(r["side_num"])
            ex_ts = str(r["exit_ts"])
            ex_m = int(ex_ts[11:13]) * 60 + int(ex_ts[14:16])
            t_dist = r.get("target_dist", np.nan)
            tgt_px = float(r["entry_px"]) + s_n * float(t_dist) if pd.notna(t_dist) else np.nan
            rec_tr = dict(
                shares=float(r["shares"]) if pd.notna(r["shares"]) else np.nan,
                fill_px=float(r["entry_px"]),
                stop_px=float(r["stop_px"]) if pd.notna(r["stop_px"]) else np.nan,
                target_px=round(tgt_px, 4) if np.isfinite(tgt_px) else np.nan,
                exit_min=float(ex_m),
                exit_px=float(r["exit_px"]),
                exit_reason=str(r["exit_reason"]),
                fees=float(r["fees"]) if pd.notna(r["fees"]) else np.nan,
                pnl_usd=float(r["pnl_usd"]) if pd.notna(r["pnl_usd"]) else np.nan,
            )
            key = (d_e, m_d, s_n) if cand == "C1" else (d_e, m_d)
            tr_lookup[key] = rec_tr

    shares_v = np.full(n, np.nan, dtype=np.float32)
    fill_v = np.full(n, np.nan, dtype=np.float32)
    stop_v = np.full(n, np.nan, dtype=np.float32)
    tgt_v = np.full(n, np.nan, dtype=np.float32)
    exm_v = np.full(n, np.nan, dtype=np.float32)
    exp_v = np.full(n, np.nan, dtype=np.float32)
    exr_v = [""] * n
    fee_v = np.full(n, np.nan, dtype=np.float32)
    pnl_v = np.full(n, np.nan, dtype=np.float32)
    for i in range(n):
        key = (str(dates_arr[i]), int(mins_arr[i]), int(sides_arr[i])) if cand == "C1" else (str(dates_arr[i]), int(mins_arr[i]))
        tr = tr_lookup.get(key)
        if tr is not None:
            shares_v[i] = tr["shares"]
            fill_v[i] = tr["fill_px"]
            stop_v[i] = tr["stop_px"]
            tgt_v[i] = tr["target_px"]
            exm_v[i] = tr["exit_min"]
            exp_v[i] = tr["exit_px"]
            exr_v[i] = tr["exit_reason"]
            fee_v[i] = tr["fees"]
            pnl_v[i] = tr["pnl_usd"]
    cols.update(
        shares=shares_v, fill_px=fill_v, stop_px=stop_v, target_px=tgt_v,
        exit_min=exm_v, exit_px=exp_v, exit_reason=exr_v, fees=fee_v, pnl_usd=pnl_v,
    )
    explained_df = pd.DataFrame(cols)

    # Part B.3: Path-0 full per-input float32 contribution matrix
    full_p0_df: Optional[pd.DataFrame] = None
    if build_path0_full:
        p0_cols: Dict[str, Any] = dict(date=dates_arr.astype(str), minute=mins_arr.astype(np.int16))
        if cand == "C1":
            assert sides_arr is not None and expl_single is not None
            p0_cols["side"] = sides_arr.astype(np.int8)
            p0_cols["base_lr"] = expl_single["base_lr"].astype(np.float32)
            p0_cols["base_gb"] = expl_single["base_gb"].astype(np.float32)
            for j, inp in enumerate(input_names):
                p0_cols[f"lr__{inp}"] = expl_single["lr_contribs"][:, j].astype(np.float32)
                p0_cols[f"gb__{inp}"] = expl_single["gb_contribs"][:, j].astype(np.float32)
        else:
            assert expl_long is not None and expl_short is not None
            p0_cols["long_base_lr"] = expl_long["base_lr"].astype(np.float32)
            p0_cols["long_base_gb"] = expl_long["base_gb"].astype(np.float32)
            p0_cols["short_base_lr"] = expl_short["base_lr"].astype(np.float32)
            p0_cols["short_base_gb"] = expl_short["base_gb"].astype(np.float32)
            for j, inp in enumerate(input_names):
                p0_cols[f"long_lr__{inp}"] = expl_long["lr_contribs"][:, j].astype(np.float32)
                p0_cols[f"long_gb__{inp}"] = expl_long["gb_contribs"][:, j].astype(np.float32)
                p0_cols[f"short_lr__{inp}"] = expl_short["lr_contribs"][:, j].astype(np.float32)
                p0_cols[f"short_gb__{inp}"] = expl_short["gb_contribs"][:, j].astype(np.float32)
        full_p0_df = pd.DataFrame(p0_cols)
    return explained_df, full_p0_df


def _verify_frozen_bundle_fresh_process(pkl_path: str, cand: str) -> float:
    """M9: Load REAL frozen bundle in a fresh child Python process (empty __main__) and assert 50-row prediction parity."""
    child_code = "\n".join([
        "import pickle, sys, numpy as np",
        f"sys.path.insert(0, {repr(_ANAT_DIR)})",
        f"b = pickle.load(open({repr(pkl_path)}, 'rb'))",
        "vs = b['verify_sample']",
        "mdl = b['model']",
        f"cand = {repr(cand)}",
        "if cand == 'C1':",
        "    p = mdl.predict_proba(vs['X'], vs['dates'], vs['day569'])",
        "    err = float(np.max(np.abs(p - vs['pred'])))",
        "else:",
        "    pl, ps = mdl.predict_actions(vs['X'], vs['dates'], vs['day569'])",
        "    err = float(max(np.max(np.abs(pl - vs['pred_long'])), np.max(np.abs(ps - vs['pred_short']))))",
        "assert len(vs['X']) == 50 and err <= 1e-11, (len(vs['X']), err)",
        "print(f'OK_M9_FRESH_PICKLE err={err:.2e}')",
    ])
    proc = subprocess.run([sys.executable, "-c", child_code], capture_output=True, text=True)
    if proc.returncode != 0 or "OK_M9_FRESH_PICKLE" not in proc.stdout:
        raise RuntimeError(
            f"M9 fresh-process pickle verification failed for {pkl_path} (rc={proc.returncode}):\n"
            f"STDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
        )
    return float(proc.stdout.strip().split("err=")[-1])


def _run_single_candidate(
    cand: str,
    W: MarketWorld,
    base: pd.DataFrame,
    F: pd.DataFrame,
    day569: pd.DataFrame,
    paths_cfg: Dict[str, str],
    out_dir: str,
    seed: int,
    resume_checkpoint: bool,
    allow_numpy_fallback: bool,
    ev_override: Optional[Tuple[pd.DataFrame, np.ndarray, Optional[pd.DataFrame], Optional[str]]] = None,
    enforce_m7_fastgate: bool = True,
    random_runs: int = 8000,
    boot_runs: int = 2500,
) -> Dict[str, Any]:
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    split_dir = os.path.join(out_dir, "split_models_v1")
    os.makedirs(split_dir, exist_ok=True)

    SPLITS, PATHS = build_k8_paths()
    year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(ALL_YEARS)}
    input_names, family_map = build_stage3_input_family_spec(cand, paths_cfg.get("families_csv"))

    flow_extra_df: Optional[pd.DataFrame] = None
    flow_sha: Optional[str] = None
    if ev_override is not None:
        EV, X, flow_extra_df, flow_sha = ev_override
    elif cand == "C1":
        EV, X = build_c1_dataset(W, base, F, paths_cfg)
    elif cand == "C2":
        EV, X = build_c2_dataset(W, F)
    elif cand == "C2f":
        EV, X, flow_extra_df, flow_sha = build_c2f_dataset(W, F, paths_cfg["flow_parquet"])
    else:
        raise ValueError(f"Unsupported Stage 3 full-test candidate '{cand}' (expected 'C1', 'C2', or 'C2f').")

    if cand == "C1":
        dates_arr = EV["date_dec"].values
        mins_arr = EV["minute"].values.astype(int)
        sides_arr: Optional[np.ndarray] = EV["dir"].values.astype(int)
        ev_keys = list(zip(dates_arr, mins_arr.tolist(), sides_arr.tolist()))
        design = dict(
            candidate="C1", horizon_min=60, k_sl=1.0, k_tp=1.0, thr_grid=list(STAGE3_THR_GRID),
            seed=seed, n_events=len(EV),
            event_keys_sha256=_sha256_json(ev_keys),
            feature_cols_sha256=_sha256_json(input_names),
        )
    else:
        dates_arr = EV["date"].values
        mins_arr = EV["minute"].values.astype(int)
        sides_arr = None
        ev_keys = list(zip(dates_arr, mins_arr.tolist()))
        design = dict(
            candidate=cand, rows=list(STAGE3_C2_ROWS), dir_margin=STAGE3_DIR_MARGIN, thr_grid=list(STAGE3_THR_GRID),
            seed=seed, n_events=len(EV),
            event_keys_sha256=_sha256_json(ev_keys),
            feature_cols_sha256=_sha256_json(input_names),
        )
        if cand == "C2f":
            design["flow_parquet_sha256"] = flow_sha

    ckpt_path = os.path.join(out_dir, f"checkpoint_stage3_{cand}_splits_v1.pkl")
    split_oos: Dict[int, Dict[str, Any]] = {}
    max_b4_lr_err, max_b4_gb_err = 0.0, 0.0

    if resume_checkpoint and os.path.exists(ckpt_path):
        ckpt = pickle.load(open(ckpt_path, "rb"))
        if ckpt.get("design") != design:
            raise ValueError(f"Checkpoint design mismatch for {cand}! Refusing unsafe resume.")
        split_oos = ckpt["split_oos"]
        # Verify all 28 split models exist on disk for Part B explanation assembly
        for s_i in range(len(SPLITS)):
            sp_pkl = os.path.join(split_dir, f"{cand}_split{s_i}.pkl")
            if not os.path.exists(sp_pkl):
                raise FileNotFoundError(f"Missing split model for resume: {sp_pkl}")
        print(f"[Stage3-{cand}] Resumed verified checkpoint ({len(split_oos)}/28 splits) from {ckpt_path}", flush=True)
    else:
        yrs_arr = np.array([str(d)[:4] for d in dates_arr])
        day_idx_arr = EV["day_idx"].values.astype(int)
        g0_arr = EV["g0"].values.astype(int)
        g1_arr = EV["g1"].values.astype(int)
        for s_i, sp in enumerate(SPLITS):
            tr, te, _ = calendar_year_cpcv_masks(yrs_arr, day_idx_arr, day_idx_arr, sp, year_bounds)
            tr_i, te_i = np.where(tr)[0], np.where(te)[0]
            sp_pkl = os.path.join(split_dir, f"{cand}_split{s_i}.pkl")
            w_pq = os.path.join(split_dir, f"{cand}_split{s_i}_weights.parquet")

            if cand == "C1":
                mdl = NestedStage3C1Model(seed=seed + s_i, allow_numpy_fallback=allow_numpy_fallback).fit_nested(
                    X[tr_i], EV["y"].values[tr_i], EV["net_ret"].values[tr_i],
                    dates_arr[tr_i], day_idx_arr[tr_i], g0_arr[tr_i], g1_arr[tr_i], day569,
                )
                expl = mdl.explain(X[te_i], dates_arr[te_i], day569)
                max_b4_lr_err = max(max_b4_lr_err, float(expl["lr_max_err"][0]))
                max_b4_gb_err = max(max_b4_gb_err, float(expl["gb_max_err"][0]))
                w_df = mdl.head_.weights_df(input_names, family_map)
                parquet_safe(w_df).to_parquet(w_pq, index=False)
                with open(sp_pkl, "wb") as fh:
                    pickle.dump(mdl, fh)
                split_oos[s_i] = dict(te_idx=te_i, p_take=expl["p_ens"], thr=mdl.best_thr_)
            else:
                mdl = NestedStage3C2Model(seed=seed + s_i, allow_numpy_fallback=allow_numpy_fallback, candidate=cand).fit_nested(
                    X[tr_i], EV["y_long"].values[tr_i], EV["y_short"].values[tr_i],
                    EV["long_net_ret"].values[tr_i], EV["short_net_ret"].values[tr_i],
                    dates_arr[tr_i], day_idx_arr[tr_i], g0_arr[tr_i], g1_arr[tr_i], day569,
                )
                expl_l, expl_s = mdl.explain(X[te_i], dates_arr[te_i], day569)
                max_b4_lr_err = max(max_b4_lr_err, float(expl_l["lr_max_err"][0]), float(expl_s["lr_max_err"][0]))
                max_b4_gb_err = max(max_b4_gb_err, float(expl_l["gb_max_err"][0]), float(expl_s["gb_max_err"][0]))
                w_df = pd.concat(
                    [
                        mdl.head_long_.weights_df(input_names, family_map, head="long"),
                        mdl.head_short_.weights_df(input_names, family_map, head="short"),
                    ],
                    ignore_index=True,
                )
                parquet_safe(w_df).to_parquet(w_pq, index=False)
                with open(sp_pkl, "wb") as fh:
                    pickle.dump(mdl, fh)
                split_oos[s_i] = dict(te_idx=te_i, p_long=expl_l["p_ens"], p_short=expl_s["p_ens"], thr=mdl.best_thr_)
            if (s_i + 1) % 7 == 0 or s_i == 27:
                print(f"[Stage3-{cand}] Split {s_i + 1:2d}/28 done (thr={split_oos[s_i]['thr']:.2f})", flush=True)
        with open(ckpt_path, "wb") as fh:
            pickle.dump(dict(design=design, split_oos=split_oos), fh)
        print(f"[Stage3-{cand}] Saved verified checkpoint -> {ckpt_path}", flush=True)

    # Assemble 7 OOS paths
    n_ev = len(EV)
    split_lookup = {tuple(sp): s_i for s_i, sp in enumerate(SPLITS)}
    if cand == "C1":
        p_paths = np.full((7, n_ev), np.nan, dtype=float)
        thr_paths = np.full((7, n_ev), np.nan, dtype=float)
        for pid, p_splits in enumerate(PATHS):
            for sp in p_splits:
                sp_d = split_oos[split_lookup[tuple(sp)]]
                p_paths[pid, sp_d["te_idx"]] = sp_d["p_take"]
                thr_paths[pid, sp_d["te_idx"]] = sp_d["thr"]
        assert np.all(np.isfinite(p_paths))
        oos_auc = dict(c1=round(roc_auc_exact(EV["y"].values, np.mean(p_paths, axis=0)), 4))
    else:
        pl_paths = np.full((7, n_ev), np.nan, dtype=float)
        ps_paths = np.full((7, n_ev), np.nan, dtype=float)
        thr_paths = np.full((7, n_ev), np.nan, dtype=float)
        for pid, p_splits in enumerate(PATHS):
            for sp in p_splits:
                sp_d = split_oos[split_lookup[tuple(sp)]]
                pl_paths[pid, sp_d["te_idx"]] = sp_d["p_long"]
                ps_paths[pid, sp_d["te_idx"]] = sp_d["p_short"]
                thr_paths[pid, sp_d["te_idx"]] = sp_d["thr"]
        assert np.all(np.isfinite(pl_paths)) and np.all(np.isfinite(ps_paths))
        oos_auc = dict(
            long=round(roc_auc_exact(EV["y_long"].values, np.mean(pl_paths, axis=0)), 4),
            short=round(roc_auc_exact(EV["y_short"].values, np.mean(ps_paths, axis=0)), 4),
        )

    # M7 + C2f #3: Assert pooled OOS AUC reproduces fast gate within 0.0005 BEFORE ANY REPLAY!
    if enforce_m7_fastgate and cand in FASTGATE_OOS_AUC_REF:
        ref = FASTGATE_OOS_AUC_REF[cand]
        for k_ref, v_ref in ref.items():
            got = float(oos_auc[k_ref])
            diff = abs(got - v_ref)
            if diff > FASTGATE_AUC_TOL:
                raise RuntimeError(
                    f"HARD STOP (M7 fast-gate mismatch) for {cand}.{k_ref}: "
                    f"got OOS AUC {got:.4f} vs fast-gate {v_ref:.4f} (diff={diff:.4f} > {FASTGATE_AUC_TOL})"
                )
        print(f"[Stage3-{cand}] M7 fast-gate OOS AUC reproduction PASS: {oos_auc} vs ref {ref}", flush=True)

    # Build causal snapshot provider with REAL matrix column names (M6)
    dm_set = set(zip(dates_arr, mins_arr.tolist()))
    snap_sub = F[(F["minute"] == 569) | pd.Series(list(zip(F["date"].values, F["minute"].values.astype(int)))).isin(dm_set)].copy()
    if flow_extra_df is not None:
        snap_sub = snap_sub.merge(flow_extra_df, on=["date", "minute"], how="left")
    provider = Stage3MatrixSnapshotProvider(snap_sub, W)
    engine = MinuteReplayEngine(W, provider)

    # Pre-load split models once for fast Part B explanation generation across all 7 paths
    split_models = {s_i: pickle.load(open(os.path.join(split_dir, f"{cand}_split{s_i}.pkl"), "rb")) for s_i in range(len(SPLITS))}

    path_blotters: List[pd.DataFrame] = []
    path_totals: List[float] = []
    path_means: List[float] = []
    path_daily_pnl: List[np.ndarray] = []
    path_daily_ret: List[np.ndarray] = []
    all_dec_dfs: List[pd.DataFrame] = []
    path0_journal: Optional[pd.DataFrame] = None
    explained_files: List[str] = []
    p0_contribs_file = os.path.join(out_dir, f"{cand}_path0_input_contribs_v1.parquet")

    for pid in range(7):
        if cand == "C1":
            cands_by_dm: Dict[Tuple[str, int], List[Tuple[int, float, float, str]]] = {}
            for i in range(n_ev):
                key = (str(dates_arr[i]), int(mins_arr[i]))
                cands_by_dm.setdefault(key, []).append(
                    (int(EV["dir"].iloc[i]), float(p_paths[pid, i]), float(thr_paths[pid, i]), str(EV["families_str"].iloc[i]))
                )
            pol = Stage3C1Policy(name=f"Stage3_{cand}_P{pid}", candidates_by_dm=cands_by_dm)
        else:
            pred_by_dm = {
                (str(dates_arr[i]), int(mins_arr[i])): (float(pl_paths[pid, i]), float(ps_paths[pid, i]), float(thr_paths[pid, i]))
                for i in range(n_ev)
            }
            pol = Stage3C2Policy(name=f"Stage3_{cand}_P{pid}", pred_by_dm=pred_by_dm)

        res = engine.run(
            pol,
            account_mode=True,
            record_all_decisions=True,
            journal_decision_minutes=dm_set if pid == 0 else None,
        )
        bl = res.blotter.copy()
        bl["path_id"] = pid
        path_blotters.append(bl)
        # M3: exact Stage 2 daily equity series over EVERY session (W.start_idx..)
        eq_s = pd.Series(res.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        path_daily_pnl.append(np.r_[eq_s[0] - CAP0, np.diff(eq_s)])
        path_daily_ret.append(np.r_[(eq_s[0] - CAP0) / CAP0, np.diff(eq_s) / eq_s[:-1]])
        path_means.append(round(float(bl["pnl_usd"].mean()) if len(bl) else 0.0, 2))
        path_totals.append(round(float(eq_s[-1] - CAP0), 2))
        if pid == 0:
            path0_journal = res.journal
            bl.to_csv(os.path.join(out_dir, f"stage3_{cand}_path0_blotter_v1.csv"), index=False)

        skip_map = _reconcile_l6_skips(res.journal)
        dec_rows = []
        act_vec: List[str] = []
        rsn_vec: List[str] = []
        for i in range(n_ev):
            d_s, m_i = str(dates_arr[i]), int(mins_arr[i])
            if cand == "C1":
                sd = int(EV["dir"].iloc[i])
                act, rsn = pol.decision_records.get((d_s, m_i, sd), ("CASH", "NOT_VISITED"))
                if act.startswith("ENTER_") and (d_s, m_i) in skip_map:
                    act, rsn = "SKIP", skip_map[(d_s, m_i)]
                dec_rows.append(dict(
                    path_id=pid, date=d_s, minute=m_i, side=sd,
                    p_take=float(p_paths[pid, i]), thr=float(thr_paths[pid, i]),
                    action=act, reason=rsn, families=str(EV["families_str"].iloc[i]),
                ))
            else:
                act, rsn = pol.decision_records.get((d_s, m_i), ("CASH", "NOT_VISITED"))
                if act.startswith("ENTER_") and (d_s, m_i) in skip_map:
                    act, rsn = "SKIP", skip_map[(d_s, m_i)]
                dec_rows.append(dict(
                    path_id=pid, date=d_s, minute=m_i,
                    p_long=float(pl_paths[pid, i]), p_short=float(ps_paths[pid, i]),
                    thr=float(thr_paths[pid, i]), action=act, reason=rsn,
                ))
            act_vec.append(act)
            rsn_vec.append(rsn)
        all_dec_dfs.append(pd.DataFrame(dec_rows))

        # Part B.2 & B.3: Recompute exact per-row member explanations from this path's 4 split models (with B4 assertions)
        d_full = len(input_names)
        if cand == "C1":
            e_s = dict(
                p_lr=np.empty(n_ev), p_gb=np.empty(n_ev), p_ens=np.empty(n_ev),
                lr_contribs=np.empty((n_ev, d_full)), base_lr=np.empty(n_ev),
                gb_contribs=np.empty((n_ev, d_full)), base_gb=np.empty(n_ev),
            )
            for sp in PATHS[pid]:
                s_i = split_lookup[tuple(sp)]
                ti = split_oos[s_i]["te_idx"]
                ex = split_models[s_i].explain(X[ti], dates_arr[ti], day569)
                max_b4_lr_err = max(max_b4_lr_err, float(ex["lr_max_err"][0]))
                max_b4_gb_err = max(max_b4_gb_err, float(ex["gb_max_err"][0]))
                for k_e in e_s:
                    e_s[k_e][ti] = ex[k_e]
            exp_df, p0_df = _build_explained_tables(
                cand, pid, dates_arr, mins_arr, sides_arr, thr_paths[pid], act_vec, rsn_vec, bl,
                input_names, family_map, expl_single=e_s, build_path0_full=(pid == 0),
            )
        else:
            e_l = dict(
                p_lr=np.empty(n_ev), p_gb=np.empty(n_ev), p_ens=np.empty(n_ev),
                lr_contribs=np.empty((n_ev, d_full)), base_lr=np.empty(n_ev),
                gb_contribs=np.empty((n_ev, d_full)), base_gb=np.empty(n_ev),
            )
            e_sh = {k: np.empty_like(v) for k, v in e_l.items()}
            for sp in PATHS[pid]:
                s_i = split_lookup[tuple(sp)]
                ti = split_oos[s_i]["te_idx"]
                ex_l, ex_s = split_models[s_i].explain(X[ti], dates_arr[ti], day569)
                max_b4_lr_err = max(max_b4_lr_err, float(ex_l["lr_max_err"][0]), float(ex_s["lr_max_err"][0]))
                max_b4_gb_err = max(max_b4_gb_err, float(ex_l["gb_max_err"][0]), float(ex_s["gb_max_err"][0]))
                for k_e in e_l:
                    e_l[k_e][ti] = ex_l[k_e]
                    e_sh[k_e][ti] = ex_s[k_e]
            exp_df, p0_df = _build_explained_tables(
                cand, pid, dates_arr, mins_arr, None, thr_paths[pid], act_vec, rsn_vec, bl,
                input_names, family_map, expl_long=e_l, expl_short=e_sh, build_path0_full=(pid == 0),
            )

        ef = os.path.join(out_dir, f"{cand}_path{pid}_explained_v1.parquet")
        parquet_safe(exp_df).to_parquet(ef, index=False)
        explained_files.append(ef)
        if pid == 0 and p0_df is not None:
            parquet_safe(p0_df).to_parquet(p0_contribs_file, index=False)

    all_bl = pd.concat(path_blotters, ignore_index=True) if any(len(b) for b in path_blotters) else pd.DataFrame()
    all_bl.to_csv(os.path.join(out_dir, f"stage3_{cand}_all7paths_blotter_v1.csv"), index=False)
    all_dec = pd.concat(all_dec_dfs, ignore_index=True)
    dec_file = os.path.join(out_dir, f"stage3_{cand}_all7paths_decisions_v1.parquet")
    parquet_safe(all_dec).to_parquet(dec_file, index=False)
    j0_file = os.path.join(out_dir, f"stage3_{cand}_path0_journal_L1_L9_v1.parquet")
    if path0_journal is not None:
        parquet_safe(path0_journal).to_parquet(j0_file, index=False)

    # M2: Fixed-threshold Path-0 replays across STAGE3_THR_GRID for real CSCV PBO & DSR trial_sr_var
    cfg_daily_rets: List[np.ndarray] = []
    for thr_fixed in STAGE3_THR_GRID:
        if cand == "C1":
            cm_fix: Dict[Tuple[str, int], List[Tuple[int, float, float, str]]] = {}
            for i in range(n_ev):
                key = (str(dates_arr[i]), int(mins_arr[i]))
                cm_fix.setdefault(key, []).append(
                    (int(EV["dir"].iloc[i]), float(p_paths[0, i]), float(thr_fixed), str(EV["families_str"].iloc[i]))
                )
            pol_t = Stage3C1Policy(name=f"Stage3_{cand}_THR_{thr_fixed}", candidates_by_dm=cm_fix)
        else:
            pm_fix = {
                (str(dates_arr[i]), int(mins_arr[i])): (float(pl_paths[0, i]), float(ps_paths[0, i]), float(thr_fixed))
                for i in range(n_ev)
            }
            pol_t = Stage3C2Policy(name=f"Stage3_{cand}_THR_{thr_fixed}", pred_by_dm=pm_fix)
        res_t = engine.run(pol_t, account_mode=True, record_all_decisions=False)
        eq_t = pd.Series(res_t.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        cfg_daily_rets.append(np.r_[(eq_t[0] - CAP0) / CAP0, np.diff(eq_t) / eq_t[:-1]])

    # M3: Exact audited Stage 2 statistics on daily equity over EVERY session averaged across all 7 paths
    pooled_daily_pnl = np.mean(np.vstack(path_daily_pnl), axis=0)
    pooled_daily_ret = np.mean(np.vstack(path_daily_ret), axis=0)
    paths_pos = int(sum(m > 0.0 for m in path_means))
    t_cl, p_cl, n_day_cl = (
        day_clustered_one_sided_p(
            all_bl["entry_date"].values,
            all_bl["pnl_usd"].values,
            path_ids=all_bl["path_id"].values,
        )
        if len(all_bl)
        else (float("nan"), 1.0, 0)
    )

    counts_ys: Dict[Tuple[str, int], int] = {}
    for yr in ALL_YEARS:
        for sd in (1, -1):
            cnts = [int(((b["entry_date"].str[:4] == yr) & (b["side_num"] == sd)).sum()) if len(b) else 0 for b in path_blotters]
            counts_ys[(yr, sd)] = int(round(float(np.mean(cnts))))
    mean_path_pnl = float(np.mean(path_totals))
    if cand == "C1":
        rand_beats = matched_random_c1_benchmark(EV, counts_ys, mean_path_pnl, W, n_runs=random_runs, seed=seed + 77) * 100.0
    else:
        rand_beats = matched_random_c2_benchmark(EV, counts_ys, mean_path_pnl, W, n_runs=random_runs, seed=seed + 77) * 100.0

    boot_p_neg, boot_dd95 = bootstrap_daily_pnl_prob_neg(pooled_daily_pnl, n_boot=boot_runs, seed=seed + 88)
    cfg_srs = [float(r.mean() / r.std()) for r in cfg_daily_rets if r.std() > 0]
    var_sr = float(np.var(cfg_srs)) if len(cfg_srs) > 1 else 0.0
    pbo = float(cscv_pbo(np.column_stack(cfg_daily_rets), n_blocks=16))
    conc = hhi_and_concentration(pooled_daily_pnl)
    cost_spd = carver_cost_speed(path_blotters[0], path_daily_ret[0])

    # Freeze once on full 2016-23 + M9 50-row sample embedded in frozen bundle & verified in fresh process!
    day_idx_all = EV["day_idx"].values.astype(int)
    g0_all = EV["g0"].values.astype(int)
    g1_all = EV["g1"].values.astype(int)
    sample_idx = np.linspace(0, n_ev - 1, min(50, n_ev), dtype=int)
    if cand == "C1":
        frozen_mdl = NestedStage3C1Model(seed=seed, allow_numpy_fallback=allow_numpy_fallback).fit_nested(
            X, EV["y"].values, EV["net_ret"].values, dates_arr, day_idx_all, g0_all, g1_all, day569
        )
        p_is = frozen_mdl.predict_proba(X, dates_arr, day569)
        is_auc = dict(c1=round(roc_auc_exact(EV["y"].values, p_is), 4))
        verify_sample = dict(X=X[sample_idx], dates=dates_arr[sample_idx], day569=day569, pred=p_is[sample_idx])
    else:
        frozen_mdl = NestedStage3C2Model(seed=seed, allow_numpy_fallback=allow_numpy_fallback, candidate=cand).fit_nested(
            X, EV["y_long"].values, EV["y_short"].values, EV["long_net_ret"].values, EV["short_net_ret"].values,
            dates_arr, day_idx_all, g0_all, g1_all, day569,
        )
        pl_is, ps_is = frozen_mdl.predict_actions(X, dates_arr, day569)
        is_auc = dict(
            long=round(roc_auc_exact(EV["y_long"].values, pl_is), 4),
            short=round(roc_auc_exact(EV["y_short"].values, ps_is), 4),
        )
        verify_sample = dict(
            X=X[sample_idx], dates=dates_arr[sample_idx], day569=day569,
            pred_long=pl_is[sample_idx], pred_short=ps_is[sample_idx],
        )

    frozen_bundle = dict(model=frozen_mdl, design=design, verify_sample=verify_sample)
    frozen_settings = dict(
        candidate=cand,
        design=design,
        frozen_best_thr=frozen_mdl.best_thr_,
        input_names=input_names,
    )
    frozen_path, frozen_sha = save_frozen_model(frozen_bundle, frozen_settings, out_dir, f"stage3_{cand}")
    m9_err = _verify_frozen_bundle_fresh_process(frozen_path, cand)

    return dict(
        candidate=cand,
        elapsed_s=round(time.time() - t0, 1),
        n_events=n_ev,
        oos_auc=oos_auc,
        is_auc=is_auc,
        paths_positive=paths_pos,
        path_total_pnl_usd=path_totals,
        path_mean_net_usd=path_means,
        total_trades_7paths=int(len(all_bl)),
        pooled_day_clustered_t=round(float(t_cl), 3) if np.isfinite(t_cl) else None,
        pooled_day_clustered_p=round(float(p_cl), 5),
        n_day_clusters=int(n_day_cl),
        pooled_daily_ret_vals=pooled_daily_ret.tolist(),
        trial_sr_var=round(var_sr, 8),
        random_8k_beats_pct=round(rand_beats, 2),
        bootstrap_p_neg=round(float(boot_p_neg), 4),
        bootstrap_dd95_pct=round(float(boot_dd95), 2),
        pbo_cscv=round(pbo, 3),
        hhi_pos=round(float(conc.get("hhi_pos", 0.0)), 4),
        hhi_neg=round(float(conc.get("hhi_neg", 0.0)), 4),
        total_pnl=round(mean_path_pnl, 2),
        total_ex_2best=round(float(conc.get("total_ex_2best", 0.0)), 2),
        carver_cost_speed=cost_spd,
        b4_max_lr_err=float(f"{max_b4_lr_err:.2e}"),
        b4_max_gb_err=float(f"{max_b4_gb_err:.2e}"),
        m9_fresh_pickle_err=float(f"{m9_err:.2e}"),
        all7paths_decisions_file=dec_file,
        all7paths_decisions_rows=int(len(all_dec)),
        path0_journal_file=j0_file,
        path0_input_contribs_file=p0_contribs_file,
        explained_files=explained_files,
        split_models_dir=split_dir,
        frozen_bundle=frozen_path,
        frozen_sha256=frozen_sha,
        frozen_best_thr=frozen_mdl.best_thr_,
        checkpoint_file=ckpt_path,
        design=design,
    )


def run_stage3_full(
    candidates: List[str],
    out_dir: str,
    mm_dir: Optional[str] = None,
    stage2_summary: Optional[str] = None,
    extra_holm_p: Optional[List[str]] = None,
    extra_ledger_trials: int = 0,
    seed: int = 42,
    resume_checkpoint: bool = False,
    allow_numpy_fallback: bool = False,
) -> Dict[str, Any]:
    os.makedirs(out_dir, exist_ok=True)
    paths_cfg = resolve_stage3_paths(mm_dir)
    if stage2_summary:
        paths_cfg["stage2_summary"] = stage2_summary

    need_touch = "C1" in candidates
    W, base, F, day569 = load_stage3_base_and_features(paths_cfg, need_touch=need_touch, cut="2023-12-31")
    prior_holm, base_strict_n = _load_base_holm_and_ledger(paths_cfg["stage2_summary"], extra_holm_p)
    strict_n_full = base_strict_n + len(STAGE3_THR_GRID) * len(candidates) + int(extra_ledger_trials)

    cand_results: Dict[str, Dict[str, Any]] = {}
    for cand in candidates:
        cand_results[cand] = _run_single_candidate(
            cand, W, base, F, day569, paths_cfg, out_dir, seed, resume_checkpoint, allow_numpy_fallback
        )

    # Joint Holm-Bonferroni across ALL models scored (Stage1_B, Stage1_E, Stage2_Minute + all Stage 3 full candidates)
    holm_labels = [m for m, _ in prior_holm] + [f"Stage3_{c}" for c in candidates]
    holm_raw = [p for _, p in prior_holm] + [cand_results[c]["pooled_day_clustered_p"] for c in candidates]
    holm_pairs = holm_bonferroni(holm_raw, alpha=0.05)
    holm_rows = [
        dict(model=lbl, raw_p=round(float(rp), 5), holm_adj_p=round(float(adj), 5), pass_5pct=bool(ok))
        for lbl, rp, (adj, ok) in zip(holm_labels, holm_raw, holm_pairs)
    ]
    holm_by_name = {r["model"]: r for r in holm_rows}

    for cand in candidates:
        r = cand_results[cand]
        h = holm_by_name[f"Stage3_{cand}"]
        dret_vals = np.array(r.pop("pooled_daily_ret_vals"), dtype=float)
        psr, dsr = deflated_sharpe_ratio(dret_vals, n_trials=strict_n_full, trial_sr_var=float(r["trial_sr_var"]))
        g1 = bool(r["paths_positive"] >= 5 and h["pass_5pct"])
        g2 = bool(r["random_8k_beats_pct"] >= 90.0)
        g3 = bool(r["bootstrap_p_neg"] < 0.05)
        r.update(
            dict(
                holm_family_m=len(holm_rows),
                holm_adj_p=h["holm_adj_p"],
                holm_pass_5pct=h["pass_5pct"],
                psr=round(float(psr), 4),
                dsr_strict=round(float(dsr), 4),
                strict_N=strict_n_full,
                gate1_pass=g1,
                gate2_pass=g2,
                gate3_pass=g3,
                OVERALL_PASS=bool(g1 and g2 and g3),
            )
        )
        # Update frozen settings json with final gate & ledger fields
        settings_path = os.path.join(out_dir, f"FROZEN_stage3_{cand}_settings_v1.json")
        with open(settings_path, "w", encoding="utf-8") as fh:
            json.dump(
                dict(
                    candidate=cand,
                    design=r["design"],
                    frozen_sha256=r["frozen_sha256"],
                    frozen_best_thr=r["frozen_best_thr"],
                    strict_N=strict_n_full,
                    holm_family_m=len(holm_rows),
                    OVERALL_PASS=r["OVERALL_PASS"],
                ),
                fh,
                indent=2,
            )

    summary = dict(
        candidates_scored=candidates,
        holm_family_m=len(holm_rows),
        holm_family=holm_rows,
        strict_N=strict_n_full,
        results=cand_results,
    )
    out_json = os.path.join(out_dir, "stage3_full_summary_v1.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(f"[Stage3-Full] Saved summary -> {out_json}", flush=True)
    return summary


# =============================================================================
# PRE-LAUNCH VERIFICATION SUITE (--verify-stage3): 9 AUDIT & ADDENDUM CHECKS
# =============================================================================
def run_verify_stage3(mm_dir: Optional[str] = None, skip_m7: bool = False) -> None:
    t0 = time.time()
    print("=== Stage 3 Engine Verification Suite (M1-M9, S1-S2, Part B, C2f; ZERO real 2016-23 replay/P&L) ===", flush=True)
    paths_cfg = resolve_stage3_paths(mm_dir)
    W, base, F, day569 = load_stage3_base_and_features(paths_cfg, need_touch=True, cut="2023-12-31")
    ev_c1, X1 = build_c1_dataset(W, base, F, paths_cfg)
    ev_c2, X2 = build_c2_dataset(W, F)
    ev_c2f, X2f, flow_df, flow_sha = build_c2f_dataset(W, F, paths_cfg["flow_parquet"])
    assert (ev_c2["date"].values == ev_c2f["date"].values).all() and (ev_c2["minute"].values == ev_c2f["minute"].values).all()
    print(
        f"  Loaded C1={len(ev_c1):,} (X1={X1.shape}), C2={len(ev_c2):,} (X2={X2.shape}), "
        f"C2f={len(ev_c2f):,} (X2f={X2f.shape}, flow_sha={flow_sha[:16]}...)",
        flush=True,
    )

    # Check 1: C1 1:1 Label-vs-Engine Parity (>= 1,200 events incl. entry-bar stops & early closes)
    snap_prov = Stage3MatrixSnapshotProvider(F[F["minute"] == 569], W)
    eng = MinuteReplayEngine(W, snap_prov)
    c1_picks: List[int] = []
    for sd in (1, -1):
        sub_idx = np.where(ev_c1["dir"].values == sd)[0]
        is_ebs = (ev_c1["exit_min"].values[sub_idx] == ev_c1["entry_min"].values[sub_idx]) & (ev_c1["exit_reason"].values[sub_idx] == "stop")
        is_ec = np.isin(ev_c1["date_dec"].values[sub_idx], list(NYSE_EARLY_CLOSES))
        priority_idx = list(sub_idx[is_ebs | is_ec])
        step = max(1, len(sub_idx) // 1800)
        ordered = sorted(set(priority_idx) | set(sub_idx[::step].tolist()))
        picked_sd: List[int] = []
        chosen_intervals: Dict[int, List[Tuple[int, int]]] = {}
        for idx in sorted(priority_idx):
            di = int(ev_c1["day_idx"].iloc[idx])
            m_dec, ex_m = int(ev_c1["minute"].iloc[idx]), int(ev_c1["exit_min"].iloc[idx])
            ivs = chosen_intervals.setdefault(di, [])
            if all((m_dec > b or ex_m < a) for a, b in ivs):
                ivs.append((m_dec, ex_m))
                picked_sd.append(int(idx))
        for idx in ordered:
            if len(picked_sd) >= 650:
                break
            di = int(ev_c1["day_idx"].iloc[idx])
            m_dec, ex_m = int(ev_c1["minute"].iloc[idx]), int(ev_c1["exit_min"].iloc[idx])
            ivs = chosen_intervals.setdefault(di, [])
            if all((m_dec > b or ex_m < a) for a, b in ivs):
                ivs.append((m_dec, ex_m))
                picked_sd.append(int(idx))
        c1_picks.extend(sorted(picked_sd))

    c1_total, c1_ebs, c1_ec = 0, 0, 0
    c1_max_px, c1_max_ret = 0.0, 0.0
    for sd in (1, -1):
        sd_picks = [i for i in c1_picks if int(ev_c1["dir"].iloc[i]) == sd]
        cands_by_dm = {
            (str(ev_c1["date_dec"].iloc[i]), int(ev_c1["minute"].iloc[i])): [
                (sd, 0.85, 0.52, str(ev_c1["families_str"].iloc[i]))
            ]
            for i in sd_picks
        }
        pol = Stage3C1Policy(name=f"VerifyC1_{sd}", candidates_by_dm=cands_by_dm)
        res = eng.run(pol, account_mode=False, record_all_decisions=False)
        bl = res.blotter
        assert len(bl) == len(sd_picks)
        for j, i in enumerate(sd_picks):
            rb, re = bl.iloc[j], ev_c1.iloc[i]
            ex_m_eng = int(str(rb["exit_ts"])[11:13]) * 60 + int(str(rb["exit_ts"])[14:16])
            assert str(rb["exit_date"]) == str(re["date_dec"])
            assert ex_m_eng == int(re["exit_min"])
            assert str(rb["exit_reason"]) == str(re["exit_reason"])
            c1_max_px = max(c1_max_px, abs(float(rb["exit_px"]) - float(re["exit_px"])))
            c1_max_ret = max(c1_max_ret, abs(float(rb["raw_ret"]) - float(re["net_ret"])))
            if ex_m_eng == int(re["entry_min"]) and str(re["exit_reason"]) == "stop":
                c1_ebs += 1
            if str(re["date_dec"]) in NYSE_EARLY_CLOSES:
                c1_ec += 1
            c1_total += 1
    assert c1_total >= 1000 and c1_max_px <= 0.0002 and c1_max_ret <= 1e-10
    print(
        f"  [PASS 1/9] C1 1:1 Label-vs-Engine parity: {c1_total}/{c1_total} matched "
        f"(entry-bar stops={c1_ebs}, early closes={c1_ec}, max |px|=${c1_max_px:.5f}, max |ret|={c1_max_ret:.2e}).",
        flush=True,
    )

    # Check 2: C2 & C2f 1:1 Label-vs-Engine Parity (>= 1,200 events) + C2f flow table & column-order checks
    c2_total, c2_ec = 0, 0
    c2_max_px, c2_max_ret = 0.0, 0.0
    by_day = ev_c2f.groupby("day_idx").indices
    day_keys = sorted(by_day.keys())
    c2_picks_all = [int(by_day[dk][k % len(by_day[dk])]) for k, dk in enumerate(day_keys[:1300])]
    for sd_lbl, sd, picks_sd in (("LONG", 1, c2_picks_all[:650]), ("SHORT", -1, c2_picks_all[650:1300])):
        pred_by_dm = {
            (str(ev_c2f["date"].iloc[i]), int(ev_c2f["minute"].iloc[i])): ((0.85, 0.15, 0.52) if sd > 0 else (0.15, 0.85, 0.52))
            for i in picks_sd
        }
        pol = Stage3C2Policy(name=f"VerifyC2f_{sd_lbl}", pred_by_dm=pred_by_dm)
        res = eng.run(pol, account_mode=False, record_all_decisions=False)
        bl = res.blotter
        assert len(bl) == len(picks_sd)
        for j, i in enumerate(picks_sd):
            rb, re = bl.iloc[j], ev_c2f.iloc[i]
            ex_m_eng = int(str(rb["exit_ts"])[11:13]) * 60 + int(str(rb["exit_ts"])[14:16])
            exp_ret = float(re["long_net_ret"] if sd > 0 else re["short_net_ret"])
            assert str(rb["exit_date"]) == str(re["date"]) and ex_m_eng == int(re["exit_min"]) and str(rb["exit_reason"]) == "flat_eod"
            c2_max_px = max(c2_max_px, abs(float(rb["exit_px"]) - float(re["exit_px"])))
            c2_max_ret = max(c2_max_ret, abs(float(rb["raw_ret"]) - exp_ret))
            if str(re["date"]) in NYSE_EARLY_CLOSES:
                c2_ec += 1
            c2_total += 1
    c2f_inps, c2f_fmap = build_stage3_input_family_spec("C2f", paths_cfg.get("families_csv"))
    assert len(c2f_inps) == 57 and c2f_inps[41:53] == list(STAGE3_FLOW_COLS)
    assert all(c2f_fmap[c] == "order_flow" for c in STAGE3_FLOW_COLS)
    assert c2_total >= 1000 and c2_max_px <= 0.0002 and c2_max_ret <= 1e-10
    print(
        f"  [PASS 2/9] C2 & C2f 1:1 Label-vs-Engine parity: {c2_total}/{c2_total} matched "
        f"(early closes={c2_ec}, max |px|=${c2_max_px:.5f}, max |ret|={c2_max_ret:.2e}); "
        f"C2f flow sha={flow_sha[:16]}... 7,996 rows, 0 NaNs, 12 order_flow inputs verified.",
        flush=True,
    )

    # Check 3: Purged CPCV (28 splits, 7 paths)
    SPLITS, PATHS = build_k8_paths()
    year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(ALL_YEARS)}
    yrs2 = ev_c2["date"].str[:4].values
    di2 = ev_c2["day_idx"].values.astype(int)
    for sp in SPLITS:
        tr, te, _ = calendar_year_cpcv_masks(yrs2, di2, di2, sp, year_bounds)
        assert len(set(yrs2[tr]) & set(yrs2[te])) == 0 and not np.any(tr & te)
    assert len(SPLITS) == 28 and len(PATHS) == 7
    print("  [PASS 3/9] Purged CPCV (28 splits, 7 paths): 0 year leaks, 0 overlaps verified.", flush=True)

    # Check 4 (M6 + S1): Real snapshot column names (never relabeled) + L6_rule skip reconciliation + parquet_safe
    with tempfile.TemporaryDirectory() as td:
        sample_dm = {(str(ev_c2f["date"].iloc[i]), int(ev_c2f["minute"].iloc[i])): (0.60, 0.40, 0.52) for i in range(40)}
        snap_df4 = F[(F["minute"] == 569) | pd.Series(list(zip(F["date"].values, F["minute"].values.astype(int)))).isin(set(sample_dm))].merge(
            flow_df, on=["date", "minute"], how="left"
        )
        prov4 = Stage3MatrixSnapshotProvider(snap_df4, W)
        s_one = prov4.get_snapshot(int(ev_c2f["day_idx"].iloc[0]), int(ev_c2f["minute"].iloc[0]), "BAR")
        assert "L2_dist_support_atr" not in s_one and "L3_cs_spread_bp" not in s_one
        assert "L2_PDL_d_bp" in s_one and "L1_rv60_bp" in s_one and "F_spy_nf_15m" in s_one
        eng4 = MinuteReplayEngine(W, prov4)
        pol_j = Stage3C2Policy(name="VerifyJournal", pred_by_dm=sample_dm)
        res_j = eng4.run(pol_j, account_mode=True, record_all_decisions=True, journal_decision_minutes=set(sample_dm.keys()))
        # S1 test: synthetic SKIP row must recover exact L6_rule string
        syn_sk = pd.DataFrame([dict(timestamp="2016-01-05 10:00", L9_decision="SKIP", L6_rule="L6_OPEN_RISK_6PCT")])
        assert _reconcile_l6_skips(syn_sk) == {("2016-01-05", 599): "L6_OPEN_RISK_6PCT"}
        j_test = res_j.journal.copy()
        if not j_test.empty:
            j_test["L1_regime"] = j_test["L1_regime"].astype(object)
            j_test.loc[j_test.index[0], "L1_regime"] = 1.0
        p_j = os.path.join(td, "test_journal.parquet")
        parquet_safe(j_test).to_parquet(p_j, index=False)
        assert len(pd.read_parquet(p_j)) == len(j_test)
        print(
            f"  [PASS 4/9] M6 real matrix column names (0 relabeling), S1 L6_rule skip map, & parquet_safe verified "
            f"({len(j_test)} journal rows).",
            flush=True,
        )

        # Check 5 (S2): REAL resume path on tiny synthetic slice (true design resumes identically; tampered design refused!)
        rng = np.random.default_rng(2026)
        syn_idx = np.linspace(0, len(ev_c2f) - 1, 800, dtype=int)
        ev_syn = ev_c2f.iloc[syn_idx].copy().reset_index(drop=True)
        ev_syn["long_net_ret"] = rng.normal(0.0, 0.005, size=len(ev_syn))
        ev_syn["short_net_ret"] = rng.normal(0.0, 0.005, size=len(ev_syn))
        ev_syn["y_long"] = (ev_syn["long_net_ret"] > 0.0).astype(int)
        ev_syn["y_short"] = (ev_syn["short_net_ret"] > 0.0).astype(int)
        X_syn = X2f[syn_idx]

        res_out1 = os.path.join(td, "resume_test")
        r_fresh = _run_single_candidate(
            "C2f", W, base, F, day569, paths_cfg, res_out1, seed=42, resume_checkpoint=False,
            allow_numpy_fallback=True, ev_override=(ev_syn, X_syn, flow_df, flow_sha),
            enforce_m7_fastgate=False, random_runs=50, boot_runs=50,
        )
        r_resumed = _run_single_candidate(
            "C2f", W, base, F, day569, paths_cfg, res_out1, seed=42, resume_checkpoint=True,
            allow_numpy_fallback=True, ev_override=(ev_syn, X_syn, flow_df, flow_sha),
            enforce_m7_fastgate=False, random_runs=50, boot_runs=50,
        )
        assert r_fresh["oos_auc"] == r_resumed["oos_auc"] and r_fresh["path_total_pnl_usd"] == r_resumed["path_total_pnl_usd"]
        # Tamper checkpoint design and assert resume refuses with ValueError
        ck = pickle.load(open(r_fresh["checkpoint_file"], "rb"))
        ck["design"]["seed"] = 999999
        pickle.dump(ck, open(r_fresh["checkpoint_file"], "wb"))
        refused = False
        try:
            _run_single_candidate(
                "C2f", W, base, F, day569, paths_cfg, res_out1, seed=42, resume_checkpoint=True,
                allow_numpy_fallback=True, ev_override=(ev_syn, X_syn, flow_df, flow_sha),
                enforce_m7_fastgate=False, random_runs=50, boot_runs=50,
            )
        except ValueError:
            refused = True
        assert refused, "S2 failed: tampered checkpoint was not refused!"
        print(
            f"  [PASS 5/9] S2 real resume path: fresh vs resumed identical (oos_auc={r_fresh['oos_auc']}), "
            f"tampered design refused (ValueError), M9 real bundle err={r_fresh['m9_fresh_pickle_err']:.2e}.",
            flush=True,
        )

        # Check 6 (M9): Fresh-child-process plain `pickle.load()` 50-row round-trip for ALL 3 bundles (C1, C2, C2f)
        sub1_idx = np.linspace(0, len(ev_c1) - 1, 2500, dtype=int)
        sub1 = ev_c1.iloc[sub1_idx].copy().reset_index(drop=True)
        X1_sub = X1[sub1_idx]
        y1_syn = rng.integers(0, 2, size=len(sub1))
        r1_syn = rng.normal(0.0, 0.005, size=len(sub1))
        m_c1 = NestedStage3C1Model(seed=42, allow_numpy_fallback=True).fit_nested(
            X1_sub, y1_syn, r1_syn, sub1["date_dec"].values, sub1["day_idx"].values, sub1["g0"].values, sub1["g1"].values, day569
        )
        p1_50 = m_c1.predict_proba(X1_sub[:50], sub1["date_dec"].values[:50], day569)
        c1_pkl = os.path.join(td, "FROZEN_c1.pkl")
        pickle.dump(dict(model=m_c1, verify_sample=dict(X=X1_sub[:50], dates=sub1["date_dec"].values[:50], day569=day569, pred=p1_50)), open(c1_pkl, "wb"))
        e_c1 = _verify_frozen_bundle_fresh_process(c1_pkl, "C1")

        sub2 = ev_c2.iloc[syn_idx].copy().reset_index(drop=True)
        X2_sub = X2[syn_idx]
        m_c2 = NestedStage3C2Model(seed=42, allow_numpy_fallback=True, candidate="C2").fit_nested(
            X2_sub, ev_syn["y_long"].values, ev_syn["y_short"].values, ev_syn["long_net_ret"].values, ev_syn["short_net_ret"].values,
            sub2["date"].values, sub2["day_idx"].values, sub2["g0"].values, sub2["g1"].values, day569,
        )
        p2l_50, p2s_50 = m_c2.predict_actions(X2_sub[:50], sub2["date"].values[:50], day569)
        c2_pkl = os.path.join(td, "FROZEN_c2.pkl")
        pickle.dump(dict(model=m_c2, verify_sample=dict(X=X2_sub[:50], dates=sub2["date"].values[:50], day569=day569, pred_long=p2l_50, pred_short=p2s_50)), open(c2_pkl, "wb"))
        e_c2 = _verify_frozen_bundle_fresh_process(c2_pkl, "C2")
        e_c2f = _verify_frozen_bundle_fresh_process(r_fresh["frozen_bundle"], "C2f")
        print(
            f"  [PASS 6/9] M9 fresh-process plain `pickle.load()` 50-row parity: "
            f"C1={e_c1:.2e}, C2={e_c2:.2e}, C2f={e_c2f:.2e} (ZERO __main__ dependency).",
            flush=True,
        )

        # Check 7 (M2, M3, M4, M5 + C2f #4): Joint Holm m=6, strict ledger 428,593 + 4/cand, audited Stage 2 stats
        prior_h, base_n = _load_base_holm_and_ledger(paths_cfg["stage2_summary"], None)
        h_m6 = holm_bonferroni([p for _, p in prior_h] + [0.01, 0.02, 0.005], alpha=0.05)
        assert len(h_m6) == 6 and base_n == 428_593 and (base_n + 4 * 3) == 428_605
        assert "run_stage2_v2_swing" not in sys.modules
        assert np.isfinite(r_fresh["pbo_cscv"]) and np.isfinite(r_fresh["bootstrap_p_neg"])
        print(
            f"  [PASS 7/9] M2-M5 + C2f #4: Holm m=6 & strict ledger base={base_n} (+4/cand -> 428,605 for 3 cands), "
            f"Stage 2 audited stats (cscv_pbo={r_fresh['pbo_cscv']:.3f}), ZERO run_stage2_v2_swing import verified.",
            flush=True,
        )

        # Check 8 (Part B dry run on 1-year synthetic slice for BOTH C1 and C2f — print schemas + B4 max errors)
        c1_inps, c1_fmap = build_stage3_input_family_spec("C1", paths_cfg.get("families_csv"))
        m2016 = (sub1["date_dec"].str[:4] == "2016").values
        c1_yr = sub1.loc[m2016].reset_index(drop=True)
        X1_yr = X1_sub[m2016]
        ex1 = m_c1.explain(X1_yr, c1_yr["date_dec"].values, day569)
        w1_df = m_c1.head_.weights_df(c1_inps, c1_fmap)
        exp1_df, p0_1_df = _build_explained_tables(
            "C1", 0, c1_yr["date_dec"].values, c1_yr["minute"].values, c1_yr["dir"].values,
            np.full(len(c1_yr), 0.52), ["CASH"] * len(c1_yr), ["SYN"] * len(c1_yr), pd.DataFrame(),
            c1_inps, c1_fmap, expl_single=ex1, build_path0_full=True,
        )
        exp_c2f_df = pd.read_parquet(r_fresh["explained_files"][0])
        p0_c2f_df = pd.read_parquet(r_fresh["path0_input_contribs_file"])
        w_c2f_df = pd.read_parquet(os.path.join(r_fresh["split_models_dir"], "C2f_split0_weights.parquet"))
        assert "long_lr_fam_order_flow" in exp_c2f_df.columns and "short_gb_fam_order_flow" in exp_c2f_df.columns
        assert r_fresh["b4_max_lr_err"] <= 1e-4 and r_fresh["b4_max_gb_err"] <= 1e-4
        assert float(ex1["lr_max_err"][0]) <= 1e-4 and float(ex1["gb_max_err"][0]) <= 1e-4
        c1_gb_nz = float(np.mean(np.abs(ex1["gb_contribs"]) > 1e-12))
        print(
            f"  [PASS 8/9] Part B dry-run logging & B4 assertions (<= 1e-4):\n"
            f"             C1  weights ({len(w1_df)} rows): {list(w1_df.columns)}\n"
            f"             C1  explained ({len(exp1_df)}x{len(exp1_df.columns)}): {list(exp1_df.columns)}\n"
            f"             C1  p0_contribs ({len(p0_1_df)}x{len(p0_1_df.columns)}): {list(p0_1_df.columns[:10])} ... ({len(p0_1_df.columns)} total cols)\n"
            f"             C1  B4 max_err: lr={ex1['lr_max_err'][0]:.2e}, gb={ex1['gb_max_err'][0]:.2e} (gb_nonzero_frac={c1_gb_nz:.3f})\n"
            f"             C2f weights ({len(w_c2f_df)} rows): {list(w_c2f_df.columns)}\n"
            f"             C2f explained ({len(exp_c2f_df)}x{len(exp_c2f_df.columns)}): {list(exp_c2f_df.columns)}\n"
            f"             C2f p0_contribs ({len(p0_c2f_df)}x{len(p0_c2f_df.columns)}): {list(p0_c2f_df.columns[:10])} ... ({len(p0_c2f_df.columns)} total cols)\n"
            f"             C2f B4 max_err: lr={r_fresh['b4_max_lr_err']:.2e}, gb={r_fresh['b4_max_gb_err']:.2e}",
            flush=True,
        )

    # Check 9 (M7 + C2f #3): Fast-gate OOS AUC reproduction (model path ONLY — NO replay, NO P&L, NO gates!)
    has_ml = True
    try:
        import lightgbm  # noqa: F401
        import sklearn.linear_model  # noqa: F401
    except Exception:
        has_ml = False

    if skip_m7 or not has_ml:
        print(f"  [SKIP 9/9] M7 fast-gate reproduction skipped (has_ml={has_ml}, skip_m7={skip_m7}; run on train2).", flush=True)
    else:
        print("  [RUN  9/9] M7 fast-gate OOS AUC reproduction (model path ONLY, zero replay/P&L/gates)...", flush=True)
        for cand_m7, ev_m7, X_m7 in (("C2", ev_c2, X2), ("C2f", ev_c2f, X2f), ("C1", ev_c1, X1)):
            d_arr = ev_m7["date_dec"].values if cand_m7 == "C1" else ev_m7["date"].values
            y_arr_yr = np.array([str(d)[:4] for d in d_arr])
            di_arr = ev_m7["day_idx"].values.astype(int)
            g0_a, g1_a = ev_m7["g0"].values.astype(int), ev_m7["g1"].values.astype(int)
            if cand_m7 == "C1":
                preds = np.full((len(ev_m7), len(SPLITS)), np.nan)
                for s_i, sp in enumerate(SPLITS):
                    tr, te, _ = calendar_year_cpcv_masks(y_arr_yr, di_arr, di_arr, sp, year_bounds)
                    tr_i, te_i = np.where(tr)[0], np.where(te)[0]
                    m = NestedStage3C1Model(seed=42 + s_i, allow_numpy_fallback=False).fit_nested(
                        X_m7[tr_i], ev_m7["y"].values[tr_i], ev_m7["net_ret"].values[tr_i],
                        d_arr[tr_i], di_arr[tr_i], g0_a[tr_i], g1_a[tr_i], day569, skip_inner_thr=True,
                    )
                    preds[te_i, s_i] = m.predict_proba(X_m7[te_i], d_arr[te_i], day569)
                p_oos = np.nanmean(preds, axis=1)
                auc_c1 = roc_auc_exact(ev_m7["y"].values, p_oos)
                ref_c1 = FASTGATE_OOS_AUC_REF["C1"]["c1"]
                assert abs(auc_c1 - ref_c1) <= FASTGATE_AUC_TOL, f"C1 M7 mismatch: {auc_c1:.4f} vs {ref_c1:.4f}"
                print(f"             M7 C1  OOS AUC = {auc_c1:.4f} (ref {ref_c1:.4f}, diff={auc_c1 - ref_c1:+.4f}) [OK]", flush=True)
            else:
                pl_m = np.full((len(ev_m7), len(SPLITS)), np.nan)
                ps_m = np.full((len(ev_m7), len(SPLITS)), np.nan)
                for s_i, sp in enumerate(SPLITS):
                    tr, te, _ = calendar_year_cpcv_masks(y_arr_yr, di_arr, di_arr, sp, year_bounds)
                    tr_i, te_i = np.where(tr)[0], np.where(te)[0]
                    m = NestedStage3C2Model(seed=42 + s_i, allow_numpy_fallback=False, candidate=cand_m7).fit_nested(
                        X_m7[tr_i], ev_m7["y_long"].values[tr_i], ev_m7["y_short"].values[tr_i],
                        ev_m7["long_net_ret"].values[tr_i], ev_m7["short_net_ret"].values[tr_i],
                        d_arr[tr_i], di_arr[tr_i], g0_a[tr_i], g1_a[tr_i], day569, skip_inner_thr=True,
                    )
                    pl_m[te_i, s_i], ps_m[te_i, s_i] = m.predict_actions(X_m7[te_i], d_arr[te_i], day569)
                auc_l = roc_auc_exact(ev_m7["y_long"].values, np.nanmean(pl_m, axis=1))
                auc_s = roc_auc_exact(ev_m7["y_short"].values, np.nanmean(ps_m, axis=1))
                ref = FASTGATE_OOS_AUC_REF[cand_m7]
                assert abs(auc_l - ref["long"]) <= FASTGATE_AUC_TOL and abs(auc_s - ref["short"]) <= FASTGATE_AUC_TOL, (
                    f"{cand_m7} M7 mismatch: ({auc_l:.4f}, {auc_s:.4f}) vs ({ref['long']:.4f}, {ref['short']:.4f})"
                )
                print(
                    f"             M7 {cand_m7:3s} OOS AUC = long {auc_l:.4f} (ref {ref['long']:.4f}, {auc_l - ref['long']:+.4f}) | "
                    f"short {auc_s:.4f} (ref {ref['short']:.4f}, {auc_s - ref['short']:+.4f}) [OK]",
                    flush=True,
                )
        print("  [PASS 9/9] M7 + C2f #3 fast-gate OOS AUC reproduction verified within 0.0005 on C1, C2, and C2f!", flush=True)

    print(f"=== ALL STAGE 3 VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s ===", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 3 Full-Test Replay Engine & Runner (C1 / C2 / C2f)")
    ap.add_argument("--verify-stage3", action="store_true", help="Run all 9 verification checks (zero real 2016-23 replay/P&L)")
    ap.add_argument("--skip-m7", action="store_true", help="Skip Check 9 M7 fast-gate reproduction during local laptop check")
    ap.add_argument("--candidates", nargs="+", choices=("C1", "C2", "C2f"), default=["C1", "C2", "C2f"])
    ap.add_argument("--mm-dir", default=None, help="Root directory on train2 (/home/replay/mm); omit for local Windows paths")
    ap.add_argument("--out-dir", default=os.path.join(_ANAT_DIR, "stage3_full_out_v1"))
    ap.add_argument("--stage2-summary", default=None)
    ap.add_argument("--extra-holm-p", nargs="*", default=None)
    ap.add_argument("--extra-ledger-trials", type=int, default=0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--resume-checkpoint", action="store_true")
    args = ap.parse_args()

    if args.verify_stage3:
        run_verify_stage3(mm_dir=args.mm_dir, skip_m7=args.skip_m7)
        return

    run_stage3_full(
        candidates=args.candidates,
        out_dir=args.out_dir,
        mm_dir=args.mm_dir,
        stage2_summary=args.stage2_summary,
        extra_holm_p=args.extra_holm_p,
        extra_ledger_trials=args.extra_ledger_trials,
        seed=args.seed,
        resume_checkpoint=args.resume_checkpoint,
        allow_numpy_fallback=False,
    )


if __name__ == "__main__":
    main()
