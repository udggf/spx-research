"""Lean-list direction model: 16 inputs + 2 trend-record inputs (PREREG_2026-11-26_lean-direction-model_v1.md).
train2:  nice -n 10 ~/mm/venv/bin/python -I lean_direction_model_v1.py ~/mm <flow parquet> <out json>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
from collections import deque
import numpy as np, pandas as pd

MM, FLOWX, OUTJ = sys.argv[1:4]; sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
import warnings  # noqa: E402
warnings.filterwarnings("ignore")

YEARS = [str(y) for y in range(2016, 2024)]
LEAN = ["L2_PDH_d_bp", "L2_PDL_d_bp", "L2_PDC_d_bp", "L2_ORH_d_bp", "L2_ORL_d_bp", "L2_POC_d_bp", "L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp",
        "L1_state_15m", "L1_state_1h", "L1_rv60_bp", "L4_vix_pct252_prev", "B_gap_bp", "L4_B_cumrsi2_prev", "F_spy_nf_15m", "B_minutes_to_close"]
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill", "B_gap_bp", "B_minutes_to_close"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
for blk in ("L1", "L2", "L4"):
    cols = [c for c in LEAN if c.startswith(blk + "_")]
    d = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", blk, f"{y}.parquet"), columns=cols) for y in YEARS], ignore_index=True)
    for c in cols:
        base[c] = d[c].values
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
FL = FlowState(FLOWX).feats(R.date.values, R.minute.values - 570); R["F_spy_nf_15m"] = FL[:, list(FLOW_COLS).index("F_spy_nf_15m")]
R["d"] = np.sign(R.L1_state_15m.values)
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
    ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
R["er"] = ER
TG = {"15m": 15, "60m": 60, "close": "close"}
for k, h in TG.items():
    R[f"r_{k}"] = [float(CL[d_].get(955 if h == "close" else m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) * 1e4 if (h == "close" and m_ < 955) or h != "close" else np.nan
                   for d_, m_ in zip(R.date, R.minute)]
for h in (15, 60):                                                            # trend signal's recent record, outcomes known at the decision minute
    hit = np.where(R.d != 0, (R.d * R[f"r_{h}m"] > 0).astype(float), np.nan); rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
    for i, (d_, m_, x) in enumerate(zip(R.date.values, R.minute.values, hit)):
        while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + h <= m_)):
            past.append(pend.popleft()[2])
        if len(past) == 20:
            rec[i] = np.mean(past)
        if np.isfinite(x):
            pend.append((d_, m_, x))
    R[f"rec{h}"] = rec
yrs = R.date.str[:4].values; tr = yrs <= "2019"; te = yrs >= "2020"
udays, dinv = np.unique(R.date.values, return_inverse=True); rng = np.random.default_rng(26); OUT = dict(rows=int(len(R)), cells={}); PASS = []


def judge(y, p, msk):
    yy, pp, dd = y[msk], p[msk], dinv[msk]; ud = np.unique(dd); pos = {d_: np.where(dd == d_)[0] for d_ in ud}; bs = []
    for _ in range(300):
        pick = np.concatenate([pos[d_] for d_ in rng.choice(ud, len(ud))]); bs.append(roc_auc_score(yy[pick], pp[pick]))
    per = {y_: round(float(roc_auc_score(yy[yrs[msk] == y_], pp[yrs[msk] == y_])), 4) for y_ in ("2020", "2021", "2022", "2023")}
    return dict(auc=round(float(roc_auc_score(yy, pp)), 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])], by_year=per, n=int(msk.sum()))


for k in TG:
    feats = LEAN + [("rec15" if k == "15m" else "rec60"), "er"]; X = R[feats].values.astype(np.float32); r = R[f"r_{k}"].values; y = (r > 0).astype(int)
    fin = np.isfinite(r); trr = tr & fin
    med = np.nanmedian(X[trr], 0); iqr = np.nanpercentile(X[trr], 75, 0) - np.nanpercentile(X[trr], 25, 0); iqr = np.where(iqr > 1e-12, iqr, 1); med = np.where(np.isfinite(med), med, 0)
    Z = np.clip(np.nan_to_num((X - med) / iqr, nan=0.0), -10, 10)
    w = np.where(y[trr] == 1, 0.5 / y[trr].mean(), 0.5 / (1 - y[trr].mean()))
    for kind in ("M1", "M2"):
        if kind == "M1":
            lr = LogisticRegression(C=0.005, max_iter=2000).fit(Z[trr], y[trr], sample_weight=w)
            gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                    reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z[trr], y[trr], sample_weight=w)
            p = 0.5 * (lr.predict_proba(Z)[:, 1] + gb.predict_proba(Z)[:, 1]); imp = gb.booster_.feature_importance("gain")
        else:
            gb = lgb.LGBMClassifier(max_depth=4, num_leaves=31, min_child_samples=300, n_estimators=400, learning_rate=0.03, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                    reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z[trr], y[trr], sample_weight=w)
            p = gb.predict_proba(Z)[:, 1]; imp = gb.booster_.feature_importance("gain")
        msk = te & fin; j = judge(y, p, msk)
        q_hi, q_lo = np.quantile(p[msk], 0.9), np.quantile(p[msk], 0.1); top = msk & (p >= q_hi); bot = msk & (p <= q_lo)
        conf = dict(top10_up=round(float(y[top].mean()), 4), top10_bp=round(float(np.nanmean(r[top])), 2), bottom10_down=round(float(1 - y[bot].mean()), 4), bottom10_bp=round(float(np.nanmean(r[bot])), 2),
                    base_up=round(float(y[msk].mean()), 4))
        passes = bool(j["auc"] >= 0.60 and j["ci"][0] > 0.5 and all(v > 0.5 for v in j["by_year"].values()))
        impn = dict(sorted(zip(feats, (imp / imp.sum()).round(3).tolist()), key=lambda z: -z[1])[:8])
        OUT["cells"][f"{k}|{kind}"] = dict(read=j, confident=conf, top_inputs=impn, passes=passes)
        print(f"{k:6s} {kind}: AUC {j['auc']:.4f} {j['ci']} by year {j['by_year']} | top 10% calls up {100 * conf['top10_up']:.1f}% ({conf['top10_bp']:+.2f} bp), "
              f"bottom 10% down {100 * conf['bottom10_down']:.1f}% ({conf['bottom10_bp']:+.2f} bp), base up {100 * conf['base_up']:.1f}%" + ("  <== PASSES" if passes else ""), flush=True)
        print("        top inputs:", impn, flush=True)
        if passes:
            PASS.append(f"{k}|{kind}")
OUT["passes"] = PASS; print("PASSES:", PASS if PASS else "none"); json.dump(OUT, open(OUTJ, "w"), indent=1)
