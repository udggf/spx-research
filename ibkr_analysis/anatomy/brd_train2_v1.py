#!/usr/bin/env python3
"""PREREG_2026-12-10_market-breadth-daily-state_v1.md.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore brd_train2_v1.py [rehearse|run]"""
import json, os, sys
from math import erf, sqrt
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RES = os.path.join(HERE, "brd_result_v1.json"); CSV = os.path.expanduser("~/mm/in/breadth/market_breadth_data_20261209.csv")
TRAIN = ["2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]; ALPHA = 0.05 / 4


def gap_test(X, fac, hor):
    tr = X[X.y.isin(TRAIN) & X[fac].notna() & X[hor].notna()]; ju = X[X.y.isin(JUDGED) & X[fac].notna() & X[hor].notna()]
    if len(tr) < 100 or len(ju) < 100: return dict(n=int(len(ju)), WORD="NOT RESOLVED", note="too few rows")
    q20, q80 = np.quantile(tr[fac], [0.2, 0.8])
    def g(Z):
        t, b = Z[Z[fac] >= q80][hor], Z[Z[fac] <= q20][hor]
        if len(t) < 2 or len(b) < 2: return float("nan"), float("nan"), int(len(t)), int(len(b))   # erratum 1: an empty fifth in a year
        d = t.mean() - b.mean(); se = np.sqrt(t.var(ddof=1) / len(t) + b.var(ddof=1) / len(b)); return float(d), float(se), int(len(t)), int(len(b))
    dtr = g(tr); dj = g(ju); z = dj[0] / dj[1] if dj[1] > 0 else 0.0; p = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
    word = "PASS" if (p <= ALPHA and np.sign(dj[0]) == np.sign(dtr[0])) else "NOT RESOLVED"
    return dict(WORD=word, gap_bp=round(dj[0], 2), se=round(dj[1], 2), p_two_sided=round(p, 4), n_top=dj[2], n_bottom=dj[3], train_gap_bp=round(dtr[0], 2),
                cuts=[round(float(q20), 4), round(float(q80), 4)],
                years={y: round(g(ju[ju.y == y])[0], 2) for y in JUDGED if (ju.y == y).sum() > 20})


def table(rows):
    X = pd.DataFrame(rows); return {f"{f}|{h}": gap_test(X, f, h) for f in ("B200", "B50M") for h in ("INTRA", "NEXT")}


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "rehearse":
        rng = np.random.default_rng(3); passes = 0
        for t in range(50):
            rows = []
            for yi, y in enumerate(TRAIN + JUDGED):
                for k in range(250):
                    b = rng.uniform(0.2, 0.9); m = rng.normal(0, 0.01)
                    rows.append(dict(y=y, B200=b, B50M=m, INTRA=rng.normal(0, 80), NEXT=rng.normal(0, 110)))
            passes += sum(v["WORD"] == "PASS" for v in table(rows).values())
        rows = []
        for y in TRAIN + JUDGED:
            for k in range(250):
                b = rng.uniform(0.2, 0.9); rows.append(dict(y=y, B200=b, B50M=rng.normal(0, 0.01), INTRA=rng.normal(0, 80) + (40 if b > 0.76 else -0 if b > 0.34 else 0) , NEXT=rng.normal(0, 110)))
        planted = table(rows)["B200|INTRA"]
        print("noise: PASS words in 50 tries x 4 readings:", passes, "| planted 40 bp:", planted["WORD"], planted["gap_bp"], planted["p_two_sided"])
        sys.exit(0)
    assert not os.path.exists(RES), "run already"
    import holdout_2021 as HO
    import rb1_train2_v1 as R1
    B = pd.read_csv(CSV, usecols=["Date", "Breadth_Index_Raw", "Breadth_50_Index_Raw"]); B["di"] = B.Date.str.replace("-", "").astype(np.int64)
    B = B[HO.keep(B.di.to_numpy())].sort_values("Date").reset_index(drop=True); HO.refuse(B.di.to_numpy(), "brd breadth")
    B["e8"] = B.Breadth_50_Index_Raw.ewm(span=8, adjust=False).mean(); B["e8d"] = B.e8.diff()
    prev = {}                                                     # day d -> values of the latest breadth row strictly before d
    bd = B.Date.to_numpy()
    D = R1.load(); HO.refuse(np.array([int(x["date"].replace("-", "")) for x in D]), "brd spy")
    rows = []
    for j, x in enumerate(D):
        if x["half"]: continue
        k = np.searchsorted(bd, x["date"]) - 1
        if k < 0: continue
        a = x["a"]; c0, c1 = R1.close_at(a, 575), R1.close_at(a, 955); nx = np.nan
        if j + 1 < len(D) and not D[j + 1]["half"] and (pd.Timestamp(D[j + 1]["date"]) - pd.Timestamp(x["date"])).days <= 4:
            nx = (R1.close_at(D[j + 1]["a"], 955) / c1 - 1) * 1e4
        rows.append(dict(date=x["date"], y=x["date"][:4], B200=float(B.Breadth_Index_Raw.iloc[k]), B50M=float(B.e8d.iloc[k]) if k > 0 else np.nan,
                         INTRA=(c1 / c0 - 1) * 1e4 if np.isfinite(c0) and np.isfinite(c1) else np.nan, NEXT=nx))
    out = dict(days=len(rows), readings=table(rows))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
