"""Z6d: the session after a fear dip in five other stock markets, shares only (PREREG_2026-11-26_zdte-search_v1.md, section Z6d).
train2:  ~/mm/venv/bin/python -I zdte_z6d_other_markets_v1.py ~/fwdD/hist <VIX_History.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

H, VIXF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "z6d.log"), "w")
MK = {"N225": "Asia/Tokyo", "HSI": "Asia/Hong_Kong", "AXJO": "Australia/Sydney", "FTSE": "Europe/London", "GDAXI": "Europe/Berlin"}


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


V = pd.read_csv(VIXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vd = V.date.values; vc = V.CLOSE.values.astype(float)
ALL = []; KEPT = []
for mk, tz in MK.items():
    r = json.load(open(os.path.join(H, f"{mk}.json")))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    df = pd.DataFrame(dict(date=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).strftime("%Y-%m-%d"), o=q["open"], h=q["high"], l=q["low"], c=q["close"])).dropna().drop_duplicates("date", keep="last")
    df = df[(df.date >= "1993-01-01") & (df.c > 0) & (df.o > 0)].reset_index(drop=True)
    d, o, c = df.date.values, df.o.values.astype(float), df.c.values.astype(float); n = len(d)
    stale = float(np.mean(np.isclose(o[1:], c[:-1], rtol=1e-6)))
    r2 = rsi(c, 2); cum = r2 + np.r_[np.nan, r2[:-1]]
    j = np.searchsorted(vd, d, side="left") - 1                              # last US session strictly before the market's date
    vprev = np.where(j >= 0, vc[np.clip(j, 0, None)], np.nan)
    sig = (cum < 35) & (vprev >= 30); nxt = np.r_[c[1:] / o[1:] - 1, np.nan] * 1e4
    ok = (d >= "1994-01-01") & np.isfinite(nxt)
    s = sig & ok; a = ok
    line = f"{mk:6s} days {int(a.sum())} from {d[ok][0]} to {d[ok][-1]}; stale opens {100 * stale:.0f}%; signal days {int(s.sum())}"
    if stale > 0.20:
        P(line + "  -> LEFT OUT (stale opens)"); continue
    KEPT.append(mk)
    def part(m):
        x = nxt[m]; return f"{x.mean():+6.1f} bp (se {x.std() / np.sqrt(len(x)):.1f}, n {len(x)}, up {100 * (x > 0).mean():.0f}%)" if len(x) >= 5 else f"n {len(x)}"
    P(line + f" | after a fear dip {part(s)} | all days {part(a)} | 1994-2015 {part(s & (d <= '2015-12-31'))} | 2016 on {part(s & (d >= '2016-01-01'))}")
    ALL += [dict(mk=mk, date=x, month=x[:7], r=float(y)) for x, y in zip(d[s], nxt[s])]
T = pd.DataFrame(ALL); T.to_csv(os.path.join(OUT, "z6d_signal_days.csv"), index=False)
rng = np.random.default_rng(26); g = T.groupby("month").r.agg(["sum", "size"]); S_, N_ = g["sum"].values, g["size"].values; m = len(g)
idx = rng.integers(0, m, (10000, m)); bm = S_[idx].sum(1) / N_[idx].sum(1)
pos = int(sum(T[T.mk == k].r.mean() > 0 for k in KEPT))
RES = dict(kept=KEPT, pooled_n=int(len(T)), months=int(m), pooled_mean_bp=round(float(T.r.mean()), 1), lb95=round(float(np.percentile(bm, 5)), 1), markets_positive=pos,
           supports=bool(pos >= 4 and T.r.mean() > 0 and np.percentile(bm, 5) > 0))
P(f"\npooled over {KEPT}: {RES['pooled_n']} signal days in {RES['months']} months; mean {RES['pooled_mean_bp']:+.1f} bp; month-resampled 95% bound {RES['lb95']:+.1f} bp; markets positive {pos} of {len(KEPT)}")
P(f"Z6d SUPPORTS the mechanism: {RES['supports']}")
json.dump(RES, open(os.path.join(OUT, "z6d_result.json"), "w"), indent=1); P("done")
