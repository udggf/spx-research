"""Read the overdue WN3 forward checks (weather project, due 28 Nov - 5 Dec review), as pre-registered:
- PREREG_2026-11-16_wn3-forward-check.md: HI+P+W3f minus HI+P at 14:00, bucket log loss < 0 with day-bootstrap P < 0.10 (4000 draws,
  seed 11), p_in Brier not worse, top-1 hit not lower; 11:00 reported.
- its addendum (descriptive): v2 + WN3 vs v2 at the morning cuts, delta log loss with day-bootstrap P.
Plus, descriptive: forecast error of the mean (v2_mu vs v2+WN3 mu) against the settled high, by cut.
Inputs: reports/hipw3f_forward.csv, reports/v2wn3_forward.csv (copied from the laptop's weather project)."""
import numpy as np
import pandas as pd


def boot(d):
    """d: per-day mean difference series; P(no gain) = share of resamples with mean >= 0."""
    v = d.to_numpy(); r = np.random.default_rng(11)
    bs = np.array([v[r.integers(0, len(v), len(v))].mean() for _ in range(4000)])
    return v.mean(), float((bs >= 0).mean())


H = pd.read_csv("hipw3f_forward.csv")
H = H[(H.status == "ok") & H.ll_hip.notna() & H.ll_hipw3f.notna()]
print(f"HI+P+W3f forward: rows {len(H)}, days {H.target_date.nunique()}, {H.target_date.min()} .. {H.target_date.max()}")
for cut in ("14:00", "11:00"):
    X = H[H.cut == cut]
    if X.empty: print(f"  {cut}: no rows"); continue
    d = (X.ll_hipw3f - X.ll_hip).groupby(X.target_date).mean(); m, p = boot(d)
    bw, bh = X.brier_hipw3f.mean(), X.brier_hip.mean(); tw, th = X.top1_hipw3f.mean(), X.top1_hip.mean()
    ok = m < 0 and p < 0.10 and bw <= bh and tw >= th
    print(f"  {cut}: n {len(X)} rows / {len(d)} days | d log loss {m:+.4f} (P no gain {p:.3f}) | Brier {bw:.4f} vs {bh:.4f} | top-1 {tw:.1%} vs {th:.1%}"
          f"{' -> ' + ('CONFIRMED' if ok else 'NOT confirmed') if cut == '14:00' else ' (reported)'}")

V = pd.read_csv("v2wn3_forward.csv")
V = V[(V.status == "ok") & (V.has_wn == 1) & V.ll_v2.notna() & V.ll_v2wn3.notna()]
print(f"\nv2 + WN3 vs v2 (descriptive): rows {len(V)}, days {V.target_date.nunique()}, {V.target_date.min()} .. {V.target_date.max()}")
for cut, X in V.groupby("cut"):
    d = (X.ll_v2wn3 - X.ll_v2).groupby(X.target_date).mean(); m, p = boot(d)
    e2, e3 = (X.v2_mu - X.truth).abs().mean(), (X.v2wn3_mu_bag_mean - X.truth).abs().mean()
    print(f"  {cut}: n {len(X):3d} | log loss v2 {X.ll_v2.mean():.3f} -> v2+WN3 {X.ll_v2wn3.mean():.3f} (d {m:+.4f}, P no gain {p:.3f}) | "
          f"top-1 {X.top1_v2.mean():.0%} -> {X.top1_v2wn3.mean():.0%} | error of the forecast high {e2:.2f} -> {e3:.2f}")
print("\nby station at 01:10 (error of the forecast high v2 -> v2+WN3, n):")
X = V[V.cut == "01:10"]
print(X.assign(e2=(X.v2_mu - X.truth).abs(), e3=(X.v2wn3_mu_bag_mean - X.truth).abs()).groupby("station")[["e2", "e3"]].agg(["mean", "size"]).round(2).to_string())
