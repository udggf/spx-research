#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, sections 1, 3, 4: tree rungs B0 / B1 / B2 (LightGBM), out-of-fold scores.
Modes (argv[1]): noise   - outcomes replaced by another kept day's outcomes of the same era (one seeded day permutation, all symbols)
                 planted - the noise outcomes plus the planted effect (section 8.4); 'planted_shuf' also swaps every B2-only column
                           with the same columns of another day of the same symbol and era (seeded, same clock time)
                 real    - real outcomes (only after the audit, rehearsals and prereg update)
Scheme (argv[2]): folds (six calendar folds) | wf (walk-forward). Rungs: argv[3:] (default B0 B1 B2).
Writes lw_out/oof_<mode>_<scheme>_<rung>.parquet with sym, di, m, fold, score (= [pred(x) - pred(mirror(x))] / 2)."""
import json, os, sys, time
import numpy as np, pandas as pd
import lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
PLB = sys.argv[sys.argv.index("--placebo") + 1] if "--placebo" in sys.argv else ""          # b2 / b12: the extra columns come from other days (audit B1)
if PLB: assert PLB in ("b2", "b12"); i_ = sys.argv.index("--placebo"); del sys.argv[i_:i_ + 2]
CO = "--co" in sys.argv
if CO: sys.argv.remove("--co")
OUT = os.path.join(HERE, "lw_out"); FD = os.path.join(HERE, "lw_out_co") if CO else OUT; TAG = ("_co" if CO else "") + (f"_pl{PLB}" if PLB else ""); SEED = 20261204
MODE, SCHEME = sys.argv[1], sys.argv[2]; RUNGS = sys.argv[3:] or ["B0", "B1", "B2"]
assert MODE in ("noise", "planted", "planted_shuf", "planted_shuf_b12", "planted_b0", "planted_x", "real") and SCHEME in ("folds", "wf")
SMOKE = os.environ.get("LW_SMOKE") == "1"; assert not (SMOKE and MODE == "real")                # one fold, one seed: only to rehearse the run script
if MODE == "real": assert os.path.exists(os.path.join(OUT, "REAL_RUN_ALLOWED")), "real run needs the audit + rehearsals + prereg update first"
TRAIN = ["SPY", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK"]; SCORE_ONLY = ["GLD", "TLT"]
COLS = json.load(open(os.path.join(OUT, "lw_columns.json"))); MIR = json.load(open(os.path.join(OUT, "lw_mirror_map.json")))
FEATS = {"B0": COLS["B0"], "B1": COLS["B0"] + COLS["B1"], "B2": COLS["B0"] + COLS["B1"] + COLS["B2"]}
FOLDS = [(1, 20181101, 20191231), (2, 20200101, 20201231), (3, 20220101, 20221231), (4, 20230101, 20231231), (5, 20240101, 20241231), (6, 20250101, 20251119)]
P = dict(objective="huber", alpha=2.0, num_leaves=31, max_depth=6, min_data_in_leaf=2000, learning_rate=0.03, feature_fraction=0.5,
         bagging_fraction=0.5, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=7, verbose=-1)
T0 = time.time(); log = lambda *a: print("[%6.0fs]" % (time.time() - T0), *a, flush=True)  # noqa: E731

# ---------------- data ----------------
D = []
for s in TRAIN + SCORE_ONLY:
    F = pd.read_parquet(os.path.join(FD, f"feat_{s}.parquet")); D.append(F)
D = pd.concat(D, ignore_index=True); D["fold"] = 0
for k, a, b in FOLDS: D.loc[(D["di"] >= a) & (D["di"] <= b), "fold"] = k
DAYS = np.sort(D["di"].unique()); DPOS = {d: i for i, d in enumerate(DAYS)}; D["dpos"] = D["di"].map(DPOS)
log("rows", len(D))

# ---------------- outcomes ----------------
Y = np.full(len(D), np.nan)
for s in TRAIN + SCORE_ONLY:
    ix = np.where(D["sym"].to_numpy() == s)[0]; y, _ = LC.outcome_y(D.iloc[ix][["di", "m"]], s, 15); Y[ix] = y
if MODE != "real":                                              # one seeded permutation of days within era
    rng = np.random.default_rng(SEED); perm = {}
    for e in (1, 2):
        ds = np.array(sorted(D.loc[D["era"] == e, "di"].unique())); sh = ds.copy()
        while True:
            rng.shuffle(sh)
            if not np.any(sh == ds): break
        perm.update(dict(zip(ds, sh)))
    key = pd.Series(Y, index=pd.MultiIndex.from_arrays([D["sym"], D["di"], D["m"]]))
    Y = key.reindex(pd.MultiIndex.from_arrays([D["sym"], D["di"].map(perm), D["m"]])).to_numpy()
if MODE == "planted_b0":                                                                      # effect placed on B0 inputs only (distance from the 6-bar high / low)
    Y = Y - 0.03 * np.nan_to_num(np.clip((D["b0_dist_lo"] - D["b0_dist_hi"]).to_numpy(), -3, 3)); log("planted_b0: graded effect on B0 inputs only")   # weak and graded, so the baseline is fitted imperfectly
if MODE == "planted_x":                                                                       # wick x momentum only: big wick = reversal when the 15m RSI is stretched towards it, continuation otherwise
    c = json.load(open(os.path.join(OUT, "lw_dry_v1.json")))["planted_c"]; uw, lw = D["b2_m5_0_uw"], D["b2_m5_0_lw"]
    up, dn = (uw >= c) & (uw > lw), (lw >= c) & (lw > uw); dr_ = np.where(up, 1, np.where(dn, -1, 0)); st = dr_ * D["b0_rsi15"].to_numpy()
    k_ = pd.MultiIndex.from_frame(D[["sym", "di", "m"]]).isin(pd.MultiIndex.from_frame(LC.push_moments("SPY").assign(sym="SPY")[["sym", "di", "m"]]))
    t_ = float(np.nanmedian(st[k_ & (dr_ != 0)])); Y = Y + np.where(dr_ != 0, np.where(st >= t_, -0.15, 0.15) * dr_, 0.0)   # count-only threshold: half the wicks at SPY push moments
    log("planted_x c", c, "rsi15 threshold", round(t_, 2), "stretched share of wicks, all rows", round(float(np.nanmean(st[dr_ != 0] >= t_)), 3), "push wicks", int((k_ & (dr_ != 0)).sum()))
if MODE in ("planted", "planted_shuf", "planted_shuf_b12"):
    c = json.load(open(os.path.join(OUT, "lw_dry_v1.json")))["planted_c"]
    up = (D["b2_m5_0_uw"] >= c) & (D["b2_m5_0_uw"] > D["b2_m5_0_lw"]); dn = (D["b2_m5_0_lw"] >= c) & (D["b2_m5_0_lw"] > D["b2_m5_0_uw"])
    Y = Y - 0.15 * up.to_numpy() + 0.15 * dn.to_numpy(); log("planted c", c, "up share", float(up.mean()), "dn share", float(dn.mean()))
if MODE in ("planted_shuf", "planted_shuf_b12") or PLB:                                                                    # B2-only columns from another day, same symbol / era / clock
    rng2 = np.random.default_rng(SEED + 1); b2 = COLS["B2"] if MODE == "planted_shuf" or PLB == "b2" else COLS["B1"] + COLS["B2"]
    for s in TRAIN + SCORE_ONLY:
        for e in (1, 2):
            ix = np.where((D["sym"].to_numpy() == s) & (D["era"].to_numpy() == e))[0]
            if not len(ix): continue
            ds = np.array(sorted(D["di"].iloc[ix].unique())); sh = ds.copy(); rng2.shuffle(sh)
            while np.any(sh == ds): rng2.shuffle(sh)
            mp = dict(zip(ds, sh))
            sub = D.iloc[ix][["di", "m"] + b2].set_index(["di", "m"])
            D.loc[D.index[ix], b2] = sub.reindex(pd.MultiIndex.from_arrays([D["di"].iloc[ix].map(mp), D["m"].iloc[ix]])).to_numpy()
D["y"] = Y.astype(np.float32); log("labels", int(np.isfinite(Y).sum()))


def mirror(X, cols):
    return np.column_stack([X[:, cols.index(MIR[c][0])] * MIR[c][1] for c in cols]).astype(np.float32)


def fit_predict(tr, te, cols):
    """train on rows tr (as is + mirrored, label negated), inner early stopping on the last 15% of training days (20 sessions purged); score te"""
    tr = tr[np.isfinite(D["y"].to_numpy()[tr]) & np.isin(D["sym"].to_numpy()[tr], TRAIN)]
    tdays = np.sort(D["dpos"].to_numpy()[tr]); cut = np.unique(tdays)[int(len(np.unique(tdays)) * 0.85)]
    inner_tr = tr[D["dpos"].to_numpy()[tr] < cut - 20]; inner_va = tr[D["dpos"].to_numpy()[tr] >= cut]
    def mat(ix):
        X = D[cols].to_numpy(np.float32)[ix]; y = D["y"].to_numpy()[ix]; return np.vstack([X, mirror(X, cols)]), np.concatenate([y, -y])
    Xt, yt = mat(inner_tr); Xv, yv = mat(inner_va)
    dt = lgb.Dataset(Xt, yt, free_raw_data=False); dv = lgb.Dataset(Xv, yv, reference=dt, free_raw_data=False)
    Xe = D[cols].to_numpy(np.float32)[te]; Xem = mirror(Xe, cols); pe = np.zeros(len(te)); nt = []
    for k in range(1 if SMOKE else 5):
        p = dict(P, seed=SEED + k, bagging_seed=SEED + k, feature_fraction_seed=SEED + k)
        bst = lgb.train(p, dt, num_boost_round=1500, valid_sets=[dv], callbacks=[lgb.early_stopping(100, verbose=False)])
        n = max(bst.best_iteration or 1500, 100); nt.append(n)
        pe += (bst.predict(Xe, num_iteration=n) - bst.predict(Xem, num_iteration=n)) / 2 / 5
    return pe, nt


for rung in RUNGS:
    cols = FEATS[rung]; scores = np.full(len(D), np.nan); fold_col = np.zeros(len(D), int); info = []
    if SCHEME == "folds":
        for k, a, b in (FOLDS[:1] if SMOKE else FOLDS):
            te = np.where(D["fold"].to_numpy() == k)[0]; lo, hi = D["dpos"].to_numpy()[te].min(), D["dpos"].to_numpy()[te].max()
            dp = D["dpos"].to_numpy(); tr = np.where((D["fold"].to_numpy() != k) & ((dp < lo - 20) | (dp > hi + 20)))[0]
            pe, nt = fit_predict(tr, te, cols); scores[te] = pe; fold_col[te] = k; info.append({"fold": k, "trees": nt}); log(rung, "fold", k, "trees", nt)
    else:
        for k in (3, 4, 5, 6):
            te = np.where(D["fold"].to_numpy() == k)[0]; lo = D["dpos"].to_numpy()[te].min()
            tr = np.where((D["fold"].to_numpy() < k) & (D["fold"].to_numpy() > 0) & (D["dpos"].to_numpy() < lo - 20))[0]
            pe, nt = fit_predict(tr, te, cols); scores[te] = pe; fold_col[te] = k; info.append({"fold": k, "trees": nt}); log(rung, "wf", k, "trees", nt)
    o = D[["sym", "di", "m", "era"]].copy(); o["fold"] = fold_col; o["score"] = scores.astype(np.float32); o["y"] = D["y"]
    o.to_parquet(os.path.join(OUT, f"oof_{MODE}{TAG}_{SCHEME}_{rung}.parquet"), index=False)
    json.dump(info, open(os.path.join(OUT, f"oof_{MODE}{TAG}_{SCHEME}_{rung}.json"), "w")); log("saved", rung)
log("LW_TRAIN_END")
