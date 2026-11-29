"""Owner's IBKR fills (Trading Decision Workbench store) -> what worked, what leaked, what trading costs really were.
Local only; prints aggregates only (no account ids). python -I analyse_fills.py <fills.jsonl> [round_trips.csv]"""
import collections
import json
import sys
from datetime import datetime

import numpy as np
import pandas as pd

fills = [json.loads(l)["fill"] for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
rows = []
for f in fills:
    r = f["raw"]
    fx = float(r.get("fxRateToBase") or 1.0)
    rows.append(dict(asset=f["asset_category"], und=f["underlying"] or f["symbol"], conid=f["conid"], cur=f["currency"],
                     t=datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S"), qty=float(f["quantity"]), px=float(f["price"]),
                     mult=float(f["multiplier"] or 1), oc=f["open_close"], code=f["codes"] or "", pc=f["put_call"],
                     expiry=f["expiry"], strike=f["strike"], pnl=float(f["fifo_pnl_realized"] or 0) * fx,
                     comm=float(f["commission"] or 0) * fx, fx=fx, otype=r.get("orderType", "")))
d = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)
print(f"fills {len(d)}, {d['t'].min():%Y-%m-%d} .. {d['t'].max():%Y-%m-%d}; amounts in the account base currency (IBKR fxRateToBase)")

print("\n1) EVERYTHING BY INSTRUMENT (realised P&L and commissions, base currency)")
g = d.groupby(["asset", "und"]).agg(fills=("qty", "size"), realised=("pnl", "sum"), commissions=("comm", "sum")).sort_values("realised")
print(g.round(0).to_string())
print(f"  TOTAL realised {d['pnl'].sum():,.0f}; commissions {d['comm'].sum():,.0f} (FX conversions are CASH)")

# ---- option round trips: FIFO lots per contract ----
o = d[d["asset"].isin(["OPT", "FOP"])]
lots = collections.defaultdict(collections.deque)   # conid -> [signed qty remaining, t_open, px_open, commission per unit]
trips = []
for _, x in o.iterrows():
    q = x["qty"]
    if x["oc"] == "O":
        lots[x["conid"]].append([q, x["t"], x["px"], x["comm"] / abs(q) if q else 0.0])
        continue
    remaining = abs(q)
    exp = datetime.strptime(str(x["expiry"]), "%Y%m%d") if x["expiry"] else None
    while remaining > 1e-9 and lots[x["conid"]]:
        lot = lots[x["conid"]][0]
        take = min(remaining, abs(lot[0])); share = take / abs(q) if q else 1.0
        trips.append(dict(und=x["und"], side="long" if lot[0] > 0 else "short", pc=x["pc"], qty=take, t_open=lot[1], t_close=x["t"],
                          hold_h=(x["t"] - lot[1]).total_seconds() / 3600,
                          dte_open=(exp.date() - lot[1].date()).days if exp else np.nan,
                          pnl=x["pnl"] * share, comm=lot[3] * take + x["comm"] * share, expired=("Ep" in x["code"])))
        lot[0] -= np.sign(lot[0]) * take; remaining -= take
        if abs(lot[0]) < 1e-9:
            lots[x["conid"]].popleft()
T = pd.DataFrame(trips)
T["day"] = T["t_close"].dt.date
print(f"\n2) OPTION ROUND TRIPS (FIFO-matched): {len(T)} pieces, {T['qty'].sum():.0f} contracts; unmatched open lots left: "
      f"{sum(len(v) for v in lots.values())}; realised on them {T['pnl'].sum():,.0f} vs all option realised {o['pnl'].sum():,.0f}")


def summ(x):
    w, l = x[x["pnl"] > 0]["pnl"], x[x["pnl"] <= 0]["pnl"]
    return pd.Series({"trips": len(x), "contracts": x["qty"].sum(), "net_pnl": x["pnl"].sum(), "win%": 100 * len(w) / max(1, len(x)),
                      "avg_win": w.mean() if len(w) else 0, "avg_loss": l.mean() if len(l) else 0,
                      "profit_factor": w.sum() / -l.sum() if l.sum() < 0 else np.inf, "comm": x["comm"].sum()})


def table(by, title):
    print(f"\n  -- {title}")
    print(T.groupby(by, observed=True).apply(summ, include_groups=False).round(1).to_string())


table("und", "by underlying")
table(["und", "side"], "by underlying x long/short (short = sold to open)")
T["dte_b"] = pd.cut(T["dte_open"], [-1, 0, 2, 7, 30, 3650], labels=["0 DTE", "1-2", "3-7", "8-30", ">30"])
table(["und", "dte_b"], "by underlying x days to expiry at entry")
T["hold_b"] = pd.cut(T["hold_h"], [-0.01, 0.25, 1, 4, 24, 24 * 7, 1e6], labels=["<15m", "15m-1h", "1-4h", "4h-1d", "1-7d", ">7d"])
table(["und", "hold_b"], "by underlying x holding time")
T["hour_open"] = T["t_open"].dt.hour
table(["und", "hour_open"], "by underlying x entry hour (time zone as in the IBKR report)")
T["month"] = T["t_close"].dt.strftime("%Y-%m")
table("month", "by month (all option round trips)")
table("expired", "held to expiry (True) vs closed before")

print("\n3) DAY-LEVEL BEHAVIOUR (options)")
dd = T.groupby("day").agg(pnl=("pnl", "sum"), trips=("pnl", "size")).sort_index()
print(f"  trading days {len(dd)}, net {dd['pnl'].sum():,.0f}; best day {dd['pnl'].max():,.0f}, worst day {dd['pnl'].min():,.0f}; "
      f"without the 2 best days {dd['pnl'].sort_values().iloc[:-2].sum():,.0f}; without the 2 worst {dd['pnl'].sort_values().iloc[2:].sum():,.0f}")
dd["trips_b"] = pd.cut(dd["trips"], [0, 2, 5, 10, 25, 1e6], labels=["1-2", "3-5", "6-10", "11-25", ">25"])
print("  net by number of round trips that day:")
print(dd.groupby("trips_b", observed=True)["pnl"].agg(["size", "sum", "mean"]).round(0).to_string())
T2 = T.sort_values("t_close").reset_index(drop=True)
prev_loss = T2["pnl"].shift(1) < 0; same_day = T2["day"] == T2["day"].shift(1)
print(f"  trip right after a losing trip (same day): avg {T2.loc[prev_loss & same_day, 'pnl'].mean():,.1f} (n {int((prev_loss & same_day).sum())}) "
      f"vs after a winner: {T2.loc[~prev_loss & same_day, 'pnl'].mean():,.1f} (n {int((~prev_loss & same_day).sum())})")

print("\n4) COSTS")
per = o.groupby("und").apply(lambda x: pd.Series({"contracts": x["qty"].abs().sum(), "commission": -x["comm"].sum(),
                                                   "per_contract_side": -x["comm"].sum() / max(1, x["qty"].abs().sum())}), include_groups=False)
print(per.round(2).to_string())
print("  order types:", dict(collections.Counter(o["otype"]).most_common(6)))
print(f"  option round trips: net {T['pnl'].sum():,.0f}; commissions on them {T['comm'].sum():,.0f}; "
      f"before commissions {T['pnl'].sum() - T['comm'].sum():,.0f} (fifoPnlRealized is net of commissions)")
T.to_csv(sys.argv[2] if len(sys.argv) > 2 else "option_round_trips.csv", index=False)
