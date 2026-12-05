#!/usr/bin/env python3
"""PREREG_2026-12-05_quote-rejection-at-levels_v1.md: does the quote model (Q) beat the price-only model (P) on the rejection of a level touch?
Modes: noise  - outcomes swapped with another event of the same era, side and half-hour (seeded); must be silent
       planted - noise outcomes plus 0.30 x sign(q_flow_post) (a quote-only effect): Q must beat P
       real   - real outcomes, only with qr_out/QR_RUN_ALLOWED (after the audit and the two rehearsals)
Development events only (sessions to 3 Jul 2023). Writes qr_out/qr_<mode>.json. The sealed 40% is never opened here."""
import json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "qr_out"); MODE = sys.argv[1]; SEED, NB = 20261206, 20000; assert MODE in ("noise", "planted", "dayflip", "planted60", "sealedtest", "real", "shown3", "sealed"); SEALED = MODE in ("sealed", "sealedtest"); HZ = 180 if MODE == "shown3" else 600              # shown3: the 3-minute version, shown only, after the real run
if MODE == "shown3": assert os.path.exists(os.path.join(OUT, "qr_real.json"))
import hashlib
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("qr_test_train2_v1.py", "qr_features_train2_v1.py", "qr_events_train2_v1.py", "lw_common.py", os.path.join("qr_out", "feat_dev_v2.parquet"))}
if MODE == "sealed":                                                                            # opened once, only after a development pass and its freeze
    assert json.load(open(os.path.join(OUT, "qr_real.json")))["pass"] and os.path.exists(os.path.join(OUT, "QR_SEALED_ALLOWED")) and not os.path.exists(os.path.join(OUT, "qr_sealed.json")), "sealed: one read, after a pass"
    assert json.load(open(os.path.join(OUT, "frozen_real", "FROZEN.json")))["sha"] == SHA, "code or data changed since the freeze"; os.remove(os.path.join(OUT, "QR_SEALED_ALLOWED"))
if MODE == "real":
    assert os.path.exists(os.path.join(OUT, "QR_RUN_ALLOWED")) and not os.path.exists(os.path.join(OUT, "qr_real.json")), "one real run only"
    for k in ("noise", "planted", "dayflip", "planted60", "sealedtest"): assert json.load(open(os.path.join(OUT, f"qr_{k}.json")))["sha"] == SHA, f"rehearsal {k} is from other code"
    os.remove(os.path.join(OUT, "QR_RUN_ALLOWED"))
F = pd.read_parquet(os.path.join(OUT, "feat_sealed_v2.parquet" if MODE == "sealed" else "feat_dev_v2.parquet")); assert int(F["di"].min()) > 20230703 if MODE == "sealed" else int(F["di"].max()) <= 20230703; DROP = {"stale": 0, "bad_quote": 0, "no_close": 0}; px = LC.Px(LC.data("SPY")); rng = np.random.default_rng(SEED)
Q = [c for c in F if c.startswith("q_")]; P = [c for c in F if c not in Q and c not in ("i", "di", "m", "era", "t0", "td", "u10")]


def outcome():
    y = np.full(len(F), np.nan)
    for r, (i, di, m, s, td, u) in enumerate(zip(F["i"], F["di"], F["m"], F["side"], F["td"], F["u10"])):
        z = np.load(os.path.join(OUT, "sec", f"{di}_{m:03d}_{'u' if s > 0 else 'd'}.npz")); t = z["t"].astype(float); k = int(np.searchsorted(t, td + 1, side="right")) - 1
        if k < 0 or t[k] < td - 1: DROP["stale"] += 1; continue
        e = float((z["bp"][k] + z["ap"][k]) / 2); lab = int(np.ceil((m * 60 - 80 + td + 1 + HZ) / 60)); j = lab - 571
        if not (z["bp"][k] > 0 and z["ap"][k] >= z["bp"][k] and z["ap"][k] - z["bp"][k] < 0.5): DROP["bad_quote"] += 1; continue                      # first minute close at least 10 minutes after entry
        c = px.CM[px.row[di], j] if j < px.CM.shape[1] else np.nan
        if not np.isfinite(c): DROP["no_close"] += 1
        else: y[r] = np.clip(-s * (c - e) / (u * np.sqrt(HZ / 600)), -4, 4)                              # positive = moved away from the level
    return y


y = outcome(); F["y"] = y; F = F[F["y"].notna()].reset_index(drop=True)
y_real = F["y"].to_numpy().copy()
if MODE not in ("real", "shown3", "sealed"):
    g = F.groupby(["era", "side", (F["m"] // 30)]).cumcount(); pool = {k: v.index.to_numpy() for k, v in F.groupby(["era", "side", (F["m"] // 30)])}; perm = np.empty(len(F), int)
    for k, ix in pool.items(): perm[ix] = ix[rng.permutation(len(ix))]
    F["y"] = F["y"].to_numpy()[perm]
    F["y"] = F["y"] - F["y"].mean()                                                             # rehearsals never show the real average outcome
    if MODE == "dayflip":                                                                    # each day keeps its own outcomes but with one random sign per day: tests the block bootstrap
        F["y"] = y_real - y_real.mean(); f_ = {d: rng.choice([-1.0, 1.0]) for d in F["di"].unique()}; F["y"] = F["y"] * F["di"].map(f_).to_numpy()
    if MODE in ("planted", "planted60", "sealedtest"): F["y"] = F["y"] + (0.30 if MODE == "planted" else 0.60) * np.sign(F["q_flow_post"]).fillna(0)
if MODE == "sealedtest": ud_ = np.sort(F["di"].unique()); F = F[F["di"] >= ud_[int(0.85 * len(ud_))]].reset_index(drop=True)                       # the freeze and the sealed code rehearsed on planted outcomes
if SEALED: ud_ = np.sort(F["di"].unique()); F["era"] = np.where(F["di"] < ud_[len(ud_) // 2], 1, 2)                                                   # the two halves
# folds: five runs of days, 5 sessions purged on each side
days = np.sort(F["di"].unique()); dp = {d: i for i, d in enumerate(days)}; pos = F["di"].map(dp).to_numpy(); fold = np.zeros(len(F), int) if SEALED else pos * 5 // len(days)
PAR = dict(objective="huber", alpha=2.0, num_leaves=15, min_data_in_leaf=150, learning_rate=0.03, feature_fraction=0.6, bagging_fraction=0.7, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
pp = np.arange(len(F))                                                                       # placebo: the quote inputs of ANOTHER touch of the same day (days with one touch keep their own, counted)
for k, ix in F.groupby("di").groups.items():
    ix = np.asarray(ix)
    if len(ix) > 1: pp[ix] = np.roll(ix, 1 + rng.integers(0, len(ix) - 1))
PL = F[Q].iloc[pp].reset_index(drop=True)


def oof(cols, X):
    out = np.full(len(F), np.nan); yv = F["y"].to_numpy()
    for k in range(5):
        te = np.where(fold == k)[0]; lo, hi = pos[te].min(), pos[te].max(); tr = np.where((pos < lo - 5) | (pos > hi + 5))[0]; ud = np.unique(pos[tr]); cut = ud[int(0.85 * len(ud))]
        a, b = tr[pos[tr] < cut - 5], tr[pos[tr] >= cut]; s = np.zeros(len(te))
        for sd in range(5):
            m = lgb.train(dict(PAR, seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(X[a], yv[a]), num_boost_round=800, valid_sets=[lgb.Dataset(X[b], yv[b])], callbacks=[lgb.early_stopping(50, verbose=False)]); s += m.predict(X[te], num_iteration=max(m.best_iteration or 800, 30)) / 5
        out[te] = s
    return out


XP = F[P].to_numpy(float); XQ = np.column_stack([XP, F[Q].to_numpy(float)]); XL = np.column_stack([XP, PL.to_numpy(float)])
FZ = os.path.join(OUT, "frozen_real" if MODE == "sealed" else "frozen_planted60" if MODE == "sealedtest" else f"frozen_{MODE}")


def final_fit(nm, X):                                                                         # trained before the last 15% of days (5 sessions apart), stopped on those days
    yv_ = F["y"].to_numpy(); cut = int(0.85 * len(days)); a, b = np.where(pos < cut - 5)[0], np.where(pos >= cut)[0]; s = np.zeros(len(b))
    for sd in range(5):
        m = lgb.train(dict(PAR, seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(X[a], yv_[a]), num_boost_round=800, valid_sets=[lgb.Dataset(X[b], yv_[b])], callbacks=[lgb.early_stopping(50, verbose=False)])
        n = max(m.best_iteration or 800, 30); m.save_model(os.path.join(FZ, f"{nm}_{sd}.txt"), num_iteration=n); s += m.predict(X[b], num_iteration=n) / 5
    return s


def frozen(nm, X): return np.mean([lgb.Booster(model_file=os.path.join(FZ, f"{nm}_{sd}.txt")).predict(X) for sd in range(5)], axis=0)


if SEALED:
    FR = json.load(open(os.path.join(FZ, "FROZEN.json"))); assert FR["P"] == P and FR["Q"] == Q; sP, sQ, sL = frozen("P", XP), frozen("Q", XQ), frozen("L", XL)
else: sP, sQ, sL = oof(P, XP), oof(P + Q, XQ), oof(P + Q, XL)
yv = F["y"].to_numpy(); era = F["era"].to_numpy()
blk = {d: (e, i // 5) for e in (1, 2) for i, d in enumerate(np.sort(F.loc[F["era"] == e, "di"].unique()))}; ids = sorted(set(blk.values())); bix = {b: i for i, b in enumerate(ids)}; be = np.array([b[0] for b in ids]); bk = np.array([bix[blk[d]] for d in F["di"]])


def C_of(sb, ss):
    c = np.full(len(F), np.nan)
    for k in range(5): i = fold == k; gm = max(0.0, float((sb[i] * ss[i]).sum() / max(float((ss[i] ** 2).sum()), 1e-12))); c[i] = (yv[i] - ss[i]) * (sb[i] - gm * ss[i])
    return c


def boot(v):
    S = np.bincount(bk, v, len(ids)); N = np.bincount(bk, minlength=len(ids)).astype(float); r = np.random.default_rng(SEED); o = []
    for _ in range(NB // 2000):
        W = np.zeros((2000, len(ids)))
        for e in (1, 2): ix = np.where(be == e)[0]; W[:, ix] = r.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=2000) if len(ix) else 0
        o.append((W @ S) / (W @ N))
    o = np.concatenate(o); return float((1 + (o <= 0).sum()) / (NB + 1)), float(o.std())


o = {"mode": MODE, "n": int(len(F)), "days": int(len(days)), "dropped": DROP, "y_mean": float(yv.mean()), "y_sd": float(yv.std())}
for nm, a, b in (("Q_vs_P", sQ, sP), ("placebo_vs_P", sL, sP), ("Q_vs_placebo", sQ, sL)):
    c = C_of(a, b); p, sd = boot(c); o[nm] = {"C": float(c.mean()), "p": p, "sd": sd, "E1": float(c[era == 1].mean()), "E2": float(c[era == 2].mean())}
top = np.zeros(len(F), bool)
for k in range(5): ix = np.where(fold == k)[0]; top[ix[np.argsort(-sQ[ix], kind="stable")[: int(round(0.15 * len(ix)))]]] = True
if SEALED: top = sQ >= FR["cut"]; o["share_selected"] = float(top.mean())
o["top15_mean_y"] = float(yv[top].mean()); o["all_mean_y"] = float(yv.mean()); o["r2_Q"], o["r2_P"] = [1 - float(((yv - s) ** 2).sum() / ((yv - yv.mean()) ** 2).sum()) for s in (sQ, sP)]
a, qp = o["Q_vs_P"], o["Q_vs_placebo"]; o["sha"] = SHA; o["one_touch_days"] = int((F.groupby("di").size() == 1).sum())
T = []; r9 = np.random.default_rng(SEED)
for _ in range(10):
    Wb = np.zeros((2000, len(ids)))
    for e_ in (1, 2): ix_ = np.where(be == e_)[0]; Wb[:, ix_] = r9.multinomial(len(ix_), np.full(len(ix_), 1 / len(ix_)), size=2000) if len(ix_) else 0
    Sv = np.bincount(bk[top], yv[top], len(ids)); Sn = np.bincount(bk[top], minlength=len(ids)).astype(float); den = Wb @ Sn; T.append(np.where(den > 0, (Wb @ Sv) / np.maximum(den, 1), np.nan))
T = np.concatenate(T); o["top15_low5pct"] = float(np.nanpercentile(T, 5)); o["top15_P_mean_y"] = float(yv[np.isin(np.arange(len(F)), np.concatenate([np.where(fold == k)[0][np.argsort(-sP[np.where(fold == k)[0]], kind="stable")[: int(round(0.15 * (fold == k).sum()))]] for k in range(5)]))].mean())
o["info_ok"] = bool(a["C"] > 0 and a["p"] < 0.01 and a["E1"] > 0 and a["E2"] > 0 and qp["C"] > 0 and qp["p"] < 0.01); o["tradable_ok"] = bool(o["top15_mean_y"] >= 0.50 and o["top15_low5pct"] >= 0.40); o["pass"] = bool(o["info_ok"] and o["tradable_ok"])
if SEALED: o["info_ok"] = bool(a["C"] > 0 and a["p"] < 0.05 and a["E1"] > 0 and a["E2"] > 0 and qp["C"] > 0 and qp["p"] < 0.05); o["pass"] = bool(o["info_ok"] and o["tradable_ok"])
if MODE == "shown3": o["info_ok"] = o["tradable_ok"] = o["pass"] = None; o["shown_only"] = True
if MODE in ("real", "planted60") and o["pass"]:
    os.makedirs(FZ, exist_ok=True); s_ = final_fit("Q", XQ); final_fit("P", XP); final_fit("L", XL); json.dump({"cut": float(np.percentile(s_, 85)), "P": P, "Q": Q, "sha": SHA}, open(os.path.join(FZ, "FROZEN.json"), "w"), indent=1); o["frozen"] = True
json.dump(o, open(os.path.join(OUT, f"qr_{MODE}.json"), "w"), indent=1); print(json.dumps(o, indent=1)); print("QR_TEST_END")
