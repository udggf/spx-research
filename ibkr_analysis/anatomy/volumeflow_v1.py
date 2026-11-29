r"""Layer 3 step 3e - volume flow and other markets: build, then check automatically whether each reading measures what it claims
(owner 22 Nov: test validity myself, auto-freeze passes, report only failures). Formulas: research\books\BOOKS_L3_momentum_volume.md
3.30 (OBV rolling 20, VPT, VZO 14), 3.31 (CMF-21 incl. Dormeier's four zones, Twiggs MF 21), 3.33 (NVI / PVI vs 252-day SMA, daily),
3.20 (Weis waves, reversal theta scaled from Weis's ES 0.50 / 1.25 points = 0.035% / 0.09% of price), plus SPY options net flow
(call ask - call bid - put ask + put bid volume, 5-minute buckets).
VALIDITY RULE (written before running): each reading claims to describe buying vs selling pressure over its own window; yardstick =
the SPY price change over that same window (options flow: the same 5-minute bar; NVI / PVI regimes: the 252-day change; Weis wave:
price change since the wave started). PASS = balanced accuracy >= 65% in every year 2016-2023 with >= 20 cases on each side;
the balance gap is reported as information only. Fails -> MANUAL_REVIEW_LIST.md.
python -I volumeflow_v1.py <spy_1m_2016_2023.parquet> <options_flow_5m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, FLOW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"5m": list(range(4, NM, 5)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}
E = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean().values
RS = lambda x, n: pd.Series(x).rolling(n).sum().values


def bars(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1).ravel()
    return o, h, l, c, v, np.repeat(np.arange(D), len(ends))


def grade(x, y, yr):
    res = []
    for Y in sorted(set(yr)):
        m = (yr == Y) & np.isfinite(y) & np.isfinite(x)
        up, dn = m & (x > 0), m & (x < 0)
        if up.sum() < 20 or dn.sum() < 20:
            res.append(np.nan); continue
        res.append(50 * ((y[up] > 0).mean() + (y[dn] < 0).mean()))
    ok = all(np.isfinite(r) for r in res) and min(res) >= 65
    share_up = 100 * (x[np.isfinite(y)] > 0).sum() / max((x[np.isfinite(y)] != 0).sum(), 1)
    return ok, res, share_up, 100 * (y[np.isfinite(y)] > 0).mean()


lines = [__doc__.split("python -I")[0], ""]
VER = []
STATES = {}
for tf in ("15m", "1h", "4h", "daily"):
    o, h, l, c, v, day = bars(tf); yr = YEAR[day]
    pc = np.r_[np.nan, c[:-1]]; r = c / pc - 1; sv = np.where(c > pc, v, np.where(c < pc, -v, 0.0))
    ret = lambda n: c / np.r_[np.full(n, np.nan), c[:-n]] - 1
    X = {}
    X["OBV (rolling 20)"] = (RS(sv, 20), ret(20))
    X["VPT (20-bar change)"] = (RS(v * r, 20), ret(20))
    X["VZO-14 sign"] = (100 * E(sv, 14) / E(v, 14), ret(14))
    rng = np.where(h > l, h - l, np.nan); ii = (2 * c - h - l) / rng * v
    cmf = RS(np.nan_to_num(ii), 21) / RS(v, 21)
    X["CMF-21 sign"] = (cmf, ret(21))
    X["CMF-21 Dormeier four zones"] = (np.where(cmf > 0.10, 1, np.where(cmf < -0.10, -1, np.where(cmf > 0, -1, np.where(cmf < 0, 1, 0)))), ret(21))
    trh, trl = np.maximum(pc, h), np.minimum(pc, l); trr = np.where(trh > trl, trh - trl, np.nan)
    ad = v * (2 * c - trl - trh) / trr
    X["Twiggs MF-21 sign"] = (E(np.nan_to_num(ad), 21) / E(v, 21), ret(21))
    if tf == "daily":
        vu, vd = v > np.r_[np.nan, v[:-1]], v < np.r_[np.nan, v[:-1]]
        nvi = np.cumprod(np.where(vd, 1 + np.nan_to_num(r), 1.0)); pvi = np.cumprod(np.where(vu, 1 + np.nan_to_num(r), 1.0))
        s252 = lambda x: pd.Series(x).rolling(252).mean().values
        X["NVI above 1-year average (bull regime)"] = (np.where(nvi > s252(nvi), 1, -1) * np.isfinite(s252(nvi)), ret(252))
        X["PVI below 1-year average (bear regime)"] = (np.where(pvi < s252(pvi), -1, 1) * np.isfinite(s252(pvi)), ret(252))
    lines.append(f"==== {tf} ====")
    for name, (x, y) in X.items():
        ok, res, su, yu = grade(np.asarray(x, float), y, yr)
        VER.append((tf, name, ok))
        lines.append(f"  {name:40s} worst year {np.nanmin(res) if np.isfinite(res).any() else float('nan'):5.1f}% (years: "
                     + " ".join(f"{z:.0f}" if np.isfinite(z) else "-" for z in res) + f") | says up {su:.0f}% vs market up {yu:.0f}% -> {'PASS' if ok else 'REVIEW'}")
    STATES[tf] = pd.DataFrame({k: np.sign(np.nan_to_num(np.asarray(x, float))) for k, (x, _) in X.items()})
    STATES[tf].insert(0, "date", DAYS[day]); STATES[tf].to_csv(os.path.join(OUT, f"volumeflow_states_{tf}.csv.gz"), index=False)

# ---- Weis waves on 1m closes (causal: a wave is known only once price reverses by theta from its extreme)
c1 = G["close"].ravel(); v1 = G["volume"].ravel(); yr1 = np.repeat(YEAR, NM)
for label, frac in (("Weis wave fast (0.035%)", 0.00035), ("Weis wave slow (0.09%)", 0.0009)):
    d, S_w, E_w = 1, c1[0], c1[0]; wdir = np.zeros(len(c1)); wstart = np.zeros(len(c1))
    for t in range(1, len(c1)):
        th = frac * c1[t]
        if d == 1:
            if c1[t] >= E_w:
                E_w = c1[t]
            elif E_w - c1[t] >= th:
                d, S_w, E_w = -1, E_w, c1[t]
        else:
            if c1[t] <= E_w:
                E_w = c1[t]
            elif c1[t] - E_w >= th:
                d, S_w, E_w = 1, E_w, c1[t]
        wdir[t], wstart[t] = d, S_w
    y = c1 / wstart - 1
    ok, res, su, yu = grade(wdir, y, yr1); VER.append(("1m", label, ok))
    lines.append(f"  1m {label:37s} worst year {np.nanmin(res):5.1f}% -> {'PASS' if ok else 'REVIEW'} (construction check: wave direction vs price since the wave began)")

# ---- SPY options net flow vs the same 5-minute SPY bar
F = pd.read_parquet(FLOW); F = F[F.symbol == "SPY"].copy()
ts = pd.to_datetime(F.ts, utc=True).dt.tz_convert("America/New_York")
F["d"] = ts.dt.strftime("%Y-%m-%d"); F["k"] = (ts.dt.hour * 60 + ts.dt.minute - 570) // 5
F = F[F.d.isin(di) & (F.k >= 0) & (F.k < 78)]
net = (F.call_ask_volume - F.call_bid_volume) - (F.put_ask_volume - F.put_bid_volume)
o5, h5, l5, c5, v5, day5 = bars("5m")
idx = F.d.map(di).values * 78 + F.k.values
y = (c5[idx] / o5[idx] - 1)
ok, res, su, yu = grade(net.values.astype(float), y, np.array([d[:4] for d in F.d]))
VER.append(("5m", "SPY options net flow (same 5m bar)", ok))
lines.append(f"  5m SPY options net flow vs same 5m bar          worst year {np.nanmin(res):5.1f}% (years: " + " ".join(f"{z:.0f}" for z in res)
             + f") | says up {su:.0f}% -> {'PASS' if ok else 'REVIEW'}")
lines.append("\n==== SUMMARY ====")
for tf, name, ok in VER:
    lines.append(f"  {'FROZEN' if ok else 'REVIEW'}  {tf:6s} {name}")
lines.append("  NOT BUILT (data missing) -> review: capital-weighted volume (needs market caps), TRIN / cap-weighted breadth (needs all advancers / decliners)")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "volumeflow_report.txt"), "w", encoding="utf-8").write(txt)
