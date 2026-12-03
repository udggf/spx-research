#!/usr/bin/env python3
"""Plan N6, inputs for the development rows (`n6_prep_inputs_train2_v1.py`). Reads NO outcome array.
Writes `ag_n6_inputs.npz`, row for row with `ag_n1_dataset.npz` (425,088 rows, four symbols, five-minute decisions to 19 Nov 2025):
  X1   (n, 20)  the stage-1 inputs in the order of n6_inputs_lib.STAGE1; the last column is the raw larger-frame scalar
                0.5 * (daily band + 4-hour band) + 0.125 * daily EMA stack, cut to three bands inside each fit, never here
  D5   (n, 5)   the day-level inputs, raw: prior-day VIX, its 5-day change, the opening gap, the daily RSI, the push from the open
  XM   (n, 42)  the other-market columns rebuilt with forward fill only (no back-fill), compared here with the A15 file
Checks printed and stored: every decision row finds its bar; the rebuilt 5-minute body equals the stored one; every input is finite;
how many other-market values differ from the A15 file. Allowed dates only (guard asserted)."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); gk = D["dec_gk"].astype(np.int64)
H.refuse(dt, "N6 inputs"); assert H.keep(dt).all()
ctx = D["Xctx"][:, :48].astype(np.float64); x1m = D["X1m"][gk].astype(np.float64); x5m = D["X5m"][gk].astype(np.float64); n = len(dt)
rep = {"rows": int(n), "by_symbol": {}}

new12 = np.full((n, 12), np.nan)
for s, name in enumerate(L.SYMS4):
    rth = L.load_rth(name); F = L.stage1_new(rth)
    key = L.date_int(rth["date"]) * 1000 + rth["m"].to_numpy(np.int64); assert (np.diff(key) > 0).all()
    rows = np.where(sym == s)[0]; want = dt[rows] * 1000 + tm[rows]; j = np.searchsorted(key, want)
    assert (j < len(key)).all() and (key[j] == want).all(), "%s: a decision row has no bar at its minute" % name
    new12[rows] = F[j]
    stored = x5m[rows, 0]; mine = F[j, 0]                                   # the 5-minute body is stored in the N1 file too (float16)
    rep["by_symbol"][name] = {"rows": int(len(rows)), "bars": int(len(rth)), "largest_gap_to_stored_5m_body": round(float(np.nanmax(np.abs(stored - mine))), 5)}
    P("[N6 prep] %s: %d rows on %d bars; largest gap to the stored 5-minute body %.5f [%.0fs]" % (name, len(rows), len(rth), rep["by_symbol"][name]["largest_gap_to_stored_5m_body"], time.time() - T0))
assert np.isfinite(new12).all(), "a new stage-1 input is not finite on a decision row: %s" % dict(zip(L.NEW12, (~np.isfinite(new12)).sum(axis=0).tolist()))

N = dict(zip(L.NEW12, new12.T))
X1 = np.column_stack([N["c_body5m"], N["c_body_persist3"], N["c_wick_asym"], N["c_range_exp3"], N["c_up_prog15"], N["c_dn_prog15"], N["c_mid_min4"], N["c_mid_max4"],
                      N["m_b1_pos"], x1m[:, 6], ctx[:, 0], ctx[:, 8], N["m_accel3_10"], N["m_rsi6_5m"],
                      N["s_vol_tod5m"], ctx[:, 42], ctx[:, 40], ctx[:, 41], (tm - 570.0) / 390.0, 0.5 * (ctx[:, 4] + ctx[:, 3]) + 0.125 * ctx[:, 28]]).astype(np.float32)
assert X1.shape == (n, 20) and np.isfinite(X1).all() and len(L.STAGE1) == 20
D5 = np.column_stack([ctx[:, 43], ctx[:, 44], ctx[:, 45], ctx[:, 13], ctx[:, 31]]).astype(np.float32); assert np.isfinite(D5).all()

# other markets, forward fill only
spy = L.load_rth("SPY", cols=("close",)); nb = spy.groupby("date", sort=True)["m"].size(); spy = spy[spy["date"].isin(nb.index[nb >= 180])].reset_index(drop=True)
closes = {s: (spy if s == "SPY" else L.load_rth(s, cols=("close",)))[["date", "m", "close"]] for s in L.XS}
kx, XMall, filled = L.xmkt_columns(spy, closes)
want = dt * 1000 + tm; j = np.searchsorted(kx, want); assert (j < len(kx)).all() and (kx[j] == want).all(), "a decision has no SPY bar in the other-market grid"
XM = XMall[j]; assert XM.shape == (n, 42) and np.isfinite(XM).all()
A = np.load(os.path.join(HERE, "ag_a15_dataset.npz")); ka = A["dec_dt"].astype(np.int64) * 1000 + A["dec_tm"].astype(np.int64)
ia = pd.Series(np.arange(len(ka)), index=ka); ia = ia[~ia.index.duplicated()].reindex(want).to_numpy(); ok = np.isfinite(ia)
dif = np.abs(A["Xctx"][ia[ok].astype(np.int64)][:, 48:90].astype(np.float32) - XM[ok])
rep["other_markets"] = {"rows_compared_with_a15": int(ok.sum()), "values_differing_by_more_than_1e-6": int((dif > 1e-6).sum()), "rows_with_any_difference": int((dif > 1e-6).any(axis=1).sum()),
                        "largest_difference": round(float(dif.max()), 6), "minutes_filled_forward_by_symbol": filled}
P("[N6 prep] other markets: %s" % rep["other_markets"])
q = np.quantile(X1, [0.01, 0.5, 0.99], axis=0)
rep["stage1_quantiles_1_50_99"] = {nm: [round(float(q[0, i]), 3), round(float(q[1, i]), 3), round(float(q[2, i]), 3)] for i, nm in enumerate(L.STAGE1)}
for nm, v in rep["stage1_quantiles_1_50_99"].items(): P("   %-16s 1%% %8.3f  median %8.3f  99%% %8.3f" % (nm, v[0], v[1], v[2]))
np.savez_compressed(os.path.join(HERE, "ag_n6_inputs.npz"), dec_sym=sym.astype(np.int8), dec_dt=dt.astype(np.int32), dec_tm=tm.astype(np.int16), X1=X1, D5=D5, XM=XM,
                    stage1_names=np.array(L.STAGE1), d5_names=np.array(["vix", "vix_c5", "gap", "d_rsi", "d_push"]))
json.dump(rep, open(os.path.join(HERE, "n6_prep_report_v1.json"), "w"), indent=1)
P("N6_PREP_END rows %d [%.0fs]" % (n, time.time() - T0))
