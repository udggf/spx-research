"""DESCRIPTIVE (24 Nov 2026, owner: "we will keep finding new playbooks to cater for different situations"):
which market situations does Playbook B cover, and which have no playbook? Daily data 2016-01-04 .. 2026-07-09 (all of it has been seen).

A situation is known at the previous close: SPY above or below its 200-day average, and the VIX's rank in its past 252 days
(low / middle / high third). Usage: python -I diag_playbook_coverage_v1.py
"""
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
S = pd.read_csv("ext/spy_daily.csv"); S["date"] = S.date.astype(str).str[:10]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
S = S.merge(V[["date", "CLOSE"]].rename(columns={"CLOSE": "vix"}), on="date", how="left"); S["vix"] = S.vix.ffill()
S["sma200"] = S.close.rolling(200).mean()
S["above"] = (S.close > S.sma200).shift(1)                                   # known at the previous close
S["vix_rank"] = S.vix.rolling(252).apply(lambda x: (x <= x[-1]).mean(), raw=True).shift(1)
S["cc"] = (S.close / S.close.shift(1) - 1) * 100; S["oc"] = (S.close / S.open - 1) * 100; S["rng"] = (S.high - S.low) / S.open * 100
S["ret5_prev"] = (S.close.shift(1) / S.close.shift(6) - 1) * 100
D = S[(S.date >= "2016-01-04") & (S.date <= "2026-07-09")].copy()
D["trend"] = np.where(D.above.astype(bool), "above the 200-day average", "below the 200-day average")
D["vol"] = pd.cut(D.vix_rank, [-0.01, 1 / 3, 2 / 3, 1.01], labels=["VIX low third", "VIX middle third", "VIX high third"]).astype(str)
D["situation"] = D.trend + ", " + D.vol

# Playbook B trades: 2016-23 (BASE), lockbox, Massive
b1 = pd.read_csv("playbook_B_blotter_unit_v1.csv")
print("configs in the 2016-23 blotter:", b1.config.value_counts().to_dict())
b1 = b1[b1.config.astype(str).str.startswith("BASE (")]                      # the base rule only (the others are filtered variants)
b2 = pd.read_csv("lockbox_BE_out_v1/lockbox_B_base_trades_v1.csv"); b3 = pd.read_csv("massive_BE_out_v1/B_base_trades_v1.csv")
B = pd.concat([b1[["entry_date", "exit_date", "raw_ret", "hold_days"]], b2[["entry_date", "exit_date", "raw_ret", "hold_days"]], b3[["entry_date", "exit_date", "raw_ret", "hold_days"]]], ignore_index=True)
B["entry_date"] = B.entry_date.astype(str).str[:10]; B["exit_date"] = B.exit_date.astype(str).str[:10]
dates = D.date.values; idx = {d: i for i, d in enumerate(dates)}
held = np.zeros(len(D), bool); sit_entry = []
for r in B.itertuples(index=False):
    i0 = idx.get(r.entry_date); i1 = idx.get(r.exit_date)
    if i0 is None or i1 is None:
        sit_entry.append(None); continue
    held[i0 + 1:i1 + 1] = True                                               # bought at the close of the entry day, held through the exit day
    sit_entry.append(D.situation.values[min(i0 + 1, len(D) - 1)])            # the situation of the first day held
B["situation"] = sit_entry; D["held_B"] = held
print(f"\nPlaybook B trades 2016-03 .. 2026-07: {len(B)} ({B.situation.notna().sum()} matched); days held {int(held.sum())} of {len(D)} ({held.mean():.3f})")

g = D.groupby("situation")
T = pd.DataFrame(dict(days=g.size(), share_of_days=(g.size() / len(D)).round(3), close_to_close_pct=g.cc.mean().round(3), up_days=g.cc.apply(lambda x: (x > 0).mean()).round(3),
                      open_to_close_pct=g.oc.mean().round(3), typical_day_range_pct=g.rng.median().round(2), big_days_share=g.oc.apply(lambda x: (x.abs() >= 0.95).mean()).round(3),
                      days_B_holds=g.held_B.sum().astype(int), B_share_of_days=g.held_B.mean().round(3)))
bt = B.dropna(subset=["situation"]).groupby("situation").raw_ret.agg(["count", "mean", "sum"])
T["B_trades"] = bt["count"].reindex(T.index).fillna(0).astype(int); T["B_mean_pct_a_trade"] = (bt["mean"].reindex(T.index) * 100).round(2); T["B_total_pct"] = (bt["sum"].reindex(T.index) * 100).round(1)
order = [f"{a}, {v}" for a in ("above the 200-day average", "below the 200-day average") for v in ("VIX low third", "VIX middle third", "VIX high third")]
print("\nSITUATIONS (known at the previous close), 2016-01-04 .. 2026-07-09:")
print(T.reindex(order).to_string())
print(f"\nall days: {len(D)}; close to close {D.cc.mean():.3f}% a day, up on {float((D.cc > 0).mean()):.3f}; overnight (prev close to open) {((D.open / D.close.shift(1) - 1) * 100).mean():.3f}%, intraday {D.oc.mean():.3f}%")
# inside the largest uncovered situations: what does a recent dip or a recent rally do next?
D["recent"] = pd.cut(D.ret5_prev, [-99, -2, -0.5, 0.5, 2, 99], labels=["fell over 2% in 5 days", "fell 0.5-2%", "flat", "rose 0.5-2%", "rose over 2%"]).astype(str)
print("\nNEXT-DAY close-to-close return (%) by situation and the previous 5 days (count in brackets):")
pv = D.pivot_table(index="situation", columns="recent", values="cc", aggfunc="mean").reindex(order)[["fell over 2% in 5 days", "fell 0.5-2%", "flat", "rose 0.5-2%", "rose over 2%"]].round(2)
cn = D.pivot_table(index="situation", columns="recent", values="cc", aggfunc="size").reindex(order)[pv.columns].fillna(0).astype(int)
print((pv.astype(str) + " (" + cn.astype(str) + ")").to_string())
by = D.groupby(D.date.str[:4]).apply(lambda x: pd.Series(dict(days=len(x), below_200=round(float((~x.above.astype(bool)).mean()), 2), B_days=int(x.held_B.sum()))))
print("\nby year:"); print(by.T.to_string())
