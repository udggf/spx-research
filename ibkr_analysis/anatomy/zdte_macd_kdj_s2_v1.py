"""0DTE MACD (5m) + KDJ (1m) pullback rule, stage 2: real 0DTE option quotes (PREREG_2026-11-24_0dte-macd-kdj_v1.md).
train2:  ~/mm/venv/bin/python -I zdte_macd_kdj_s2_v1.py <dir with s1_signals_v1.csv + s1_controls_v1.csv> <minute panel parquet> <opra_0dte dir>
Writes s2_result_v1.json and s2_trades_v1.csv next to the inputs; stdout is the run log.
Times: underlying bar j starts 9:30+j and closes 9:31+j; a decision at that close fills at the quote row stamped
9:32+j (ts_recv = END of the minute), i.e. one minute after the decision.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

IND, PAN, OPRA = sys.argv[1], sys.argv[2], sys.argv[3]
P = lambda *a: print(*a, flush=True)  # noqa: E731
COST = 0.0065                                                     # $0.65 a contract each side, per share
SIG = pd.read_csv(os.path.join(IND, "s1_signals_v1.csv")); CTL = pd.read_csv(os.path.join(IND, "s1_controls_v1.csv"))
CTL = CTL[CTL.control == "C-filter"]
PANEL = pd.read_parquet(PAN, columns=["d", "m", "close"]); PANEL["d"] = PANEL.d.astype(str)
SPOT = {(d, m): c for d, m, c in zip(PANEL.d, PANEL.m, PANEL.close)}
days = sorted(set(f[:10] for f in os.listdir(OPRA) if f.endswith(".parquet")))
SIG = SIG[SIG.date.isin(days)]; CTL = CTL[CTL.date.isin(days)]
P(f"option days {len(days)} ({days[0]} .. {days[-1]}); signals on them {len(SIG)}, C-filter controls {len(CTL)}")


def load_day(day):
    Q = pd.read_parquet(os.path.join(OPRA, f"{day}.parquet"), columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index()
    t = Q["ts_recv"].dt.tz_convert("America/New_York"); Q["q"] = t.dt.hour * 60 + t.dt.minute
    s = Q.symbol.str.strip(); Q["right"] = s.str[-9]; Q["k"] = s.str[-8:].astype(int) / 1000
    out = {}
    for (r, k), g in Q.groupby(["right", "k"]):
        g = g.drop_duplicates("q", keep="last").set_index("q")
        out[(r, k)] = (g.bid_px_00.astype(float), g.ask_px_00.astype(float))
    return out


def trade(book, day, side, je, jx_u):
    """one option trade; returns dict or (None, reason)."""
    spot = SPOT.get((day, 570 + je))
    if spot is None:
        return None, "no_spot"
    right = "C" if side > 0 else "P"; ks = sorted(k for r, k in book if r == right)
    cand = [k for k in ks if k <= spot] if side > 0 else [k for k in ks if k >= spot]
    if not cand:
        return None, "no_strike"
    k = max(cand) if side > 0 else min(cand); bid, ask = book[(right, k)]
    qe = 570 + je + 2
    if qe not in ask.index or not (ask[qe] > 0) or not (bid[qe] >= 0) or ask[qe] < bid[qe]:
        return None, "no_entry_quote"
    a = float(ask[qe]); qdec_u = 570 + jx_u + 1; how = "underlying"
    qdec = qdec_u
    for q in bid.index[(bid.index > qe) & (bid.index <= qdec_u)]:
        if bid[q] >= 1.25 * a:
            qdec, how = int(q), "option_+25%"; break
    qx = qdec + 1
    if qx in bid.index:
        b, fb = float(bid[qx]), "exact"
    elif qx + 1 in bid.index:
        b, fb = float(bid[qx + 1]), "next_minute"
    else:
        prev = bid[bid.index <= qx]
        if not len(prev):
            return None, "no_exit_quote"
        b, fb = float(prev.iloc[-1]), "last_seen"
    return dict(date=day, side=side, strike=k, spot=spot, j_entry=je, q_entry=qe, ask=a, exit_how=how, q_exit=qx, bid=b, fill=fb,
                ret=(b - a - 2 * COST) / a, busy_j=qdec - 571), None


PER = (("P1 2016-2019", "2016", "2019"), ("P2 2020-2023", "2020", "2023"))
RES, ROWS = {}, []
variants = list(dict.fromkeys(SIG.variant))
by_day_sig = {d: g for d, g in SIG.groupby("date")}; by_day_ctl = {d: g for d, g in CTL.groupby("date")}
skips = {v: {} for v in variants}; trades = {v: [] for v in variants}; ctl_tr = {v: [] for v in variants}
for n_, day in enumerate(days):
    if day not in by_day_sig and day not in by_day_ctl:
        continue
    book = load_day(day)
    for v in variants:
        g = by_day_sig.get(day)
        if g is not None:
            busy = -1
            for r in g[g.variant == v].sort_values("j_entry").itertuples():
                if r.j_entry <= busy:
                    continue
                t, why = trade(book, day, r.side, r.j_entry, r.j_exit)
                if t is None:
                    skips[v][why] = skips[v].get(why, 0) + 1; continue
                t["variant"] = v; t["u_reason"] = r.reason; trades[v].append(t); busy = t["busy_j"]
        c = by_day_ctl.get(day)
        if c is not None:
            for r in c[c.variant == v].itertuples():
                t, _ = trade(book, day, r.side, r.j_entry, r.j_exit)
                if t is not None:
                    ctl_tr[v].append(t)
    if n_ % 200 == 0:
        P(f"   ... {day}")
for v in variants:
    T = pd.DataFrame(trades[v]); CF = pd.DataFrame(ctl_tr[v]); T["yr"] = T.date.str[:4]; CF["yr"] = CF.date.str[:4]
    ROWS.append(T)
    out = dict(trades=len(T), skipped=skips[v], fills=T.fill.value_counts().to_dict(), exit_how=T.exit_how.value_counts().to_dict())
    P(f"\n{v}: trades {len(T)} | skipped {skips[v]} | exit fills {out['fills']} | exits {out['exit_how']}")
    ok = True
    for nm, a, b in PER:
        t = T[(T.yr >= a) & (T.yr <= b)]; cf = CF[(CF.yr >= a) & (CF.yr <= b)]
        eq = 10000.0
        for rr, ask in zip(t.ret, t.ask):
            nc = int(0.10 * eq // (ask * 100))
            eq += nc * 100 * ask * rr
        r = dict(n=len(t), mean=round(float(t.ret.mean() * 100), 2), median=round(float(t.ret.median() * 100), 2), win=round(float((t.ret > 0).mean() * 100), 1),
                 call_mean=round(float(t[t.side > 0].ret.mean() * 100), 2), put_mean=round(float(t[t.side < 0].ret.mean() * 100), 2),
                 avg_ask=round(float(t.ask.mean()), 2), cf_mean=round(float(cf.ret.mean() * 100), 2), acct_10k_end=round(eq, 0))
        ok &= r["mean"] > 0 and r["n"] >= 30; out[nm] = r
        P(f"   {nm}: trades {r['n']:4d} | mean on premium {r['mean']:+6.2f}% (median {r['median']:+6.2f}%, calls {r['call_mean']:+6.2f}, puts {r['put_mean']:+6.2f}) | win {r['win']:4.1f}%"
          f" | avg ask ${r['avg_ask']:.2f} | C-filter {r['cf_mean']:+6.2f}% | $10k at 10%/trade -> ${r['acct_10k_end']:,.0f}")
    tot = T.ret.sum(); w2 = T.ret.sum() - T.ret.nlargest(2).sum()
    out.update(sum_ret=round(float(tot), 3), sum_without_best2=round(float(w2), 3), MONEY_PASS=bool(ok and w2 > 0))
    P(f"   READING: mean > 0 with >= 30 trades in P1 and P2: {ok} | total without 2 best trades {w2:+.2f} (premium units) -> MONEY PASS: {out['MONEY_PASS']}")
    RES[v] = out
json.dump(RES, open(os.path.join(IND, "s2_result_v1.json"), "w"), indent=1)
pd.concat(ROWS).to_csv(os.path.join(IND, "s2_trades_v1.csv"), index=False)
P("\ndone")
