"""SPY direction scoreboard tests (20 Nov 2026). Pre-registrations:
  A: two_tier/PREREG_2026-11-20_spy-premacro-overnight.md
  B: two_tier/PREREG_2026-11-20_spy-pm-earnings-cluster.md
One shot each. Usage: python -I spy_driver_tests.py --spy ... --events ... --divs ... --earn ... --univ ...
"""
from __future__ import annotations

import argparse
import math

import numpy as np
import pandas as pd

NY = "America/New_York"


def daily_prices(spy_path: str) -> pd.DataFrame:
    s = pd.read_parquet(spy_path, columns=["ts", "open", "close"])
    s["et"] = s["ts"].dt.tz_convert(NY)
    s["d"] = s["et"].dt.date
    s["hm"] = s["et"].dt.hour * 100 + s["et"].dt.minute
    s = s[(s["hm"] >= 930) & (s["hm"] <= 1559)]
    g = s.groupby("d")
    out = pd.DataFrame({
        "open": g.apply(lambda x: x.loc[x["hm"].idxmin(), "open"] if (x["hm"].min() == 930) else np.nan),
        "p0955": g.apply(lambda x: x.loc[x["hm"] == 954, "close"].iloc[0] if (x["hm"] == 954).any() else np.nan),
        "close": g.apply(lambda x: x.loc[x["hm"].idxmax(), "close"]),
        "last_hm": g["hm"].max(),
    })
    out.index = pd.to_datetime(out.index)
    return out


def tstat(x: np.ndarray) -> float:
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 else float("nan")


def line(name, x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 3:
        return f"  {name:42s} n={len(x)}"
    return f"  {name:42s} n={len(x):4d} mean={x.mean() * 1e4:+7.2f} bp sd={x.std(ddof=1) * 1e4:6.1f} bp t={tstat(x):+5.2f}"


def test_a(px: pd.DataFrame, events: pd.DataFrame, divs: pd.Series, p0: str = "2018-06-01", p1: str = "2023-12-29",
           split: str = "2020-12-31") -> None:
    print("\n=== TEST A: pre-release overnight drift (NFP, GDP advance, ISM) ===")
    days = px.index
    prev_close = px["close"].shift(1)
    div_on = divs.reindex(days).fillna(0.0)
    ev = events[events["unscheduled"] == 0].copy()
    ev["d"] = pd.to_datetime(ev["date"])
    by = {k: set(ev.loc[ev["event"] == k, "d"]) for k in ev["event"].unique()}
    nfp_gdp = by.get("NFP", set()) | by.get("GDP_ADVANCE", set())
    first_td = set(pd.Series(days).groupby([days.year, days.month]).min())
    ism = {d for d in first_td if d not in nfp_gdp}
    any_release = set().union(*by.values()) | first_td           # control excludes every scheduled release day
    r_open = (px["open"] + div_on) / prev_close - 1
    r_0955 = (px["p0955"] + div_on) / prev_close - 1
    rows = []
    for d in days[1:]:
        if d in nfp_gdp:
            rows.append(dict(d=d, kind="NFP/GDP", r=r_open[d], win="open"))
        elif d in ism:
            rows.append(dict(d=d, kind="ISM", r=r_0955[d], win="0955"))
    e = pd.DataFrame(rows)
    ctrl = pd.DataFrame({"d": days[1:]}); ctrl = ctrl[~ctrl["d"].isin(any_release)]
    ctrl["r_open"] = r_open.reindex(ctrl["d"]).values; ctrl["r_0955"] = r_0955.reindex(ctrl["d"]).values
    ctrl["y"] = ctrl["d"].dt.year
    cm = ctrl.groupby("y")[["r_open", "r_0955"]].mean()
    e["y"] = e["d"].dt.year
    e["ctrl"] = [cm.loc[y, "r_open" if w == "open" else "r_0955"] if y in cm.index else np.nan for y, w in zip(e["y"], e["win"])]
    e["ex"] = e["r"] - e["ctrl"]
    P = e[(e["d"] >= p0) & (e["d"] <= p1)].dropna(subset=["ex"])
    h1 = P[P["d"] <= split]; h2 = P[P["d"] > split]
    print(f"period {p0} .. {p1}")
    t = tstat(P["ex"])
    print(line("PRIMARY excess, 2018-06..2023-12", P["ex"]))
    print(line("  half 1 2018-06..2020-12", h1["ex"]))
    print(line("  half 2 2021-01..2023-12", h2["ex"]))
    verdict = "PASS" if (t >= 2.0 and h1["ex"].mean() > 0 and h2["ex"].mean() > 0) else "FAIL"
    print(f"VERDICT A: {verdict} (t {t:+.2f}; bar t >= 2.0 and both halves > 0; expected t at the paper's effect ~1.5-1.8)")
    print("beside:")
    for k in ("NFP/GDP", "ISM"):
        print(line(f"  excess {k}", P.loc[P["kind"] == k, "ex"]))
        print(line(f"  raw {k}", P.loc[P["kind"] == k, "r"]))
    cP = ctrl[(ctrl["d"] >= p0) & (ctrl["d"] <= p1)]
    print("  events:", ", ".join(f"{d:%Y-%m-%d} {k}" for d, k in zip(P["d"], P["kind"])))
    print(line("  control close->open (non-release days)", cP["r_open"]))
    print(line("  control close->09:55 (non-release days)", cP["r_0955"]))
    print(line("  excess 2018-01..05", e[(e["d"] >= "2018-01-01") & (e["d"] < "2018-06-01")]["ex"]))
    print(f"  net of 1.5 bp a round trip: mean {(P['ex'].mean() - 1.5e-4) * 1e4:+.2f} bp")


def test_b(px: pd.DataFrame, earn: pd.DataFrame, univ: pd.DataFrame, divs: pd.Series) -> None:
    print("\n=== TEST B: SPY rally before afternoon earnings clusters ===")
    days = px.index
    c = px["close"]; div_on = divs.reindex(days).fillna(0.0)
    r = (c + div_on) / c.shift(1) - 1
    ex_dates_pre18 = {pd.Timestamp(d) for d in pd.date_range("2016-01-01", "2017-12-31", freq="W-FRI")
                      if d.month in (3, 6, 9, 12) and 15 <= d.day <= 21}
    r[r.index.isin(ex_dates_pre18)] = np.nan                       # unknown 2016-17 dividends: drop those days
    e = earn[earn["kind"] == "earnings"].copy()
    e["d"] = pd.to_datetime(pd.to_datetime(e["accepted_et"]).dt.date)
    u = univ.copy(); u["date"] = pd.to_datetime(u["date"]); u["dv"] = u["close"] * u["volume"]
    piv = u.pivot_table(index="date", columns="ticker", values="dv")
    sel_rows, am_rows = [], []
    for y in range(2016, 2024):
        for m in (1, 4, 7, 10):
            mdays = days[(days.year == y) & (days.month == m)]
            if len(mdays) == 0:
                continue
            before = piv[piv.index < mdays[0]].tail(63)
            prom = before.mean()
            tot = prom.sum()
            for timing, store in (("after_close", sel_rows), ("before_open", am_rows)):
                ee = e[(e["timing"] == timing) & (e["d"].isin(mdays))]
                sc = ee.groupby("d")["ticker"].apply(lambda t: prom.reindex(t).fillna(0).sum() / tot)
                sc = sc[sc > 0].sort_index()
                top = sc.sort_values(ascending=False, kind="stable").head(3)
                for d, s_ in top.items():
                    store.append(dict(d=d, y=y, m=m, score=s_))
    S = pd.DataFrame(sel_rows); A = pd.DataFrame(am_rows)
    pos = {d: i for i, d in enumerate(days)}
    nonsel = r[~r.index.isin(set(S["d"]))]
    ym = nonsel.groupby(nonsel.index.year).mean()
    S["r"] = r.reindex(S["d"]).values
    S["ex"] = S["r"] - S["y"].map(ym)
    S["rev3"] = [(c.iloc[pos[d] + 3] / c.iloc[pos[d]] - 1) if pos.get(d, 10**9) + 3 < len(c) else np.nan for d in S["d"]]
    P = S[(S["d"] >= "2019-01-01") & (S["d"] <= "2023-12-29")]
    h1 = P[P["d"] <= "2021-12-31"]; h2 = P[P["d"] >= "2022-01-01"]
    t = tstat(P["ex"])
    print(line("PRIMARY excess, 2019-2023", P["ex"]))
    print(line("  half 1 2019-2021", h1["ex"]))
    print(line("  half 2 2022-2023", h2["ex"]))
    verdict = "PASS" if (t >= 2.0 and h1["ex"].mean() > 0 and h2["ex"].mean() > 0) else "FAIL"
    print(f"VERDICT B: {verdict} (t {t:+.2f}; bar t >= 2.0 and both halves > 0; expected t ~2.0 at the paper's effect, ~1.0 at half)")
    print("beside:")
    print(line("  raw cluster-day return 2019-2023", P["r"]))
    print(line("  excess 2016-2018 (inside paper sample)", S[(S["d"] < "2019-01-01")]["ex"]))
    print(line("  reversal close t -> close t+3, 2019-2023", P["rev3"]))
    A["prev"] = [days[pos[d] - 1] if pos.get(d, 0) >= 1 else pd.NaT for d in A["d"]]
    A["r"] = r.reindex(A["prev"]).values; A["ex"] = A["r"] - A["y"].map(ym)
    print(line("  AM placebo (close t-2 -> close t-1), 2019-2023", A[(A["d"] >= "2019-01-01")]["ex"]))
    print(f"  mean cluster score 2019-2023: {P['score'].mean():.3f} of universe dollar volume")
    print(f"  net of 1.5 bp a round trip: mean {(P['ex'].mean() - 1.5e-4) * 1e4:+.2f} bp")
    print("  cluster days 2019-2023:", ", ".join(f"{d:%Y-%m-%d}" for d in P["d"]))


def bar_prices(spy_path: str) -> pd.DataFrame:
    """Per day: 09:31 open, price at 10:00 (09:59 bar close), price at 10:05 (10:04 bar close)."""
    s = pd.read_parquet(spy_path, columns=["ts", "open", "close"])
    et = s["ts"].dt.tz_convert(NY); s["d"] = pd.to_datetime(et.dt.date); s["hm"] = et.dt.hour * 100 + et.dt.minute
    o931 = s[s["hm"] == 931].set_index("d")["open"]
    p1000 = s[s["hm"] == 959].set_index("d")["close"]
    p1005 = s[s["hm"] == 1004].set_index("d")["close"]
    return pd.DataFrame({"o931": o931, "p1000": p1000, "p1005": p1005})


def test_c(px: pd.DataFrame, bars: pd.DataFrame, events: pd.DataFrame) -> None:
    print("\n=== TEST C: follow the first reaction after NFP / GDP / ISM releases ===")
    days = px.index; b = bars.reindex(days)
    ev = events[events["unscheduled"] == 0].copy(); ev["d"] = pd.to_datetime(ev["date"])
    by = {k: set(ev.loc[ev["event"] == k, "d"]) for k in ev["event"].unique()}
    nfp_gdp = by.get("NFP", set()) | by.get("GDP_ADVANCE", set())
    first_td = set(pd.Series(days).groupby([days.year, days.month]).min())
    ism = {d for d in first_td if d not in nfp_gdp}
    any_release = set().union(*by.values()) | first_td
    gap = px["open"] / px["close"].shift(1) - 1
    r_gap_trade = np.sign(gap) * (px["close"] / b["o931"] - 1)
    m10 = b["p1005"] / b["p1000"] - 1
    r_ism_trade = np.sign(m10) * (px["close"] / b["p1005"] - 1)
    rows = []
    for d in days[1:]:
        if d in nfp_gdp:
            rows.append(dict(d=d, kind="NFP/GDP", r=r_gap_trade[d] if gap[d] != 0 else np.nan, win="gap"))
        elif d in ism:
            rows.append(dict(d=d, kind="ISM", r=r_ism_trade[d] if m10[d] != 0 else np.nan, win="m10"))
    e = pd.DataFrame(rows).dropna(subset=["r"])
    P = e[(e["d"] >= "2018-06-01") & (e["d"] <= "2023-12-29")]
    h1 = P[P["d"] <= "2020-12-31"]; h2 = P[P["d"] >= "2021-01-01"]
    t = tstat(P["r"])
    print(line("PRIMARY follow-first-move, 2018-06..2023-12", P["r"]))
    print(line("  half 1 2018-06..2020-12", h1["r"]))
    print(line("  half 2 2021-01..2023-12", h2["r"]))
    verdict = "PASS" if (t >= 2.0 and h1["r"].mean() > 0 and h2["r"].mean() > 0) else "FAIL"
    print(f"VERDICT C: {verdict} (t {t:+.2f}; bar t >= 2.0 and both halves > 0; literature expects ~0)")
    print("beside:")
    for k in ("NFP/GDP", "ISM"):
        print(line(f"  {k}", P.loc[P["kind"] == k, "r"]))
    ctrl = pd.DataFrame({"d": days[1:]}); ctrl = ctrl[~ctrl["d"].isin(any_release)]
    ctrl = ctrl[(ctrl["d"] >= "2018-06-01") & (ctrl["d"] <= "2023-12-29")]
    cg = r_gap_trade.reindex(ctrl["d"]).values; cm = r_ism_trade.reindex(ctrl["d"]).values
    print(line("  control: gap-follow on non-release days", cg))
    print(line("  control: 10:00-10:05 follow, non-release", cm))
    ex = np.where(P["kind"] == "NFP/GDP", P["r"] - np.nanmean(cg), P["r"] - np.nanmean(cm))
    print(line("  event minus control", ex))
    print(f"  fade (minus the rule): mean {-P['r'].mean() * 1e4:+.2f} bp; net of 1.5 bp: follow {(P['r'].mean() - 1.5e-4) * 1e4:+.2f} bp")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for a in ("spy", "events", "divs", "earn", "univ"):
        ap.add_argument(f"--{a}", required=True)
    ap.add_argument("--only", default="AB", help="tests to run: A, B, C")
    ap.add_argument("--a-period", default="", help="test A period p0,p1,split (amendment 1: 2025)")
    a = ap.parse_args()
    px = daily_prices(a.spy)
    print(f"SPY days {len(px)} ({px.index.min():%Y-%m-%d} .. {px.index.max():%Y-%m-%d}); short days (last bar < 15:59): {(px['last_hm'] < 1559).sum()}")
    dv = pd.read_csv(a.divs); divs = pd.Series(dv["amount"].values, index=pd.to_datetime(dv["ex_date"]))
    if "A" in a.only:
        test_a(px, pd.read_csv(a.events), divs, *(a.a_period.split(",") if a.a_period else []))
    if "B" in a.only:
        test_b(px, pd.read_csv(a.earn), pd.read_parquet(a.univ), divs)
    if "C" in a.only:
        test_c(px, bar_prices(a.spy), pd.read_csv(a.events))
