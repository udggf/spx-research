"""One-to-five-day options, part 2 (owner "Go", 18 Nov 2026): strike choice for buyers (in / at / out of the money) and SELLING with
capped risk (credit spreads, iron condor, iron butterfly). Real bid/ask, 2014-2023 only (2024-2025 locked).
Buy at the ask, sell at the bid. Selling a spread: receive short bid - long ask; close next day at short ask - long bid, or hold to
expiry (settled on the underlying, no exit trade). $1.04 commission per leg per trade."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).parent
P = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
FEE = 1.04
OFF = [-10, -8, -5, -3, -2, -1, 0, 1, 2, 3, 5, 8, 10]
base = pd.read_parquet(HERE / "daily_2014_2023.parquet")
assert base.date.max() < "2024-01-01"
need = base[["date", "expiry", "bdte", "S", "K"]].copy()
days = sorted(pd.read_parquet(HERE / "daily_2014_2023.parquet", columns=["date"]).date.unique())
quotes = {}
alld = set()
for y in range(2014, 2024):
    t = pq.read_table(P, columns=["date", "expiry", "strike", "right", "bid", "ask"], filters=[("date", ">=", f"{y}-01-01"), ("date", "<", f"{y + 1}-01-01")]).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]; t = t[t.date < "2024-01-01"]
    t["cal"] = (pd.to_datetime(t.expiry) - pd.to_datetime(t.date)).dt.days; t = t[(t.cal >= 0) & (t.cal <= 9)]
    t["cp"] = np.where(t.right.astype(str).str[0].str.lower() == "c", 1, -1)
    for d, g in t.groupby("date"):
        quotes[d] = dict(zip(zip(g.expiry, g.strike, g.cp), zip(g.bid, g.ask))); alld.add(d)
    print(y, len(quotes), flush=True)
tdays = sorted(alld); nxt = dict(zip(tdays[:-1], tdays[1:]))
Sx = base.drop_duplicates("date").set_index("date").S
rows = []
for r in need.itertuples():
    q0 = quotes.get(r.date); d1 = nxt.get(r.date); q1 = quotes.get(d1) if d1 else None
    if q0 is None:
        continue
    rec = dict(date=r.date, expiry=r.expiry, bdte=r.bdte, S=r.S, K=r.K, S_exp=float(Sx.get(r.expiry, np.nan)), alive1=bool(d1 and d1 <= r.expiry and q1 is not None))
    for o in OFF:
        for cp, nm in ((1, "c"), (-1, "p")):
            a = q0.get((r.expiry, r.K + o, cp)); b = q1.get((r.expiry, r.K + o, cp)) if q1 else None
            rec[f"{nm}b{o}"], rec[f"{nm}a{o}"] = (a if a and a[1] > 0 and a[1] >= a[0] else (np.nan, np.nan))
            rec[f"{nm}b1_{o}"], rec[f"{nm}a1_{o}"] = (b if b and b[1] >= b[0] else (np.nan, np.nan))
    rows.append(rec)
W = pd.DataFrame(rows)
out = W[["date", "expiry", "bdte", "S", "K", "S_exp", "alive1"]].copy()
intr = lambda cp, o: np.maximum(0, cp * (W.S_exp - (W.K + o)))   # noqa: E731
# ---- buyers at different strikes: calls o<0 are in the money, puts o>0 are in the money ----
for o in OFF:
    for cp, nm in ((1, "c"), (-1, "p")):
        cost = W[f"{nm}a{o}"] * 100 + FEE
        out[f"buy_{nm}{o}_h1"] = np.where(W.alive1 & (W.bdte > 1), (W[f"{nm}b1_{o}"] * 100 - FEE) - cost, np.nan)
        out[f"buy_{nm}{o}_exp"] = intr(cp, o) * 100 - cost
        out[f"cost_{nm}{o}"] = cost


def spread(nm, cp, s_off, l_off, legs=2):
    cr = W[f"{nm}b{s_off}"] - W[f"{nm}a{l_off}"]; width = abs(l_off - s_off)
    d1 = W[f"{nm}a1_{s_off}"] - W[f"{nm}b1_{l_off}"]
    h1 = np.where(W.alive1 & (W.bdte > 1) & (cr > 0.03), (cr - d1.clip(lower=0, upper=width)) * 100 - 2 * legs * FEE, np.nan)
    ex = np.where(cr > 0.03, (cr - (intr(cp, s_off) - intr(cp, l_off))) * 100 - legs * FEE, np.nan)
    return cr, h1, ex, width


for name, parts in {"pcs_atm": [("p", -1, 0, -5)], "pcs_otm": [("p", -1, -3, -8)], "pcs_far": [("p", -1, -5, -10)], "ccs_atm": [("c", 1, 0, 5)], "ccs_otm": [("c", 1, 3, 8)], "ccs_far": [("c", 1, 5, 10)],
                    "condor": [("p", -1, -3, -8), ("c", 1, 3, 8)], "condor_far": [("p", -1, -5, -10), ("c", 1, 5, 10)], "ifly": [("p", -1, 0, -5), ("c", 1, 0, 5)]}.items():
    cr = h1 = ex = 0
    for nm, cp, so, lo in parts:
        c_, h_, e_, w_ = spread(nm, cp, so, lo); cr = cr + c_; h1 = h1 + h_; ex = ex + e_
    out[f"sell_{name}_h1"] = h1; out[f"sell_{name}_exp"] = ex; out[f"risk_{name}"] = (5 - cr) * 100 + len(parts) * 2 * FEE; out[f"credit_{name}"] = cr * 100
out = out.merge(base[["date", "expiry"] + [c for c in base.columns if c.startswith("f_")]], on=["date", "expiry"], how="left")
out.to_parquet(HERE / "daily2_2014_2023.parquet", index=False)
print("rows", len(out), "days", out.date.nunique())
pd.set_option("display.width", 220)
print("\nBLIND BUYER by strike, dollars per contract (hold to expiry | 1 day), calls: negative offset = in the money")
print(pd.DataFrame({f"{'call' if nm == 'c' else 'put'} {o:+d}": [round(float(out[f'cost_{nm}{o}'].mean())), round(float(out[f'buy_{nm}{o}_exp'].mean()), 1), round(float((out[f'buy_{nm}{o}_exp'] / out[f'cost_{nm}{o}']).mean() * 100), 1),
                                                                round(float(out[f'buy_{nm}{o}_h1'].mean()), 1), round(float((out[f'buy_{nm}{o}_h1'] / out[f'cost_{nm}{o}']).mean() * 100), 1)]
                    for nm in ("c", "p") for o in (-10, -5, -2, 0, 2, 5, 10)}, index=["avg cost $", "to expiry $", "to expiry %", "1 day $", "1 day %"]).T.to_string())
print("\nBLIND SELLER, capped risk ($5 wide), dollars per spread:")
for nm in ("pcs_atm", "pcs_otm", "pcs_far", "ccs_atm", "ccs_otm", "ccs_far", "condor", "condor_far", "ifly"):
    for h in ("exp", "h1"):
        x = out[f"sell_{nm}_{h}"].dropna(); byd = x.groupby(out.loc[x.index, "date"]).mean()
        print(f"  {nm:10s} {h:3s}: n {len(x):5d}, mean ${x.mean():+7.2f}, day-level t {byd.mean() / (byd.std() / np.sqrt(len(byd))):+5.2f}, win {(x > 0).mean() * 100:3.0f}%, worst ${x.min():+.0f}, avg credit ${out.loc[x.index, f'credit_{nm}'].mean():.0f}, avg risk ${out.loc[x.index, f'risk_{nm}'].mean():.0f}")
