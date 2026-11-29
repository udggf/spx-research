"""One-shot frozen holdout run for MES NoiseArea (PREREG_2026-11-19_holdout-mes.md).

Uses frozen D:\\0dte\\mes\\fwd\\noise_area_mes.py unchanged (sha256 verified before running).
Loads ES 1-min bars from 2023-10-01 .. 2025-11-03 (late-2023 strictly for causal 14-day
warm-up; holdout evaluation strictly 2024-01-01 .. 2025-11-03). Zero parameter variants.
"""
from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

MES_FWD = Path(r"D:\0dte\mes\fwd")
sys.path.insert(0, str(MES_FWD))
import noise_area_mes as na  # noqa: E402

EXPECTED_SHA = "c78f046c460b6d879603817fc8932128101c0b4db9cb9da6e28b6e46b4acc007"
ES_PATH = r"D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet"
VIX_PATH = r"D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv"


def main() -> None:
    sha = hashlib.sha256((MES_FWD / "noise_area_mes.py").read_bytes()).hexdigest()
    assert sha == EXPECTED_SHA, f"noise_area_mes.py hash mismatch: {sha}"

    t0_utc = pa.scalar(pd.Timestamp("2023-10-01 00:00:00+00:00"))
    es = ds.dataset(ES_PATH).to_table(filter=ds.field("ts") >= t0_utc).to_pandas()
    es["et"] = es["ts"].dt.tz_convert("America/New_York")
    es["d"] = es["et"].dt.strftime("%Y-%m-%d")
    es["hm"] = es["et"].dt.hour * 60 + es["et"].dt.minute
    es = es[es["d"] <= "2025-11-03"].sort_values("et").reset_index(drop=True)

    vix = pd.read_csv(VIX_PATH)
    vix["d"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
    vix = vix[vix["d"] <= "2025-11-03"]
    vix_map = vix.set_index("d")["CLOSE"].astype(float).to_dict()

    es_adj = na.neutralize_sunday_rolls(es)
    daily = na.build_daily_table(es_adj, vix_map)
    d_ho = daily[(daily.index >= "2024-01-01") & (daily.index <= "2025-11-03")]
    full_ho = d_ho[~d_ho["is_halfday"]]

    cfg = na.StrategyConfig(max_trades_day=1, regime="vix14")
    all_trades = na.run_backtest(es, vix_map, cfg)
    tr = all_trades[(all_trades["d"] >= "2024-01-01") & (all_trades["d"] <= "2025-11-03")].reset_index(drop=True)

    lines = [
        f"noise_area_mes.py sha256: {sha}",
        f"ES data loaded: {es['d'].min()} .. {es['d'].max()} ({len(es):,} rows)",
        f"VIX data loaded: {vix['d'].min()} .. {vix['d'].max()}",
        f"Holdout sessions (2024-01-01 .. 2025-11-03): total={len(d_ho)}, full(>=300m)={len(full_ho)}, "
        f"vix_prev NaN on full={int(full_ho['vix_prev'].isna().sum())}, VIX>=14 gated full={int((full_ho['vix_prev'] >= 14.0).sum())}",
        "",
        "=== MES NoiseArea Frozen Config 1 (Long | VIX>=14 | max 1/day | 0.50% stop) ===",
        na.format_split_metrics(
            tr,
            [
                ("HOLDOUT 24-25", "2024-01-01", "2025-11-04"),
                ("2024 only", "2024-01-01", "2025-01-01"),
                ("2025 to 11-03", "2025-01-01", "2025-11-04"),
            ],
        ),
    ]

    if len(tr) > 0:
        eq26 = np.cumsum(tr["pnl_2026"].to_numpy(float))
        dd26 = float((np.maximum.accumulate(np.maximum(eq26, 0.0)) - eq26).max())
        x = tr["pnl_1t"].to_numpy(float)
        # Week-clustered t check beside iid t
        wk = pd.to_datetime(tr["d"]).dt.strftime("%G-%V")
        wk_means = tr.groupby(wk)["pnl_1t"].sum()
        se_wk = float(np.sqrt(np.sum((tr.groupby(wk)["pnl_1t"].apply(lambda s: (s - x.mean()).sum())) ** 2) * len(wk_means) / max(len(wk_means) - 1, 1))) / len(x)
        t_wk = float(x.mean() / se_wk) if se_wk > 0 else np.nan
        lines += [
            f"  avg ES entry px: {tr['entry_px'].mean():.1f} (range {tr['entry_px'].min():.1f} .. {tr['entry_px'].max():.1f})",
            f"  week-clustered t(pnl_1t): {t_wk:+.2f} across {len(wk_means)} ISO weeks",
            f"  worst single trade (1t actual): ${tr['pnl_1t'].min():+.2f} | best: ${tr['pnl_1t'].max():+.2f}",
            f"  exits: {tr['exit_why'].value_counts().to_dict()}",
            f"  exit mean $ (1t): {tr.groupby('exit_why')['pnl_1t'].mean().round(2).to_dict()}",
            f"  2026 scale (ES={na.ES_SCALE_2026:.0f}): mean=${tr['pnl_2026'].mean():+.2f}, total=${tr['pnl_2026'].sum():+,.0f}, maxDD=${dd26:,.0f}, worst_trd=${tr['pnl_2026'].min():+.0f}",
        ]

    out = "\n".join(lines)
    print(out)
    Path(r"D:\0dte\mes\holdout_mes_2024_2025.log").write_text(out + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
