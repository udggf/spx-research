"""PREREG_2026-12-09_crypto-5m-three-arm-interaction-test_v1.md, stage 1: Arm 0 (additive hinge ridge), Arm A (mapped hinge tensors + modulators),
Arm B (LightGBM extra_trees depth 4, 10 day bags) and Arm B0 (same at depth 1). Fit BTC + ETH 2025, judged on Mar - Oct 2026; arms frozen at the end.
train2 ~/mm/crypto1s."""
import hashlib
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "4")   # at most 4 threads (set before numpy)
import pickle
import sys
import time
import numpy as np

sys.path.insert(0, os.path.expanduser("~/mm/crypto1s")); os.chdir(os.path.expanduser("~/mm/crypto1s"))
src = open("crypto_5m_native_v1.py").read()
exec(src.split("cut = int(")[0])   # noqa: S102  X, Fi, Ch (2025 / Mar - Oct 2026 BTC + ETH; v2 + M3 + native inputs)
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression

M = ["hs_z", "s_r30", "s_slope60", "z5", "z15", "s_pos300", "m60_c", "s_prevw", "sx_hs_z"]
C = ["m1_body", "m1_wbal", "m1_wbal3", "c30_0_body", "c30_0_wbal", "c10_0_body", "c10_0_wbal", "m5_body", "m5_wbal"]
S = ["u_rv1", "u_rvratio", "u_vol60", "u_vol10", "m1_stall", "m1_vol_rel", "sess0", "sess1", "sess2", "sess3", "is15"]
PAIRS = [(c, m) for c in ("m1_body", "m1_wbal", "c30_0_wbal") for m in ("hs_z", "s_pos300")] + \
        [(c, "s_slope60") for c in ("c30_0_body", "m5_body", "m1_wbal3")] + [("hs_z", "sx_hs_z"), ("hs_z", "s_prevw"), ("m1_body", "z15")]
SIGNED = M + C


def prep(D):
    D = D.copy()
    D["m60_c"] = D.m60_pos - 0.5
    D["m1_wbal"] = D.m1_wick_lo - D.m1_wick_hi; D["m1_wbal3"] = D.m1_wick_lo3 - D.m1_wick_hi3; D["m5_wbal"] = D.m5_wick_lo - D.m5_wick_hi
    h = (D.t0 % 86400) // 3600
    for k in range(4): D[f"sess{k}"] = (h // 6 == k).astype(float)
    D["is15"] = (D.t0 % 900 == 0).astype(float)
    return D.dropna(subset=M + C + S + ["y5"]).reset_index(drop=True)


def mirror(D):
    m = D.copy()
    for f in SIGNED: m[f] = -D[f].values
    m["y5"] = 1 - D.y5.values
    return m


def aug(D): return pd.concat([D, mirror(D)], ignore_index=True)


def hinge(D, c, k):
    x = D[c].values.astype(np.float32); return np.column_stack([x] + [np.maximum(0, x - kk) for kk in k])


def design(D, K, arm):
    main = np.hstack([hinge(D, c, K[c]) for c in C + M])
    if arm == 0: return main, main.shape[1]
    parts = [main]
    for c, m in PAIRS:
        bc, bm = hinge(D, c, K[c]), hinge(D, m, K[m])
        parts.append((bc[:, :, None] * bm[:, None, :]).reshape(len(D), 16))
        a1 = (np.abs(D[c].values) * D[m].values).astype(np.float32); a2 = (D[c].values * np.abs(D[m].values)).astype(np.float32)
        for s in S: sv = D[s].values.astype(np.float32); parts.append(np.column_stack([a1 * sv, a2 * sv]))
    return np.hstack(parts), main.shape[1]


class Ridge:
    """Hinge-basis logistic ridge; knots and scaling from the mirrored fit data; interaction columns scaled by `scale` (smaller = heavier penalty)."""
    def __init__(self, arm, Cpen, scale=1.0): self.arm, self.Cpen, self.scale = arm, Cpen, scale

    def fit(self, D):
        A = aug(D); self.K = {c: np.quantile(A[c], [0.2, 0.5, 0.8]) for c in C + M}
        Z, nm = design(A, self.K, self.arm); self.mu, self.sd = Z.mean(0), Z.std(0) + 1e-9; self.nm = nm
        self.lr = LogisticRegression(C=self.Cpen, max_iter=1000, tol=1e-5).fit(self._z(Z), A.y5.values)
        print(f"      ridge arm {self.arm} C {self.Cpen} scale {self.scale}: {len(A)} rows, {Z.shape[1]} columns, iterations {int(self.lr.n_iter_[0])}")
        return self

    def _z(self, Z):
        Z = (Z - self.mu) / self.sd
        if self.arm != 0: Z[:, self.nm:] *= self.scale
        return Z

    def predict(self, D): return self.lr.predict_proba(self._z(design(D, self.K, self.arm)[0]))[:, 1]


class Bag:
    def __init__(self, depth): self.depth = depth

    def fit(self, D):
        F = C + M + S; days = np.sort(D.t0.floordiv(86400).unique()); rng = np.random.default_rng(7); self.boosters = []
        P = dict(objective="binary", extra_trees=True, max_depth=self.depth, num_leaves=15 if self.depth > 1 else 2, learning_rate=0.03,
                 feature_fraction=0.8, lambda_l2=10.0, min_child_samples=2000, num_threads=4, verbose=-1)
        for b in range(10):
            pick = list(rng.choice(days, int(0.7 * len(days)), replace=False)); inb = D.t0.floordiv(86400).isin(pick)
            tr, va = aug(D[inb]), aug(D[~inb])
            bst = lgb.train({**P, "seed": b}, lgb.Dataset(tr[F], tr.y5), 3000, valid_sets=[lgb.Dataset(va[F], va.y5)],
                            callbacks=[lgb.early_stopping(100, verbose=False)])
            self.boosters.append(bst.model_to_string(num_iteration=bst.best_iteration)); self.iters = getattr(self, "iters", []) + [bst.best_iteration]
        print(f"      bag depth {self.depth}: best trees per bag {self.iters}" + ("  <- AT THE 3,000 CAP" if max(self.iters) >= 3000 else ""))
        return self

    def predict(self, D):
        F = C + M + S; return np.mean([lgb.Booster(model_str=s).predict(D[F]) for s in self.boosters], axis=0)


t_start = time.time()
FI, CH = prep(Fi), prep(Ch)
print(f"fit {len(FI)} windows, check {len(CH)} windows ({CH.t0.floordiv(86400).nunique()} days); M {len(M)}, C {len(C)}, S {len(S)}, pairs {len(PAIRS)}")
Q = pd.to_datetime(FI.t0, unit="s").dt.quarter.values


def qcv(make):
    """Pooled out-of-fold log loss over the four 2025 quarters, one day removed each side of the test quarter."""
    p = np.full(len(FI), np.nan)
    for q in (1, 2, 3, 4):
        te = Q == q; lo, hi = FI.t0[te].min() - 86400, FI.t0[te].max() + 86400
        tr = FI[(~te) & ((FI.t0 < lo) | (FI.t0 > hi))]
        p[te] = make().fit(tr).predict(FI[te])
    return log_loss(FI.y5, p)


sel = {}
CGRID = (1e-4, 1e-3, 0.01, 0.1, 1.0)   # amendment 1 (pre-run audit): grid extended downward before any number
for arm, grid in ((0, [(c, 1.0) for c in CGRID]), (1, [(c, s) for c in CGRID for s in (0.3, 1.0)])):
    res = []
    for c, s in grid:
        ll = qcv(lambda: Ridge(arm, c, s)); res.append((ll, c, s)); print(f"   Arm {'0' if arm == 0 else 'A'} C {c} scale {s}: quarter-CV log loss {ll:.5f}  ({time.time() - t_start:.0f}s)")
    sel[arm] = min(res); print(f"   Arm {'0' if arm == 0 else 'A'} chosen: C {sel[arm][1]}, scale {sel[arm][2]}")

ARMS = {"Arm 0 (additive)": Ridge(0, sel[0][1]).fit(FI), "Arm A (surfaces)": Ridge(1, sel[1][1], sel[1][2]).fit(FI),
        "Arm B (extra trees d4)": Bag(4).fit(FI), "Arm B0 (stumps d1)": Bag(1).fit(FI)}
print(f"   arms fitted ({time.time() - t_start:.0f}s)")
cut = np.quantile(np.abs(FI.hs_z), 1 / 3)
frz = f"{HOME}/m5_three_arm_frozen_v1.pkl"   # amendment 1: frozen BEFORE the check months are scored
pickle.dump({"arms": ARMS, "M": M, "C": C, "S": S, "PAIRS": PAIRS, "sel": sel, "hs_cut": cut}, open(frz, "wb"))
print(f"== FROZEN {frz} sha256 {hashlib.sha256(open(frz, 'rb').read()).hexdigest()} at {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}; "
      f"script sha256 {hashlib.sha256(open('crypto_5m_three_arm_v1.py', 'rb').read()).hexdigest()[:16]}; "
      f"lightgbm {lgb.__version__}, xgboost {xgb.__version__}, numpy {np.__version__}, pandas {pd.__version__}")
RAW = {k: a.predict(CH) for k, a in ARMS.items()}
for k, p in RAW.items():
    q = np.clip(p, 1e-12, 1 - 1e-12); print(f"   {k}: largest |logit| {np.abs(np.log(q / (1 - q))).max():.2f}, predictions clipped at 1e-6: {int(((p < 1e-6) | (p > 1 - 1e-6)).sum())}")
P = {k: np.clip(p, 1e-6, 1 - 1e-6) for k, p in RAW.items()}
y = CH.y5.values; day = CH.t0.floordiv(86400).values; udays = np.unique(day); di = np.searchsorted(udays, day)
print(f"== check Mar - Oct 2026 (base log loss {log_loss(y, np.full(len(y), y.mean())):.5f})")
for k, p in P.items(): print(f"   {k}: log loss {log_loss(y, p):.5f}, AUC {roc_auc_score(y, p):.4f}")

rng = np.random.default_rng(11); DRAWS = rng.integers(0, len(udays), size=(10000, len(udays)))
cnt = np.bincount(di, minlength=len(udays)).astype(float)


def boot_p(per_window):
    """One-sided p that the window-weighted mean of per_window is <= 0, resampling days."""
    s = np.bincount(di, weights=per_window, minlength=len(udays))
    return float(np.mean(s[DRAWS].sum(1) / cnt[DRAWS].sum(1) <= 0))


low = np.abs(CH.hs_z.values) <= cut
ll = {k: -(y * np.log(p) + (1 - y) * np.log(1 - p)) for k, p in P.items()}
verdict = {}
for X_, C_ in (("Arm A (surfaces)", "Arm 0 (additive)"), ("Arm B (extra trees d4)", "Arm B0 (stumps d1)")):
    p1 = boot_p(ll[C_] - ll[X_])
    sx = np.where(low, np.maximum(P[X_], 1 - P[X_]), -1); sc = np.where(low, np.maximum(P[C_], 1 - P[C_]), -1)
    tx = sx >= np.quantile(sx[low], 0.9); tc = sc >= np.quantile(sc[low], 0.9)
    rx = ((P[X_] >= .5) == (y == 1)).astype(float); rc = ((P[C_] >= .5) == (y == 1)).astype(float)
    hx, hc = rx[tx].mean(), rc[tc].mean()
    sxh, sxn = np.bincount(di, weights=rx * tx, minlength=len(udays)), np.bincount(di, weights=tx.astype(float), minlength=len(udays))
    sch, scn = np.bincount(di, weights=rc * tc, minlength=len(udays)), np.bincount(di, weights=tc.astype(float), minlength=len(udays))
    p2 = float(np.mean(sxh[DRAWS].sum(1) / sxn[DRAWS].sum(1) - sch[DRAWS].sum(1) / scn[DRAWS].sum(1) <= 0))
    ok = p1 <= 0.025 and p2 <= 0.025 and hx >= 0.55; verdict[X_] = ok
    print(f"   {X_} vs {C_}: log loss gain {np.mean(ll[C_] - ll[X_]):+.5f} (p {p1:.4f}); low-|hs_z| top 10%: right {hx:.1%} vs {hc:.1%} (p {p2:.4f}) -> "
          f"{'CONFIRMED' if ok else 'not confirmed'}")
if not any(verdict.values()):
    best = min(("Arm 0 (additive)", "Arm B0 (stumps d1)"), key=lambda k: log_loss(y, P[k]))
    print(f"   NO INTERACTION CONFIRMED; the better control by check log loss is {best}")

json.dump({k: bool(v) for k, v in verdict.items()}, open(f"{HOME}/m5_three_arm_verdict_v1.json", "w"))
print(f"== stage 1 done ({time.time() - t_start:.0f}s); verdict saved to m5_three_arm_verdict_v1.json")
