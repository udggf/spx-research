"""Chan setups C1-C4 on SPY. PREREG_2026-11-22_chan-v1.md.
python -I chan_test_v1.py <spy panel parquet> <spy_daily.csv> <VIX_History.csv> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); G = P.G; DAYS = P.DAYS; YR = P.YEAR; OUT = sys.argv[4]
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
O, H, L, C = G["open"], G["high"], G["low"], G["close"]
cost = lambda px: 2 * (0.0035 + 0.001) / px * 1e4

S = pd.read_csv(sys.argv[2]); S["date"] = S.date.astype(str).str[:10]; S = S.set_index("date")
S["ret"] = S.close.pct_change(); S["sig90"] = S.ret.rolling(90).std(); S["sma20"] = S.close.rolling(20).mean()
prev = S.shift(1)                                  # previous TRUE trading day, incl. half-days
pv = prev.reindex(DAYS)
vx = pd.read_csv(sys.argv[3]); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vprev = vx.set_index("d").CLOSE.shift(1).reindex(DAYS).values
# source check: panel daily high / low vs spy_daily
ph, pl = H.max(1), L.min(1); sh, sl = S.high.reindex(DAYS).values, S.low.reindex(DAYS).values
dh = np.nanmedian(np.abs(ph / sh - 1)) * 1e4; dl = np.nanmedian(np.abs(pl / sl - 1)) * 1e4
lines = ["CHAN SETUPS ON SPY 2016-2023 (book numbers; entry 09:31 unless stated; SPY costs)",
         f"source check: panel vs spy_daily daily high median diff {dh:.2f} bp, low {dl:.2f} bp "
         f"({100 * np.nanmean(np.abs(ph / sh - 1) * 1e4 > 2):.1f}% of days > 2 bp)", ""]


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-12) * np.sqrt(len(x)), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


def judge(name, side, gross, px, extra=""):
    """side: +1 / -1 / 0 per day; gross: per-day bp of the window (no side); excess vs the year's average of the same window."""
    ymean = pd.Series(gross).groupby(YR).mean().to_dict()
    ex = np.where(side != 0, side * (gross - np.array([ymean[y] for y in YR])) - cost(px), np.nan)
    raw = np.where(side != 0, side * gross - cost(px), np.nan)
    r = {k: tstat(ex[np.isin(YR, v)]) for k, v in (("D", DES), ("C", CON))}
    py = [tstat(ex[YR == y])[0] for y in CON]
    nl, ns = int((side > 0).sum()), int((side < 0).sum())
    rare = r["D"][2] < 20 or r["C"][2] < 20
    ok = (not rare) and r["D"][0] > 0 and r["D"][1] >= 2 and r["C"][0] > 0 and r["C"][1] >= 2 and sum(x > 0 for x in py if np.isfinite(x)) >= 3
    v = "TOO RARE TO JUDGE" if rare else ("PASS" if ok else "FAIL")
    bonf = " (also above Bonferroni 2.24 both halves)" if ok and min(r["D"][1], r["C"][1]) >= 2.24 else ""
    lines.append(f"{name}: trades {nl} long / {ns} short | raw net {np.nanmean(raw):+.1f} bp/trade, win {100 * np.nanmean(raw[np.isfinite(raw)] > 0):.0f}% {extra}")
    lines.append(f"   excess over the year's average: DESIGN {r['D'][0]:+.1f} bp (t {r['D'][1]:+.2f}, n {r['D'][2]}) | CONFIRM {r['C'][0]:+.1f} bp (t {r['C'][1]:+.2f}, n {r['C'][2]}) | "
                 "CONFIRM years " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {v}{bonf}")
    return ex


op = O[:, 0]; ent = C[:, 0]; o2c = (C[:, -1] / ent - 1) * 1e4; o2c_open = (C[:, -1] / op - 1) * 1e4
pH, pL, s90, sma = pv.high.values, pv.low.values, pv.sig90.values, pv.sma20.values
# C1 buy-on-gap / short-on-gap (fade)
side = np.where((op < pL * (1 - s90)) & (op > sma), 1, np.where((op > pH * (1 + s90)) & (op < sma), -1, 0))
judge("C1 buy-on-gap / short-on-gap, 1.0 sigma beyond prior low / high, against SMA20", side, o2c, ent)
judge("   [info] C1 entered at the 09:30 open print", side, o2c_open, op)
# C2 gap momentum, VIX <= 35
side = np.where(vprev <= 35, np.where(op > pH * (1 + 0.1 * s90), 1, np.where(op < pL * (1 - 0.1 * s90), -1, 0)), 0)
judge("C2 opening-gap momentum, 0.1 sigma beyond prior high / low, VIX(t-1) <= 35", side, o2c, ent)
judge("   [info] C2 entered at the 09:30 open print", side, o2c_open, op)
side_hi = np.where(vprev > 35, np.where(op > pH * (1 + 0.1 * s90), 1, np.where(op < pL * (1 - 0.1 * s90), -1, 0)), 0)
lines.append(f"   [info] C2 days with VIX(t-1) > 35 (book: momentum fails there): {int((side_hi != 0).sum())}, raw mean {np.nanmean(np.where(side_hi != 0, side_hi * o2c, np.nan)):+.1f} bp")
# C3 15:45 move > 2%
pc = pv.close.values; r1545 = C[:, 374] / pc - 1; last = (C[:, -1] / C[:, 374] - 1) * 1e4
side = np.where(r1545 > 0.02, 1, np.where(r1545 < -0.02, -1, 0))
judge("C3 prior close -> 15:45 beyond +/-2%, follow 15:45 -> 16:00", side, last, C[:, 374])
# C4 daily momentum + pullback (closes from spy_daily, 2016-2023 days)
c = S.close; pos = np.where((c > c.shift(40)) & (c < c.shift(30)), 1, np.where((c < c.shift(40)) & (c > c.shift(30)), -1, 0))
pos = pd.Series(pos, index=S.index).shift(1)                      # position set at yesterday's close
dret = S.ret * 1e4; m = (S.index >= "2016-01-01") & (S.index <= "2023-12-31")
yrs = np.array([d[:4] for d in S.index]); ym = dret[m].groupby(yrs[m]).mean().to_dict()
chg = (pos != pos.shift(1)) & (pos != 0)                          # cost on each new entry (round trip charged once)
exd = np.where(m & (pos != 0), pos * (dret - pd.Series(yrs, index=S.index).map(ym)) - np.where(chg, cost(S.close.shift(1)), 0), np.nan)
r = {k: tstat(exd[m & np.isin(yrs, v)]) for k, v in (("D", DES), ("C", CON))}
py = [tstat(exd[yrs == y])[0] for y in CON]
ok = r["D"][0] > 0 and r["D"][1] >= 2 and r["C"][0] > 0 and r["C"][1] >= 2 and sum(x > 0 for x in py) >= 3
lines.append(f"C4 daily momentum (40) + pullback (30): in the market {100 * np.mean(pos[m] != 0):.0f}% of days ({100 * np.mean(pos[m] > 0):.0f}% long, {100 * np.mean(pos[m] < 0):.0f}% short), "
             f"entries {int(chg[m].sum())}")
lines.append(f"   daily excess over the year's average day: DESIGN {r['D'][0]:+.2f} bp (t {r['D'][1]:+.2f}) | CONFIRM {r['C'][0]:+.2f} bp (t {r['C'][1]:+.2f}) | CONFIRM years "
             + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {'PASS' if ok else 'FAIL'}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "chan_test_v1_report.txt"), "w", encoding="utf-8").write(txt)
