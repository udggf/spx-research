"""PREREG_2026-11-27_timeframe-lead-lag_v1.md: lower timeframe turns while the higher one is still one big candle.
train2: nice ~/venv/bin/python -I timeframe_lead_lag_v1.py ~/mm/efeat/hf_spy_stock_1m.parquet"""
import sys
import numpy as np, pandas as pd
from scipy import stats

h = pd.read_parquet(sys.argv[1]); t = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=t.dt.strftime("%Y-%m-%d"), m=t.dt.hour * 60 + t.dt.minute, o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))
X = X[(X.m >= 570) & (X.m < 960) & (X.date <= "2025-12-31")].drop_duplicates(["date", "m"])
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)]; days = np.array(sorted(X.date.unique())); ND = len(days)
idx = pd.MultiIndex.from_product([days, range(570, 960)], names=["date", "m"])
X = X.set_index(["date", "m"]).reindex(idx); X["c"] = X.c.ffill()
for k in "ohl":
    X[k] = X[k].fillna(X.c)
O, H, L, C = (X[k].values.reshape(ND, 390) for k in "ohlc")
YR = np.array([int(d[:4]) for d in days])


def candles(w):
    nb = -(-390 // w); s = [b * w for b in range(nb)]; e = [min((b + 1) * w, 390) for b in range(nb)]
    o = np.stack([O[:, a] for a in s], 1); c = np.stack([C[:, b - 1] for b in e], 1)
    hh = np.stack([H[:, a:b].max(1) for a, b in zip(s, e)], 1); ll = np.stack([L[:, a:b].min(1) for a, b in zip(s, e)], 1)
    r = hh - ll; avg = pd.Series(r.ravel()).shift(1).rolling(20).mean().values.reshape(r.shape)
    longb = (c < o) & (o - c >= 0.6 * r) & (r >= avg) & (r > 0); longw = (c > o) & (c - o >= 0.6 * r) & (r >= avg) & (r > 0)
    return dict(w=w, o=o, c=c, white=c > o, black=c < o, longb=longb, longw=longw, end=np.array(e))


CD = {w: candles(w) for w in (1, 5, 15, 30, 60)}
PAIRS = [(1, 5), (5, 15), (5, 30), (15, 60)]; HZ = (15, 30, 60)
# unconditional drift per split and horizon (all decision minutes 10:00-15:00)
SPL = {"find": (2016, 2019), "confirm": (2020, 2023), "final": (2024, 2025)}
mins = np.arange(30, 331)                                   # minutes after 09:30 for T = 10:00 .. 15:00
DRIFT = {}
for sp, (a, b) in SPL.items():
    rows = (YR >= a) & (YR <= b)
    for hz in HZ:
        p0 = C[rows][:, mins - 1]; p1 = C[rows][:, mins - 1 + hz]; DRIFT[sp, hz] = np.nanmean((p1 / p0 - 1) * 1e4)

sig = []
for lo, hi in PAIRS:
    A, B = CD[lo], CD[hi]
    for k in range(2, A["end"].size):
        T = A["end"][k]
        if T < 30 or T > 330:
            continue
        up = A["white"][:, k] & A["white"][:, k - 1] & A["black"][:, k - 2]
        dn = A["black"][:, k] & A["black"][:, k - 1] & A["white"][:, k - 2]
        j = T // hi - 1
        okj = j >= 0 and (k - 1) * lo >= j * hi
        bU = up & (B["longb"][:, j] if okj else False); bD = dn & (B["longw"][:, j] if okj else False)
        for arm, u, d in (("A", up, dn), ("B", bU, bD)):
            for dirn, mask in ((1, u), (-1, d)):
                for di_ in np.nonzero(mask)[0]:
                    sig.append((lo, hi, arm, dirn, di_, T))
S = pd.DataFrame(sig, columns=["lo", "hi", "arm", "dir", "day", "T"]).sort_values(["lo", "hi", "arm", "dir", "day", "T"])
keep = []; last = {}
for r in S.itertuples(index=False):
    key = (r.lo, r.hi, r.arm, r.dir, r.day)
    if key in last and r.T - last[key] < 30:
        continue
    last[key] = r.T; keep.append(r)
S = pd.DataFrame(keep); S["yr"] = YR[S.day]
for hz in HZ:
    S[f"bp{hz}"] = S.dir * (C[S.day.values, S["T"].values - 1 + hz] / C[S.day.values, S["T"].values - 1] - 1) * 1e4
S["split"] = np.select([S.yr <= 2019, S.yr <= 2023], ["find", "confirm"], "final")

out = []
for (lo, hi, arm, sp), g in S.groupby(["lo", "hi", "arm", "split"]):
    for hz in HZ:
        adj = g[f"bp{hz}"] - g.dir * DRIFT[sp, hz]; dm = adj.groupby(g.day).mean()
        tt = stats.ttest_1samp(dm, 0); p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2; pneg = 1 - p
        out.append(dict(pair=f"{lo}m>{hi}m", arm=arm, split=sp, hz=hz, n=len(g), days=g.day.nunique(), up_share=round((g.dir > 0).mean(), 2),
                        hit=round((g[f"bp{hz}"] > 0).mean(), 3), mean_bp=round(adj.mean(), 2), p=p, p_neg=pneg))
R = pd.DataFrame(out)
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
fc = R[R.split.isin(["find", "confirm"])].pivot_table(index=["pair", "hz", "arm"], columns="split", values=["n", "hit", "mean_bp", "p", "p_neg"])
print(fc.round(4).to_string())
verdict = []
for pair in R.pair.unique():
    for hz in HZ:
        f = R[(R.pair == pair) & (R.hz == hz) & (R.arm == "B") & (R.split == "find")].iloc[0]
        c = R[(R.pair == pair) & (R.hz == hz) & (R.arm == "B") & (R.split == "confirm")].iloc[0]
        fa = R[(R.pair == pair) & (R.hz == hz) & (R.arm == "A") & (R.split == "find")].iloc[0]
        ca = R[(R.pair == pair) & (R.hz == hz) & (R.arm == "A") & (R.split == "confirm")].iloc[0]
        pos = f.mean_bp > 0 and f.p < 0.05 / 12 and f.hit > 0.5 and c.mean_bp > 0 and c.p < 0.05
        neg = f.mean_bp < 0 and f.p_neg < 0.05 / 12 and c.mean_bp < 0 and c.p_neg < 0.05
        v = "PASS (owner reading)" if pos else "PASS (higher timeframe wins)" if neg else "FAIL"
        row = dict(pair=pair, hz=hz, verdict=v, find_hit=f.hit, find_bp=f.mean_bp, conf_hit=c.hit, conf_bp=c.mean_bp,
                   B_minus_A_find=round(f.mean_bp - fa.mean_bp, 2), B_minus_A_conf=round(c.mean_bp - ca.mean_bp, 2))
        if pos or neg:
            fi = R[(R.pair == pair) & (R.hz == hz) & (R.arm == "B") & (R.split == "final")].iloc[0]
            row.update(final_n=fi.n, final_hit=fi.hit, final_bp=fi.mean_bp, final_p=round(fi.p if pos else fi.p_neg, 4))
        verdict.append(row)
print("\nVERDICTS (arm B)"); print(pd.DataFrame(verdict).to_string(index=False))
R.to_csv("timeframe_lead_lag_v1_cells.csv", index=False)
