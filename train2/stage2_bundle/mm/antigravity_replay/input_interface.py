"""Pluggable minute input matrix interface (Layers 1-4 + PRIOR_*).

Matches Claude's upcoming parquet interface:
  keyed by (date, minute), column groups L1_*, L2_*, L3_*, L4_*, PRIOR_*,
  each column paired with a 'known_at' rule so the engine can audit/enforce causality.

Also provides CalibrationFeatureProvider for exact Playbook B and Playbook E calibration.
"""
from __future__ import annotations

import os
import sys
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

# Read-only import of frozen Layer 1 & AFML bar helper from parent anatomy directory
_ANATOMY_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from context_lib import layer1  # noqa: E402
from a100_features_v2 import afml_bar  # noqa: E402
from antigravity_replay.market_data import MarketWorld, _shift  # noqa: E402

LAB = {1: "UP", -1: "DOWN", 0: "SHAKING"}


class MinuteInputProvider(ABC):
    """Interface for feeding strictly causal Layer 1-4 + PRIOR_* snapshots to the engine."""

    @abstractmethod
    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        """Return causal L1_*, L2_*, L3_*, L4_*, PRIOR_* fields known at (day_idx, minute, phase).

        phase is one of: 'MOO' (09:30 open), 'BAR' (1m bar m=570..959 close),
                         'MOC' (16:00 close), 'HALF_DAY' (single half-day session bar).
        """


class ParquetMinuteMatrixProvider(MinuteInputProvider):
    """Adapter for Claude's minute input matrix (MINUTE_MATRIX_COLUMNS_v1.md).

    Supports either a single parquet file OR Claude's partitioned directory layout:
      D:/0dte/ibkr_analysis/minute_matrix/v1/<block>/<year>.parquet
    Enforces strict cut <= 2023-12-31 at load and exact Section 1 consumer rules:
      - MOO (09:30 open) reads pre-open row minute == 569 (never 570).
      - MOC (16:00 close) reads row minute == 958 (asof 15:59, or earlier).
      - Intraday BAR reads row minute == m (values final at bar m close).
    """

    def __init__(
        self,
        parquet_or_root: str,
        world: MarketWorld,
        blocks: Tuple[str, ...] = ("base", "L1", "L2", "L3a", "L4"),
        column_rules: Optional[Dict[str, str]] = None,
    ):
        if os.path.isdir(parquet_or_root):
            years = [str(y) for y in range(2016, 2024) if f"{y}-01-01" <= world.cut]
            merged = None
            for b in blocks:
                bdir = os.path.join(parquet_or_root, b)
                if not os.path.isdir(bdir):
                    continue
                parts = [pd.read_parquet(os.path.join(bdir, f"{y}.parquet")) for y in years if os.path.exists(os.path.join(bdir, f"{y}.parquet"))]
                if not parts:
                    continue
                dfb = pd.concat(parts, ignore_index=True)
                dfb["date"] = dfb["date"].astype(str).str[:10]
                dfb = dfb[dfb["date"] <= world.cut].reset_index(drop=True)
                if merged is None:
                    merged = dfb
                else:
                    drop_keys = [c for c in ("date", "minute", "t", "asof") if c in dfb.columns]
                    merged = pd.concat([merged, dfb.drop(columns=drop_keys)], axis=1)
            if merged is None:
                raise ValueError(f"No parquet blocks found under {parquet_or_root}")
            df = merged
        else:
            df = pd.read_parquet(parquet_or_root)
            date_col = "date" if "date" in df.columns else "d"
            min_col = "minute" if "minute" in df.columns else "m"
            df = df.rename(columns={date_col: "date", min_col: "minute"})
            df["date"] = df["date"].astype(str).str[:10]
            df = df[df["date"] <= world.cut].reset_index(drop=True)

        self.column_rules = column_rules or {}
        self.feature_cols = [
            c for c in df.columns
            if c not in ("date", "minute", "t", "asof")
        ]
        # Index by (day_idx, minute) for O(1) chronological lookup (key column is minute: 569..959)
        self._lookup: Dict[Tuple[int, int], Dict[str, Any]] = {}
        day_map = world.date_to_idx
        for row in df[["date", "minute"] + self.feature_cols].itertuples(index=False):
            di = day_map.get(row[0])
            if di is not None:
                self._lookup[(di, int(row[1]))] = dict(zip(self.feature_cols, row[2:]))

    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        # Section 1 consumer rules: MOO -> row 569 (pre-open), MOC -> row 958 (15:59 asof)
        if phase == "MOO":
            lookup_min = 569
        elif phase == "MOC":
            lookup_min = 958
        else:
            lookup_min = minute
        return self._lookup.get((day_idx, lookup_min), {})


def _wilder_rsi(x: np.ndarray, p: int) -> np.ndarray:
    s = pd.Series(x)
    d = s.diff()
    u = d.clip(lower=0.0).ewm(alpha=1.0 / p, adjust=False).mean()
    dn = (-d.clip(upper=0.0)).ewm(alpha=1.0 / p, adjust=False).mean()
    return (100.0 * u / (u + dn)).values


class CalibrationFeatureProvider(MinuteInputProvider):
    """Causal L1-L4 feature provider for Playbook B and Playbook E calibration.

    Every feature is computed strictly from data available at or before its known-at timestamp:
    - Daily close indicators (cum_rsi2, sma5, sma200, ruleA_daily, cs_bp, relvol_daily) are
      exposed ONLY at phase == 'MOC' (16:00 close, or end of HALF_DAY).
    - Prior-day indicators (vix_prev, ruleA_prev, calm_prev) are known from 09:30 onward.
    - Playbook E's 15:50->15:59 move (bar index 379 -> bar index 388, i.e., m=949 -> m=958 close,
      known at 15:59:00), intraday range position through m=958, and 15:50-15:58 relative volume
      are exposed ONLY at minute >= 958 (known at 15:59:00, before 16:00 MOC).
    """

    def __init__(self, world: MarketWorld, design_years=("2016", "2017", "2018", "2019")):
        self.W = world
        n = world.n
        ac, ah, al = world.ac, world.ah, world.al

        # Playbook B daily causal series (forward-adjusted)
        self.rsi2 = _wilder_rsi(ac, 2)
        self.cum_rsi2 = self.rsi2 + _shift(self.rsi2, 1)
        self.sma5 = pd.Series(ac).rolling(5).mean().values
        self.sma200 = pd.Series(ac).rolling(200).mean().values

        # Frozen Layer 1 daily Rule-A (N=3) + last confirmed daily swing low
        _, piv = layer1(ah, al, ac, 3)
        ra = np.zeros(n, dtype=int)
        swl = np.full(n, np.nan, dtype=float)
        Hs, Ls, jj = [], [], 0
        pv = sorted(piv)
        for t in range(n):
            while jj < len(pv) and pv[jj][0] <= t:
                (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3])
                jj += 1
            if Ls:
                swl[t] = Ls[-1]
            if len(Hs) >= 2 and len(Ls) >= 2:
                if Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]:
                    ra[t] = 1
                elif Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]:
                    ra[t] = -1
                else:
                    ra[t] = 0
        self.ruleA_daily = ra
        self.ruleA_prev = np.r_[0, ra[:-1]]  # known at 09:30 / 15:59 before day t closes
        self.swing_low = swl

        # Prior-week low (adjusted) + nearest daily support distance in ATR14
        wk = pd.to_datetime(pd.Series(world.dates)).dt.to_period("W-FRI").astype(str).values
        wlow = pd.Series(al).groupby(wk).transform("min").values
        first_in_wk: Dict[str, int] = {}
        for k in range(n):
            first_in_wk.setdefault(wk[k], k)
        pwl = np.array([wlow[first_in_wk[wk[k]] - 1] if first_in_wk[wk[k]] > 0 else np.nan for k in range(n)])
        lv = np.column_stack([self.swing_low, _shift(al, 1), pwl, self.sma200])
        dist = (ac[:, None] - lv) / world.atr14_adj[:, None]
        dist = np.where(lv <= ac[:, None], dist, np.inf)
        self.sup_dist_atr = np.min(np.where(np.isfinite(dist), dist, np.inf), axis=1)

        # Daily relative volume & Corwin-Schultz 20-day spread (median fit strictly on 2016-19)
        self.relvol_daily = world.v_file / pd.Series(world.v_file).rolling(20).median().shift(1).values
        fa, _ = afml_bar(dict(h=ah, l=al, c=ac, v=world.v_file, n=n, yr=world.yr))
        self.cs_bp = fa["a_cs_bp"]
        des_mask = np.isin(world.yr, list(design_years))
        self.cs_med_design = float(np.nanmedian(self.cs_bp[des_mask]))

        # VIX calm state (prior close known all day)
        self.calm_prev = (world.vix_prev < 35.0) & (world.vix_prev < world.vix_ewma_prev)

        # Playbook E 15:50 -> 15:59 (indices 379 -> 388, i.e., m=949 close -> m=958 close)
        # Strictly causal across full panel days <= cut
        C = world.m_close
        H = world.m_high
        L = world.m_low
        Vm = world.m_vol
        r10_p = C[:, 388] / C[:, 379] - 1.0
        sd60_p = pd.Series(r10_p).rolling(60).std().shift(1).values
        hi_p = H[:, :389].max(axis=1)
        lo_p = L[:, :389].min(axis=1)
        posr_p = np.where(hi_p > lo_p, (C[:, 388] - lo_p) / (hi_p - lo_p), 0.5)
        vw_p = Vm[:, 380:389].sum(axis=1)
        vmed_p = pd.Series(vw_p).rolling(20).median().shift(1).values
        vrel_p = vw_p / vmed_p

        ok = world.is_full_day
        pp = np.clip(world.panel_idx, 0, max(0, len(world.panel_days) - 1))
        self.e_r10 = np.where(ok, r10_p[pp], np.nan)
        self.e_sd60 = np.where(ok, sd60_p[pp], np.nan)
        self.e_posr = np.where(ok, posr_p[pp], np.nan)
        self.e_vrel = np.where(ok, vrel_p[pp], np.nan)
        self.e_p1559 = np.where(ok, C[pp, 388], np.nan)

    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        """Return strictly CAL_* prefixed calibration fields (never colliding with matrix L1_..L4_)."""
        W = self.W
        t = day_idx
        snap: Dict[str, Any] = {
            # Always known by pre-open (row 569 / 09:30)
            "CAL_vix_prev": float(W.vix_prev[t]),
            "CAL_calm_prev": bool(self.calm_prev[t]),
            "CAL_ruleA_prev": LAB[int(self.ruleA_prev[t])],
            "CAL_ruleA_prev_num": int(self.ruleA_prev[t]),
            "CAL_is_full_day": bool(W.is_full_day[t]),
            "CAL_vol_a_prev": float(W.vol_a[t - 1]) if t > 0 else float("nan"),
        }

        # Intraday Playbook E features: known ONLY once m=958 bar closes (asof 15:59:00)
        if W.is_full_day[t] and (minute >= 958 or phase == "MOC"):
            r10 = float(self.e_r10[t])
            sd60 = float(self.e_sd60[t])
            fire_e = bool(np.isfinite(r10) and np.isfinite(sd60) and abs(r10) > 1.5 * sd60)
            side_e = (-1 if r10 > 0 else 1) if fire_e else 0
            snap.update(
                CAL_pos_in_day_range_1559=float(self.e_posr[t]),
                CAL_close_window_relvol=float(self.e_vrel[t]),
                CAL_move_1550_1559=r10,
                CAL_move_sd60=sd60,
                CAL_move_in_sd=float(abs(r10) / sd60) if (np.isfinite(sd60) and sd60 > 0) else float("nan"),
                CAL_price_1559=float(self.e_p1559[t]),
                CAL_playbook_E_fire=fire_e,
                CAL_playbook_E_side=side_e,
            )

        # Daily close features: known ONLY at MOC (16:00) or HALF_DAY close
        if phase in ("MOC", "HALF_DAY"):
            cum_r2 = float(self.cum_rsi2[t])
            above_200 = bool(W.ac[t] > self.sma200[t]) if np.isfinite(self.sma200[t]) else False
            above_5 = bool(W.ac[t] > self.sma5[t]) if np.isfinite(self.sma5[t]) else False
            fire_b = bool(np.isfinite(cum_r2) and (cum_r2 < 35.0) and above_200)
            snap.update(
                CAL_ruleA_daily=LAB[int(self.ruleA_daily[t])],
                CAL_ruleA_daily_num=int(self.ruleA_daily[t]),
                CAL_support_dist_atr=float(self.sup_dist_atr[t]),
                CAL_relvol_daily=float(self.relvol_daily[t]),
                CAL_cs_bp=float(self.cs_bp[t]),
                CAL_cs_below_med=bool(np.isfinite(self.cs_bp[t]) and self.cs_bp[t] < self.cs_med_design),
                CAL_cum_rsi2=cum_r2,
                CAL_above_sma200=above_200,
                CAL_above_sma5=above_5,
                CAL_sma5_actual=float(self.sma5[t] / W.fac[t]) if np.isfinite(self.sma5[t]) else float("nan"),
                CAL_playbook_B_fire=fire_b,
                CAL_playbook_B_side=1 if fire_b else 0,
                CAL_playbook_B_exit_sma5=above_5,
            )
        return snap
