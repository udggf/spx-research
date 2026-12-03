#!/usr/bin/env python3
"""Plan N6 forward record, step 2 (`n6_fwd_score_train2_v1.py reload | parity | forward`).
The frozen model (n6_out/frozen_v1/, sha256 357a0660...bdac2; the chart model alone) is reloaded from disk and nothing is fitted.
  reload   the reloaded model must reproduce `reference_predictions.npz` (the five sessions left out of the frozen fit) from the
           development inputs. Reads no outcome.
  parity   the forward input path (generated N1 code + the N6 input library + the volatility unit as computed here) must reproduce
           the development inputs, volatility unit and predictions for 10 - 19 Nov 2025. Needs `N6F_PARITY=1 n6_fwd_prep ... SPY` first.
  forward  scores every forward session not yet in the ledger (from `n6_fwd/fwd_SPY_n1.npz`, built by n6_fwd_prep_train2_v1.py),
           stores its scores once, and writes the paper trades. Rule (plan sections 15 and 18): one SPY position at a time; call
           target or put target, whichever scores higher; entry when that score is above zero and at or above the 98th percentile
           of the scores of the previous 60 scored forward sessions; the first 20 forward sessions are scored and not traded;
           9 cents charged a trade. A session once stored is never rescored.
NOT TO BE RUN IN FORWARD MODE before it has been audited."""
import glob, hashlib, json, os, pickle, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import n6_inputs_lib as L

MODE = sys.argv[1]; P = lambda *a: print(*a, flush=True)  # noqa: E731
FD = os.path.join(HERE, "n6_out", "frozen_v1"); FWD = os.path.join(HERE, "n6_fwd"); os.makedirs(os.path.join(FWD, "scores"), exist_ok=True)
FREEZE = "357a0660ee412bc8ba96049295c71e1e7b894bbc2a1b0a32e30ef0e8d47bdac2"; COST = 9.0; ACT = {1: "call_target", 5: "put_target"}
man = json.load(open(os.path.join(FD, "MANIFEST.json")))["files"]
assert hashlib.sha256(json.dumps({k: v for k, v in man.items() if k != "_all"}, sort_keys=True).encode()).hexdigest() == man["_all"] == FREEZE and hashlib.sha256(open(os.path.join(FD, "params.pkl"), "rb").read()).hexdigest() == man["params.pkl"], "the frozen model on disk is not the one that was frozen"
PRM = pickle.load(open(os.path.join(FD, "params.pkl"), "rb")); S1 = PRM["stage1"]
assert S1["arm"] == "A" and PRM["stage2_models"] == [] and PRM["entry_actions"] == [1, 5] and PRM["cents_hurdle"] is False and list(PRM["stage1_names"]) == L.STAGE1
C_ = {"C1": 0, "C2": 1, "C3": 2, "C4": 3, "C5": 4, "C6": 5, "C7": 6, "C8": 7}; M_ = {"M1": 8, "M2": 9, "M3": 10, "M4": 11, "M5": 12, "M6": 13}
PAIRS = [tuple(x) for x in PRM["pairs"]]; ST = S1["standardise"]; KN = S1["knots"]; MED = float(PRM["median_dec_vol_train"])


def z(a, key):
    mu, sd = ST[key]; ok = sd > 1e-9
    return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)


def predict_units(X1):
    """Stage-1 prediction in volatility units, (n, 8), from the 20 stage-1 inputs; the same arithmetic as `design` in n6_gate_train2_v1.py."""
    X1 = np.asarray(X1, np.float64); s = np.searchsorted(S1["q6"], X1[:, 19]).astype(np.float64) - 1.0
    Bz = {j: z(np.column_stack([X1[:, j]] + [np.maximum(X1[:, j] - k, 0.0) for k in KN[j]]), ("b", j)) for j in range(14)}
    blocks = [np.column_stack([Bz[j] for j in range(14)] + [z(np.column_stack([(s == -1.0).astype(float), (s == 1.0).astype(float)]), "s6")])]
    zr = z(X1[:, :14], "raw"); md = z(np.column_stack([X1[:, 14], X1[:, 15], X1[:, 16], X1[:, 17], X1[:, 18], s]), "mods")
    for i, (ch, c, m) in enumerate(PAIRS): blocks.append(z(np.column_stack([Bz[C_[c]][:, a] * Bz[M_[m]][:, k] for a in range(4) for k in range(4)]), ("t", i)))
    for i, (ch, c, m) in enumerate(PAIRS):
        pp = z(np.column_stack([zr[:, C_[c]] * zr[:, M_[m]], np.abs(zr[:, C_[c]]) * zr[:, M_[m]]]), ("p", i))
        blocks.append(z(np.column_stack([pp[:, a] * md[:, k] for a in range(2) for k in range(6)]), ("m", i)))
    PHI = np.column_stack(blocks); assert PHI.shape[1] == 898
    return PHI @ S1["beta"] + S1["intercept"]


def spy_bars(forward):
    """SPY regular-session bars as the N1 builder loads them. Forward: the moomoo history frozen at 25 Nov 2026, then the Yahoo store."""
    if not forward: return L.load_rth("SPY")
    fs = sorted(glob.glob(os.path.join(L.MM, "in", "moomoo", "1m", "SPY", "*.parquet"))); fs = [f for f in fs if "2018-11" <= os.path.basename(f)[:7] <= "2026-11"]
    cols = ["time_key", "open", "high", "low", "close", "volume"]
    raw = pd.concat([pd.read_parquet(f, columns=cols).assign(_y=False) for f in fs] + [pd.read_parquet(os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"), columns=cols).assign(_y=True)], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"]); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    raw = raw[(~raw["_y"] & (raw["date"] <= "2026-11-25")) | (raw["_y"] & (raw["date"] > "2026-11-25"))]
    raw = raw[~(raw["date"].isin({"2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]                 # audit D-S1: no phantom bar after a 13:00 close
    rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True).drop(columns=["time_key", "_y"])
    nb = rth.groupby("date")["m"].size(); return rth[rth["date"].isin(nb.index[nb >= 180])].reset_index(drop=True)      # audit D-S3


def inputs_from(npz_path, forward):
    """The 20 stage-1 inputs and the volatility unit for the decision rows of an N1-format file, through the forward path."""
    D = np.load(npz_path); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); gk = D["dec_gk"].astype(np.int64)
    ctx = D["Xctx"][:, :48].astype(np.float64); x1m = D["X1m"][gk].astype(np.float64)
    rth = spy_bars(forward); F = L.stage1_new(rth); key = L.date_int(rth["date"]) * 1000 + rth["m"].to_numpy(np.int64)
    want = dt * 1000 + tm; j = np.searchsorted(key, want); assert (j < len(key)).all() and (key[j] == want).all(), "a decision row has no bar at its minute"
    N = dict(zip(L.NEW12, F[j].T))
    X1 = np.column_stack([N["c_body5m"], N["c_body_persist3"], N["c_wick_asym"], N["c_range_exp3"], N["c_up_prog15"], N["c_dn_prog15"], N["c_mid_min4"], N["c_mid_max4"],
                          N["m_b1_pos"], x1m[:, 6], ctx[:, 0], ctx[:, 8], N["m_accel3_10"], N["m_rsi6_5m"],
                          N["s_vol_tod5m"], ctx[:, 42], ctx[:, 40], ctx[:, 41], (tm - 570.0) / 390.0, 0.5 * (ctx[:, 4] + ctx[:, 3]) + 0.125 * ctx[:, 28]]).astype(np.float32)
    assert np.isfinite(X1).all()
    # the volatility unit exactly as ag_n1_build_train2_v1.py computes it: prior 14-day mean daily range over the prior close
    db = rth.groupby("date", sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size")); db = db[db["n"] >= 180]
    Dc, Dh, Dl = db["c"].to_numpy(np.float64), db["h"].to_numpy(np.float64), db["l"].to_numpy(np.float64)
    atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).to_numpy(); di = pd.Series(np.arange(len(db)), index=L.date_int(pd.Series(db.index))).reindex(dt).to_numpy()
    assert np.isfinite(di).all(); di = di.astype(np.int64); assert np.isfinite(atr[di]).all()
    vol = (np.maximum(atr[di], 0.0008 * Dc[np.maximum(di - 1, 0)]) / Dc[np.maximum(di - 1, 0)]).astype(np.float32)
    return dt, tm, X1, vol, D["Y_moves"].astype(np.float64), D["Y_exm"].astype(np.int64)


if MODE == "reload":
    R = np.load(os.path.join(FD, "reference_predictions.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz")); rows = R["rows"]
    assert (Z["dec_dt"][rows] == R["dec_dt"]).all() and (Z["dec_tm"][rows] == R["dec_tm"]).all()
    d = float(np.abs(predict_units(Z["X1"][rows]) - R["stage1_units"]).max()); d2 = float(np.abs(R["final_units"] - R["stage1_units"]).max())
    P("[reload] %d rows, %d sessions; largest difference to the frozen run %.3e; stage 2 changed nothing in the frozen run (%.1e)" % (len(rows), len(np.unique(R["dec_dt"])), d, d2))
    ok = d <= 1e-9 and d2 == 0.0; P("N6 RELOAD %s" % ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)

elif MODE == "parity":
    dt, tm, X1, vol, Y, EX = inputs_from(os.path.join(FWD, "parity_SPY_n1.npz"), forward=False)
    A = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
    key = pd.Series(np.arange(len(A["dec_dt"])), index=pd.MultiIndex.from_arrays([A["dec_sym"].astype(int), A["dec_dt"].astype(np.int64), A["dec_tm"].astype(np.int64)]))
    ix = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(dt), int), dt, tm])).to_numpy(); assert np.isfinite(ix).all(); ix = ix.astype(np.int64)
    n_dev = int(((A["dec_sym"] == 0) & (A["dec_dt"] >= dt.min()) & (A["dec_dt"] <= dt.max())).sum())
    res = {"rows": int(len(dt)), "development_rows_in_the_same_days": n_dev, "days": int(len(np.unique(dt))),
           "inputs_largest_difference": float(np.abs(X1.astype(np.float64) - Z["X1"][ix].astype(np.float64)).max()),
           "volatility_unit_largest_difference": float(np.abs(vol.astype(np.float64) - A["dec_vol"][ix].astype(np.float64)).max()),
           "outcomes_largest_difference": float(np.abs(Y - A["Y_moves"][ix].astype(np.float64)).max()), "exit_minutes_differing": int((EX != A["Y_exm"][ix]).sum())}
    R = np.load(os.path.join(FD, "reference_predictions.npz")); rk = pd.Series(np.arange(len(R["rows"])), index=pd.MultiIndex.from_arrays([R["dec_dt"], R["dec_tm"]]))
    m = np.isin(dt, np.unique(R["dec_dt"])); jr = rk.reindex(pd.MultiIndex.from_arrays([dt[m], tm[m]])).to_numpy().astype(np.int64)
    res["predictions_largest_difference_on_the_reference_sessions"] = float(np.abs(predict_units(X1[m]) - R["stage1_units"][jr]).max()); res["reference_rows"] = int(m.sum())
    ok = bool(res["rows"] == n_dev and res["inputs_largest_difference"] == 0.0 and res["volatility_unit_largest_difference"] == 0.0 and res["outcomes_largest_difference"] == 0.0
              and res["exit_minutes_differing"] == 0 and res["predictions_largest_difference_on_the_reference_sessions"] <= 1e-9)
    res["pass"] = ok; json.dump(res, open(os.path.join(FWD, "n6_fwd_parity_results_v1.json"), "w"), indent=1); P(json.dumps(res, indent=1)); P("N6 FORWARD PARITY %s" % ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)

elif MODE == "forward":
    dt, tm, X1, vol, Y, EX = inputs_from(os.path.join(FWD, "fwd_SPY_n1.npz"), forward=True)
    assert int(dt.min()) >= 20261203, "a row before the forward start"
    done = {int(os.path.basename(f)[:8]) for f in glob.glob(os.path.join(FWD, "scores", "*.npz"))}; new = [int(x) for x in np.unique(dt) if int(x) not in done]
    for x in new:                                                            # a session is scored once, from the bars as they are tonight, and never again
        m = dt == x; o = np.argsort(tm[m]); pu = predict_units(X1[m][o]); u = vol[m][o].astype(np.float64) / MED
        fin = os.path.join(FWD, "scores", "%d.npz" % x); tmp = os.path.join(FWD, "scores", ".%d.tmp" % x)          # audit D-S4: atomic write
        with open(tmp, "wb") as fh: np.savez_compressed(fh, tm=tm[m][o], units=pu[:, [1, 5]], u=u, result_c=Y[m][o][:, [1, 5]], exit_m=EX[m][o][:, [1, 5]], inputs_sha=hashlib.sha256(X1[m][o].tobytes()).hexdigest())
        os.replace(tmp, fin)
    days = sorted(int(os.path.basename(f)[:8]) for f in glob.glob(os.path.join(FWD, "scores", "*.npz"))); S = {x: np.load(os.path.join(FWD, "scores", "%d.npz" % x)) for x in days}
    rows = []; trades = []
    for i, x in enumerate(days):
        s = S[x]; su = s["units"].max(axis=1); side = s["units"].argmax(axis=1); rec = {"date": x, "session_no": i + 1, "decisions": int(len(su)), "top_score_units": round(float(su.max()), 4), "traded": 0, "after_cost_c": 0.0, "status": "warm-up (not traded)"}
        if i >= 20:
            thr = float(np.quantile(np.concatenate([S[y]["units"].max(axis=1) for y in days[max(0, i - 60):i]]), 0.98)); busy = -1; rec["status"] = "counted"; rec["bar_units"] = round(thr, 4)
            for j in range(len(su)):
                if su[j] >= thr and su[j] > 0.0 and int(s["tm"][j]) >= busy:
                    a = int(side[j]); busy = int(s["exit_m"][j, a]); r = float(s["result_c"][j, a])
                    trades.append({"date": x, "tm": int(s["tm"][j]), "action": ACT[[1, 5][a]], "score_units": round(float(su[j]), 4), "u": round(float(s["u"][j]), 3), "result_c": round(r, 2), "after_cost_c": round(r - COST, 2)})
                    rec["traded"] += 1; rec["after_cost_c"] = round(rec["after_cost_c"] + r - COST, 2)
        rows.append(rec)
    for fn, df in (("n6_forward_days.csv", pd.DataFrame(rows)), ("n6_forward_trades.csv", pd.DataFrame(trades, columns=["date", "tm", "action", "score_units", "u", "result_c", "after_cost_c"]))):
        df.to_csv(os.path.join(FWD, "." + fn + ".tmp"), index=False); os.replace(os.path.join(FWD, "." + fn + ".tmp"), os.path.join(FWD, fn))
    P("[N6 forward] sessions stored %d (new tonight: %s); counted %d; paper trades %d" % (len(days), new, sum(r["status"] == "counted" for r in rows), len(trades)))
else:
    raise SystemExit("usage: n6_fwd_score_train2_v1.py reload | parity | forward")
