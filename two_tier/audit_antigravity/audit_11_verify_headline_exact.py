"""Verify exact headline sensitivity numbers (wk-cluster t with $1.00/leg & $2.078 RT Cboe costs, plus read-only check)."""
import json
import pathlib
import numpy as np
import pandas as pd

MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
PREDS_DIR = MLD / "server_out" / "preds"


def wk_t(df, col):
    x = df[col].to_numpy()
    mu = x.mean()
    e = x - mu
    g = pd.Series(e).groupby(df["yw"].values).sum().to_numpy()
    G = len(g)
    N = len(x)
    se = np.sqrt((G / (G - 1)) * np.sum(g ** 2) / (N ** 2))
    return mu / se


def main():
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet", columns=["night", "T", "right", "c_in", "cost", "x45", "ror45"])
    ml["buy45"] = ml["ror45"] / 100.0 * ml["cost"]
    ml["buy45_100"] = ((np.maximum(0.0, ml["x45"] - 0.01) * 100.0 - 1.00) - ((ml["c_in"] + 0.01) * 100.0 + 1.00))
    ml["buy45_cboe"] = ml["buy45_100"] - 0.07762  # OCC 0.05 + CAT 0.0006 + ORF 0.02496 + SEC ~0.00206

    folds = []
    for fidx in range(5):
        thr = float(json.loads((PREDS_DIR / f"side45__all__m2__exp__{fidx}.json").read_text())["cal_q"]["0.98"])
        p = pd.read_parquet(PREDS_DIR / f"side45__all__m2__exp__{fidx}.parquet")
        folds.append(p[p["score"] >= thr].assign(fold=fidx))
    df = pd.concat(folds).merge(ml, on=["night", "T", "right"], how="left")
    tr = df[df["buy45"].notna()].sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night", as_index=False).first()
    tr["yw"] = pd.to_datetime(tr["night"]).dt.strftime("%G-W%V")

    for col, lbl in [("buy45", "$0.65/leg ($1.30 RT)"), ("buy45_100", "$1.00/leg ($2.00 RT)"), ("buy45_cboe", "IBKR+Cboe pass-thru ($2.078 RT)")]:
        x = tr[col].to_numpy()
        t_iid = x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
        t_wk = wk_t(tr, col)
        cum = np.cumsum(x)
        dd = float(np.max(np.maximum(0.0, np.maximum.accumulate(np.insert(cum, 0, 0.0))[1:] - cum)))
        print(f"{lbl}: n={len(x)} mean=${x.mean():.2f} total=${x.sum():.2f} t_iid={t_iid:.2f} t_wk={t_wk:.2f} dd=${dd:.2f}")

    # Same for drop top 2 with $2.00 RT & $2.078 RT
    trs = tr.sort_values("buy45", ascending=False).iloc[2:]
    for col, lbl in [("buy45_100", "Drop top-2 ($2.00 RT)"), ("buy45_cboe", "Drop top-2 ($2.078 RT)")]:
        x = trs[col].to_numpy()
        print(f"{lbl}: n={len(x)} mean=${x.mean():.2f} total=${x.sum():.2f} t_iid={x.mean()/(x.std(ddof=1)/np.sqrt(len(x))):.2f}")


if __name__ == "__main__":
    main()
