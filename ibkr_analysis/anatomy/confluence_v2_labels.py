"""Cycle 2, step 1: REAL option outcomes as labels + option-price features, 5-minute grid.
tune   (SPX quotes 2024-01-02..2025-10-31): features AND outcomes (3 exits, both sides)  -> confluence_v2_labels_tune.parquet
confirm(SPY quotes 2025-11-03..2026-10-30): option-price FEATURES ONLY (no outcomes read) -> confluence_v2_optfeats_confirm.parquet
  py -3.14 -X utf8 confluence_v2_labels.py tune|confirm"""
import os, sys, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import confluence_bench_v1 as B
mode = sys.argv[1]; t0, t1, src = B.PERIOD[mode]; mult = 1 if src == "spx" else 10
F = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet"), columns=["date", "e", "c"])
days = sorted(F[(F.date >= t0) & (F.date <= t1)].date.unique()); GRID = list(range(585, 931, 5))
EX = {"his": (0.08, -0.11, 15), "mid": (0.15, -0.11, 30), "run": (None, -0.15, 60)}
rows = []
for i, d in enumerate(days):
    QQ = B.day_quotes(d, src)
    if QQ is None:
        continue
    for e in GRID:
        K = B.atm(QQ, e)
        if K is None:
            continue
        qc, qp = QQ[("C", K)], QQ[("P", K)]
        t = next((m for m in (e, e + 1, e + 2) if m in qc.index and m in qp.index), None)
        if t is None:
            continue
        ca, cb, pa, pb = float(qc.ask.at[t]), float(np.nan_to_num(qc.bid.at[t])), float(qp.ask.at[t]), float(np.nan_to_num(qp.bid.at[t]))
        rec = dict(date=d, e=e, K=K, strad=(ca + cb + pa + pb) / 2, c_spr=(ca - cb) / max(ca, 1e-6), p_spr=(pa - pb) / max(pa, 1e-6), c_ask=ca, p_ask=pa)
        # 15-minute change of the straddle mid (is premium being bid up or bleeding?) - past only
        tb = next((m for m in (e - 15, e - 14, e - 16) if m in qc.index and m in qp.index), None)
        if tb is not None:
            s0 = (float(qc.ask.at[tb]) + float(np.nan_to_num(qc.bid.at[tb])) + float(qp.ask.at[tb]) + float(np.nan_to_num(qp.bid.at[tb]))) / 2
            rec["strad_chg15_sameK"] = rec["strad"] / s0 - 1 if s0 > 0 else np.nan
        if mode == "tune":
            for sd, tag in ((1, "c"), (-1, "p")):
                for xn, ex in EX.items():
                    r = B.price(QQ, e, sd, ex, mult)
                    rec[f"ret_{tag}_{xn}"] = r["ret"] if r else np.nan; rec[f"mid_{tag}_{xn}"] = r["ret_mid"] if r else np.nan; rec[f"xm_{tag}_{xn}"] = r["exit_m"] if r else -1
        rows.append(rec)
    if (i + 1) % 50 == 0:
        print(f"{i + 1}/{len(days)} days", flush=True)
O = pd.DataFrame(rows); fn = "confluence_v2_labels_tune.parquet" if mode == "tune" else "confluence_v2_optfeats_confirm.parquet"
O.to_parquet(os.path.join(AN, fn), index=False); print("saved", fn, len(O), "rows,", O.date.nunique(), "days")
if mode == "tune":
    print({c: round(float(O[c].mean()), 2) for c in O.columns if c.startswith("ret_")})
