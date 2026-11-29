"""Score-band lab for the one-week model (laptop, 18 Nov 2026). Question: do changes to HOW the model is taught make the score bands
ordered? Calls and puts held to expiry, forward periods 2021H2..2023H2, 2018-2023 only; 2024 locked.
 A baseline   : target = return on cost to expiry, every 15-minute entry (as before)
 B excess     : target = result minus what a matched SPY position made (0.5 x SPY move at the money, 0.7 x for $2 in the money)
 C one-a-day  : baseline target, but trained on 2 entries a day (10:30 and 13:00) so same-day copies do not swamp the model
 D exit-rule  : target = result when sold if SPY goes 0.5% against the entry (the trade one would actually run)
 E excess+one-a-day
Every variant is JUDGED on the real dollars of the plain trade (D on its own exit rule too), in bands of the score percentile."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

HERE = Path(__file__).parent; NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 8
FOLDS = [("2021-07-01", "2022-01-01"), ("2022-01-01", "2022-07-01"), ("2022-07-01", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01")]
CFG = dict(depth=2, lr=0.03, n=400, leaf=500)
KEYS = ["night", "T", "expiry", "right", "itm"]
W = pd.concat([pd.read_parquet(HERE / f"w_{y}.parquet") for y in range(2018, 2024)], ignore_index=True); W = W[W.usd_exp.notna()]
X2 = pd.read_parquet(HERE / "exit_sim_stage2.parquet", columns=KEYS + ["usd_spy05"]); W = W.merge(X2, on=KEYS, how="left")
vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet"); ex = pd.read_parquet(HERE / "clean" / "extra_2018_2023.parquet"); cx = pd.read_parquet(HERE / "context_2018_2023.parquet")
assert max(W.night.max(), vx.night.max(), ex.night.max(), cx.night.max()) <= "2023-12-31" and "vi_1d_open_gap" not in ex.columns
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"]); s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2018-01-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; CL = s[(s.m >= 570) & (s.m < 960)].sort_values("m").groupby("d").close.last()
sg = np.where(W.right == "C", 1.0, -1.0); beta = np.where(W.itm > 0, 0.7, 0.5)
W["spy_usd"] = sg * (W.expiry.map(CL) - W.spot) * 100 * beta
W["t_A"] = (W.usd_exp / W.cost * 100).clip(-100, 300); W["t_B"] = ((W.usd_exp - W.spy_usd) / W.cost * 100).clip(-150, 150); W["t_D"] = (W.usd_spy05 / W.cost * 100).clip(-100, 300)
WF = [c for c in W.columns if c.startswith("w_") and c != "w_is_call"]; VX = [c for c in vx.columns if c != "night"]; EX = [c for c in ex.columns if c not in ("night", "T")]; CX = [c for c in cx.columns if c not in ("night", "T")]
D = W.merge(cx, on=["night", "T"], how="left").merge(vx, on="night", how="left").merge(ex, on=["night", "T"], how="left")
FS = {"no_ta": WF + CX + VX + EX, "base": WF + CX + VX}
VAR = {"A baseline": ("t_A", False), "B excess over SPY": ("t_B", False), "C two entries a day": ("t_A", True), "D exit-rule target": ("t_D", False), "E excess + two a day": ("t_B", True)}


def fit_predict(a, b, F, target):
    out = np.full(len(b), np.nan)
    for sd in ("C", "P"):
        ma = (a.right == sd).to_numpy(); mb = (b.right == sd).to_numpy(); nun = a.loc[ma, F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]
        Xa = a.loc[ma, F2]; y = a.loc[ma, target].to_numpy(float); med = Xa.median(); Xb = b.loc[mb, F2]; leaf = max(30, int(CFG["leaf"] * min(1.0, ma.sum() / 60000)))
        m1 = xgb.XGBRegressor(max_depth=CFG["depth"], learning_rate=CFG["lr"], n_estimators=CFG["n"], min_child_weight=leaf, subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=7, n_jobs=1).fit(Xa, y)
        m2 = HistGradientBoostingRegressor(max_depth=CFG["depth"], learning_rate=CFG["lr"], max_iter=CFG["n"], min_samples_leaf=leaf, l2_regularization=20.0, max_features=0.5, random_state=7).fit(Xa, y)
        m3 = ExtraTreesRegressor(n_estimators=100, min_samples_leaf=max(30, leaf // 2), max_features=0.2, random_state=7, n_jobs=1).fit(Xa.fillna(med).fillna(0), y)
        out[mb] = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3
    return out


def task(v, fs, fi):
    target, thin = VAR[v]; lo, hi = FOLDS[fi]; d = D.dropna(subset=[target]); tr = d[(d.expiry < lo) & (d.night < lo)]; te = d[(d.night >= lo) & (d.night < hi)]
    if thin:
        tr = tr[tr["T"].isin((630, 780))]
    o = te[KEYS + ["usd_exp", "usd_spy05", "spy_usd", "cost"]].copy(); o["score"] = fit_predict(tr, te, FS[fs], target); o["variant"] = v; o["fs"] = fs; o["fold"] = fi
    o["pct"] = o.groupby("right").score.rank(pct=True)                      # percentile inside the forward period, per side (descriptive)
    return o


if __name__ == "__main__":
    tasks = [(v, fs, fi) for v in VAR for fs in FS for fi in range(5)]; print("rows", len(D), "tasks", len(tasks), flush=True)
    P_ = pd.concat(Parallel(n_jobs=NJ, verbose=5)(delayed(task)(*t) for t in tasks), ignore_index=True)
    C = P_.groupby(["variant"] + KEYS, as_index=False).agg(pct=("pct", "mean"), usd_exp=("usd_exp", "first"), usd_spy05=("usd_spy05", "first"), spy_usd=("spy_usd", "first")); C.to_parquet(HERE / "band_lab_scores.parquet", index=False)
    bins = [0, .2, .4, .6, .8, .9, .95, 1.0]; lab = ["0-20", "20-40", "40-60", "60-80", "80-90", "90-95", "top 5%"]; pd.set_option("display.width", 230)
    with open(HERE / "band_lab.txt", "w", encoding="utf-8") as fh:
        def P(*a):
            print(*a); print(*a, file=fh)
        P("SCORE BANDS, one-week options held to expiry, dollars per contract after costs. 'excess' = result minus matched SPY position.")
        summ = []
        for per, lo in (("whole test 2021H2-2023", "2021-07-01"), ("after May 2022", "2022-05-16")):
            for side in ("C", "P"):
                x = C[(C.night >= lo) & (C.right == side)].copy(); x["band"] = pd.cut(x.pct, bins, labels=lab, include_lowest=True)
                for col, nm in (("usd_exp", "avg $ (plain trade)"), ("excess", "avg $ excess over SPY"), ("usd_spy05", "avg $ with SPY-0.5% exit")):
                    x["excess"] = x.usd_exp - x.spy_usd
                    t = x.groupby(["variant", "band"], observed=True)[col].mean().round(1).unstack()
                    P(f"\n{per} | {'CALLS' if side == 'C' else 'PUTS'} | {nm}\n" + t.to_string())
                dd = x.groupby(["variant", "band"], observed=True).night.nunique().unstack(); P(f"days per band:\n" + dd.to_string())
                for v, g in x.groupby("variant"):
                    dm = g.groupby("night").agg(p=("pct", "mean"), u=("usd_exp", "mean"), e=("excess", "mean"))
                    wi = g.groupby("night").apply(lambda q: q.pct.corr(q.usd_exp, method="spearman") if len(q) > 5 else np.nan).mean()
                    summ.append(dict(period=per, side="call" if side == "C" else "put", variant=v, rank_corr_all=round(g.pct.corr(g.usd_exp, method="spearman"), 3), between_days=round(dm.p.corr(dm.u, method="spearman"), 3),
                                     within_day=round(float(wi), 3), excess_corr=round(g.pct.corr(g.excess, method="spearman"), 3), top5_minus_bottom20=round(g[g.pct > .95].usd_exp.mean() - g[g.pct <= .2].usd_exp.mean(), 1)))
        P("\nSUMMARY: ranking skill (rank correlation of score with dollars): all signals / between days (picking days) / within a day (picking the contract and time) / with excess over SPY\n" + pd.DataFrame(summ).to_string(index=False))
