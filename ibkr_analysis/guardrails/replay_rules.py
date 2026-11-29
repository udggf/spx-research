"""Replay the owner's ACTUAL trades with a rule set applied cumulatively (entries unchanged; local only).
Rules (only information available at the time):
  E no adding       keep only the first entry of each position (fills within 60 s of the first)
  D same-day close  a position held past its opening trading day is closed at IBKR's close mark of that day
  F size cap        position size capped at 2x the median of the previous 20 positions (P&L scaled down)
  C SPX hours       no SPX option opened outside 09:30-16:00 New York
  A stop after loss no new position after a losing one has closed the same trading day
  B max 2 a day     at most 2 positions opened per trading day
In-sample: these rules come from this same record, so the result is an optimistic estimate; only new weeks can confirm it.
python -I replay_rules.py [fills.jsonl]"""
import collections
import json
import os
import sys
from datetime import datetime

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FILLS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("LOCALAPPDATA", ""), "TradingDecisionWorkbench", "fupan", "fills.jsonl")
rows = []
for line in open(FILLS, encoding="utf-8"):
    if not line.strip():
        continue
    f = json.loads(line)["fill"]
    if f["asset_category"] == "CASH":
        continue
    r = f["raw"]; fx = float(r.get("fxRateToBase") or 1.0)
    rows.append(dict(conid=f["conid"], kind=f["asset_category"], tk=f["underlying"] or f["symbol"],
                     t=pd.Timestamp(datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S")).tz_localize("Australia/Brisbane"),
                     tdate=str(r.get("tradeDate")), qty=float(f["quantity"]), px=float(f["price"]), mult=float(f["multiplier"] or 1),
                     fx=fx, oc=f["open_close"], pnl=float(f["fifo_pnl_realized"] or 0) * fx, comm=float(f["commission"] or 0) * fx,
                     mark=float(r.get("closePrice") or np.nan)))
d = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)

# positions with FIFO lots; lot 0 = first entry (fills within 60 s of the position's first fill)
pos, live = [], {}
for _, x in d.iterrows():
    p = live.get(x.conid)
    if p is None:
        p = live[x.conid] = dict(conid=x.conid, kind=x.kind, tk=x.tk, open_t=x.t, open_date=x.tdate, side=np.sign(x.qty),
                                 q=0.0, lots=collections.deque(), pieces=[], last_t=x.t, last_date=x.tdate)
    if np.sign(x.qty) == p["side"] and (x.oc == "O" or p["q"] == 0 or np.sign(p["q"]) == np.sign(x.qty)):
        first = (x.t - p["open_t"]).total_seconds() <= 60
        p["lots"].append(dict(q=abs(x.qty), px=x.px, mark=x.mark, tdate=x.tdate, cpu=x.comm / abs(x.qty), first=first,
                              notional=abs(x.qty * x.px * x.mult * x.fx), mult=x.mult, fx=x.fx))
        p["q"] += x.qty
    else:
        rem = abs(x.qty)
        while rem > 1e-9 and p["lots"]:
            lot = p["lots"][0]; take = min(rem, lot["q"]); sh = take / abs(x.qty)
            cf = p["side"] * (lot["mark"] - lot["px"]) * lot["mult"] * take * lot["fx"] + lot["cpu"] * take + x.comm * sh
            p["pieces"].append(dict(first=lot["first"], pnl=x.pnl * sh, cf_eod=cf, overnight=(x.tdate != lot["tdate"]),
                                    notional=lot["notional"] * take / max(lot["q"], 1e-9) if False else abs(lot["px"] * lot["mult"] * lot["fx"] * take)))
            lot["q"] -= take; rem -= take
            if lot["q"] < 1e-9:
                p["lots"].popleft()
        p["q"] += x.qty
    p["last_t"], p["last_date"] = x.t, x.tdate
    if abs(p["q"]) < 1e-9 and p["pieces"]:
        pos.append(p); del live[x.conid]
P = pd.DataFrame([dict(tk=p["tk"], kind=p["kind"], open_t=p["open_t"], open_date=p["open_date"], close_t=p["last_t"],
                       close_date=p["last_date"], pieces=p["pieces"]) for p in pos]).sort_values("open_t").reset_index(drop=True)
ny = P.open_t.dt.tz_convert("America/New_York"); mny = ny.dt.hour * 60 + ny.dt.minute
P["spx_off"] = (P.tk == "SPX") & ((mny < 570) | (mny >= 960))


def value(row, E, D):
    pcs = [x for x in row.pieces if x["first"]] if E else row.pieces
    if not pcs:
        pcs = row.pieces[:1]
    pnl = 0.0; notional = 0.0; held = False
    for x in pcs:
        notional += x["notional"]
        if D and x["overnight"] and np.isfinite(x["cf_eod"]):
            pnl += x["cf_eod"]
        else:
            pnl += x["pnl"]; held = held or x["overnight"]
    return pnl, notional, held


def replay(E=False, D=False, F=False, C=False, A=False, B=False):
    out = []; hist = []
    by_day = collections.defaultdict(list)
    for _, r in P.iterrows():
        if C and r.spx_off:
            continue
        pnl, notional, held = value(r, E, D)
        if F:
            med = np.median(hist[-20:]) if len(hist) >= 5 else None
            if med and notional > 2 * med:
                pnl *= 2 * med / notional
        hist.append(notional)
        day = r.open_date; kept = by_day[day]
        close_t = r.close_t if not (D and r.close_date != r.open_date) else pd.Timestamp.max.tz_localize("UTC")
        if A and any(k["pnl"] < 0 and k["close_t"] < r.open_t for k in kept):
            continue
        if B and len(kept) >= 2:
            continue
        kept.append(dict(pnl=pnl, close_t=close_t))
        out.append((r.open_t, pnl))
    s = pd.DataFrame(out, columns=["t", "pnl"])
    eq = s.pnl.cumsum(); dd = (eq - eq.cummax()).min()
    h1 = s[s.t < pd.Timestamp("2026-04-01", tz="Australia/Brisbane")].pnl.sum(); h2 = s.pnl.sum() - h1
    return len(s), s.pnl.sum(), 100 * (s.pnl > 0).mean(), dd, h1, h2, s


steps = [("Actual (your trades as they happened)", {}),
         ("+ no adding (first entry only)", dict(E=True)),
         ("+ close by end of the opening day", dict(E=True, D=True)),
         ("+ size cap 2x usual", dict(E=True, D=True, F=True)),
         ("+ no SPX outside US hours", dict(E=True, D=True, F=True, C=True)),
         ("+ stop for the day after a loss", dict(E=True, D=True, F=True, C=True, A=True)),
         ("+ max 2 positions a day", dict(E=True, D=True, F=True, C=True, A=True, B=True))]
print(f"{'rule set (cumulative)':40s} {'positions':>9s} {'P&L':>10s} {'win%':>5s} {'worst drawdown':>15s} {'Sep-Mar':>9s} {'Apr-Nov':>9s}")
res = {}
for name, kw in steps:
    n, tot, win, dd, h1, h2, s = replay(**kw); res[name] = s
    print(f"{name:40s} {n:9d} {tot:10,.0f} {win:5.0f} {dd:15,.0f} {h1:9,.0f} {h2:9,.0f}")
print("\nEach rule ALONE (from your actual trades):")
for key, lab in (("E", "no adding"), ("D", "close by end of day"), ("F", "size cap"), ("C", "no SPX off-hours"), ("A", "stop after loss"), ("B", "max 2 a day")):
    n, tot, win, dd, h1, h2, s = replay(**{key: True})
    print(f"  {lab:22s} positions {n:5d} | P&L {tot:10,.0f} | win {win:3.0f}% | worst drawdown {dd:10,.0f} | Sep-Mar {h1:9,.0f} | Apr-Nov {h2:9,.0f}")
full = res[steps[-1][0]]
m = full.groupby(full.t.dt.strftime("%Y-%m")).pnl.sum()
print("\nAll rules, by month:", ", ".join(f"{k} {v:+,.0f}" for k, v in m.items()))
