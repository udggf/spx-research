"""Route 1: short-term SPY direction models fitted ONLY on high-volatility days / fresh 1-hour downturns (PREREG_2026-11-26_direction-highvol_v1.md).
train2:  nice -n 10 ~/mm/venv/bin/python -I direction_highvol_v1.py ~/mm <flow parquet> <out dir>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys, time
import numpy as np, pandas as pd

MM, FLOWX, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
import warnings  # noqa: E402
warnings.filterwarnings("ignore"); np.seterr(all="ignore")
T0 = time.time(); LOG = open(os.path.join(OUT, "direction_highvol.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


YEARS = [str(y) for y in range(2016, 2024)]
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "t", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
L1 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L1", f"{y}.parquet"), columns=["L1_state_1h"]) for y in YEARS], ignore_index=True)
L4 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L4", f"{y}.parquet"), columns=["L4_vix_pct252_prev"]) for y in YEARS], ignore_index=True)
assert len(L1) == len(base) == len(L4)
base["st1h"] = L1.L1_state_1h.values; base["vixr"] = L4.L4_vix_pct252_prev.values
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1)
ok &= ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].reset_index(drop=True); ix = np.where(ok.values)[0]
P(f"decision rows {len(R):,} on {R.date.nunique()} days ({time.time() - T0:.0f}s)")


def fwd(d, m, h):
    s = CL[d]; m2 = 955 if h == "close" else m + h
    return float(s.get(m2, np.nan) / s.get(m, np.nan) - 1) if m2 > m else np.nan


TG = {"15m": 15, "60m": 60, "to 15:55": "close"}
Y = {k: np.array([fwd(d, m, h) for d, m in zip(R.date, R.minute)]) for k, h in TG.items()}
excl = set(pd.read_csv(f"{MM}/LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv")["column"].astype(str).str.strip())
bad = ("target_", "o30", "o60", "fwd_", "future_", "next_", "outcome")
srcs = [os.path.join(MM, "out", "full", b) for b in ("base", "L1", "L2", "L3a", "L4", "L3b", "L3c", "L4s")]
srcs += [os.path.join(MM, "antigravity_replay", "wave1b_v1"), os.path.join(MM, "antigravity_replay", "wave1b_extra_v1")]
cols, mats, seen = [], [], set()
for src_ in srcs:
    dd = pd.concat([pd.read_parquet(os.path.join(src_, f"{y}.parquet")) for y in YEARS], ignore_index=True)
    assert len(dd) == len(base) and (dd["minute"].values.astype(int) == base["minute"].values).all(), src_
    keep = [c for c in dd.columns if c not in ("date", "minute", "t", "asof") and c not in seen and c not in excl
            and not any(tok in c.lower() for tok in bad) and np.issubdtype(dd[c].dtype, np.number)]
    seen.update(dd.columns); mats.append(dd[keep].values[ix].astype(np.float32)); cols += keep; del dd
FS = FlowState(FLOWX); FL = FS.feats(R.date.values, R.minute.values - 570).astype(np.float32)
X = np.column_stack(mats + [FL]); cols += list(FLOW_COLS); del mats
P(f"inputs {X.shape[1]} ({len(cols) - len(FLOW_COLS)} matrix + {len(FLOW_COLS)} flow) ({time.time() - T0:.0f}s)")
yrs = R.date.str[:4].values; tr = yrs <= "2019"; te = yrs >= "2020"
vq = np.nanquantile(R.vixr.values[tr], 2 / 3)
COND = {"HV high-VIX third": R.vixr.values >= vq, "ND new 1-hour downturn": R.st1h.values == -1}
P("rows by condition: " + ", ".join(f"{k}: fit {int((m & tr).sum()):,} / read {int((m & te).sum()):,}" for k, m in COND.items()))
udays, dinv = np.unique(R.date.values, return_inverse=True); rng = np.random.default_rng(26)


def scale(rows):
    Z = X[rows]; med = np.nanmedian(Z, 0); iqr = np.nanpercentile(Z, 75, 0) - np.nanpercentile(Z, 25, 0)
    med = np.where(np.isfinite(med), med, 0); iqr = np.where(iqr > 1e-12, iqr, 1)
    return lambda M: np.clip(np.nan_to_num((M - med) / iqr, nan=0.0, posinf=0.0, neginf=0.0), -10, 10).astype(np.float32)


def fit(kind, Z, y):
    w = np.where(y == 1, 0.5 / y.mean(), 0.5 / (1 - y.mean()))
    if kind == "M1":
        lr = LogisticRegression(C=0.005, max_iter=2000).fit(Z, y, sample_weight=w)
        gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1,
                                colsample_bytree=0.8, reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z, y, sample_weight=w)
        return lambda M: 0.5 * (lr.predict_proba(M)[:, 1] + gb.predict_proba(M)[:, 1])
    gb = lgb.LGBMClassifier(max_depth=4, num_leaves=31, min_child_samples=300, n_estimators=400, learning_rate=0.03, subsample=0.8, subsample_freq=1,
                            colsample_bytree=0.8, reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z, y, sample_weight=w)
    return lambda M: gb.predict_proba(M)[:, 1]


def judge(y, p, msk):
    yy, pp, dd = y[msk], p[msk], dinv[msk]; a = float(roc_auc_score(yy, pp)); ud = np.unique(dd); bs = []
    pos = {d_: np.where(dd == d_)[0] for d_ in ud}
    for _ in range(300):
        pick = np.concatenate([pos[d_] for d_ in rng.choice(ud, len(ud))])
        if len(np.unique(yy[pick])) == 2:
            bs.append(roc_auc_score(yy[pick], pp[pick]))
    per = {y_: round(float(roc_auc_score(yy[yrs[msk] == y_], pp[yrs[msk] == y_])), 4) for y_ in ("2020", "2021", "2022", "2023") if (yrs[msk] == y_).sum() > 100}
    return dict(auc=round(a, 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])], by_year=per, n=int(msk.sum()))


RES = {}; PASS = []
for tn, r in Y.items():
    y = (r > 0).astype(int); fin = np.isfinite(r)
    for kind in ("M1", "M2"):
        allrows = np.where(tr & fin)[0]; sc_all = scale(allrows); f_all = fit(kind, sc_all(X[allrows]), y[allrows]); p_all = f_all(sc_all(X))
        for cn, cm in COND.items():
            rows = np.where(tr & fin & cm)[0]; sc = scale(rows); f = fit(kind, sc(X[rows]), y[rows]); p = f(sc(X))
            msk = te & fin & cm; j = judge(y, p, msk); jb = judge(y, p_all, msk)
            ok_ = bool(j["auc"] >= 0.60 and j["ci"][0] > 0.5 and len(j["by_year"]) == 4 and all(v > 0.5 for v in j["by_year"].values()))
            RES[f"{cn}|{tn}|{kind}"] = dict(fitted_on_condition=j, fitted_on_all=jb, up_share=round(float(y[msk].mean()), 3), passes=ok_)
            P(f"{cn:24s} {tn:9s} {kind}: fitted on the condition AUC {j['auc']:.4f} {j['ci']} by year {j['by_year']} | fitted on all rows {jb['auc']:.4f} | "
              f"n {j['n']:,} up {100 * y[msk].mean():.1f}%" + ("  <== PASSES" if ok_ else "") + f" ({time.time() - T0:.0f}s)")
            if ok_:
                PASS.append(f"{cn}|{tn}|{kind}")
P(f"\nPASSING CELLS (AUC >= 0.60, interval above 0.50, 4 of 4 years): {PASS if PASS else 'none'}")
json.dump(dict(cells=RES, passes=PASS), open(os.path.join(OUT, "direction_highvol_result.json"), "w"), indent=1); P("done")
