"""PREREG_2026-12-07_crypto-newrule-late-window_v1.md, step 2 (train2 ~/mm/crypto1s): locked-in chance from 1 s mids against late-window prints.
  python crypto_newrule_lock_v1.py prints_dev_dec4_6_v1.json"""
import glob, json, os, sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

ts_ = lambda y, m, d: int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())  # noqa: E731
A, B, PAD = ts_(2025, 1, 1), ts_(2026, 12, 7), 3600
CAL_END = 1796402700 - 900   # last calibration window opens 4 Dec 2026 16:30 UTC
GRID = (780, 810, 840, 850, 860, 870, 880, 890)


class Coin:
    def __init__(self, coin):
        n = B - A + 2 * PAD; M = np.full(n, np.nan)
        for f in glob.glob(f"{D}/{coin}/*.parquet") + glob.glob(f"{D}/vps1s/{coin}USDT-1s-*.parquet"):
            t = ts_(*map(int, os.path.basename(f).replace(".parquet", "")[-10:].split("-")))
            if t + 86400 <= A - PAD or t >= B + PAD: continue
            d = pd.read_parquet(f, columns=["ts", "high", "low"]); i = d.ts.values - (A - PAD); k = (i >= 0) & (i < n)
            M[i[k]] = np.log((d.high.values[k] + d.low.values[k]) / 2)
        self.M = M; ok = np.isfinite(M)
        self.C = np.concatenate([[0.0], np.cumsum(np.where(ok, M, 0.0))]); self.N = np.concatenate([[0], np.cumsum(ok)])
        d2 = np.diff(M) ** 2; ok2 = np.isfinite(d2)
        self.C2 = np.concatenate([[0.0], np.cumsum(np.where(ok2, d2, 0.0))]); self.N2 = np.concatenate([[0], np.cumsum(ok2)])
        print(coin, "seconds present", int(ok.sum()), flush=True)

    def mean(self, lo, hi, need):  # mean of M over index [lo, hi)
        c = self.N[hi] - self.N[lo]; return np.where(c >= need, (self.C[hi] - self.C[lo]) / np.maximum(c, 1), np.nan)

    def z(self, t0, s):
        """Signed (for Up) z of the lead, known at second s-1 of window t0: uses mids of bars opening up to t0+s-2. Arrays t0, s."""
        i0 = t0 - (A - PAD); last = i0 + s - 2; S = self.mean(i0 - 60, i0, 50); P = self.M[last]
        c2 = self.N2[last] - self.N2[last - 300]; v = np.where(c2 >= 200, (self.C2[last] - self.C2[last - 300]) / np.maximum(c2, 1), np.nan)
        k = np.clip(s - 1 - 840, 0, 60); r = 60 - k
        Ak = self.mean(i0 + 840, i0 + 840 + np.maximum(k, 1), 1); Ak = np.where(k > 0, Ak, P)
        lead = np.where(k > 0, (k * Ak + r * P) / 60, P) - S
        var = np.where(k > 0, v * r * (r + 1) * (2 * r + 1) / 21600, v * (np.maximum(840 - (s - 1), 0) + 20.5))
        return lead / np.sqrt(np.maximum(var, 1e-14))

    def up(self, t0):
        i0 = t0 - (A - PAD); S = self.mean(i0 - 60, i0, 50); E = self.mean(i0 + 840, i0 + 900, 50); return np.where(np.isfinite(S) & np.isfinite(E), (E >= S).astype(float), np.nan)


CO = {c: Coin(c) for c in ("BTC", "ETH")}
cal = []
for c, X in CO.items():
    t0 = np.arange(A, CAL_END + 1, 900); u = X.up(t0)
    for s in GRID: cal.append(pd.DataFrame(dict(coin=c, s=s, z=X.z(t0, np.full(len(t0), s)), up=u)))
cal = pd.concat(cal).dropna(); cal["az"] = cal.z.abs(); cal["lead_won"] = ((cal.z > 0) == (cal.up == 1)).astype(int)
q = np.quantile(cal.az, np.linspace(0, 1, 61)); b = np.clip(np.searchsorted(q, cal.az, side="right") - 1, 0, 59)
g = cal.groupby(b).agg(az=("az", "mean"), w=("lead_won", "mean")); wz = np.maximum.accumulate(g.w.values); zz = g.az.values
chance_lead = lambda az: np.interp(az, zz, wz)  # noqa: E731
print(f"calibration rows {len(cal)}; lead wins by |z| band:", {f"{a:.1f}": round(float(w), 4) for a, w in zip(zz[::6], wz[::6])}, "top band", round(float(wz[-1]), 4))
cal["pl"] = chance_lead(cal.az)
print("check by second (mean chance vs actual lead win):", {int(s): (round(float(gg.pl.mean()), 4), round(float(gg.lead_won.mean()), 4)) for s, gg in cal.groupby("s")})
hi = cal[cal.pl >= 0.97]; print("check where chance >= 0.97, by second (n, actual):", {int(s): (len(gg), round(float(gg.lead_won.mean()), 4)) for s, gg in hi.groupby("s")})

rows = []
for w in json.load(open(f"{D}/{sys.argv[1]}")):
    if "err" in w or not w.get("new_wording"): continue
    for ti, tk, sd, p, sz in w["prints"]:
        s = ti - w["t0"]
        if sd == "BUY" and 780 <= s < 897 and 0.5 <= p < 0.99: rows.append((w["coin"], w["t0"], s, 1 if tk == w["tok_up"] else -1, p, sz * p, int((tk == w["tok_up"]) == (w["up"] == 1))))
P = pd.DataFrame(rows, columns=["coin", "t0", "s", "sgn", "p", "usd", "win"]); P["z"] = np.nan
for c, X in CO.items():
    m = P.coin == c; P.loc[m, "z"] = X.z(P.t0[m].values, P.s[m].values) * P.sgn[m].values
P = P.dropna(subset=["z"]); P["chance"] = np.where(P.z >= 0, chance_lead(P.z.abs()), 1 - chance_lead(P.z.abs())); P["ret"] = P.win / (P.p + fee(P.p)) - 1; P["edge"] = P.chance - P.p - fee(P.p)
print(f"\nnew-rule BUY prints 0.50 - 0.99 in [780, 897) with a chance: {len(P)}, ${P.usd.sum():,.0f}")
bands = pd.cut(P.chance, [0, 0.6, 0.8, 0.9, 0.97, 1.0])
print("chance band -> prints, mean chance, actual win, mean price:", {str(k): (len(gg), round(float(gg.chance.mean()), 3), round(float(gg.win.mean()), 3), round(float(gg.p.mean()), 3)) for k, gg in P.groupby(bands, observed=True)})
pwb = P.groupby(["coin", "t0", "sgn"]).agg(chance=("chance", "mean"), win=("win", "max")); bb = pd.cut(pwb.chance, [0, 0.6, 0.8, 0.9, 0.97, 1.0])
print("same by window-side:", {str(k): (len(gg), round(float(gg.chance.mean()), 3), round(float(gg.win.mean()), 3)) for k, gg in pwb.groupby(bb, observed=True)})


def show(lab, t):
    if len(t) < 5: print(f"  {lab}: prints {len(t)}"); return
    pw = t.groupby(["coin", "t0"]).apply(lambda q_: np.average(q_.ret, weights=q_.usd)); n = len(pw); tt = pw.mean() / pw.std() * np.sqrt(n) if n > 5 and pw.std() > 0 else float("nan")
    lost = int((t.groupby(["coin", "t0"]).win.min() == 0).sum())
    print(f"  {lab}: prints {len(t)} ${t.usd.sum():,.0f} windows {n} (with a losing print {lost}) price {np.average(t.p, weights=t.usd):.3f} chance {np.average(t.chance, weights=t.usd):.3f} "
          f"win {np.average(t.win, weights=t.usd):.3f} $-w ret {np.average(t.ret, weights=t.usd):+.4f} | per-window {pw.mean():+.4f} (t {tt:.2f})")


for a, b_ in ((780, 840), (840, 897)):
    T = P[(P.s >= a) & (P.s < b_)]; print(f"seconds [{a}, {b_}):")
    for mg in (0.02, 0.03, 0.05): show(f"chance >= price + fee + {mg}", T[T.edge >= mg])
    show("rejected (edge < 0)", T[T.edge < 0]); show("in between (0 <= edge < 0.02)", T[(T.edge >= 0) & (T.edge < 0.02)])
T = P[(P.s >= 840) & (P.edge >= 0.03)]
print("accepted at 0.03 in [840, 897) by price:", {str(k): (len(gg), round(float(np.average(gg.win, weights=gg.usd)), 3), round(float(np.average(gg.ret, weights=gg.usd)), 4)) for k, gg in T.groupby(pd.cut(T.p, [0.5, 0.7, 0.85, 0.95, 0.99], right=False), observed=True)})
json.dump(dict(z=list(map(float, zz)), chance=list(map(float, wz)), cal_rows=len(cal), cal_end=CAL_END), open(f"{D}/lock_chance_map_v1.json", "w"))
