"""PREREG_2026-12-08_crypto-side-and-clock-phase_v1.md: Up vs Down and the window's open minute, on the 574 either-model trades (train2 ~/mm/crypto1s).
Rules and bar fixed in the prereg before this ran."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

# ---- trades and the two models' chances (as crypto_never_ahead_v1.py)
T = pd.DataFrame(json.load(open(f"{D}/exit_paths_v1.json")))
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"])
F = pd.concat([X[["coin", "t0", "p1", "p2"]], W[["coin", "t0", "p1", "p2"]]], ignore_index=True).drop_duplicates(["coin", "t0"])
T = T.merge(F, on=["coin", "t0"], how="left"); assert T.p1.notna().all() and len(T) == 574
up = (T.side == "Up").values
c1 = np.where(up, T.p1, 1 - T.p1); c2 = np.where(up, T.p2, 1 - T.p2)
capf = lambda c: np.minimum(np.floor((c - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60)  # noqa: E731
cap1, cap2 = capf(c1), capf(c2); ask = T.ask.values
clr = np.where(ask <= cap1 + 1e-9, cap1, -1.0); clr = np.maximum(clr, np.where(ask <= cap2 + 1e-9, cap2, -1.0))
print(f"trades {len(T)}: Up {up.sum()}, Down {(~up).sum()}; trades where neither recomputed cap clears the ask: {(clr < 0).sum()}")
HOLD = (T.win / (T.ask + fee(T.ask)) - 1).values
minute = ((T.t0 % 3600) // 60).astype(int).values

days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1); WEEKS = [0, 1795305600, 1795910400, 2e9]


def stats(r):
    d = pd.Series(np.nan_to_num(r), index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)
    wk = pd.Series(np.nan_to_num(r)).groupby(pd.cut(T.t0, WEEKS, labels=False)).sum().round(1).tolist()
    return dict(n=int(np.isfinite(r).sum()), total=float(np.nansum(r)), sharpe=float(d.mean() / d.std() * np.sqrt(365)), wk=wk)


def group(name, m):
    print(f"  {name}: trades {m.sum()}, won {T.win[m].mean():.1%}, mean ask {ask[m].mean():.3f}, gap (win - ask) {(T.win[m] - ask[m]).mean():+.3f}, "
          f"{HOLD[m].mean():+.3f} a trade, total {HOLD[m].sum():+.1f}")


H = stats(HOLD)
print(f"HOLD: {H['n']} trades, total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, weeks {H['wk']}")
print("by side:"); group("Up", up); group("Down", ~up)
print("by open minute:")
for mm in (0, 15, 30, 45): group(f":{mm:02d}", minute == mm)

keep = {"S1": ~up, "S2": up, "S3": ~up | (ask <= clr - 0.02 + 1e-9), "P1": minute != 0, "P2": minute == 0}
rng = np.random.default_rng(0); best = None
for nm, k in keep.items():
    r = np.where(k, HOLD, np.nan); S = stats(r); better = sum(a > b for a, b in zip(S["wk"], H["wk"]))
    rnd = []
    for _ in range(2000):
        kk = np.zeros(len(T), bool); kk[rng.choice(len(T), k.sum(), replace=False)] = True
        rnd.append(stats(np.where(kk, HOLD, np.nan))["sharpe"])
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= H["sharpe"] + 1.0 and S["total"] >= 0.5 * H["total"] and better >= 2 and pct >= 0.95
    print(f"{nm}: trades {S['n']} | total {S['total']:+.1f} ({100 * S['total'] / H['total']:.0f}% of HOLD) | Sharpe {S['sharpe']:.1f} | weeks {S['wk']} "
          f"(better in {better}/3) | beats {pct:.0%} of random skips of the same size | {'QUALIFIES' if q else 'no'}")
    if q and (best is None or S["sharpe"] > best[1]): best = (nm, S["sharpe"])
print("BEST QUALIFYING:", best[0] if best else "none")
