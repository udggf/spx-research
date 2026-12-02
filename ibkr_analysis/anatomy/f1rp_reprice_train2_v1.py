#!/usr/bin/env python3
"""PREREG F1-RP (`f1rp_reprice_train2_v1.py`): re-price a random 30 of the 118 older dip-call trades from the raw quotes.
Written from the rule as the log states it; the 0DTE session's script was not read. Read-only on its stores."""
import json, os
import numpy as np
import pandas as pd

C = os.path.expanduser("~/mm/conf_v1"); HERE = os.path.dirname(os.path.abspath(__file__)); FEE = 1.40 / 100.0
rows = []
for tag in ("c30", "c47"):
    d = pd.read_csv("%s/%s/cycle%s_sessions_v1.csv" % (C, tag, tag[1:]))
    s = d[d["tg"].notna() & d["r1601"].notna()].copy(); s["src"] = tag; rows.append(s)
S = pd.concat(rows, ignore_index=True).sort_values("date").reset_index(drop=True)
assert len(S) == 118, len(S)
pick = np.sort(np.random.default_rng(20261202).choice(len(S), 30, replace=False)); P = S.iloc[pick].reset_index(drop=True)


def quotes(tag, day, hh, mm):
    """Quotes of one day stamped hh:mm New York, with the option symbol parsed."""
    p = "%s/%s/quotes/%s.parquet" % (C, tag, day)
    if not os.path.exists(p): return None
    q = pd.read_parquet(p, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
    t = q["ts_recv"].dt.tz_convert("America/New_York"); q = q[(t.dt.hour == hh) & (t.dt.minute == mm)].copy()
    sym = q["symbol"].str.strip(); body = sym.str[-15:]
    q["exp"] = "20" + body.str[0:2] + "-" + body.str[2:4] + "-" + body.str[4:6]; q["cp"] = body.str[6]; q["K"] = body.str[7:].astype(float) / 1000.0
    return q.drop_duplicates(["exp", "cp", "K"], keep="last")


def price(tag, day, x, K_given=None):
    q = quotes(tag, day, 16, 1)
    if q is None or not len(q): return {"err": "no 16:01 quotes on the signal day"}
    exps = sorted(e for e in q["exp"].unique() if e > day)
    if not exps: return {"err": "no expiry after the signal day"}
    e = exps[0]; qe = q[q["exp"] == e]
    c = qe[qe["cp"] == "C"].set_index("K"); p = qe[qe["cp"] == "P"].set_index("K")
    both = c.join(p, lsuffix="_c", rsuffix="_p", how="inner")
    both = both[(both["ask_px_00_c"] > 0) & (both["ask_px_00_p"] > 0) & both["bid_px_00_c"].notna() & both["bid_px_00_p"].notna()]
    if not len(both): return {"err": "no strike with a call and a put at 16:01"}
    gap = ((both["bid_px_00_c"] + both["ask_px_00_c"]) / 2 - (both["bid_px_00_p"] + both["ask_px_00_p"]) / 2).abs()
    K = float(gap.idxmin()) if K_given is None else float(K_given)
    if K not in c.index: return {"err": "strike %.1f has no call at 16:01" % K, "exp": e}
    ask = float(c.loc[K, "ask_px_00"])
    if not (ask > 0): return {"err": "no ask", "exp": e, "K": K}
    qx = quotes(tag, x, 15, 55)
    if qx is None: return {"err": "no file for the next session", "exp": e, "K": K}
    hit = qx[(qx["exp"] == e) & (qx["cp"] == "C") & (qx["K"] == K)]
    bid = float(hit["bid_px_00"].iloc[0]) if len(hit) and np.isfinite(hit["bid_px_00"].iloc[0]) else 0.0
    return {"exp": e, "K": K, "ask": ask, "exit_bid": bid, "ret": 100.0 * (bid - ask - FEE) / ask, "strikes_with_both": int(len(both)), "exit_quote_found": bool(len(hit))}


out = []; print("%-10s %-4s | theirs: K, ask, exit bid, return | mine (own strike): K, ask, exit bid, return | on their strike: return | verdict" % ("date", "src"))
for _, r in P.iterrows():
    a = price(r["src"], r["date"], r["x"]); b = price(r["src"], r["date"], r["x"], K_given=r["r1601_K"]) if ("K" not in a or abs(a.get("K", -1) - r["r1601_K"]) > 1e-6) else a
    theirs = float(r["r1601"]); d1 = (a["ret"] - theirs) if "ret" in a else np.nan; d2 = (b["ret"] - theirs) if "ret" in b else np.nan
    v = "MATCH" if np.isfinite(d2) and abs(d2) <= 0.5 else "DIFFERENT"
    out.append({"date": r["date"], "src": r["src"], "next_session": r["x"], "their_K": float(r["r1601_K"]), "their_ask": float(r["r1601_prem"]), "their_exit_bid": float(r["r1601_exit_bid"]), "their_ret": round(theirs, 2),
                "mine": a, "on_their_strike": b, "diff_own_strike": None if not np.isfinite(d1) else round(float(d1), 2), "diff_their_strike": None if not np.isfinite(d2) else round(float(d2), 2), "same_strike": bool("K" in a and abs(a["K"] - r["r1601_K"]) < 1e-6), "verdict": v})
    print("%-10s %-4s | %6.1f %6.2f %6.2f %8.2f | %s %s %s %s | %s | %s" % (r["date"], r["src"], r["r1601_K"], r["r1601_prem"], r["r1601_exit_bid"], theirs,
          a.get("K"), a.get("ask"), a.get("exit_bid"), None if "ret" not in a else round(a["ret"], 2), None if "ret" not in b else round(b["ret"], 2), v + ("" if "err" not in b else " (" + b["err"] + ")")), flush=True)
m = sum(o["verdict"] == "MATCH" for o in out); d2 = np.array([o["diff_their_strike"] for o in out if o["diff_their_strike"] is not None]); same = sum(o["same_strike"] for o in out)
mine = np.array([o["mine"]["ret"] for o in out if "ret" in o["mine"]]); th = np.array([o["their_ret"] for o in out])
summ = {"drawn": 30, "match_on_their_strike": int(m), "mean_diff_on_their_strike": round(float(d2.mean()), 3) if len(d2) else None, "largest_abs_diff": round(float(np.abs(d2).max()), 3) if len(d2) else None,
        "same_strike_chosen": int(same), "mean_return_theirs": round(float(th.mean()), 2), "mean_return_my_own_strike": round(float(mine.mean()), 2) if len(mine) else None, "priced_with_own_strike": int(len(mine)),
        "confirmed": bool(m >= 28 and len(d2) and abs(d2.mean()) <= 1.0)}
print("\nSUMMARY %s" % summ)
json.dump({"summary": summ, "trades": out}, open(os.path.join(HERE, "f1rp_results_v1.json"), "w"), indent=1, default=str)
print("F1RP_END", flush=True)
