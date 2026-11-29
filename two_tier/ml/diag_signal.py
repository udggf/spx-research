"""What is the validation signal made of: direction of SPY, or size of the move? (validation months only; 2024 locked)"""
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr

HERE = Path(__file__).parent
v = pd.read_parquet(HERE / "val_full_ror45.parquet")
d = pd.read_parquet(HERE / "ml_2022_2023.parquet", columns=["night", "T", "right", "mv45", "spot", "f_strad_pct", "c_in"])
v = v.merge(d, on=["night", "T", "right"])
w = v.pivot_table(index=["night", "T"], columns="right", values=["score", "mv45", "ror45", "f_strad_pct", "spot"]).dropna()
w.columns = [f"{a}_{b}" for a, b in w.columns]; w = w.reset_index()
w["dir"] = w.score_C - w.score_P                 # positive = model prefers the call
w["lvl"] = (w.score_C + w.score_P) / 2            # high = model likes owning options (expects a big move)
w["move"] = w.mv45_C                              # SPY % move over the next 45 minutes
w["absmove_vs_strad"] = w.move.abs() / w.f_strad_pct_C
print("rows", len(w), "days", w.night.nunique())
print(f"direction: rank correlation of (call score - put score) with the SPY move: {spearmanr(w.dir, w.move).correlation:+.4f}")
print(f"size: rank correlation of the average score with |move| / straddle price: {spearmanr(w.lvl, w.absmove_vs_strad).correlation:+.4f}; with the straddle buyer's return: {spearmanr(w.lvl, w.ror45_C + w.ror45_P).correlation:+.4f}")


def nightstat(x, col):
    nm = x.groupby("night")[col].mean(); return nm.mean(), nm.mean() / (nm.std() / np.sqrt(len(nm))), len(nm)


for q in (0.2, 0.1, 0.05):
    hi, lo = w[w.dir >= w.dir.quantile(1 - q)], w[w.dir <= w.dir.quantile(q)]
    s = pd.concat([hi.assign(sm=hi.move), lo.assign(sm=-lo.move)])
    m, t, n = nightstat(s, "sm")
    print(f" strongest {int(q * 100)}% direction calls each way: rows {len(s)}, SPY moved the model's way {float((s.sm > 0).mean()) * 100:.1f}% of the time, mean signed move {s.sm.mean() * 100:+.2f} bp (night-mean {m * 100:+.2f} bp, t {t:+.2f}, {n} days)"
          f" | long side only {hi.move.mean() * 100:+.2f} bp, short side only {-lo.move.mean() * 100:+.2f} bp")
print(f" all rows: SPY mean 45-minute move {w.move.mean() * 100:+.2f} bp, up {float((w.move > 0).mean()) * 100:.1f}% of the time, typical |move| {w.move.abs().median() * 100:.1f} bp")
print("cost comparison for one decision: ATM option round trip about 3% of premium; SPY shares about 0.5 bp of price (1 cent each way on ~$450)")
