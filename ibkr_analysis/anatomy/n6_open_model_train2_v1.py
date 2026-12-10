#!/usr/bin/env python3
"""Plan N6, description of the frozen model (`n6_open_model_train2_v1.py`). Descriptive only: nothing is fitted, nothing is changed,
no reserved period is read. It uses the 907 trades of the gate (2022 - 19 Nov 2025, already seen) and the frozen parameters.
  1. Where the inputs sit when it enters a call and when it enters a put (percentile among all SPY decisions of 2022 - Nov 2025).
  2. Which parts of the frozen model speak at those entries (additive part and the five interaction channels; the leading pairs).
  3. How the gate trades split by side, time of day, volatility and holding time (after the 9-cent cost).
Note: the trades were made by the fold models of the gate; the frozen model is the same design fitted on all the years, so item 2 is
the frozen model's reading of those moments, in sample for it."""
import json, os, pickle, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "N6 open model")
X1 = Z["X1"].astype(np.float64); EX = D["Y_exm"].astype(np.int64); vol = D["dec_vol"].astype(np.float64)
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); PRM = pickle.load(open(os.path.join(HERE, "n6_out", "frozen_v1", "params.pkl"), "rb")); S1 = PRM["stage1"]
spy = np.where((sym == 0) & (dt >= 20220110) & (dt <= 20251119))[0]
key = pd.Series(np.arange(len(dt)), index=pd.MultiIndex.from_arrays([sym, dt, tm])); ti = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(T), int), T["date"], T["tm"]])).to_numpy().astype(np.int64)
call = (T["action"] == 1).to_numpy(); net = T["result_c"].to_numpy() - 9.0
PLAIN = {"c_body5m": "5-minute candle body (up +, down -)", "c_body_persist3": "last 3 one-minute bodies, same way (up +)", "c_wick_asym": "tails: lower longer (+) or upper longer (-)", "c_range_exp3": "last 3 bars wide against normal",
         "c_up_prog15": "new highs against the prior 15 minutes", "c_dn_prog15": "new lows against the prior 15 minutes", "c_mid_min4": "lowest distance from the 1m middle line, 4 bars", "c_mid_max4": "highest distance from the 1m middle line, 4 bars",
         "m_b1_pos": "position in the 1-minute band", "m_b5_pos": "position in the 5-minute band", "m_b15_pos": "position in the 15-minute band", "m_slp5": "slope of the 5-minute middle line", "m_accel3_10": "acceleration (3 bars against 10)", "m_rsi6_5m": "5-minute RSI",
         "s_vol_tod5m": "volume against the same minute of past days", "s_bw5_r": "band width against normal", "s_dist_sup15": "room down to support", "s_dist_res15": "room up to resistance", "s_frac_day": "time of day (0 open, 1 close)", "s_htf_raw": "daily and 4-hour side (up +)"}
out = {"entries": {}}
P("== 1. Where each input sits at entry: median percentile among all SPY moments of 2022 - Nov 2025 (50 = ordinary)")
P("   %-46s %10s %10s" % ("input", "calls (%d)" % call.sum(), "puts (%d)" % (~call).sum()))
for j, nm in enumerate(L.STAGE1):
    base = np.sort(X1[spy, j]); pc = lambda v: 100.0 * np.searchsorted(base, v, side="right") / len(base)  # noqa: E731
    a = float(np.median(pc(X1[ti[call], j]))); b = float(np.median(pc(X1[ti[~call], j]))); out["entries"][nm] = [round(a), round(b)]
    P("   %-46s %10.0f %10.0f%s" % (PLAIN[nm], a, b, "   <--" if max(abs(a - 50), abs(b - 50)) >= 20 else ""))

# 2. the frozen model's channels at those entries
C_ = {"C1": 0, "C2": 1, "C3": 2, "C4": 3, "C5": 4, "C6": 5, "C7": 6, "C8": 7}; M_ = {"M1": 8, "M2": 9, "M3": 10, "M4": 11, "M5": 12, "M6": 13}; ST = S1["standardise"]; KN = S1["knots"]; PAIRS = [tuple(x) for x in PRM["pairs"]]
def z(a, k): mu, sd = ST[k]; ok = sd > 1e-9; return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)
Xr = X1[ti]; s = np.searchsorted(S1["q6"], Xr[:, 19]).astype(np.float64) - 1.0
Bz = {j: z(np.column_stack([Xr[:, j]] + [np.maximum(Xr[:, j] - k, 0.0) for k in KN[j]]), ("b", j)) for j in range(14)}
blocks = [np.column_stack([Bz[j] for j in range(14)] + [z(np.column_stack([(s == -1.0).astype(float), (s == 1.0).astype(float)]), "s6")])]; lab = ["additive (each read alone)"] * 58
zr = z(Xr[:, :14], "raw"); md = z(np.column_stack([Xr[:, 14], Xr[:, 15], Xr[:, 16], Xr[:, 17], Xr[:, 18], s]), "mods")
NAME = {"I1": "stretch x candle rejection or thrust", "I2": "speed x candle persistence", "I3": "break or stall x trend"}
for i, (ch, c, m) in enumerate(PAIRS):
    blocks.append(z(np.column_stack([Bz[C_[c]][:, a] * Bz[M_[m]][:, k] for a in range(4) for k in range(4)]), ("t", i))); lab += [NAME[ch]] * 16
pairlab = []
for i, (ch, c, m) in enumerate(PAIRS):
    pp = z(np.column_stack([zr[:, C_[c]] * zr[:, M_[m]], np.abs(zr[:, C_[c]]) * zr[:, M_[m]]]), ("p", i))
    blocks.append(z(np.column_stack([pp[:, a] * md[:, k] for a in range(2) for k in range(6)]), ("m", i))); lab += [("the same, adjusted by volume and band width" if k < 2 else "the same, adjusted by room, time of day and the larger frame") for a in range(2) for k in range(6)]
PHI = np.column_stack(blocks); lab = np.array(lab); beta = S1["beta"]; act = T["action"].to_numpy()
contrib = {}
for g in pd.unique(lab):
    cols = lab == g; v = np.where(call, PHI[:, cols] @ beta[cols, 1], PHI[:, cols] @ beta[cols, 5]); contrib[g] = v
tot = sum(np.abs(v).mean() for v in contrib.values())
P("\n== 2. What speaks in the frozen model at these entries (share of the absolute contribution to the chosen side's score)")
out["channels"] = {}
for g, v in sorted(contrib.items(), key=lambda kv: -np.abs(kv[1]).mean()):
    out["channels"][g] = round(100 * float(np.abs(v).mean() / tot), 1); P("   %-62s %5.1f%%   (pushes towards the trade on %2.0f%% of entries)" % (g, out["channels"][g], 100 * float((v > 0).mean())))
INP = L.STAGE1; pc_ = []
for i, (ch, c, m) in enumerate(PAIRS):
    cols = np.zeros(898, bool); cols[58 + 16 * i:58 + 16 * (i + 1)] = True; cols[58 + 480 + 12 * i:58 + 480 + 12 * (i + 1)] = True
    v = np.where(call, PHI[:, cols] @ beta[cols, 1], PHI[:, cols] @ beta[cols, 5]); pc_.append((float(np.abs(v).mean()), "%s  WITH  %s" % (PLAIN[INP[C_[c]]], PLAIN[INP[M_[m]]])))
P("   leading candle-with-momentum pairs (surface and its adjustments together):")
out["pairs"] = []
for v, nm in sorted(pc_, reverse=True)[:6]: out["pairs"].append([nm, round(100 * v / tot, 1)]); P("      %5.1f%%  %s" % (100 * v / tot, nm))

# 3. splits of the gate trades (already seen; after cost)
def line(m, nm):
    if m.sum() < 5: return
    v = net[m]; g = T["date"].to_numpy()[m]; sgrp = pd.Series(v - v.mean()).groupby(g).sum().to_numpy(); G = len(sgrp); se = float(np.sqrt((sgrp ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1)))
    out.setdefault("splits", {})[nm] = [int(m.sum()), round(float(v.mean()), 1), round(se, 1)]; P("   %-34s trades %4d   after cost %+7.1f +- %5.1f   winners %2.0f%%" % (nm, m.sum(), v.mean(), se, 100 * (T["result_c"].to_numpy()[m] > 0).mean()))
hold = EX[ti, act] - T["tm"].to_numpy(); u = T["u"].to_numpy(); hr = T["tm"].to_numpy() // 60
P("\n== 3. The 907 gate trades, after the 9-cent cost (seen data; a description, not a rule)")
line(call, "calls"); line(~call, "puts")
for lo, hi, nm in ((9, 10, "entered before 11:00"), (11, 12, "11:00 - 13:00"), (13, 14, "13:00 - 15:00"), (15, 16, "after 15:00")): line((hr >= lo) & (hr <= hi), nm)
for lo, hi, nm in ((0, 0.8, "calm (volatility under 0.8 of normal)"), (0.8, 1.3, "normal (0.8 to 1.3)"), (1.3, 99, "volatile (above 1.3)")): line((u >= lo) & (u < hi), nm)
for lo, hi, nm in ((0, 15, "held under 15 minutes"), (15, 45, "held 15 to 45 minutes"), (45, 999, "held over 45 minutes")): line((hold >= lo) & (hold < hi), nm)
P("   median holding time %d minutes; trades a traded day %.2f" % (int(np.median(hold)), len(T) / T["date"].nunique()))
json.dump(out, open(os.path.join(HERE, "n6_out", "n6_open_model_v1.json"), "w"), indent=1)
P("OPEN_MODEL_END")
