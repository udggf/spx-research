"""PREREG_2026-11-26_gex-10yr-daily_v1.md: SqueezeMetrics daily SPX GEX vs SPY's next move, 2016-2025.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore gex_10yr_daily_v1.py ~/mm/in/lockbox_build ~/mm/in/squeezemetrics_dix_gex.csv ~/fwdB/data/VIX_History.csv <out json>"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score as AUC
from sklearn.linear_model import LogisticRegression

BD, GXF, VXF, OUTJ = sys.argv[1:5]
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); dord = {d: i for i, d in enumerate(days)}; ND = len(days)
C = np.full((ND, 390), np.nan); inn = (b.minute >= 570) & (b.minute <= 959)
C[b.date.map(dord).values[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; C = pd.DataFrame(C.T).ffill().bfill().values.T
G = pd.read_csv(GXF); G["date"] = G.date.astype(str).str[:10]; G = G.sort_values("date").reset_index(drop=True)
G["GEXN"] = G.gex / G.gex.abs().rolling(252, min_periods=126).median().shift(1)
gprev = {}                                   # value dated D used on the next trading day
gd = G.date.values; gv = G.GEXN.values; graw = G.gex.values
for d in days:
    k = np.searchsorted(gd, d, side="left") - 1                  # last GEX row strictly before d
    gprev[d] = (gv[k], graw[k]) if k >= 0 else (np.nan, np.nan)
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE; vdates = np.array(sorted(vx.index))
vprev = {d: vx[vdates[np.searchsorted(vdates, d) - 1]] if np.searchsorted(vdates, d) > 0 else np.nan for d in days}
ok = ((~b.date.isin(EARLY)) & (b.minute >= 600) & (b.minute <= 900) & (b.B_ffill != 1) & ((b.minute - 599 - b.date.map(dord) % 5) % 5 == 0)).values
R = b[ok][["date", "minute"]].reset_index(drop=True); d_i = R.date.map(dord).values; j = R.minute.values - 570; cl = C[d_i, j]
R["GEXN"] = R.date.map(lambda d: gprev[d][0]); R["GEXRAW"] = R.date.map(lambda d: gprev[d][1]); R["VIXP"] = R.date.map(vprev)
for k, h in (("15m", 15), ("60m", 60)):
    R["y_" + k] = np.where(j + h <= 385, C[d_i, np.minimum(j + h, 385)] / cl - 1, np.nan) * 1e4
R["y_close"] = (C[d_i, 385] / cl - 1) * 1e4
yr = R.date.str[:4].values; PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}
# VIX rank (1-year percentile of the previous close), known before the open
vr = pd.Series(vx.values, index=vx.index).sort_index(); vrank = vr.rolling(252, min_periods=126).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True).shift(0)
R["VIXR"] = R.date.map(lambda d: vrank.get(vdates[np.searchsorted(vdates, d) - 1], np.nan) if np.searchsorted(vdates, d) > 0 else np.nan)
OUT = dict(corr_gexn_vix=round(float(R[["GEXN", "VIXP"]].corr().iloc[0, 1]), 3), H1={}, H2={}, model={}, open_close={})
print("rows", len(R), "days", R.date.nunique(), "corr(GEXN, VIX)", OUT["corr_gexn_vix"], flush=True)
for k in ("15m", "60m", "close"):
    row = {}
    for p, pm in PER.items():
        y = R["y_" + k].values; m = pm & np.isfinite(y) & (y != 0) & R.GEXN.notna().values & R.VIXP.notna().values
        a = AUC(y[m] > 0, R.GEXN.values[m]); terc = pd.qcut(R.VIXP[m], 3, labels=False, duplicates="drop").values
        within = [AUC((y[m] > 0)[terc == t], R.GEXN.values[m][terc == t]) for t in range(3)]
        row[p] = dict(auc=round(float(a), 4), within_vix=[round(float(x), 4) for x in within], within_mean=round(float(np.mean(within)), 4), n=int(m.sum()))
    OUT["H1"][k] = row
    print(f"H1 {k:5s} " + " | ".join(f"{p}: AUC {v['auc']:.3f}, within VIX terciles {v['within_vix']} (mean {v['within_mean']:.3f})" for p, v in row.items()), flush=True)
OUT["H1_holds_60m"] = bool(all(OUT["H1"]["60m"][p]["auc"] >= 0.52 and OUT["H1"]["60m"][p]["within_mean"] >= 0.51 for p in PER))
# open -> close, one per day
D = pd.DataFrame(dict(date=days)); D["oc"] = (C[:, 385] / C[:, 1] - 1) * 1e4; D["GEXN"] = D.date.map(lambda d: gprev[d][0]); D = D[~D.date.isin(EARLY)]
dy = D.date.str[:4]
for p, pm in {"2016-19": dy <= "2019", "2020-23": (dy >= "2020") & (dy <= "2023"), "2024-25": dy >= "2024"}.items():
    m = pm & D.GEXN.notna() & (D.oc != 0); OUT["open_close"][p] = round(float(AUC(D.oc[m] > 0, D.GEXN[m])), 4)
print("open->close AUC", OUT["open_close"], flush=True)
# VIX rank alone vs VIX rank + GEXN (fit 2016-19)
for k in ("60m", "close"):
    y = R["y_" + k].values; v = np.isfinite(y) & (y != 0) & R.GEXN.notna().values & R.VIXR.notna().values; fit = PER["2016-19"] & v; res = {}
    for nm, cols in (("VIX rank", ["VIXR"]), ("VIX rank + GEXN", ["VIXR", "GEXN"])):
        X = R[cols].values; mu, sd = X[fit].mean(0), X[fit].std(0); Z = (X - mu) / sd
        mdl = LogisticRegression(C=1.0).fit(Z[fit], y[fit] > 0); s = mdl.decision_function(np.nan_to_num(Z))
        res[nm] = {p: round(float(AUC(y[PER[p] & v] > 0, s[PER[p] & v])), 4) for p in ("2020-23", "2024-25")}
    OUT["model"][k] = res; print("model", k, res, flush=True)
a60 = np.abs(R.y_60m.values); neg = (R.GEXRAW.values < 0)
for p, pm in PER.items():
    m = pm & np.isfinite(a60) & R.VIXP.notna().values; terc = pd.qcut(R.VIXP[m], 3, labels=False, duplicates="drop").values; rat = []
    for t in range(3):
        mm = np.zeros(len(R), bool); mm[np.where(m)[0][terc == t]] = True
        rat.append(round(float(np.nanmean(a60[mm & neg]) / np.nanmean(a60[mm & ~neg])), 3) if (mm & neg).sum() > 200 and (mm & ~neg).sum() > 200 else None)
    OUT["H2"][p] = dict(neg_share=round(float(neg[m].mean()), 3), ratio_all=round(float(np.nanmean(a60[m & neg]) / np.nanmean(a60[m & ~neg])), 3) if (m & neg).sum() > 200 else None, by_vix=rat)
    print("H2", p, OUT["H2"][p], flush=True)
OUT["H2_holds"] = bool(all(all(x is not None and x >= 1.10 for x in OUT["H2"][p]["by_vix"]) for p in PER))
print("H1 holds (60 min):", OUT["H1_holds_60m"], "| H2 holds:", OUT["H2_holds"])
json.dump(OUT, open(OUTJ, "w"), indent=1); print("done")
