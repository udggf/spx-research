"""What lost, what worked, and exit timing, from the owner's IBKR fills (local only, aggregates only).
Exit counterfactual with real data: IBKR's closePrice on each fill = that contract's close on that trade date, so every
round trip can be compared with "same entry, exit at the close of the entry day" (mark price, not the bid).
python -I analyse_behaviour.py <fills.jsonl>"""
import collections
import json
import sys
from datetime import datetime

import numpy as np
import pandas as pd

rows = []
for l in open(sys.argv[1], encoding="utf-8"):
    if not l.strip():
        continue
    f = json.loads(l)["fill"]; r = f["raw"]
    if f["asset_category"] == "CASH":
        continue
    fx = float(r.get("fxRateToBase") or 1.0)
    rows.append(dict(kindc=f["asset_category"], tk=f["underlying"] or f["symbol"], conid=f["conid"],
                     t=pd.Timestamp(datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S")), qty=float(f["quantity"]), px=float(f["price"]),
                     mult=float(f["multiplier"] or 1), oc=f["open_close"], fx=fx, pnl=float(f["fifo_pnl_realized"] or 0) * fx,
                     comm=float(f["commission"] or 0) * fx, close=float(r.get("closePrice") or np.nan), tdate=str(r.get("tradeDate", "")),
                     code=f["codes"] or "", exp=str(f["expiry"] or "")))
d = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)

# ---- FIFO pieces with entry-day close counterfactual ----
lots = collections.defaultdict(collections.deque); P = []
for _, x in d.iterrows():
    if x.oc == "O" or (x.oc != "C" and not lots[x.conid]):
        lots[x.conid].append(dict(q=x.qty, t=x.t, px=x.px, close=x.close, tdate=x.tdate, cpu=x.comm / abs(x.qty) if x.qty else 0)); continue
    rem = abs(x.qty)
    while rem > 1e-9 and lots[x.conid]:
        lot = lots[x.conid][0]; take = min(rem, abs(lot["q"])); sh = take / abs(x.qty); side = 1 if lot["q"] > 0 else -1
        comm = lot["cpu"] * take + x.comm * sh
        cf = side * (lot["close"] - lot["px"]) * x.mult * take * x.fx + comm if np.isfinite(lot["close"]) else np.nan
        P.append(dict(tk=x.tk, kind=x.kindc, side=side, qty=take, t_in=lot["t"], t_out=x.t, same_day=(lot["tdate"] == x.tdate),
                      hold_min=(x.t - lot["t"]).total_seconds() / 60, pnl=x.pnl * sh, cf_eod=cf, expired="Ep" in x.code,
                      notional=abs(lot["px"] * x.mult * take * x.fx), conid=x.conid))
        lot["q"] -= side * take; rem -= take
        if abs(lot["q"]) < 1e-9:
            lots[x.conid].popleft()
P = pd.DataFrame(P)
P["win"] = P["pnl"] > 0


def m(v):
    return f"{'+' if v > 0 else '-' if v < 0 else ''}${abs(v):,.0f}"


print("A) WHERE THE LOSS CAME FROM (pieces)")
w, l = P[P.win], P[~P.win]
print(f"  {len(P)} pieces: {len(w)} wins total {m(w.pnl.sum())} (avg {m(w.pnl.mean())}), {len(l)} losses total {m(l.pnl.sum())} (avg {m(l.pnl.mean())})")
big = P.nsmallest(10, "pnl")
print(f"  10 biggest losing pieces: {m(big.pnl.sum())} = {100 * big.pnl.sum() / P.pnl.sum():.0f}% of the net result; tickers: "
      + ", ".join(f"{k} {m(v)}" for k, v in big.groupby('tk').pnl.sum().sort_values().items()))
print(f"  without the 10 biggest losing pieces the net would be {m(P.pnl.sum() - big.pnl.sum())}")

print("\nB) HOLDING WINNERS vs LOSERS (median minutes held)")
for tk in ["ALL", "SPX", "K200", "META", "MSFT", "BMNR", "N225M", "ORCL", "PLTR", "AAOI", "SPY"]:
    g = P if tk == "ALL" else P[P.tk == tk]
    if len(g) < 3:
        continue
    print(f"  {tk:6s} winners {g[g.win].hold_min.median():8.0f} min | losers {g[~g.win].hold_min.median():8.0f} min | "
          f"losers held to expiry {int(g[~g.win].expired.sum())}")

print("\nC) ADDING TO A LOSING POSITION (position from flat to flat; long positions; a later buy below the first buy)")
ep = []
for cid, g in d.groupby("conid"):
    pos = 0.0; buys = []; pnl = 0.0; tk = g.tk.iloc[0]
    for _, x in g.iterrows():
        if x.oc == "O" and x.qty > 0:
            buys.append(x.px)
        pos += x.qty; pnl += x.pnl
        if abs(pos) < 1e-9 and buys:
            ep.append(dict(tk=tk, n_buys=len(buys), avg_down=any(b < buys[0] * 0.98 for b in buys[1:]), pnl=pnl)); buys = []; pnl = 0.0
E = pd.DataFrame(ep)
for flag, g in E.groupby("avg_down"):
    print(f"  {'added lower' if flag else 'no adding lower':16s}: {len(g):4d} positions, net {m(g.pnl.sum())}, avg {m(g.pnl.mean())}, "
          f"win {100 * (g.pnl > 0).mean():.0f}%")

print("\nD) SIZE AFTER A LOSING DAY (notional of the next day's pieces vs the median day)")
dd = P.groupby(P.t_in.dt.date).agg(pnl=("pnl", "sum"), notional=("notional", "sum"))
nxt = dd.notional.shift(-1)
print(f"  median day notional {m(dd.notional.median())}; next day after a losing day {m(nxt[dd.pnl < 0].median())}, "
      f"after a winning day {m(nxt[dd.pnl > 0].median())}")
big_days = dd.sort_values("notional").tail(10)
print(f"  10 biggest-notional days: net {m(big_days.pnl.sum())}; all other days {m(dd.pnl.sum() - big_days.pnl.sum())}")

print("\nE) EXIT TIMING: your exit vs holding to the close of the entry day (same entry, real IBKR close mark)")
print(f"  {'ticker':7s} {'pieces':>6s} {'your exits':>11s} {'hold to EOD':>12s} {'difference':>11s} {'your exit better in':>20s}")
ok = P[P.cf_eod.notna()]
rows_e = []
for tk, g in ok.groupby("tk"):
    rows_e.append((tk, len(g), g.pnl.sum(), g.cf_eod.sum(), (g.pnl > g.cf_eod).mean()))
for tk, n, a, b, share in sorted(rows_e, key=lambda r: r[2]):
    if n >= 3:
        print(f"  {tk:7s} {n:6d} {m(a):>11s} {m(b):>12s} {m(a - b):>11s} {100 * share:18.0f}%")
tot_a, tot_b = ok.pnl.sum(), ok.cf_eod.sum()
print(f"  ALL     {len(ok):6d} {m(tot_a):>11s} {m(tot_b):>12s} {m(tot_a - tot_b):>11s} {100 * (ok.pnl > ok.cf_eod).mean():18.0f}%")
for lab, g in (("closed the same day", ok[ok.same_day]), ("held overnight or longer", ok[~ok.same_day])):
    print(f"  {lab:26s}: your exits {m(g.pnl.sum())} vs exit at the entry day's close {m(g.cf_eod.sum())} ({len(g)} pieces)")
for lab, g in (("winners", ok[ok.win]), ("losers", ok[~ok.win])):
    print(f"  your {lab:8s}: your exits {m(g.pnl.sum())} vs entry-day close {m(g.cf_eod.sum())}")

print("\nF) WHAT WORKED (pieces, by ticker x holding time)")
P["hold_b"] = pd.cut(P.hold_min, [-0.1, 15, 60, 240, 1440, 1e9], labels=["<15m", "15-60m", "1-4h", "4h-1d", ">1d"])
t = P.groupby(["tk", "hold_b"], observed=True).agg(n=("pnl", "size"), pnl=("pnl", "sum"), win=("win", "mean"))
good = t[(t.n >= 5) & (t.pnl > 0)].sort_values("pnl", ascending=False)
print(good.assign(win=lambda x: (100 * x.win).round(0), pnl=lambda x: x.pnl.round(0)).to_string())
P.to_csv("pieces_with_eod_counterfactual.csv", index=False)
