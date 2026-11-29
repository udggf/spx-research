"""Pre-registered: two_tier/PREREG_2026-11-20_calendar-and-momentum-checks.md (C1-C4). One shot.
python -I checks_2026_11_20.py --fetch ; python -I checks_2026_11_20.py --monthly monthly"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from datetime import date, datetime, timezone

import numpy as np
import pandas as pd

SECT = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
END = "2025-10-31"


def yahoo(sym, p1, p2):
    u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}"
         "&interval=1d&events=div,split&includeAdjustedClose=true")
    j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60).read())
    r = j["chart"]["result"][0]
    d = [datetime.fromtimestamp(int(t), timezone.utc).date().isoformat() for t in r["timestamp"]]
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame({"open": q["open"], "close": q["close"], "adj": r["indicators"]["adjclose"][0]["adjclose"]}, index=d)
    divs = {datetime.fromtimestamp(int(t), timezone.utc).date().isoformat(): v["amount"]
            for t, v in r.get("events", {}).get("dividends", {}).items()}
    df["div"] = pd.Series(divs).reindex(df.index).fillna(0.0)
    return df


def fetch():
    p2 = 1762041600  # 2025-11-02
    yahoo("SPY", 1354320000, p2).to_csv("spy_ohlc_2013_2025.csv")          # 2012-12-01
    adj = {s: yahoo(s, 912470400, p2)["adj"] for s in SECT + ["SPY"]}       # 1998-12-01
    pd.DataFrame(adj).dropna().to_csv("spdr_adj_1999_2025.csv")
    print("saved")


def tt(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (x.mean(), x.std(ddof=1), x.mean() / (x.std(ddof=1) / math.sqrt(len(x))), len(x)) if len(x) > 2 else (np.nan,) * 3 + (len(x),)


def line(name, x, unit="bp", scale=1e4):
    m, s, t, n = tt(x)
    return f"  {name:46s} n={n:4d} mean={m * scale:+7.2f} {unit} sd={s * scale:7.2f} t={t:+5.2f}"


def third_fridays(days: pd.DatetimeIndex):
    out = []
    for y in range(days[0].year, days[-1].year + 1):
        for m in range(1, 13):
            fr = [date(y, m, d) for d in range(1, 22) if date(y, m, d).weekday() == 4][2]
            ts = pd.Timestamp(fr)
            if ts < days[0] or ts > days[-1]:
                continue
            e = ts if ts in days else days[days < ts][-1]
            out.append(e)
    return out


def c1(spy):
    print("\n=== C1: option-expiry Friday spike + reversal ===")
    d = spy.index; pos = {x: i for i, x in enumerate(d)}
    rows = []
    for e in third_fridays(d):
        i = pos[e]
        if i == 0:
            continue
        p = d[i - 1]
        on = (spy.at[e, "open"] + spy.at[e, "div"]) / spy.at[p, "close"] - 1
        intra = spy.at[e, "close"] / spy.at[e, "open"] - 1
        rows.append(dict(d=e, on=on, intra=intra, tr=on - intra))
    E = pd.DataFrame(rows).set_index("d")
    P = E[(E.index >= "2022-01-01") & (E.index <= END)]
    h1 = P[P.index <= "2023-12-31"]; h2 = P[P.index >= "2024-01-01"]
    m, s, t, n = tt(P["tr"])
    print(line("PRIMARY trade (overnight long + intraday short)", P["tr"]))
    print(line("  2022-2023", h1["tr"])); print(line("  2024-2025", h2["tr"]))
    ok = t >= 2.0 and h1["tr"].mean() > 0 and h2["tr"].mean() > 0
    print(f"VERDICT C1: {'PASS' if ok else 'FAIL'} (t {t:+.2f}; bar t >= 2.0, both halves > 0; expected ~0.7-1.5)")
    print("beside:")
    print(line("  overnight leg (close P -> open E)", P["on"])); print(line("  intraday leg (open -> close E)", P["intra"]))
    fri = [x for x in d if x.weekday() == 4 and x not in set(E.index) and "2022-01-01" <= str(x.date()) <= END]
    on_o = [(spy.at[x, "open"] + spy.at[x, "div"]) / spy.at[d[pos[x] - 1], "close"] - 1 for x in fri]
    in_o = [spy.at[x, "close"] / spy.at[x, "open"] - 1 for x in fri]
    print(line("  other Fridays: overnight", on_o)); print(line("  other Fridays: intraday", in_o))
    print(line("  other Fridays: same trade", np.array(on_o) - np.array(in_o)))
    print(line("  2013-2021 (inside the paper's sample)", E[E.index <= "2021-12-31"]["tr"]))
    print(f"  net of 1.5 bp x 4 legs: {(m - 6e-4) * 1e4:+.2f} bp")


def c2(spy):
    print("\n=== C2: settlement-adjusted month-end reversal (conditional) ===")
    a = spy["adj"]; d = a.index; pos = {x: i for i, x in enumerate(d)}
    r3 = a.shift(-3) / a - 1
    yr3 = r3.groupby(d.year).mean()
    rows = []
    T_list = [x for x, nx in zip(d[:-1], d[1:]) if x.month != nx.month]
    for T in T_list:
        i = pos[T]
        ref = d[i - 4]
        s = 3 if ref < pd.Timestamp("2017-09-05") else (2 if ref < pd.Timestamp("2024-05-28") else 1)
        c = d[i - (s + 1)]; k = pos[c]
        if k - 5 < 0 or k + 3 >= len(d):
            continue
        past = a.iloc[k] / a.iloc[k - 5] - 1
        ret = a.iloc[k + 3] / a.iloc[k] - 1
        rows.append(dict(d=c, s=s, past=past, ret=ret, ex=ret - yr3.get(c.year, np.nan)))
    M = pd.DataFrame(rows).set_index("d")
    M = M[(M.index >= "2014-01-01") & (M.index <= END)]
    C = M[M["past"] < 0]
    h1 = C[C.index <= "2019-12-31"]; h2 = C[C.index >= "2020-01-01"]
    m, s_, t, n = tt(C["ex"])
    print(line("PRIMARY conditional excess (prior 5 days < 0)", C["ex"]))
    print(line("  2014-2019", h1["ex"])); print(line("  2020-2025", h2["ex"]))
    ok = t >= 2.0 and h1["ex"].mean() > 0 and h2["ex"].mean() > 0
    print(f"VERDICT C2: {'PASS' if ok else 'FAIL'} (t {t:+.2f}; bar t >= 2.0, both halves > 0; expected ~1.1-1.9)")
    print("beside:")
    print(line("  conditional raw", C["ret"])); print(line("  unconditional excess (every month)", M["ex"]))
    print(line("  unconditional raw", M["ret"]))
    for s in (3, 2, 1):
        print(line(f"  conditional excess, T+{s} regime", C[C["s"] == s]["ex"]))
    print(f"  net of 3 bp a round trip: {(m - 3e-4) * 1e4:+.2f} bp")


def r1_block(mdir):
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
    return block(f"{mdir}/49_Industry_Portfolios.csv", "Average Value Weighted Returns -- Monthly"), block(f"{mdir}/F-F_Research_Data_Factors.csv", "")


def c3(mdir):
    print("\n=== C3: R1a on new data 2024-01 .. last month ===")
    ind, ff = r1_block(mdir); mkt = ff["Mkt-RF"] + ff["RF"]
    sig = np.log1p(ind).rolling(12, min_periods=12).sum()
    ex = {}
    for t in sig.index:
        nxt = t + 1
        if nxt < pd.Period("2024-01", "M") or nxt not in ind.index or nxt not in mkt.index:
            continue
        s = sig.loc[t].dropna(); r = ind.loc[nxt]; s = s[r.reindex(s.index).notna()]
        top = s.nlargest(5).index
        ex[str(nxt)] = r[top].mean() - mkt[nxt]
    x = pd.Series(ex)
    print(line(f"R1a excess {x.index[0]} .. {x.index[-1]}", x.values, "%/mo", 100))
    print(f"READ C3: {'CONSISTENT' if x.mean() > 0 else 'INCONSISTENT'} (mean {x.mean() * 100:+.3f}%/month; expected t ~0.5)")
    print("  by year:", {y: round(float(v) * 100, 2) for y, v in x.groupby(x.index.str[:4]).sum().items()})


def c4():
    print("\n=== C4: R1a tradable version on 9 SPDR sector ETFs ===")
    df = pd.read_csv("spdr_adj_1999_2025.csv", index_col=0, parse_dates=True)
    df = df[df.index <= END]; d = df.index
    ends = [x for x, nx in zip(d[:-1], d[1:]) if x.month != nx.month] + [d[-1]]
    pos = {x: i for i, x in enumerate(d)}
    rows = []; prev = set()
    for a, b in zip(ends[:-1], ends[1:]):
        k = pos[a]
        if k - 252 < 0:
            continue
        past = df.iloc[k][SECT] / df.iloc[k - 252][SECT] - 1
        top = set(past.nlargest(3).index); bot = set(past.nsmallest(3).index)
        f = df.loc[b] / df.loc[a] - 1
        rows.append(dict(d=b, ex=f[list(top)].mean() - f["SPY"], ls=f[list(top)].mean() - f[list(bot)].mean(),
                         cost=len(top - prev) / 3 * 2 * 2e-4))
        prev = top
    O = pd.DataFrame(rows).set_index("d")
    P = O[(O.index >= "2000-01-01") & (O.index <= "2023-12-31")]
    h1 = P[P.index <= "2011-12-31"]; h2 = P[P.index >= "2012-01-01"]
    m, s, t, n = tt(P["ex"])
    print(line("PRIMARY top-3 minus SPY, 2000-2023", P["ex"], "%/mo", 100))
    print(line("  2000-2011", h1["ex"], "%/mo", 100)); print(line("  2012-2023", h2["ex"], "%/mo", 100))
    ok = t >= 2.0 and h1["ex"].mean() > 0 and h2["ex"].mean() > 0
    print(f"VERDICT C4: {'PASS' if ok else 'FAIL'} (t {t:+.2f}; bar t >= 2.0, both halves > 0; expected ~1.4)")
    print("beside:")
    print(line("  2024-01 .. 2025-10", O[O.index >= "2024-01-01"]["ex"], "%/mo", 100))
    print(line("  top 3 minus bottom 3, 2000-2023", P["ls"], "%/mo", 100))
    print(f"  net of costs: {(m - P['cost'].mean()) * 100:+.3f}%/month (mean cost {P['cost'].mean() * 1e4:.1f} bp)")


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    else:
        spy = pd.read_csv("spy_ohlc_2013_2025.csv", index_col=0, parse_dates=True)
        spy = spy[spy.index <= END].dropna(subset=["open", "close", "adj"])
        c1(spy); c2(spy); c3(sys.argv[sys.argv.index("--monthly") + 1]); c4()
