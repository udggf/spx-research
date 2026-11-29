"""Causal intraday MES NoiseArea + VWAP breakout research & replay engine (2016-2023 only).

Implements the dynamic NoiseArea framework (Zarattini, Aziz, & Barbon 2025) natively on
1-minute ES futures bars with:
  - Strict bar-start causality: decision at bar `m` reads only completed bar `m - 1`, enters at bar `m` open.
  - Sunday evening Globex roll-jump neutralization for roll-safe prior RTH close anchors.
  - Self-contained volatility regime gate (`VIX_prev >= 14` or causal 14-day ES range `>= 0.7%`).
  - Intra-bar resting bracket stop checked conservatively on every minute bar (including entry bar).
  - Hard 2024-01-01 data lock so holdout years remain untouched.
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

MULT = 5.0          # MES point multiplier ($5 / S&P point)
TICK_SIZE = 0.25    # CME minimum tick
FEE_RT_USD = 1.24   # ~$0.62/side IBKR tiered + CME micro exchange/clearing fee
RTH_START_MIN = 570 # 09:30 ET
RTH_END_MIN = 959   # 15:59 ET (last bar [15:59, 16:00))
LOCK_CUTOFF_UTC = pa.scalar(pd.Timestamp("2024-01-01 05:00:00+00:00"))
ES_SCALE_2026 = 7417.0


@dataclass(frozen=True)
class StrategyConfig:
    lookback_days: int = 14
    band_mult: float = 1.0
    grid_step_min: int = 30
    first_mark_min: int = 600   # 10:00 ET
    last_entry_min: int = 930   # 15:30 ET
    flatten_min: int = 955      # 15:55 ET
    hard_stop_pct: float = 0.005
    max_trades_day: int = 1
    sides: tuple[int, ...] = (1,)
    regime: str = "vix14"       # "vix14", "rng07", or "all"
    slip_pts_per_side: float = 0.25


def load_es_pre2024(es_parquet_path: str) -> pd.DataFrame:
    """Load pre-2024 ES 1-minute bars via Arrow predicate pushdown (2024+ stays locked)."""
    table = ds.dataset(es_parquet_path).to_table(filter=ds.field("ts") < LOCK_CUTOFF_UTC)
    df = table.to_pandas()
    df["et"] = df["ts"].dt.tz_convert("America/New_York")
    df = df[df["et"] < "2024-01-01"].sort_values("et").reset_index(drop=True)
    if len(df) > 0:
        assert str(df["et"].max()) < "2024-01-01", "Locked 2024+ rows leaked into memory"
    df["d"] = df["et"].dt.strftime("%Y-%m-%d")
    df["hm"] = df["et"].dt.hour * 60 + df["et"].dt.minute
    return df


def load_vix_map(vix_csv_path: str) -> dict[str, float]:
    """Load daily VIX close series filtered strictly pre-2024."""
    vix = pd.read_csv(vix_csv_path)
    vix["d"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
    vix = vix[vix["d"] < "2024-01-01"]
    return vix.set_index("d")["CLOSE"].astype(float).to_dict()


def neutralize_sunday_rolls(es: pd.DataFrame) -> pd.DataFrame:
    """Construct a synthetic roll-free cumulative ES series for cross-day anchors.

    Quarterly contract switches in this continuous feed occur during Sunday evening
    Globex (18:00-21:00 ET) and show up as >0.35% open-vs-prev-close jumps.
    Removing only the opening gap at those roll timestamps keeps RTH anchors accurate
    without distorting intra-bar returns.
    """
    out = es.copy()
    prev_c = out["close"].shift(1)
    dow = out["et"].dt.day_of_week
    open_jump = out["open"] / prev_c - 1.0
    is_roll = (dow == 6) & (out["hm"].between(1080, 1260)) & (open_jump.abs() > 0.0035)
    bar_factor = np.where(is_roll, out["close"] / out["open"], out["close"] / prev_c)
    bar_factor[0] = 1.0
    out["roll_adj_idx"] = pd.Series(bar_factor, index=out.index).cumprod().to_numpy()
    return out


def build_daily_table(es_adj: pd.DataFrame, vix_map: dict[str, float] | None = None) -> pd.DataFrame:
    """Compute strictly causal prior-day metadata (VIX, range, roll-adjusted prev close)."""
    rth = es_adj[es_adj["hm"].between(RTH_START_MIN, RTH_END_MIN)]
    daily = rth.groupby("d").agg(
        n_bars=("hm", "count"),
        es_open=("open", "first"),
        es_high=("high", "max"),
        es_low=("low", "min"),
        es_close=("close", "last"),
        idx_open=("roll_adj_idx", "first"),
        idx_close=("roll_adj_idx", "last"),
    ).sort_index()
    daily["is_halfday"] = daily["n_bars"] < 300
    first_bar = rth.groupby("d").first()
    today_idx_at_open = first_bar["roll_adj_idx"] / (first_bar["close"] / first_bar["open"])
    daily["prev_es_close_adj"] = daily["es_open"] * (daily["idx_close"].shift(1) / today_idx_at_open)
    daily["rng14_prev"] = ((daily["es_high"] - daily["es_low"]) / daily["es_open"]).rolling(14).mean().shift(1)
    if vix_map is not None:
        daily["vix_prev"] = daily.index.map(vix_map)
        daily["vix_prev"] = daily["vix_prev"].shift(1)
    else:
        daily["vix_prev"] = np.nan
    return daily


def compute_noise_area_features(
    rth: pd.DataFrame,
    full_days: list[str],
    lookback_days: int = 14,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Pivot 1m RTH bars into dense matrices and compute causal 14-day sigma & VWAP."""
    mins = np.arange(RTH_START_MIN, RTH_END_MIN + 1)
    piv_c = rth.pivot(index="d", columns="hm", values="close").reindex(index=full_days, columns=mins).ffill(axis=1)
    piv_o = rth.pivot(index="d", columns="hm", values="open").reindex(index=full_days, columns=mins).ffill(axis=1)
    piv_h = rth.pivot(index="d", columns="hm", values="high").reindex(index=full_days, columns=mins).ffill(axis=1)
    piv_l = rth.pivot(index="d", columns="hm", values="low").reindex(index=full_days, columns=mins).ffill(axis=1)
    piv_v = rth.pivot(index="d", columns="hm", values="volume").reindex(index=full_days, columns=mins).fillna(0.0)

    abs_mv = np.abs(piv_c.to_numpy() / piv_o[RTH_START_MIN].to_numpy()[:, None] - 1.0)
    sigma = (
        pd.DataFrame(abs_mv, index=full_days, columns=mins)
        .rolling(lookback_days, min_periods=lookback_days)
        .mean()
        .shift(1)
    )
    tp = (piv_h + piv_l + piv_c) / 3.0
    vwap = (tp * piv_v).cumsum(axis=1) / piv_v.cumsum(axis=1).replace(0.0, np.nan)
    return piv_o, piv_c, sigma, vwap


def _passes_regime(row: pd.Series, regime: str) -> bool:
    if regime == "all":
        return True
    if regime == "vix14":
        return bool(np.isfinite(row["vix_prev"]) and row["vix_prev"] >= 14.0)
    if regime == "rng07":
        return bool(np.isfinite(row["rng14_prev"]) and row["rng14_prev"] >= 0.007)
    raise ValueError(f"Unknown regime gate: {regime}")


def _check_bracket_stop(
    side: int,
    entry_px: float,
    hard_stop_pct: float,
    bar_open: float,
    bar_high: float,
    bar_low: float,
) -> float | None:
    """Return conservative fill price if intra-bar high/low breaches resting bracket stop."""
    stop_dist = entry_px * hard_stop_pct
    if side == 1:
        stop_px = round((entry_px - stop_dist) / TICK_SIZE) * TICK_SIZE
        if bar_low <= stop_px:
            return min(bar_open, stop_px)
    else:
        stop_px = round((entry_px + stop_dist) / TICK_SIZE) * TICK_SIZE
        if bar_high >= stop_px:
            return max(bar_open, stop_px)
    return None


def run_backtest(
    es: pd.DataFrame,
    vix_map: dict[str, float] | None,
    cfg: StrategyConfig,
) -> pd.DataFrame:
    """Run strictly causal 1-MES intraday NoiseArea backtest across pre-2024 days."""
    es_adj = neutralize_sunday_rolls(es)
    daily = build_daily_table(es_adj, vix_map)
    full_days = [d for d in daily.index if not bool(daily.loc[d, "is_halfday"])]

    rth = es_adj[es_adj["hm"].between(RTH_START_MIN, RTH_END_MIN)]
    piv_o, piv_c, sigma, vwap = compute_noise_area_features(rth, full_days, cfg.lookback_days)
    es_rth_dict = {d: g.set_index("hm") for d, g in rth.groupby("d")}
    decision_marks = set(range(cfg.first_mark_min, cfg.last_entry_min + 1, cfg.grid_step_min))

    trades: list[dict] = []
    for idx, d in enumerate(full_days):
        if idx <= cfg.lookback_days or not _passes_regime(daily.loc[d], cfg.regime):
            continue
        eb = es_rth_dict.get(d)
        if eb is None or cfg.flatten_min not in eb.index:
            continue
        sig_row = sigma.loc[d]
        if sig_row.isna().any():
            continue

        op0 = float(piv_o.loc[d, RTH_START_MIN])
        pc = float(daily.loc[d, "prev_es_close_adj"])
        anc_hi, anc_lo = (max(op0, pc), min(op0, pc)) if np.isfinite(pc) else (op0, op0)
        ub = anc_hi * (1.0 + cfg.band_mult * sig_row)
        lb = anc_lo * (1.0 - cfg.band_mult * sig_row)
        ec = piv_c.loc[d]
        vw = vwap.loc[d]

        pos = 0
        entry_px = np.nan
        entry_m = -1
        trades_today = 0

        for m in range(cfg.first_mark_min, cfg.flatten_min + 1):
            if m == cfg.flatten_min:
                if pos != 0 and cfg.flatten_min in eb.index:
                    trades.append(_make_trade(d, pos, entry_m, m, entry_px, float(eb.loc[m, "open"]), "EOD", cfg))
                    pos = 0
                break
            if m not in eb.index:
                continue

            m_obs = m - 1
            c_obs = float(ec[m_obs])
            vw_obs = float(vw[m_obs])
            px_open = float(eb.loc[m, "open"])

            if pos != 0 and ((pos == 1 and c_obs < vw_obs) or (pos == -1 and c_obs > vw_obs)):
                trades.append(_make_trade(d, pos, entry_m, m, entry_px, px_open, "VWAP", cfg))
                pos = 0

            if pos == 0 and m in decision_marks and trades_today < cfg.max_trades_day:
                if 1 in cfg.sides and c_obs > float(ub[m_obs]):
                    pos, entry_px, entry_m = 1, px_open, m
                    trades_today += 1
                elif -1 in cfg.sides and c_obs < float(lb[m_obs]):
                    pos, entry_px, entry_m = -1, px_open, m
                    trades_today += 1

            if pos != 0 and cfg.hard_stop_pct > 0:
                stop_fill = _check_bracket_stop(
                    pos, entry_px, cfg.hard_stop_pct,
                    float(eb.loc[m, "open"]), float(eb.loc[m, "high"]), float(eb.loc[m, "low"]),
                )
                if stop_fill is not None:
                    trades.append(_make_trade(d, pos, entry_m, m, entry_px, stop_fill, "STOP", cfg))
                    pos = 0

    return pd.DataFrame(trades)


def _make_trade(
    d: str, side: int, entry_m: int, exit_m: int, entry_px: float, exit_px: float,
    exit_why: str, cfg: StrategyConfig,
) -> dict:
    gross = side * (exit_px - entry_px) * MULT
    cost_1t = 2 * cfg.slip_pts_per_side * MULT + FEE_RT_USD
    cost_2t = 4 * cfg.slip_pts_per_side * MULT + FEE_RT_USD
    ret_pct = side * (exit_px / entry_px - 1.0)
    return dict(
        d=d, side=side, entry_m=entry_m, exit_m=exit_m,
        entry_px=entry_px, exit_px=exit_px, exit_why=exit_why,
        ret_bps=ret_pct * 1e4,
        pnl_1t=gross - cost_1t,
        pnl_2t=gross - cost_2t,
        pnl_2026=ret_pct * (ES_SCALE_2026 * MULT) - cost_1t,
    )


def format_split_metrics(trades: pd.DataFrame, labels: Iterable[tuple[str, str, str]]) -> str:
    """Format clean IS / OOS / All performance metrics for human review."""
    lines: list[str] = []
    for name, start_d, end_d in labels:
        sub = trades[(trades["d"] >= start_d) & (trades["d"] < end_d)]
        if len(sub) < 3:
            lines.append(f"  {name:13s}: n={len(sub)}")
            continue
        x = sub["pnl_1t"].to_numpy(float)
        x2 = sub["pnl_2t"].to_numpy(float)
        gb = sub["ret_bps"].to_numpy(float)
        eq = np.cumsum(x)
        dd = float((np.maximum.accumulate(np.maximum(eq, 0.0)) - eq).max())
        tstat = x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if x.std(ddof=1) > 0 else 0.0
        pf = x[x > 0].sum() / (-x[x < 0].sum()) if (x < 0).any() else np.inf
        cal_days = max(1, (pd.Timestamp(sub["d"].max()) - pd.Timestamp(sub["d"].min())).days * 252 / 365.25)
        daily_sum = sub.groupby("d")["pnl_1t"].sum()
        mean_d = x.sum() / cal_days
        var_d = (daily_sum ** 2).sum() / cal_days - mean_d ** 2
        sr = mean_d / math.sqrt(max(var_d, 1e-12)) * math.sqrt(252)
        lines.append(
            f"  {name:13s}: n={len(x):4d} ({sub['d'].nunique():4d}d) | gross={gb.mean():+5.1f}bps | "
            f"win={(x>0).mean()*100:4.1f}% | net1t=${x.mean():+6.2f} sum=${x.sum():+7.0f} PF={pf:4.2f} "
            f"t={tstat:+5.2f} SR={sr:+5.2f} maxDD=${dd:4.0f} worstD=${daily_sum.min():+5.0f} | 2t_sum=${x2.sum():+6.0f}"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Pre-2024 MES NoiseArea Backtest")
    parser.add_argument("--es-path", default=r"D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet")
    parser.add_argument("--vix-path", default=r"D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv")
    args = parser.parse_args()

    es = load_es_pre2024(args.es_path)
    vix_map = load_vix_map(args.vix_path)
    splits = [
        ("ALL (16-23)", "2016-01-01", "2024-01-01"),
        ("IS  (16-20)", "2016-01-01", "2021-01-01"),
        ("OOS1(2021)", "2021-01-01", "2022-01-01"),
        ("OOS2(22-23)", "2022-01-01", "2024-01-01"),
    ]
    configs = [
        ("Longs | VIX>=14 | max 1/day | 0.50% stop", StrategyConfig(max_trades_day=1, regime="vix14")),
        ("Longs | VIX>=14 | max 2/day | 0.50% stop", StrategyConfig(max_trades_day=2, regime="vix14")),
        ("Longs | Rng14>=0.7% | max 2/day | 0.50% stop", StrategyConfig(max_trades_day=2, regime="rng07")),
    ]
    for title, cfg in configs:
        trades = run_backtest(es, vix_map, cfg)
        eq26 = np.cumsum(trades["pnl_2026"].to_numpy())
        dd26 = float((np.maximum.accumulate(np.maximum(eq26, 0.0)) - eq26).max())
        yr_sum = trades.groupby(trades["d"].str[:4])["pnl_1t"].sum().round(0).astype(int).to_dict()
        print(f"\n=== {title} ===")
        print(format_split_metrics(trades, splits))
        print(f"  yr sum $: {yr_sum}")
        print(f"  2026 scale (ES={ES_SCALE_2026:.0f}): total=${trades['pnl_2026'].sum():+,.0f} (~${trades['pnl_2026'].sum()/7.5:+,.0f}/yr), maxDD=${dd26:,.0f}, worst_trd=${trades['pnl_2026'].min():+.0f}")


if __name__ == "__main__":
    main()
