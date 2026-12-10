"""PREREG_2026-12-09_crypto-5m-three-arm-interaction-test_v1.md, stage 1b: reserved years 2021, 2022, 2024 (BTC + ETH, new TWAP-60 rule by the
Binance stand-in), read ONCE after the stage-1 freeze. Four frozen arms + the five 15 Dec models; nothing refit. No 2023 window is built or scored; only 31 Dec 2023 is read as lookback for the first windows of 1 Jan 2024.
train2 ~/mm/crypto1s."""
import hashlib
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "4")
import pickle
import sys
import numpy as np

sys.path.insert(0, os.path.expanduser("~/mm/crypto1s")); os.chdir(os.path.expanduser("~/mm/crypto1s"))
exec(open("crypto_5m_three_arm_v1.py").read().split("t_start = time.time()")[0])   # noqa: S102  prep, Ridge, Bag, lists, windows, native_span
print(f"frozen arms sha256 {hashlib.sha256(open(f'{HOME}/m5_three_arm_frozen_v1.pkl', 'rb').read()).hexdigest()} (must equal the stage-1 FROZEN line)")
FZ = pickle.load(open(f"{HOME}/m5_three_arm_frozen_v1.pkl", "rb"))
ARMS, cut = FZ["arms"], FZ["hs_cut"]; verdict = json.load(open(f"{HOME}/m5_three_arm_verdict_v1.json"))
XM = {}
for nm, f in (("v2", "m5h_model_5m_v2.json"), ("v3-5m", "m5_m3inputs_v3_v1.json"), ("M3-5m", "m5_m3alone_v1.json"), ("N2", "m5_native_N2_v1.json")):
    XM[nm] = xgb.XGBClassifier(); XM[nm].load_model(f); XM[nm].set_params(n_jobs=4)
XF = {"v2": FEATS, "v3-5m": FEATS + M3F, "M3-5m": M3F, "N2": NF + FEATS + M3S}
YEARS = (2021, 2022, 2024)
assert 2023 not in YEARS


def year_rows(Y):
    f = f"{HOME}/m5_reserved_{Y}_v1.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    a, b = dt.date(Y, 1, 1), dt.date(Y, 12, 31)
    W = windows(["BTC", "ETH"], a, b).merge(native_span(["BTC", "ETH"], a, b), on=["coin", "t0"])
    W = W[(W.t0 >= int(dt.datetime(Y, 1, 1, tzinfo=dt.timezone.utc).timestamp())) & (W.t0 < int(dt.datetime(Y + 1, 1, 1, tzinfo=dt.timezone.utc).timestamp()))]
    W.to_parquet(f); return W


def lo(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))


def preds(D):
    P = {k: np.clip(a.predict(D), 1e-6, 1 - 1e-6) for k, a in ARMS.items()}
    for k in XM: P[k] = np.clip(XM[k].predict_proba(D[XF[k]])[:, 1], 1e-6, 1 - 1e-6)
    P["BLEND-5m"] = 1 / (1 + np.exp(-(lo(P["v2"]) + lo(P["M3-5m"])) / 2))
    return P


ALLY = []
for Y in YEARS:
    D = prep(year_rows(Y).dropna(subset=["y5", "r240", "rv60", "hs_z"] + M3F)); D["year"] = Y; ALLY.append(D)
    print(f"{Y}: {len(D)} windows ({D.t0.floordiv(86400).nunique()} days), Up {D.y5.mean():.1%}")
D = pd.concat(ALLY, ignore_index=True)
assert not pd.to_datetime(D.t0, unit="s").dt.year.eq(2023).any()
P = preds(D); y = D.y5.values; low = np.abs(D.hs_z.values) <= cut


def stats(mask):
    out = {}
    for k, p in P.items():
        pm, ym, lm = p[mask], y[mask], low[mask]
        ps = np.where(lm, np.maximum(pm, 1 - pm), -1); top = ps >= np.quantile(ps[lm], 0.9)
        out[k] = (log_loss(ym, pm), roc_auc_score(ym, pm), ((pm >= .5) == (ym == 1))[top].mean(), int(top.sum()))
    return out


for lab, mask in [(str(Y), D.year.values == Y) for Y in YEARS] + [("pooled", np.ones(len(D), bool))]:
    print(f"== {lab}: base log loss {log_loss(y[mask], np.full(mask.sum(), y[mask].mean())):.5f}")
    for k, (ll_, auc, hit, n) in stats(mask).items():
        print(f"   {k:24s} log loss {ll_:.5f}  AUC {auc:.4f}  low-|hs_z| top 10% right {hit:.1%} ({n})")

print("== interactions on the reserved years (applies to arms CONFIRMED in stage 1: " + (", ".join(k for k, v in verdict.items() if v) or "none") + ")")
day = D.t0.floordiv(86400).values; udays = np.unique(day); di = np.searchsorted(udays, day)
rng = np.random.default_rng(13); DRAWS = rng.integers(0, len(udays), size=(10000, len(udays))); cnt = np.bincount(di, minlength=len(udays)).astype(float)
LL = {k: -(y * np.log(p) + (1 - y) * np.log(1 - p)) for k, p in P.items()}
for X_, C_ in (("Arm A (surfaces)", "Arm 0 (additive)"), ("Arm B (extra trees d4)", "Arm B0 (stumps d1)")):
    g = LL[C_] - LL[X_]; s = np.bincount(di, weights=g, minlength=len(udays)); p1 = float(np.mean(s[DRAWS].sum(1) / cnt[DRAWS].sum(1) <= 0))
    by = {Y: g[D.year.values == Y].mean() for Y in YEARS}
    sx = np.where(low, np.maximum(P[X_], 1 - P[X_]), -1); sc = np.where(low, np.maximum(P[C_], 1 - P[C_]), -1)
    tx = sx >= np.quantile(sx[low], 0.9); tc = sc >= np.quantile(sc[low], 0.9)
    rx = ((P[X_] >= .5) == (y == 1)).astype(float); rc = ((P[C_] >= .5) == (y == 1)).astype(float)
    a1, a2 = np.bincount(di, weights=rx * tx, minlength=len(udays)), np.bincount(di, weights=tx.astype(float), minlength=len(udays))
    b1, b2 = np.bincount(di, weights=rc * tc, minlength=len(udays)), np.bincount(di, weights=tc.astype(float), minlength=len(udays))
    p2 = float(np.mean(a1[DRAWS].sum(1) / a2[DRAWS].sum(1) - b1[DRAWS].sum(1) / b2[DRAWS].sum(1) <= 0))
    hold = verdict.get(X_, False) and p1 <= 0.025 and p2 <= 0.025 and rx[tx].mean() >= 0.55 and all(v > 0 for v in by.values())
    print(f"   {X_} vs {C_}: log loss gain {g.mean():+.5f} (p {p1:.4f}; by year " + ", ".join(f"{Y} {v:+.5f}" for Y, v in by.items()) +
          f"); low-third top 10% right {rx[tx].mean():.1%} vs {rc[tc].mean():.1%} (p {p2:.4f}) -> {'HOLDS' if hold else 'does not hold'}")
