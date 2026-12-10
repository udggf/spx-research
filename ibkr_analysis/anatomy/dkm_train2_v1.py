#!/usr/bin/env python3
"""PREREG_2026-12-09_down-turn-keeps-falling-model_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dkm_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hen_train2_v1 as E
import lbl_events_train2_v1 as LE
RES = os.path.join(HERE, "dkm_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build"); LAYERS = ("L1", "L2", "L3b", "L3c", "L4")
TRAIN, JUDGE = (2016, 2018, 2020, 2023), (2017, 2019, 2022); YEARS = TRAIN + JUDGE; DROP = {"date", "minute", "t", "asof"}


def layer_rows(keys):
    """build rows at minute t-1 for every (d, t) key; years outside 2021 only."""
    out = []
    for y in sorted(YEARS):
        K = keys[keys.d // 10000 == y]
        if not len(K): continue
        want = pd.DataFrame(dict(date=K.d.astype(str).str[:4] + "-" + K.d.astype(str).str[4:6] + "-" + K.d.astype(str).str[6:8], minute=K.t - 1, d=K.d, t=K.t)).drop_duplicates(["d", "t"])
        X = want.copy()
        for L in LAYERS:
            f = pd.read_parquet(os.path.join(BD, L, f"{y}.parquet")); f["date"] = f.date.astype(str).str[:10]; f["minute"] = f.minute.astype(int)
            f = f.merge(want[["date", "minute"]], on=["date", "minute"], how="inner").drop_duplicates(["date", "minute"])
            keep = [c for c in f.columns if c not in DROP and pd.api.types.is_numeric_dtype(f[c])]
            X = X.merge(f[["date", "minute"] + keep], on=["date", "minute"], how="left")
        out.append(X)
    return pd.concat(out, ignore_index=True)


def own(keys):
    """five inputs from the card bars, known at t."""
    rows = []
    for src, (lo, hi) in LE.SPANS.items():
        b = E.bars_of(V.PERIODS[src]).reset_index(); HO.refuse(b.di.to_numpy(), "dkm bars"); b = b[(b.m >= 571) & (b.m <= 960)]
        C = b.pivot_table(index="di", columns="m", values="close").sort_index(); days = C.index.to_numpy()
        for _, r in keys[(keys.d >= lo) & (keys.d <= hi)].iterrows():
            d, t = int(r.d), int(r.t); i = int(np.searchsorted(days, d)); P = C.iloc[max(0, i - 20):i]
            c, c15, cb = C.at[d, t], C.at[d, t - 15], C.at[d, max(571, t - 75)]
            usual = np.nanmedian(np.abs(P[t].to_numpy() / P[t - 15].to_numpy() - 1)) if (t in P.columns and t - 15 in P.columns and len(P)) else np.nan
            rows.append(dict(d=d, t=t, px=float(c), o_drop=(c / c15 - 1) * 100, o_before=(c15 / cb - 1) * 100, o_drop_rel=(c / c15 - 1) / usual if usual and usual > 0 else np.nan, o_minute=t))
    return pd.DataFrame(rows)


def cell(y, s):
    y = np.asarray(y, float); s = np.asarray(s, float); n = len(y)
    if n < 20 or len(set(y)) < 2: return dict(n=int(n))
    top = s >= np.quantile(s, 0.8)
    return dict(n=int(n), base_pct=round(float(y.mean() * 100), 1), auc=round(float(roc_auc_score(y, s)), 3), top_n=int(top.sum()), top_pct=round(float(y[top].mean() * 100), 1))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Lb = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); HO.refuse(Lb.d.to_numpy(), "dkm labels"); assert not ((Lb.d // 10000) == 2021).any()
    Lb = Lb[Lb.label.isin(["C", "R", "F"])].reset_index(drop=True); Lb["y"] = (Lb.label != "F").astype(int); Lb["fb"] = Lb.fb.astype(str).str.lower().eq("true").astype(int)
    keys = Lb[["d", "t"]].drop_duplicates().reset_index(drop=True)
    X = layer_rows(keys).merge(own(keys), on=["d", "t"], how="left")
    A = Lb.merge(X, on=["d", "t"], how="left", validate="m:1"); A["yr"] = A.d // 10000
    feats = [c for c in X.columns if c not in ("date", "minute", "d", "t", "px")] + ["fb"]
    tr = (A.kind == "downturn") & A.yr.isin(TRAIN)
    px = A.loc[tr, "px"].to_numpy(float); lvl = [c for c in feats if c != "fb" and np.nanmedian(np.abs(A.loc[tr, c].to_numpy(float) / px - 1)) < 0.10]   # price-level: within 10% of SPY itself; feats = [c for c in feats if c not in lvl]
    Xtr, ytr = A.loc[tr, feats].astype(float), A.loc[tr, "y"]
    m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, colsample_bytree=0.5, subsample=0.8, subsample_freq=1, random_state=9, verbose=-1)
    m.fit(Xtr, ytr); A["s"] = m.predict_proba(A[feats].astype(float))[:, 1]
    out = dict(rows=int(len(A)), inputs=len(feats), dropped_price_level=len(lvl), train_rows=int(tr.sum()), train_auc=round(float(roc_auc_score(ytr, A.loc[tr, "s"])), 3), cells={}, hours={})
    jd = (A.kind == "downturn") & A.yr.isin(JUDGE); out["pooled_judged_auc"] = round(float(roc_auc_score(A.loc[jd, "y"], A.loc[jd, "s"])), 3)
    jh = (A.kind == "hour") & A.yr.isin(JUDGE); out["pooled_judged_auc_hours"] = round(float(roc_auc_score(A.loc[jh, "y"], A.loc[jh, "s"])), 3)
    ok58 = 0; beat5 = 0
    for y in JUDGE:
        for kname, kv in (("C-type", 1), ("R-type", 0)):
            g = A[(A.kind == "downturn") & (A.yr == y) & (A.fb == kv)]; c = cell(g.y, g.s); out["cells"][f"{y} {kname}"] = c
            ok58 += c.get("top_pct", 0) >= 58; beat5 += c.get("top_pct", 0) >= c.get("base_pct", 100) + 5
            h = A[(A.kind == "hour") & (A.yr == y) & (A.fb == kv)]; out["hours"][f"{y} {kname}"] = cell(h.y, h.s)
    out["WORD"] = "PASS" if ok58 == 6 else "LEAN" if (beat5 >= 5 and out["pooled_judged_auc"] >= 0.55) else "FAIL"
    out["cells_top_58"] = int(ok58); out["cells_beat_base_by_5"] = int(beat5)
    gi = pd.Series(m.booster_.feature_importance("gain"), index=feats).sort_values(ascending=False); out["top_inputs"] = {k: round(float(v), 1) for k, v in gi.head(15).items()}
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
