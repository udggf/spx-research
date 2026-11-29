"""PREREG_2026-11-27_copy-bot-optimise_v1.md stage 1: the fixed 12-setting grid on SPY moves. Build 2016-19 picks; confirm 2020-23 judges."""
import numpy as np, pandas as pd

M = pd.read_parquet("copy_bot_scale_v1_marks.parquet").dropna(subset=["lean", "mv30", "mv60"])
M["yr"] = M.date.str[:4].astype(int); M["sgn"] = np.sign(M.lean)
B, C = M[M.yr <= 2019], M[(M.yr >= 2020) & (M.yr <= 2023)]
print("marks: build", len(B), "confirm", len(C), "| bot Buy share build", round((B.sgn > 0).mean(), 2))


def stat(R, hz):
    x = R.sgn * R[f"mv{hz}"]; return len(R), (x > 0).mean(), x.mean()


def placebo(R, hz, n=2000, seed=1):
    rng = np.random.default_rng(seed); v = R[f"mv{hz}"].values
    s = rng.choice([-1, 1], size=(n, len(v))); return (s * v).mean(axis=1)


print("\nplain copy (every mark, lean sign):")
for hz in (30, 60):
    for nm, R in (("build", B), ("confirm", C)):
        n, hit, mean = stat(R, hz); print(f"  {hz} min {nm:7s}: n {n} right {hit:.1%} mean {mean:+.4f}%")
rows = []
for top in (0.50, 0.30, 0.15):
    cut = B.lean.abs().quantile(1 - top)                       # cut-off set on the build years
    for htf in (False, True):
        for hz in (30, 60):
            def sel(R): R = R[R.lean.abs() >= cut]; return R[np.sign(R.dslope) == R.sgn] if htf else R
            nb, hb, mb = stat(sel(B), hz); nc, hc, mc = stat(sel(C), hz)
            rows.append(dict(top=top, htf=htf, hz=hz, cut=round(cut, 3), n_build=nb, right_build=round(hb, 4), mean_build=round(mb, 4),
                             n_conf=nc, right_conf=round(hc, 4), mean_conf=round(mc, 4)))
G = pd.DataFrame(rows); print("\n" + G.to_string(index=False))
best = G.sort_values(["mean_build", "n_build"], ascending=[False, False]).iloc[0]
print("\nchosen on build:", best[["top", "htf", "hz"]].to_dict())
R = C[C.lean.abs() >= best.cut]; R = R[np.sign(R.dslope) == R.sgn] if best.htf else R
pl = placebo(R, int(best.hz)); n, hit, mean = stat(R, int(best.hz))
print(f"confirm 2020-23: n {n} right {hit:.1%} mean {mean:+.4f}% | placebo 95th pct {np.percentile(pl, 95):+.4f}% share >= {np.mean(pl >= mean):.3f}")
print("PASS to options:", bool(hit >= 0.55 and mean > 0 and mean > np.percentile(pl, 95)))
by = R.assign(x=R.sgn * R[f"mv{int(best.hz)}"]).groupby("yr").x.agg(["size", "mean", lambda s: (s > 0).mean()]); print(by.round(4))
