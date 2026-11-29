"""Stage 2 failure diagnosis (read-only; owner 23 Nov 2026 "So why did it fail"). Uses only the saved Stage 2 outputs and the
runner's own label builder. Nothing is refitted, re-chosen or re-scored; any new design would be a new pre-registered trial.
python stage2_failure_diag_v1.py <mm dir> <stage2 out dir>"""
import os
import sys

import numpy as np
import pandas as pd

MM, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import build_stage2_triple_barrier_events  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = pd.concat([pd.read_parquet(f"{MM}/out/full/base/{y}.parquet") for y in range(2016, 2024)], ignore_index=True)
base["date"] = base["date"].astype(str).str[:10]; base["minute"] = base["minute"].astype(np.int16)
ev = build_stage2_triple_barrier_events(W, base, stride=5, horizon_min=60, k_sl=1.0, k_tp=1.5)
dec = pd.read_parquet(f"{OUT}/stage2_all7paths_decisions_v1.parquet")
dec["date"] = dec["date"].astype(str)
m = dec.merge(ev[["date", "minute", "y_long", "y_short", "long_net_ret", "short_net_ret", "long_reason", "short_reason", "entry_px"]],
              on=["date", "minute"], how="left", validate="many_to_one")
assert m["y_long"].notna().all(), "every decision minute must have a label"
P = print
P(f"decision minutes per path {len(ev):,}; rows {len(m):,}")
P("\n1. WHAT THE LABEL LOOKS LIKE (all decision minutes, net of $0.029/share costs)")
P(f"   long wins {100 * ev.y_long.mean():.1f}% | short wins {100 * ev.y_short.mean():.1f}% | mean net ret long {1e4 * ev.long_net_ret.mean():+.2f} bp, "
  f"short {1e4 * ev.short_net_ret.mean():+.2f} bp")
P(f"   exit reasons (long): {(100 * ev.long_reason.value_counts(normalize=True)).round(1).to_dict()}")
cost_bp = 1e4 * 0.029 / ev.entry_px.mean()
P(f"   round-trip cost {cost_bp:.2f} bp of price; typical |60-min gross move| {1e4 * (ev.long_net_ret.abs()).median():.1f} bp (median of |net long|)")
P("\n2. COULD THE MODEL RANK MINUTES? out-of-sample AUC (0.50 = coin flip), pooled over the 7 paths and per year")
P(f"   long head AUC {roc_auc_score(m.y_long, m.p_long):.4f} | short head AUC {roc_auc_score(m.y_short, m.p_short):.4f}")
yr = m.assign(yr=m.date.str[:4]).groupby("yr").apply(
    lambda g: pd.Series(dict(auc_long=roc_auc_score(g.y_long, g.p_long), auc_short=roc_auc_score(g.y_short, g.p_short))), include_groups=False)
P("   " + yr.round(3).to_string().replace("\n", "\n   "))
P("\n3. HOW CONFIDENT WAS IT? spread of the out-of-sample probabilities")
for c in ("p_long", "p_short"):
    q = m[c].quantile([0.01, 0.10, 0.50, 0.90, 0.99]).round(3).to_dict(); P(f"   {c} percentiles {q}")
P("   calibration (p_long deciles -> realised long win rate):")
m["dec_l"] = pd.qcut(m.p_long, 10, labels=False, duplicates="drop")
cal = m.groupby("dec_l").agg(p_mean=("p_long", "mean"), win=("y_long", "mean"), n=("y_long", "size"))
P("   " + cal.round(3).to_string().replace("\n", "\n   "))
P("\n4. THE MINUTES IT CHOSE vs ALL MINUTES (unit trade outcomes from the labels, before the account rules)")
ent = m[m.action.astype(str).str.startswith("ENTER")].copy()
ent["side"] = np.where(ent.action.astype(str).str.contains("LONG"), 1, -1)
ent["ret"] = np.where(ent.side > 0, ent.long_net_ret, ent.short_net_ret)
P(f"   chosen entries {len(ent):,} over 7 paths: mean net {1e4 * ent.ret.mean():+.2f} bp, win {100 * (ent.ret > 0).mean():.1f}% "
  f"| long {1e4 * ent[ent.side > 0].ret.mean():+.2f} bp (n {int((ent.side > 0).sum()):,}), short {1e4 * ent[ent.side < 0].ret.mean():+.2f} bp "
  f"(n {int((ent.side < 0).sum()):,})")
P(f"   same-side ALL minutes: long {1e4 * ev.long_net_ret.mean():+.2f} bp, short {1e4 * ev.short_net_ret.mean():+.2f} bp "
  f"-> selection added long {1e4 * (ent[ent.side > 0].ret.mean() - ev.long_net_ret.mean()):+.2f} bp, short "
  f"{1e4 * (ent[ent.side < 0].ret.mean() - ev.short_net_ret.mean()):+.2f} bp")
P(f"   gross of costs, chosen entries: {1e4 * ent.ret.mean() + cost_bp:+.2f} bp per trade")
P("\n5. ACCOUNT-LEVEL TRADES (blotters): gross vs net, by year")
B = pd.read_csv(f"{OUT}/stage2_all7paths_blotter_v1.csv")
fee_col = [c for c in B.columns if c.lower() in ("fees", "fees_usd", "commission")]
B["gross_usd"] = B.pnl_usd + (B[fee_col[0]] if fee_col else 0.0)
B["yr"] = B.entry_date.astype(str).str[:4]
by = B.groupby("yr").agg(trades=("pnl_usd", "size"), net_per_trade=("pnl_usd", "mean"), gross_per_trade=("gross_usd", "mean"),
                         win_pct=("pnl_usd", lambda s: 100 * (s > 0).mean()))
P(f"   fee column used: {fee_col or 'none found (gross = net)'}")
P("   " + by.round(2).to_string().replace("\n", "\n   "))
