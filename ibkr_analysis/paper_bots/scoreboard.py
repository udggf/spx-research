"""Scoreboard for the SPX v3 paper books (local). python scoreboard.py -> prints and writes scoreboard.md"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "trades.csv")
if not os.path.exists(T):
    print("no paper trades yet"); raise SystemExit
D = pd.read_csv(T); D["month"] = D.date.str[:7]
NAMES = {"A": "v3 as written", "B": "looser V1 (band + RSI)", "C": "v3, no take-profit", "D": "1-minute style", "R": "random control"}
rows = []
for b, g in D.groupby("book"):
    rows.append(dict(book=f"{b} {NAMES.get(b, '')}", trades=len(g), winners=f"{(g.pnl_usd > 0).mean() * 100:.0f}%", avg_bid=f"{g.ret_bid_pct.mean():+.1f}%",
                     avg_mid=f"{g.ret_mid_pct.mean():+.1f}%", total_usd=f"{g.pnl_usd.sum():+,.0f}",
                     months_positive=f"{int((g.groupby('month').pnl_usd.sum() > 0).sum())}/{g.month.nunique()}", exits=g.reason.value_counts().to_dict()))
S = pd.DataFrame(rows); txt = S.to_markdown(index=False) if hasattr(S, "to_markdown") else S.to_string(index=False)
out = (f"# SPX v3 paper books - scoreboard ({D.date.min()} to {D.date.max()})\n\n1 contract each; ask in / bid out (avg_mid = at mid prices).\n"
       f"Review rule (PREREG): at >= 40 trades in book A or 28 Feb 2027; a book works only if avg at bid > 0, >= 5 points above R, and positive in >= 2 months.\n\n" + txt + "\n")
open(os.path.join(HERE, "scoreboard.md"), "w", encoding="utf-8").write(out); print(out)
