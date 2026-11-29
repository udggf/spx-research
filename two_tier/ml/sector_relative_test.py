"""Pre-registered test: two_tier/PREREG_2026-11-20_sector-relative-momentum.md. One shot.
python -I sector_relative_test.py --fetch            (SPDR + SPY daily adjusted closes from Yahoo -> spdr_daily_adj.csv)
python -I sector_relative_test.py --monthly monthly  (runs R1a, R1b, R2a, R2b)"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

ETF = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SPY"]
CSV = "spdr_daily_adj.csv"


def fetch() -> None:
    out = {}
    for s in ETF:
        u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=912470400&period2=1704153600"
             "&interval=1d&events=div,split&includeAdjustedClose=true")
        j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60).read())
        r = j["chart"]["result"][0]
        d = [datetime.fromtimestamp(int(t), timezone.utc).date().isoformat() for t in r["timestamp"]]
        out[s] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=d)
    df = pd.DataFrame(out).dropna(); df.index.name = "date"; df.to_csv(CSV)
    print(f"saved {len(df)} rows {df.index.min()} .. {df.index.max()}")


def stat(x) -> tuple:
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return x.mean(), x.std(ddof=1), x.mean() / (x.std(ddof=1) / math.sqrt(len(x))), len(x)


def report(name, ex, dates, split, unit, ls=None, cost=None):
    ex = pd.Series(np.asarray(ex, float), index=pd.Index(dates))
    m, s, t, n = stat(ex)
    h1 = ex[ex.index <= split]; h2 = ex[ex.index > split]
    ok = t >= 2.5 and h1.mean() > 0 and h2.mean() > 0
    print(f"\n{name}: n={n} mean={m * 100:+.3f}%/{unit} sd={s * 100:.2f}% t={t:+.2f} hit={np.mean(ex > 0):.3f}")
    print(f"  half 1 (<= {split}): {h1.mean() * 100:+.3f}% (t {stat(h1)[2]:+.2f}); half 2: {h2.mean() * 100:+.3f}% (t {stat(h2)[2]:+.2f})")
    print(f"  VERDICT {name.split()[0]}: {'PASS' if ok else 'FAIL'} (bar t >= 2.5 and both halves > 0)")
    if ls is not None:
        mm, ss, tt, nn = stat(ls); print(f"  beside: top minus bottom {mm * 100:+.3f}%/{unit} (t {tt:+.2f})")
    if cost is not None:
        print(f"  beside: mean cost {np.nanmean(cost) * 1e4:.1f} bp/{unit}; net mean {(m - np.nanmean(cost)) * 100:+.3f}%/{unit}")
    yr = ex.groupby(pd.Index([str(d)[:4] for d in ex.index])).sum()
    print(f"  worst year {yr.idxmin()} {yr.min() * 100:+.1f}%, best year {yr.idxmax()} {yr.max() * 100:+.1f}%")


def r1(mdir: str) -> None:
    def block(path, marker):
        lines = open(path, encoding="latin-1").read().splitlines()
        i = next(k for k, l in enumerate(lines) if ((marker in l) if marker else l.replace(" ", "").startswith(",Mkt-RF")))
        hdr = [h.strip() for h in lines[i + (1 if marker else 0)].split(",")]
        rows = []
        for l in lines[i + (2 if marker else 1):]:
            p = [x.strip() for x in l.split(",")]
            if not p[0].isdigit() or len(p[0]) != 6:
                break
            rows.append(p)
        df = pd.DataFrame(rows, columns=["ym"] + hdr[1:])
        df["ym"] = pd.PeriodIndex(df["ym"].str[:4] + "-" + df["ym"].str[4:], freq="M")
        return df.set_index("ym").astype(float).replace([-99.99, -999], np.nan) / 100.0
    ind = block(f"{mdir}/49_Industry_Portfolios.csv", "Average Value Weighted Returns -- Monthly")
    ff = block(f"{mdir}/F-F_Research_Data_Factors.csv", "")
    mkt = ff["Mkt-RF"] + ff["RF"]
    lg = np.log1p(ind)
    for label, look in (("R1a (12-month industry momentum)", 12), ("R1b (1-month industry momentum)", 1)):
        sig = lg.rolling(look, min_periods=look).sum()
        out = {}
        for t in sig.index:
            nxt = t + 1
            if nxt not in ind.index or nxt not in mkt.index:
                continue
            s = sig.loc[t].dropna(); r = ind.loc[nxt]
            s = s[r.reindex(s.index).notna()]
            if len(s) < 20:
                continue
            top = s.nlargest(5).index; bot = s.nsmallest(5).index
            prev_top = out.get(t, {}).get("top", [])
            out[nxt] = dict(ex=r[top].mean() - mkt[nxt], ls=r[top].mean() - r[bot].mean(), top=list(top),
                            turn=1 - len(set(top) & set(prev_top)) / 5)
        o = pd.DataFrame(out).T
        for a, b, tag in (("1999-01", "2023-12", ""), ("1963-07", "1998-12", " [beside: 1963-1998]")):
            w = o[(o.index >= pd.Period(a, "M")) & (o.index <= pd.Period(b, "M"))]
            cost = w["turn"].astype(float) * 2 * 5e-4
            report(label + tag, w["ex"].astype(float).values, [str(p) for p in w.index], "2011-12" if not tag else "1980-12",
                   "mo", ls=w["ls"].astype(float).values, cost=cost.values)


def r2() -> None:
    df = pd.read_csv(CSV, index_col="date", parse_dates=True)
    df = df[df.index <= "2023-12-31"]
    sec = [s for s in ETF if s != "SPY"]
    days = df.index
    for label, mode in (("R2a (21-day sector-vs-SPY momentum, monthly)", "M"), ("R2b (5-day sector-vs-SPY momentum, weekly)", "W")):
        if mode == "M":
            ends = [d for d, nx in zip(days[:-1], days[1:]) if d.month != nx.month]
            look = 21
        else:
            ends = list(days[21::5]); look = 5
        pos = {d: k for k, d in enumerate(days)}
        rows = []; prev = set()
        for a, b in zip(ends[:-1], ends[1:]):
            k = pos[a]
            if k - look < 0:
                continue
            past = df.iloc[k] / df.iloc[k - look] - 1
            rel = past[sec] - past["SPY"]
            top = set(rel.nlargest(3).index); bot = set(rel.nsmallest(3).index)
            fwd = df.loc[b] / df.loc[a] - 1
            rows.append(dict(d=b, ex=fwd[list(top)].mean() - fwd["SPY"], ls=fwd[list(top)].mean() - fwd[list(bot)].mean(),
                             cost=(len(top - prev) / 3) * 2 * 2e-4))
            prev = top
        o = pd.DataFrame(rows)
        o = o[(o["d"] >= "1999-02-01") & (o["d"] <= "2023-12-31")]
        report(label, o["ex"].values, [str(d.date()) for d in o["d"]], "2011-12-31", "mo" if mode == "M" else "wk",
               ls=o["ls"].values, cost=o["cost"].values)


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    else:
        mdir = sys.argv[sys.argv.index("--monthly") + 1]
        r1(mdir); r2()
