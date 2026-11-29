"""PREREG_2026-11-18_rsi30-bounce.md. SPY daily RSI(14) < 30 -> next-5-day return. Reads 2016-2023 only (2024+ held out)."""
import numpy as np
import pandas as pd

s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et < "2024-01-01")]
s = s[(s.et.dt.hour * 60 + s.et.dt.minute >= 570) & (s.et.dt.hour * 60 + s.et.dt.minute < 960)]
d = s.groupby(s.et.dt.strftime("%Y-%m-%d")).close.last()
assert d.index.max() < "2024-01-01"
ch = d.diff(); up = ch.clip(lower=0); dn = -ch.clip(upper=0)
rsi = 100 - 100 / (1 + up.ewm(alpha=1 / 14, adjust=False).mean() / dn.ewm(alpha=1 / 14, adjust=False).mean())
f5 = d.shift(-5) / d - 1
D = pd.DataFrame({"close": d, "rsi": rsi, "f5": f5}).iloc[20:].dropna()          # skip RSI warm-up; last 5 days have no outcome
base = D.f5; rng = np.random.default_rng(7)


def episodes(th):
    out, nxt = [], -1
    for i, (day, r) in enumerate(D.iterrows()):
        if i > nxt and r.rsi < th:
            out.append(day); nxt = i + 5
    return D.loc[out]


def report(th, sub=None, label="2016-2023"):
    E = episodes(th); b = base
    if sub:
        E = E[(E.index >= sub[0]) & (E.index <= sub[1])]; b = base[(base.index >= sub[0]) & (base.index <= sub[1])]
    if len(E) == 0:
        return dict(th=th, period=label, n=0)
    boot = np.array([rng.choice(E.f5.to_numpy(), len(E)).mean() for _ in range(20000)])
    p = float((boot <= b.mean()).mean())
    return dict(th=th, period=label, episodes=len(E), mean_5d=round(E.f5.mean() * 100, 2), base_mean=round(b.mean() * 100, 2),
                up_rate=round((E.f5 > 0).mean(), 2), base_up=round((b > 0).mean(), 2), worst=round(E.f5.min() * 100, 2), p_boot=round(p, 4))


rows = [report(30), report(30, ("2016-01-01", "2019-12-31"), "2016-2019"), report(30, ("2020-01-01", "2023-12-31"), "2020-2023"), report(30.5)]
R = pd.DataFrame(rows); pd.set_option("display.width", 200)
print("SPY daily RSI(14) below threshold -> return over next 5 trading days (%), episodes non-overlapping\n")
print(R.to_string(index=False))
a, h1, h2 = rows[0], rows[1], rows[2]
ok = a["p_boot"] < 0.05 and a["up_rate"] > a["base_up"] and all(h.get("episodes", 0) and h["mean_5d"] > h["base_mean"] and h["up_rate"] > h["base_up"] for h in (h1, h2))
print("\nVERDICT:", "PASS" if ok else "FAIL")
print("\nEpisodes (threshold 30):")
print((episodes(30)[["close", "rsi", "f5"]].assign(f5=lambda x: (x.f5 * 100).round(2), rsi=lambda x: x.rsi.round(1))).to_string())
