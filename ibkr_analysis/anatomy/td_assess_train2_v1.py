#!/usr/bin/env python3
"""PREREG_2026-12-05_tree-direction-assessment_v1.md: direction skill of v2 (N6, walk-forward scores) and book T (A16 arm T, folds 1-4), SPY 2022 - Nov 2025.
Descriptive only. Writes td_out/td_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
import ag_a16_score_train2_v1 as S
OUT = os.path.join(HERE, "td_out"); os.makedirs(OUT, exist_ok=True); HS = tuple(int(x) for x in os.environ.get("TD_HS", "15,30,60").split(",")); TAG = os.environ.get("TD_TAG", "")
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[r["di"] >= 20220101]; px = LC.Px(r); C = px.CM


def moves(di, m):
    k = np.array([px.row.get(int(d), -1) for d in di]); j = np.asarray(m, int) - 571; out = {}
    ok = (k >= 0) & (j >= 0) & (j < 390)
    for H in HS:
        v = np.full(len(k), np.nan); jj = j + H; g = ok & (jj < 390)
        v[g] = (C[k[g], jj[g]] / C[k[g], j[g]] - 1.0) * 1e4; out[H] = v
    v = np.full(len(k), np.nan); g = ok & (j >= 15); v[g] = (C[k[g], j[g]] / C[k[g], j[g] - 15] - 1.0) * 1e4; out["past15"] = v
    return out


# v2 = N6 walk-forward
W = pd.read_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet")); W = W[HO.keep(W["di"].to_numpy())].reset_index(drop=True)
W["lean"] = W["n6_call"] - W["n6_put"]; W["conf"] = W["lean"].abs()
# T = A16 arm T, folds 1-4: every SPY decision row's ensemble score and action
D = np.load(S.DATA_NPZ); D = {k: D[k] for k in D.files}; trows = []
for ft in S.B.FOLDS:
    if ft[0] > 4: continue
    fid, _, _, v_s, v_e, te_s, te_e = ft; dt, tm, sym = D["dec_dt"], D["dec_tm"], D["dec_sym"]
    mta = (dt >= te_s) & (dt <= te_e); st = sym[mta] == 0
    _, qt, _, _ = S.load_fold("T", fid, S.ARMS["T"]); qt = qt[:, st]; it = np.where(mta)[0][st]
    _, sct, act = S.ensemble(qt, True)
    trows.append(pd.DataFrame(dict(di=dt[it], m=tm[it], score=sct, act=act)))
TT = pd.concat(trows, ignore_index=True); TT = TT[HO.keep(TT["di"].to_numpy())].reset_index(drop=True)
TT["lean"] = np.where(TT["act"] < 3, 1.0, -1.0); TT["conf"] = TT["score"]


def day_ci(x, days, n=2000):
    g = pd.Series(x).groupby(days); s, c = g.sum().to_numpy(), g.size().to_numpy(); b = np.random.default_rng(11).integers(0, len(s), size=(n, len(s)))
    v = s[b].sum(1) / c[b].sum(1); return [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)]


def auc(score, y):
    ok = np.isfinite(score) & np.isfinite(y) & (y != 0); s, u = score[ok], y[ok] > 0
    rk = pd.Series(s).rank().to_numpy(); n1, n0 = u.sum(), (~u).sum(); return float((rk[u].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def block(df, lean, conf, H, mv, mean_all):
    sg = np.sign(lean); x = sg * mv; xd = sg * (mv - mean_all); ok = np.isfinite(x) & (sg != 0)
    dd = df["di"].to_numpy(); res = {"rows": int(ok.sum()), "hit": round(float((x[ok] > 0).mean()), 4), "bp": round(float(x[ok].mean()), 2), "bp_nodrift": round(float(xd[ok].mean()), 2), "bp_ci": day_ci(x[ok], dd[ok])}
    if conf is not None:
        cq = pd.Series(conf).rank(pct=True).to_numpy(); tenths = []
        for lo in np.arange(0, 1, 0.1):
            g = ok & (cq > lo) & (cq <= lo + 0.1); tenths.append({"tenth": int(round(lo * 10)) + 1, "rows": int(g.sum()), "hit": round(float((x[g] > 0).mean()), 4), "bp": round(float(x[g].mean()), 2), "bp_nodrift": round(float(xd[g].mean()), 2)})
        res["by_tenth"] = tenths; g = ok & (cq > 0.99); res["top1pct"] = {"rows": int(g.sum()), "hit": round(float((x[g] > 0).mean()), 4), "bp": round(float(x[g].mean()), 2), "bp_ci": day_ci(x[g], dd[g])}
        g = ok & (cq > 0.9); res["top10_ci"] = day_ci(x[g], dd[g])
    return res


out = {}
for name, df in (("v2_N6", W), ("T", TT)):
    mv = moves(df["di"].to_numpy(), df["m"].to_numpy()); out[name] = {"rows": int(len(df)), "days": int(df["di"].nunique()), "call_share": round(float((df["lean"] > 0).mean()), 3)}
    for H in HS:
        y = mv[H]; ma = float(np.nanmean(y)); R = {"model": block(df, df["lean"].to_numpy(float), df["conf"].to_numpy(float), H, y, ma)}
        if name == "v2_N6": R["auc_lean"] = round(auc(df["lean"].to_numpy(float), y), 4)
        else: R["auc_side_x_score"] = round(auc(df["lean"].to_numpy(float) * df["score"].rank(pct=True).to_numpy(), y), 4)
        R["always_up"] = block(df, np.ones(len(df)), None, H, y, ma); R["momentum15"] = block(df, mv["past15"], None, H, y, ma); R["reversal15"] = block(df, -mv["past15"], None, H, y, ma)
        yrs = df["di"].to_numpy() // 10000; R["by_year"] = {int(Y): block(df[yrs == Y], df["lean"].to_numpy(float)[yrs == Y], None, H, y[yrs == Y], ma) for Y in np.unique(yrs)}
        mm = df["m"].to_numpy(); tod = np.where(mm <= 660, "to_11", np.where(mm <= 840, "11_14", "after_14"))
        R["by_time"] = {t: block(df[tod == t], df["lean"].to_numpy(float)[tod == t], None, H, y[tod == t], ma) for t in ("to_11", "11_14", "after_14")}
        sd = df["lean"].to_numpy(float) > 0; R["by_side"] = {"call": block(df[sd], df["lean"].to_numpy(float)[sd], None, H, y[sd], ma), "put": block(df[~sd], df["lean"].to_numpy(float)[~sd], None, H, y[~sd], ma)}
        out[name][f"H{H}"] = R
json.dump(out, open(os.path.join(OUT, f"td_result{TAG}.json"), "w"), indent=1)
print("written td_out/td_result.json", {k: (v["rows"], v["days"]) for k, v in out.items()}, flush=True)
