"""Descriptive: value lost by at-the-money SPY options with 1-10 business days to expiry, bought at 10:00 ET, held to
later 10:00s or expiry. Trade dates 2022-2023 only (all-expiry files exist only for expiries in 2022-2023; 2024 locked).
Same rules as decay_1to5.py (last trade 09:55-09:59, +-$0.01, $0.65 a leg, a leg with no trade valued at intrinsic)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

HERE = Path(__file__).parent; MD = HERE.parent.parent / "market_data"
SL, FEE = 0.01, 0.65
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
nb = s.groupby("d").size(); days = sorted(nb.index); full = set(nb[nb >= 380].index); pos = {d: i for i, d in enumerate(days)}
SP = s[s.m == 599].set_index("d").close.to_dict(); CL = s.sort_values("m").groupby("d").close.last().to_dict()

parts = []
for y in (2022, 2023):
    t = pq.read_table(MD / f"hf_spy_options_{y}.parquet", columns=["ts", "expiry", "right", "strike", "close"])
    um = pc.add(pc.multiply(pc.hour(t["ts"]), 60), pc.minute(t["ts"]))
    t = t.filter(pc.or_(pc.and_(pc.greater_equal(um, 810), pc.less(um, 870)), pc.and_(pc.greater_equal(um, 870), pc.less(um, 930))))
    x = t.to_pandas(); x["et"] = x.ts.dt.tz_convert("America/New_York")
    x["m"] = x.et.dt.hour * 60 + x.et.dt.minute; x = x[(x.m >= 570) & (x.m < 630)]
    x["d"] = x.et.dt.strftime("%Y-%m-%d"); x["expiry"] = x.expiry.astype(str).str[:10]
    parts.append(x[["d", "m", "expiry", "right", "strike", "close"]])
A = pd.concat(parts); A = A[(A.d < "2024-01-01") & (A.expiry < "2024-01-01")]
A = A.sort_values("m")
L = A[(A.m >= 595) & (A.m < 600)].groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()   # entry: as before
LX = A[A.m < 600].groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()                    # exit: last trade 09:30-09:59
LX2 = A[A.m >= 600].groupby(["d", "expiry", "strike", "right"]).close.first().to_dict()                 # else first trade 10:00-10:29
FILL = {"trade": 0, "late": 0, "intrinsic": 0}


def xprice(d2, e, K, r, S2):
    iv = max(S2 - K, 0.0) if r == "C" else max(K - S2, 0.0)
    v = LX.get((d2, e, K, r))
    if v is not None:
        FILL["trade"] += 1; return max(v, iv)
    v = LX2.get((d2, e, K, r))
    if v is not None:
        FILL["late"] += 1; return max(v, iv)
    FILL["intrinsic"] += 1; return iv
A["bd"] = A.expiry.map(pos) - A.d.map(pos)
A = A[(A.m >= 595) & (A.m < 600)]
ent = A[(A.d >= "2022-01-01") & A.bd.between(1, 10)].drop_duplicates(["d", "expiry"])[["d", "expiry", "bd"]]


def proceeds(v):
    return (v - SL) * 100 - FEE if v >= 0.05 else 0.0


rows = []
for d, e, bd in ent.itertuples(index=False):
    if d not in full or d not in SP:
        continue
    S = SP[d]; K = float(round(S)); c, p = L.get((d, e, K, "C")), L.get((d, e, K, "P"))
    if not (c and p):
        continue
    ex = {}
    for h in (1, 3, 5, 10):
        if h > bd:
            continue
        d2 = days[pos[d] + h] if pos[d] + h < len(days) else None
        if d2 is None or d2 not in SP:
            continue
        S2 = SP[d2]
        xc = xprice(d2, e, K, "C", S2); xp = xprice(d2, e, K, "P", S2)
        ex[f"day +{h} 10:00"] = (xc, xp)
    if e in CL:
        ex["expiry close"] = (max(CL[e] - K, 0.0), max(K - CL[e], 0.0))
    cc, cp_ = (c + SL) * 100 + FEE, (p + SL) * 100 + FEE
    for lab, (xc, xp) in ex.items():
        rows.append(dict(d=d, bd=int(bd), S=S, c=c, p=p, prem_bp=(c + p) / S * 1e4, exit=lab, g_str=(xc + xp) / (c + p) - 1,
                         n_str=(proceeds(xc) + proceeds(xp)) / (cc + cp_) - 1, n_c=proceeds(xc) / cc - 1, n_p=proceeds(xp) / cp_ - 1))
R = pd.DataFrame(rows)
out = ["ATM SPY options bought 10:00, trade dates 2022-2023. Straddle = call + put. Mean % of price; per-leg loss in bp of SPY.",
       f"{'days to exp':>11} {'n':>5} {'1 leg $':>8} {'exit':<15} {'str gross':>9} {'str net':>8} {'call net':>9} {'put net':>8} {'loss/leg bp':>11} {'per held day':>12}"]
for bd in range(1, 11):
    sub = R[R.bd == bd]
    if sub.empty:
        continue
    leg_usd = (sub.drop_duplicates("d")[["c", "p"]].mean(axis=1) * 100).median()
    for lab in ["day +1 10:00", "day +3 10:00", "day +5 10:00", "day +10 10:00", "expiry close"]:
        x = sub[sub.exit == lab]
        if len(x) < 20:
            continue
        held = int(lab.split("+")[1].split()[0]) if "+" in lab else bd
        loss_leg_bp = -(x.n_str.mean()) * x.prem_bp.mean() / 2
        out.append(f"{bd:>11} {len(x):>5} {leg_usd:>8.0f} {lab:<15} {x.g_str.mean():>+9.1%} {x.n_str.mean():>+8.1%} {x.n_c.mean():>+9.1%} {x.n_p.mean():>+8.1%} "
                   f"{loss_leg_bp:>11.1f} {loss_leg_bp / held:>12.1f}")
out.insert(1, f"exit legs priced: last trade 09:30-09:59 {FILL['trade']}, first trade 10:00-10:29 {FILL['late']}, intrinsic (no trade) {FILL['intrinsic']}")
print("\n".join(out)); (HERE / "decay_1to10.log").write_text("\n".join(out) + "\n")
