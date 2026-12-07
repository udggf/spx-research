"""Fable review of the real-ask check (7 Dec 2026), train2 ~/mm/crypto1s: the same trades scored on the markets' ACTUAL settlement, with fill size.
  python crypto_newrule_realask_review_v1.py      needs books_oldrule_rich_v1.json (VPS crypto_oldrule_books_rich_v1.py)"""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})" if len(r) > 5 else "-"  # noqa: E731
WK = lambda t: pd.cut(t.t0, [0, 1795305600, 1795910400, 2e9], labels=["16-22Nov", "23-29Nov", "30Nov-4Dec"])  # noqa: E731
for v in ("s1base", "v1"):
    J = pd.read_parquet(f"{D}/wf_{v}_preds.parquet", columns=["coin", "t0", "p", "up", "H60", "month"]).merge(B, on=["coin", "t0"])
    s = np.where(J.p >= .5, 1, -1); ps = np.maximum(J.p, 1 - J.p); pick = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float)  # noqa: E731
    ask = pick("ask_up", "ask_dn")
    J = J.assign(s=s, ps=ps, ask=ask, asz=pick("asz_up", "asz_dn"), w10=pick("w10_up", "w10_dn"), w50=pick("w50_up", "w50_dn"), w100=pick("w100_up", "w100_dn"),
                 win_new=((J.up == 1) == (s > 0)).astype(int), win_act=((J.up_actual == 1) == (s > 0)).astype(int), edge=ps - ask - fee(ask))
    J = J[np.isfinite(J.ask)]
    print(f"== {v}: {len(J)} windows; rebuilt new-rule outcome equals the actual settlement on {np.mean(J.up == J.up_actual):.3f}; "
          f"model side wins: new-rule {J.win_new.mean():.3f}, actual {J.win_act.mean():.3f}")
    for mg in (0.02, 0.03, 0.04, 0.05):
        t = J[J.edge >= mg]; rn = t.win_new / (t.ask + fee(t.ask)) - 1; ra = t.win_act / (t.ask + fee(t.ask)) - 1; dis = t[t.win_new != t.win_act]
        print(f" margin {mg}: n {len(t)} ask {t.ask.mean():.3f} | new-rule outcome: win {t.win_new.mean():.3f} ret {f(rn)} | ACTUAL: win {t.win_act.mean():.3f} ret {f(ra)}"
              f" | outcomes differ on {len(dis)} (new-rule wins {int(dis.win_new.sum())}, actual wins {int(dis.win_act.sum())})")
        if mg == 0.03:
            usd = t.ask * t.asz; r = lambda px: t.win_act / (px + fee(px)) - 1  # noqa: E731
            print(f"   size at best ask: median ${np.median(usd):.0f}, 25th pct ${np.percentile(usd, 25):.0f}; ACTUAL ret at the $10 fill {f(r(t.w10.fillna(t.ask + 0.05)))}, "
                  f"$50 {f(r(t.w50.fillna(t.ask + 0.05)))}, $100 {f(r(t.w100.fillna(t.ask + 0.05)))}; avg $100 fill {t.w100.mean():.3f}")
            print("   by week, ACTUAL:", {str(k): f"n {len(g)} {f(g.win_act / (g.ask + fee(g.ask)) - 1)}" for k, g in t.groupby(WK(t), observed=True)})
            print("   by coin, ACTUAL:", {k: f"n {len(g)} {f(g.win_act / (g.ask + fee(g.ask)) - 1)}" for k, g in t.groupby("coin")})
    b = pd.cut(J.edge, [-1, -0.03, 0, 0.02, 0.04, 1])
    print(" by edge bucket, ACTUAL:", {str(a): f"n {len(g)} {f(g.win_act / (g.ask + fee(g.ask)) - 1)}" for a, g in J.groupby(b, observed=True)})
