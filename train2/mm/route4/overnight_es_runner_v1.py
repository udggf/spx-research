"""Overnight ES test (PREREG_2026-11-26_overnight-es_v1.md): single inputs, open-to-close, and M1 models with the 7 overnight inputs.
train2:  nice -n 10 ~/mm/venv/bin/python -I overnight_es_runner_v1.py ~/mm/in/lockbox_build <out json> <features parquet>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
from collections import deque
import numpy as np, pandas as pd

BD, OUTJ, FEATP = sys.argv[1:4]; INL = "baseline"; sys.path.insert(0, os.path.expanduser("~/mm"))
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
import warnings  # noqa: E402
warnings.filterwarnings("ignore")
P = lambda *a: print(*a, flush=True)  # noqa: E731
BASELINE = ["L2_PDH_d_bp", "L2_PDL_d_bp", "L2_PDC_d_bp", "L2_ORH_d_bp", "L2_ORL_d_bp", "L2_POC_d_bp", "L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp",
            "L1_state_15m", "L1_state_1h", "L1_rv60_bp", "L4_vix_pct252_prev", "B_gap_bp", "L4_B_cumrsi2_prev", "F_spy_nf_15m", "B_minutes_to_close", "REC", "ER"]
ONIN = ["ON", "ASIA", "EUROPE", "PRE", "ONRANGE", "ONVOL", "ONPOS"]
INPUTS = list(BASELINE)
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
base = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet")) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
for blk in ("L1", "L2", "L4"):
    want = [c for c in INPUTS if c.startswith(blk + "_")] + (["L1_state_15m"] if blk == "L1" else [])
    if want:
        d = pd.concat([pd.read_parquet(os.path.join(BD, blk, f"{y}.parquet"), columns=sorted(set(want))) for y in YEARS], ignore_index=True)
        assert len(d) == len(base)
        for c in d.columns:
            base[c] = d[c].values
ONF = pd.read_parquet(FEATP).set_index("date")
for c in ONIN:
    base[c] = base.date.map(ONF[c]).values
missing = [c for c in INPUTS if c not in base.columns and c not in ("REC", "ER") and c not in FLOW_COLS]
assert not missing, f"inputs not found in the build: {missing}"
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(EARLY)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
FLX = pd.read_parquet(os.path.join(BD, "flow_spy_qqq_iwm_2016_2025.parquet"))
FL = FlowState(FLX, max_date="2025-10-31").feats(R.date.values, R.minute.values - 570)
for j, c in enumerate(FLOW_COLS):
    if c in INPUTS:
        R[c] = FL[:, j]
TG = {"15m": 15, "60m": 60, "close": "close"}
for k, h in TG.items():
    R[f"r_{k}"] = [float(CL[d_].get(955 if h == "close" else m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
if "ER" in INPUTS:
    ER = []
    for d_, m_ in zip(R.date, R.minute):
        s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
        ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
    R["ER"] = ER
R["d"] = np.sign(R.L1_state_15m.values)
for h in (15, 60):
    hit = np.where(R.d != 0, (R.d * R[f"r_{h}m"] > 0).astype(float), np.nan); rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
    for i, (d_, m_, x) in enumerate(zip(R.date.values, R.minute.values, hit)):
        while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + h <= m_)):
            past.append(pend.popleft()[2])
        if len(past) == 20:
            rec[i] = np.mean(past)
        if np.isfinite(x):
            pend.append((d_, m_, x))
    R[f"REC{h}"] = rec
R = R[R.date >= "2016-07-01"].reset_index(drop=True)            # ES starts 29 May 2016 (+20-day averages)
yrs = R.date.str[:4].values; dinv = np.unique(R.date.values, return_inverse=True)[1]; rng = np.random.default_rng(26)
P(f"inputs ({len(INPUTS)}): {INPUTS}\nmoments {len(R):,} on {R.date.nunique():,} days")


def fit_read(fit_m, read_m, k):
    feats = [("REC15" if k == "15m" else "REC60") if c == "REC" else c for c in INPUTS]
    X = R[feats].values.astype(np.float64); r = R[f"r_{k}"].values; y = (r > 0).astype(int); fin = np.isfinite(r)
    trr = fit_m & fin; med = np.nanmedian(X[trr], 0); iqr = np.nanpercentile(X[trr], 75, 0) - np.nanpercentile(X[trr], 25, 0)
    med = np.where(np.isfinite(med), med, 0); iqr = np.where(np.isfinite(iqr) & (iqr > 1e-12), iqr, 1)
    Z = np.clip(np.nan_to_num((X - med) / iqr, nan=0.0), -10, 10); w = np.where(y[trr] == 1, 0.5 / y[trr].mean(), 0.5 / (1 - y[trr].mean()))
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Z[trr], y[trr], sample_weight=w)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                            reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z[trr], y[trr], sample_weight=w)
    p = 0.5 * (lr.predict_proba(Z)[:, 1] + gb.predict_proba(Z)[:, 1]); msk = read_m & fin
    yy, pp, dd = y[msk], p[msk], dinv[msk]; ud = np.unique(dd); pos = {d_: np.where(dd == d_)[0] for d_ in ud}; bs = []
    for _ in range(300):
        pick = np.concatenate([pos[d_] for d_ in rng.choice(ud, len(ud))]); bs.append(roc_auc_score(yy[pick], pp[pick]))
    per = {y_: round(float(roc_auc_score(yy[yrs[msk] == y_], pp[yrs[msk] == y_])), 4) for y_ in sorted(set(yrs[msk]))}
    q_hi = np.quantile(pp, 0.9); top = pp >= q_hi
    imp = gb.booster_.feature_importance("gain"); imp = dict(sorted(zip(INPUTS, (imp / max(imp.sum(), 1e-9)).round(3).tolist()), key=lambda z: -z[1])[:6])
    return dict(auc=round(float(roc_auc_score(yy, pp)), 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])], by_year=per, n=int(msk.sum()),
                top10_up=round(float(yy[top].mean()), 4), top10_bp=round(float(np.nanmean(r[msk][top])), 2), base_up=round(float(yy.mean()), 4), top_inputs=imp)


from sklearn.metrics import roc_auc_score as _auc
OUT = dict(single={}, open_close={}, models={})
PER = {"2016-19": yrs <= "2019", "2020-23": (yrs >= "2020") & (yrs <= "2023"), "2024-25": yrs >= "2024"}
for c in ONIN:
    row = {}
    for k in TG:
        r = R[f"r_{k}"].values; x = R[c].values; okk = np.isfinite(r) & np.isfinite(x) & (r != 0)
        a0 = _auc(r[okk & PER["2016-19"]] > 0, x[okk & PER["2016-19"]]); sg = 1 if a0 >= 0.5 else -1
        row[k] = [round(float(_auc(r[okk & pm] > 0, sg * x[okk & pm])), 4) for pm in PER.values()] + [sg]
    OUT["single"][c] = row; P(f"{c:8s} " + " | ".join(f"{k}: " + "/".join(f"{v:.3f}" for v in row[k][:3]) + f" (sign {row[k][3]:+d})" for k in TG))
# open -> close, one row a day (09:31 -> 15:55)
D = ONF.copy(); D = D[D.index >= "2016-07-01"]
D["oc"] = [float(CL[d_].get(955, np.nan) / CL[d_].get(571, np.nan) - 1) if d_ in CL else np.nan for d_ in D.index]
dy = D.index.str[:4]; DP = {"2016-19": dy <= "2019", "2020-23": (dy >= "2020") & (dy <= "2023"), "2024-25": dy >= "2024"}
for c in ONIN:
    x = D[c].values; y = D.oc.values; okk = np.isfinite(x) & np.isfinite(y) & (y != 0)
    a0 = _auc(y[okk & DP["2016-19"]] > 0, x[okk & DP["2016-19"]]); sg = 1 if a0 >= 0.5 else -1
    OUT["open_close"][c] = [round(float(_auc(y[okk & pm] > 0, sg * x[okk & pm])), 4) for pm in DP.values()] + [sg]
    P(f"open->close {c:8s} " + "/".join(f"{v:.3f}" for v in OUT["open_close"][c][:3]) + f" (sign {sg:+d}) days " + "/".join(str(int((okk & pm).sum())) for pm in DP.values()))
for nm, inl in (("overnight 7", ONIN), ("lean 18 + overnight 7", BASELINE + ONIN)):
    INPUTS = inl; OUT["models"][nm] = dict(check={}, holdout={})
    for k in TG:
        c = fit_read(yrs <= "2019", (yrs >= "2020") & (yrs <= "2023"), k); OUT["models"][nm]["check"][k] = c
        P(f"{nm}: check fit 2016-19 -> read 2020-23, {k:5s}: AUC {c['auc']:.4f} {c['ci']}")
    for k in TG:
        h = fit_read(yrs <= "2023", yrs >= "2024", k)
        h["passes"] = bool(h["auc"] >= 0.60 and h["ci"][0] > 0.5 and all(v > 0.5 for v in h["by_year"].values())); OUT["models"][nm]["holdout"][k] = h
        P(f"{nm}: HOLDOUT 2024-25, {k:5s}: AUC {h['auc']:.4f} {h['ci']} by year {h['by_year']} | top 10% up {100 * h['top10_up']:.1f}% base {100 * h['base_up']:.1f}% | top {h['top_inputs']}" + ("  <== PASSES" if h["passes"] else ""))
json.dump(OUT, open(OUTJ, "w"), indent=1); P("done")
