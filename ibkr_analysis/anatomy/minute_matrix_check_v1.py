"""Checks on the Wave 1A minute matrix (read-only): row set and dtypes, NaN share by year, 10 sample minutes per block, and
cross-checks against outputs that already exist (condition map end-of-day Layer 1 / rvol, Playbook B and E blotter entry days).
The blotters and the condition map are read only for their DATES and labels, never for outcomes.
python -I minute_matrix_check_v1.py <matrix dir> <anatomy dir> > CHECK_v1.txt"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MM, AN = sys.argv[1], sys.argv[2]
BLOCKS = ["base", "L1", "L2", "L3a", "L4"]


def load(blk):
    return pd.concat([pd.read_parquet(os.path.join(MM, blk, f)) for f in sorted(os.listdir(os.path.join(MM, blk)))], ignore_index=True)


R = load("_rows")
print(f"rows {len(R):,} | sessions {R.date.nunique():,} | {R.date.min()} .. {R.date.max()} | minutes {R.minute.min()}..{R.minute.max()}")
per = R.groupby("date").size().value_counts().to_dict(); print(f"rows per session: {per}")
X = {}
for b in BLOCKS:
    X[b] = load(b)
    assert (X[b].date.values == R.date.values).all() and (X[b].minute.values == R.minute.values).all(), b
    feat = [c for c in X[b].columns if c not in ("date", "minute", "t", "asof")]
    print(f"\n=== block {b}: {len(feat)} columns, keys identical to _rows: yes")
    dt = X[b][feat].dtypes.astype(str).value_counts().to_dict(); print(f"  dtypes: {dt}")
    yr = X[b].date.str[:4]
    nan = X[b][feat].isna().groupby(yr).mean()
    hi = nan.loc[:, nan.max() > 0.5]
    if len(hi.columns):
        print(f"  columns with > 50% NaN in some year ({len(hi.columns)}):")
        print("   " + hi.T.round(2).to_string().replace("\n", "\n   "))
    allnan = [c for c in feat if X[b][c].isna().all()]
    print(f"  all-NaN columns: {allnan or 'none'}")

print("\n=== 10 sample minutes (eye check against a chart), one line per block")
rng = np.random.default_rng(22); pick = np.sort(rng.choice(len(R), 10, replace=False))
show = {"base": ["B_close", "B_ffill", "B_hi_sofar", "B_lo_sofar", "B_F15m_high", "B_F15m_min_in", "B_age_1h"],
        "L1": ["L1_state_15m", "L1_ruleA_15m", "L1_lastH_15m", "L1_lastL_15m", "L1_state_daily", "L1_rv60_bp", "L1_volread_bp"],
        "L2": ["L2_PDH_px", "L2_PDL_px", "L2_ORH_px", "L2_POC_px", "L2_band_bp", "L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp"],
        "L3a": ["L3a_rvol_1m", "L3a_rvol_15m", "L3a_cls_15m", "L3a_rvol_daily", "L3a_xform_ratio_15m"],
        "L4": ["L4_vix_prev", "L4_dow", "L4_tdom", "L4_B_cumrsi2_prev", "L4_B_cumrsi2_now", "L4_B_signal_now", "L4_E_sd60"]}
for k in pick:
    print(f"  {R["date"][k]} {R["asof"][k]} (minute {R["minute"][k]})")
    for b, cols in show.items():
        print(f"     {b:4s} " + " | ".join(f"{c.split('_', 1)[1]}={X[b][c][k]:.4g}" for c in cols))

print("\n=== cross-checks")
r959 = (R.minute == 959).values
cm = pd.read_csv(os.path.join(AN, "condition_map_daily_v1.csv"), usecols=["date", "ruleA_daily_num", "ruleA_4h_num", "ruleA_1h_num", "rvol"])
L1e = X["L1"][r959].set_index("date"); L3e = X["L3a"][r959].set_index("date")
j = cm.set_index("date").join(L1e[["L1_ruleA_daily", "L1_ruleA_4h", "L1_ruleA_1h"]]).join(L3e[["L3a_rvol_daily"]]).dropna()
for a, b in (("ruleA_daily_num", "L1_ruleA_daily"), ("ruleA_4h_num", "L1_ruleA_4h"), ("ruleA_1h_num", "L1_ruleA_1h")):
    print(f"  condition map {a} vs matrix {b} at 15:59 close: agree {np.mean(j[a] == j[b]) * 100:.2f}% of {len(j)} days")
print(f"  condition map daily rvol vs L3a_rvol_daily: median |diff| {np.median(np.abs(j.rvol - j.L3a_rvol_daily)):.4f}, max {np.max(np.abs(j.rvol - j.L3a_rvol_daily)):.4f}")
dis = j[j.ruleA_daily_num != j.L1_ruleA_daily].index
print(f"  daily Rule A disagreements: first dates {list(dis[:6])} (expected only after the 15 early closes changed the daily series)")

days = np.array(sorted(R.date.unique())); nxt = dict(zip(days[:-1], days[1:]))
L4 = X["L4"]; pre = L4[L4.minute == 569].set_index("date")
bB = pd.read_csv(os.path.join(AN, "playbook_B_blotter_unit_v1.csv")); bB = bB[bB.config.str.startswith("BASE")]
ent = [nxt.get(d) for d in bB.entry_date if d in nxt]
sig = pre.loc[[d for d in ent if d in pre.index], "L4_B_signal_prev"]
print(f"  Playbook B BASE entries {len(bB)}: L4_B_signal_prev = 1 on the next session for {int((sig == 1).sum())} / {len(sig)}")
r958 = L4[L4.minute == 958].set_index("date")
fire = set(r958.index[r958.L4_E_fire == 1]); bE = pd.read_csv(os.path.join(AN, "playbook_E_blotter_unit_v1.csv"))
eb = set(bE[bE.config == "L1=OFF L2=OFF L3=OFF"].entry_date)
print(f"  Playbook E base: blotter entries {len(eb)}, matrix fire days {len(fire)}, both {len(eb & fire)}; blotter only {sorted(eb - fire)[:8]}; matrix only {sorted(fire - eb)[:8]}")
nw = L4[L4.minute == 958].set_index("date").L4_B_signal_now
prv = pd.Series({nxt[d]: v for d, v in nw.items() if d in nxt})
both = pre.L4_B_signal_prev.reindex(prv.index)
ok = np.isfinite(both) & np.isfinite(prv)
print(f"  B signal at 15:59 (1-minute price) vs official-close signal: agree {np.mean(prv[ok] == both[ok]) * 100:.2f}% of {int(ok.sum())} days")
B = X["base"]
print(f"  forward-filled minutes: {int(B.B_ffill.sum())} on {B[B.B_ffill == 1].date.nunique()} sessions; by date (top): "
      f"{B[B.B_ffill == 1].groupby('date').size().sort_values(ascending=False).head(6).to_dict()}")
L2 = X["L2"]
print(f"  ORH known from minute {int(L2[L2.L2_ORH_px.notna()].minute.min())} (expected 599); first touch-band day {L2[L2.L2_band_bp.notna()].date.min()}")
tch = [c for c in L2.columns if c.endswith("_touch") and not c.startswith("L2_sw")]
print(f"  day-level touches: {int((L2[tch].abs() > 0).sum().sum()):,} over {len(tch)} levels; swing-level touch rows: "
      + ", ".join(f"{tf} {int((L2[f'L2_sw{tf}_touch'].abs() > 0).sum()):,}" for tf in ("15m", "1h", "4h", "daily")))
