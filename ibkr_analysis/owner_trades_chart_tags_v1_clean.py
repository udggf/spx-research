"""PREREG_2026-11-27_owner-trades-chart-tags_v1.md. LOCAL ONLY (owner's own trades). py -3.14 -I -X utf8 owner_trades_chart_tags_v1.py"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.join(os.path.dirname(HERE), "market_data")
T = pd.read_csv(os.path.join(HERE, "spx_trades_all.csv"))
T["k"] = T.opened_brisbane + "|" + T.contract + "|" + T.side
g = T.groupby("k"); D = pd.DataFrame(dict(opened=g.opened_brisbane.first(), contract=g.contract.first(), side=g.side.first(), session=g.session.first(),
                                         qty=g.qty.sum(), pnl=g.pnl.sum(), held=g.held.first(),
                                         px_in=g.apply(lambda x: np.average(x.px_in, weights=x.qty)), px_out=g.apply(lambda x: np.average(x.px_out, weights=x.qty)))).reset_index(drop=True)
D["t"] = pd.to_datetime(D.opened).dt.tz_localize("Australia/Brisbane").dt.tz_convert("America/New_York")
D["date"] = D.t.dt.strftime("%Y-%m-%d"); D["em"] = D.t.dt.hour * 60 + D.t.dt.minute
D["cp"] = D.contract.str.split().str[1]; D["dr"] = np.where(D.side == "buy", np.where(D.cp == "C", 1, -1), 0)
u = D.held.str.split(); D["held_min"] = u.str[0].astype(float) * u.str[1].map({"min": 1, "m": 1, "h": 60, "d": 1440}).fillna(1)
D["ret"] = np.where(D.side == "buy", D.px_out / D.px_in - 1, D.px_in / D.px_out - 1) * 100
print(f"{len(T)} fill rows -> {len(D)} trade decisions; buys {int((D.side == 'buy').sum())}, sells {int((D.side == 'sell').sum())}; total ${D.pnl.sum():,.0f}")

# ---- SPY minutes: regular hours + extended hours ----
h = pd.read_parquet(os.path.join(MD, "hf_spy_stock_1m_clean.parquet")); ts = h.ts.dt.tz_convert("America/New_York")
h = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), minute=ts.dt.hour * 60 + ts.dt.minute, open=h.open, high=h.high, low=h.low, close=h.close, volume=h.volume))
h = h[h.date < "2025-11-03"]
def ld(sub):
    x = pd.concat([pd.read_parquet(os.path.join(MD, "oos_2025_11", sub, f)) for f in sorted(os.listdir(os.path.join(MD, "oos_2025_11", sub))) if f.endswith(".parquet")])
    return x.rename(columns=lambda c: c.replace("B_", "")).dropna(subset=["open"])
b, pm = ld("base"), ld("premarket")
pm = pm[(pm.minute < 570) | (pm.minute >= 960)]
M = pd.concat([h, b[["date", "minute", "open", "high", "low", "close", "volume"]], pm[["date", "minute", "open", "high", "low", "close", "volume"]]])
M["date"] = M.date.astype(str); M = M.drop_duplicates(["date", "minute"]).sort_values(["date", "minute"]).reset_index(drop=True)
R = M[(M.minute >= 570) & (M.minute < 960)]; gd = R.groupby("date"); DAY = pd.DataFrame(dict(o=gd.open.first(), h=gd.high.max(), l=gd.low.min(), c=gd.close.last()))
days = list(DAY.index); BYD = {d: x for d, x in M.groupby("date")}


def rsi(x, p=6):
    s = pd.Series(x); dd = s.diff(); a = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); b_ = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * a / (a + b_)).values


rows = []
for r in D.itertuples():
    out = dict(chart=False)
    x = BYD.get(r.date)
    if x is not None and r.dr != 0:
        x = x[x.minute <= r.em - 1]
        if len(x) and x.minute.iloc[-1] >= r.em - 60:
            k = int(np.searchsorted(days, r.date)); prev = days[k - 1] if k > 0 and (k >= len(days) or days[k] == r.date) else (days[k - 1] if k > 0 else None)
            if prev is not None:
                pd_ = DAY.loc[prev]; px = x.close.iloc[-1]; rth = 570 <= r.em < 960
                ref = x[x.minute >= 570].open.iloc[0] if rth and (x.minute >= 570).any() else (DAY.loc[r.date].c if (r.em >= 960 and r.date in DAY.index) else pd_.c)
                mv = (px / ref - 1) * 100
                prem = x[x.minute < 570]; lv = [pd_.h, pd_.l, pd_.c] + ([prem.high.max(), prem.low.min()] if len(prem) else [])
                lv = np.array(lv); near = np.abs(lv / px - 1) <= 0.001
                at_lv = bool((near & ((lv <= px) if r.dr > 0 else (lv >= px))).any())
                f = x.assign(b=x.minute // 5).groupby("b").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
                O, H, L, C = f.o.values, f.h.values, f.l.values, f.c.values; body = np.abs(C - O); rg = H - L; lo = np.minimum(O, C) - L; up = H - np.maximum(O, C)
                def cand(j):
                    if j < 1 or rg[j] <= 0:
                        return False
                    if r.dr > 0:
                        return (lo[j] >= 2 * body[j] and up[j] <= 0.25 * rg[j]) or (C[j - 1] < O[j - 1] and C[j] > O[j] and O[j] <= C[j - 1] and C[j] >= O[j - 1] and body[j] > body[j - 1])
                    return (up[j] >= 2 * body[j] and lo[j] <= 0.25 * rg[j]) or (C[j - 1] > O[j - 1] and C[j] < O[j] and O[j] >= C[j - 1] and C[j] <= O[j - 1] and body[j] > body[j - 1])
                n5 = len(C); rev = bool(cand(n5 - 1) or cand(n5 - 2))
                bb = None
                if n5 >= 20:
                    m20, s20 = C[-20:].mean(), C[-20:].std(); bb = bool(C[-1] < m20 - 2 * s20) if r.dr > 0 else bool(C[-1] > m20 + 2 * s20)
                rs = rsi(C)[-1] if n5 >= 7 else np.nan; rx = (bool(rs < 20) if r.dr > 0 else bool(rs > 80)) if np.isfinite(rs) else None
                if rth:
                    y = x[x.minute >= 570]; vw = (((y.high + y.low + y.close) / 3) * y.volume).sum() / max(y.volume.sum(), 1); tr = bool((px > vw) if r.dr > 0 else (px < vw))
                else:
                    tr = bool((px > pd_.c) if r.dr > 0 else (px < pd_.c))
                out = dict(chart=True, T1_with=bool(np.sign(mv) == r.dr), T2_stretched=bool(abs(mv) >= 0.5), T3_level=at_lv, T4_reversal=rev,
                           T5_bollinger=bb, T6_rsi=rx, T7_trend=tr, move=mv)
    out["T8_quick"] = bool(r.held_min < 15); rows.append(out)
D = pd.concat([D, pd.DataFrame(rows)], axis=1); D["month"] = D.date.str[:7]
B = D[D.side == "buy"]
print(f"buy decisions {len(B)}: with chart {int(B.chart.sum())} (${B[B.chart].pnl.sum():,.0f}), no chart {int((~B.chart).sum())} (${B[~B.chart].pnl.sum():,.0f})")
C_ = B[B.chart]


def line(name, m, base):
    a, z = base[m == True], base[m == False]  # noqa: E712
    mm = base.assign(tag=m).dropna(subset=["tag"]).groupby("month").apply(lambda q: (q[q.tag == True].ret.mean() - q[q.tag == False].ret.mean()) if (q.tag == True).any() and (q.tag == False).any() else np.nan).dropna()  # noqa: E712
    return f"{name:22s} | with: n {len(a):3d} win {(a.ret > 0).mean() * 100 if len(a) else 0:3.0f}% mean {a.ret.mean():+6.1f}% med {a.ret.median():+6.1f}% ${a.pnl.sum():>9,.0f} | without: n {len(z):3d} win {(z.ret > 0).mean() * 100 if len(z) else 0:3.0f}% mean {z.ret.mean():+6.1f}% ${z.pnl.sum():>9,.0f} | months tag better {int((mm > 0).sum())}/{len(mm)}"


print("\nAll buys with a chart: n", len(C_), f"win {(C_.ret > 0).mean() * 100:.0f}% mean {C_.ret.mean():+.1f}% of premium, ${C_.pnl.sum():,.0f}")
for t in ["T1_with", "T2_stretched", "T3_level", "T4_reversal", "T5_bollinger", "T6_rsi", "T7_trend", "T8_quick"]:
    print(line(t, C_[t], C_))
print("\nT8 on all buys (incl. no chart):"); print(line("T8_quick", B.T8_quick, B))
print("\nWith-move AND trend agree vs fades (against the move AND against the trend):")
w = C_[(C_.T1_with == True) & (C_.T7_trend == True)]; f_ = C_[(C_.T1_with == False) & (C_.T7_trend == False)]  # noqa: E712
for nm, q in (("with move + trend", w), ("fade move + trend", f_)):
    print(f"  {nm:20s} n {len(q):3d} win {(q.ret > 0).mean() * 100:3.0f}% mean {q.ret.mean():+6.1f}% med {q.ret.median():+6.1f}% ${q.pnl.sum():>9,.0f}")
print("\nBy session:"); print(C_.groupby("session").agg(n=("ret", "size"), win=("ret", lambda s: round((s > 0).mean() * 100)), mean=("ret", "mean"), usd=("pnl", "sum")).round(1).to_string())
D.drop(columns=["opened"]).to_csv(os.path.join(HERE, "owner_trades_chart_tags_v1_clean.csv"), index=False)
