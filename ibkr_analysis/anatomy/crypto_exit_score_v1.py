"""PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md, step 3 (train2 ~/mm/crypto1s): nine exit rules on the 574 either-model trades, minute prices."""
import json
import numpy as np
import pandas as pd

fee = lambda p: 0.07 * p * (1 - p)  # noqa: E731
T = json.load(open("/home/replay/mm/crypto1s/exit_paths_v1.json")); rows = []
for r in T:
    m = {}
    for dt, p in (r["path"] or []):
        k = int(dt // 60)
        if 1 <= k <= 14: m[k] = p          # last print of the minute
    rows.append(dict(coin=r["coin"], t0=r["t0"], ask=r["ask"], win=r["win"], by=r["by"], path=m if len(m) >= 10 else None, npts=len(m)))
print("trades", len(rows), "held in every rule (history missing or under 10 minutes):", sum(r["path"] is None for r in rows), "| median minutes with a price", int(np.median([r["npts"] for r in rows])))
fin = [(r["path"][max(r["path"])], r["win"]) for r in rows if r["path"]]; print("check, last minute price against settlement: winners mean %.2f, losers mean %.2f" % (np.mean([p for p, w in fin if w]), np.mean([p for p, w in fin if not w])))
RULES = {"HOLD": {}, "TP80": dict(tp=.80), "TP85": dict(tp=.85), "TP90": dict(tp=.90), "TP95": dict(tp=.95), "LTP90": dict(tp=.90, frm=10), "LTP95": dict(tp=.95, frm=10),
         "SL30": dict(sl=.30), "SL20": dict(sl=.20), "TP90+SL20": dict(tp=.90, sl=.20)}


def ret(r, tp=None, sl=None, frm=1, adj=0.02):
    cost = r["ask"] + fee(r["ask"])
    if r["path"] is not None:
        for k in sorted(r["path"]):
            p = r["path"][k]
            if (tp is not None and k >= frm and p >= tp) or (sl is not None and p <= sl):
                q = max(p - adj, 0.0); return (q - fee(q)) / cost - 1, k
    return r["win"] / cost - 1, None


def stats(name, adj=0.02):
    x = [ret(r, adj=adj, **RULES[name]) for r in rows]; D = pd.DataFrame(rows).assign(ret=[a for a, _ in x], ex=[b for _, b in x])
    days = np.arange(D.t0.min() // 86400, D.t0.max() // 86400 + 1); d = D.groupby(D.t0 // 86400).ret.sum().reindex(days, fill_value=0.0)
    pw = D.groupby("t0").ret.sum().sort_index(); cum = np.r_[0, pw.cumsum().values]; dd = float((np.maximum.accumulate(cum) - cum).max())
    wk = D.groupby(pd.cut(D.t0, [0, 1795305600, 1795910400, 2e9], labels=["w1", "w2", "w3"]), observed=True).ret.sum()
    return dict(name=name, n_exit=int(D.ex.notna().sum()), total=float(D.ret.sum()), sharpe=float(d.mean() / d.std() * np.sqrt(365)), drop=dd, worst_day=float(d.min()), wk=wk.round(1).tolist(), winrate=float((D.ret > 0).mean()), d=d, D=D)


H = stats("HOLD"); print(f"HOLD: total {H['total']:+.1f} Sharpe {H['sharpe']:.1f} worst drop {H['drop']:.1f} worst day {H['worst_day']:+.1f} weeks {H['wk']} share of trades ending in profit {H['winrate']:.3f}")
for nm in list(RULES)[1:]:
    s = stats(nm); s4 = stats(nm, adj=0.04); wkbetter = sum(a > b for a, b in zip(s["wk"], H["wk"]))
    q = s["sharpe"] >= H["sharpe"] + 1.0 and s["total"] >= 0.9 * H["total"] and wkbetter >= 2 and s4["sharpe"] > H["sharpe"]
    print(f"{nm}: exits {s['n_exit']} | total {s['total']:+.1f} ({100 * s['total'] / H['total']:.0f}% of HOLD) | Sharpe {s['sharpe']:.1f} | worst drop {s['drop']:.1f} | worst day {s['worst_day']:+.1f} | weeks {s['wk']} (better in {wkbetter}/3) | profit on {s['winrate']:.3f} | at 4c under: total {s4['total']:+.1f} Sharpe {s4['sharpe']:.1f} | {'QUALIFIES' if q else 'no'}")
# what the exits did to trades, for the two families' middle rules
for nm in ("TP90", "SL20"):
    s = stats(nm)["D"]; e = s[s.ex.notna()]; hold = e.win / (e.ask + fee(e.ask)) - 1
    print(f"{nm}: of {len(e)} exited trades, {int(e.win.sum())} would have won and {int((1 - e.win).sum())} lost if held; exit return mean {e.ret.mean():+.3f} against held {hold.mean():+.3f}; median exit minute {int(e.ex.median())}")
