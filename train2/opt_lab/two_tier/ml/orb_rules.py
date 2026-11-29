"""Test the precisely stated buy-side rules from the owner's second research report on our own minute data, 2018-2023 only
(2024-2025 locked; the best-known source backtest covers Feb 2024-Mar 2026, so this is an independent period).
No tuning: rules as stated. One contract, trade close +1 cent in, -1 cent out on stops and time exits, targets filled at the limit
only if the bar trades at least 1 cent through it, stop wins if stop and target fall in the same minute, $1.04 commission each way."""
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
FEE = 1.04
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2017-12-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
stock = {d: g.set_index("m") for d, g in s.groupby("d")}
dclose = s.groupby("d").close.last(); sma5 = dclose.rolling(5).mean().shift(1)          # 5-day average of PRIOR closes
prevc = dclose.shift(1)
ev = pd.read_csv(r"D:\0dte\market_data\hf_gemini\us_events_2018_2024.csv"); FOMC = set(ev[(ev.event == "FOMC_RATE") & (ev.unscheduled != 1) & (ev.time_et == "14:00")].date)
res = {k: [] for k in ("R1 5-min ORB (all days)", "R1 5-min ORB (Mon/Wed/Fri, as stated)", "R2 30-min ORB + VWAP + 5-day avg (all days)", "R2 (Tue/Wed/Fri, as stated)", "R4 post-FOMC continuation 14:15")}


def run(o, T, k, rt, tp, sl, t_stop, stag=None, stock_stop=None, b=None):
    """Walk the option's minute bars from decision time T. Returns dollars or None."""
    e = o.get((T - 1, float(k), rt))
    if e is None or e[3] + 0.01 < 0.25:
        return None
    fill = e[3] + 0.01; last = e[3]
    for m in range(T, t_stop):
        bar = o.get((m, float(k), rt))
        if stock_stop is not None and (m - 1) in b.index and stock_stop(float(b.close[m - 1])):
            return (max(0.0, last - 0.01) - fill) * 100 - 2 * FEE
        if bar is None:
            continue
        op_, hi, lo, cl = bar; last = cl
        if sl is not None and lo <= fill * (1 - sl):
            return (max(0.0, min(op_, fill * (1 - sl)) - 0.01) - fill) * 100 - 2 * FEE          # gaps through the stop fill at the open
        if tp is not None and hi >= fill * (1 + tp) + 0.01:
            return (fill * (1 + tp) - fill) * 100 - 2 * FEE
        if stag is not None and m - T == stag[0] and cl < fill * (1 + stag[1]):
            return (max(0.0, cl - 0.01) - fill) * 100 - 2 * FEE
    return (max(0.0, last - 0.01) - fill) * 100 - 2 * FEE


for y in range(2018, 2024):
    z = pd.read_parquet(HERE.parent / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "open", "high", "low", "close"])
    assert z.d.max() <= "2023-12-31"
    z["m"] = z.hm.str[:2].astype(int) * 60 + z.hm.str[3:].astype(int)
    for d, g in z.groupby("d"):
        b = stock.get(d)
        if b is None or len(b) < 380:
            continue
        o = dict(zip(zip(g.m, g.strike, g.right), zip(g.open, g.high, g.low, g.close))); dow = pd.Timestamp(d).dayofweek
        # ---- Rule 1: 5-minute opening range, first break, ATM, +100% / -50%, out by 15:30 ----
        r5 = b[(b.index >= 570) & (b.index < 575)]
        if len(r5) == 5:
            hi5, lo5 = r5.high.max(), r5.low.min()
            for m in range(575, 930):
                if m not in b.index:
                    continue
                up, dn = b.high[m] > hi5, b.low[m] < lo5
                if up or dn:
                    rt = "C" if (up and not dn) or (up and dn and b.close[m] >= (hi5 + lo5) / 2) else "P"
                    v = run(o, m + 1, round(float(b.close[m])), rt, 1.0, 0.5, 930)
                    if v is not None:
                        res["R1 5-min ORB (all days)"].append((d, v, rt))
                        if dow in (0, 2, 4):
                            res["R1 5-min ORB (Mon/Wed/Fri, as stated)"].append((d, v, rt))
                    break
        # ---- Rule 2: 30-minute range (width >= 0.2%), 5-min close beyond it and beyond VWAP and the 5-day average, 10:00-11:30 ----
        r30 = b[(b.index >= 570) & (b.index < 600)]
        if len(r30) == 30 and d in sma5.index and sma5[d] == sma5[d]:
            hi30, lo30 = r30.high.max(), r30.low.min()
            if (hi30 - lo30) / float(b.close.get(599, np.nan)) >= 0.002:
                tpv = ((b.high + b.low + b.close) / 3 * b.volume).cumsum() / b.volume.cumsum()
                for T in range(605, 695, 5):                         # completed 5-minute bars
                    if (T - 1) not in b.index:
                        continue
                    c = float(b.close[T - 1]); vw = float(tpv[T - 1]); rt = None
                    if c > hi30 and c > vw and c > sma5[d]:
                        rt = "C"
                    elif c < lo30 and c < vw and c < sma5[d]:
                        rt = "P"
                    if rt:
                        v = run(o, T, round(c), rt, 1.0, 0.5, 930, stag=(90, 0.15))
                        if v is not None:
                            res["R2 30-min ORB + VWAP + 5-day avg (all days)"].append((d, v, rt))
                            if dow in (1, 2, 4):
                                res["R2 (Tue/Wed/Fri, as stated)"].append((d, v, rt))
                        break
        # ---- Rule 4: FOMC days, after the 14:00-14:15 reaction, follow it; out if SPY re-crosses the 14:00 price, -50% stop, else 15:50 ----
        if d in FOMC and 839 in b.index and 854 in b.index:
            s0, s1 = float(b.close[839]), float(b.close[854]); mv = s1 / s0 - 1
            if abs(mv) >= 0.002:
                rt = "C" if mv > 0 else "P"; e = o.get((854, float(round(s1)), rt))
                if e is not None and e[3] + 0.01 <= 2.50:
                    v = run(o, 855, round(s1), rt, None, 0.5, 950, stock_stop=(lambda x: x < s0) if rt == "C" else (lambda x: x > s0), b=b)
                    if v is not None:
                        res["R4 post-FOMC continuation 14:15"].append((d, v, rt))
    print(y, {k[:6]: len(v) for k, v in res.items()}, flush=True)


def st(x):
    if len(x) < 3:
        return f"n {len(x)}"
    eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    return f"n {len(x):4d}, win {(x > 0).mean() * 100:3.0f}%, mean ${x.mean():+7.2f}, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+5.2f}, total ${x.sum():+8.0f}, avg win ${x[x > 0].mean():.0f}, avg loss ${x[x <= 0].mean():.0f}, max drawdown ${dd:.0f}"


for k, v in res.items():
    t = pd.DataFrame(v, columns=["d", "usd", "rt"]).sort_values("d"); t.to_csv(HERE / f"orb_{k[:2]}_{'stated' if 'stated' in k else 'all'}.csv", index=False)
    print(f"\n=== {k} ===")
    print("  2018-2023      :", st(t.usd.to_numpy()))
    print("  before May 2022:", st(t[t.d < "2022-05-16"].usd.to_numpy()))
    print("  after  May 2022:", st(t[t.d >= "2022-05-16"].usd.to_numpy()))
    print("  by year mean $ :", t.groupby(t.d.str[:4]).usd.mean().round(1).to_dict(), "| calls", int((t.rt == "C").sum()), "puts", int((t.rt == "P").sum()))
