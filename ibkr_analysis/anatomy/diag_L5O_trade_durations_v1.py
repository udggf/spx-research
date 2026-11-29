"""DESCRIPTIVE: how long the L5-O v1 single-option trades lasted, when they were entered and how they turned out.
Reads v1's own trade lists (2016-2023, 30-minute decisions, 69 inputs). Usage: python -I diag_L5O_trade_durations_v1.py ~/mm
"""
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; OUT = f"{MM}/out/L5O"
P = lambda *a: print(*a, flush=True)  # noqa: E731
oos = pd.read_parquet(f"{OUT}/L5O_oos_v1.parquet", columns=["date", "minute", "spot", "k0"])
NAME = {"C0": "call, at the money", "C1": "call, 1 strike out", "C2": "call, 2 strikes out", "P0": "put, at the money", "P1": "put, 1 strike out", "P2": "put, 2 strikes out"}
OFF = {"C0": 0, "C1": 1, "C2": 2, "P0": 0, "P1": -1, "P2": -2}
EXN = {"T": "time only", "TP": "time or +50%", "SL": "time or -50%", "TPSL": "time, +50% or -50%"}
hm = lambda m: f"{int(m) // 60}:{int(m) % 60:02d}"  # noqa: E731


def tidy(f, policy):
    T = pd.read_csv(f).merge(oos, on=["date", "minute"], how="left")
    D = pd.DataFrame(dict(policy=policy, date=T.date, year=T.date.str[:4], decision_time=(T.minute + 1).map(hm), entry_time=(T.minute + 2).map(hm),
                          entry_hour=(T.minute + 2) // 60, option=T.inst.map(NAME), side=np.where(T.inst.str[0] == "C", "call", "put"),
                          strike=T.k0 + T.inst.map(OFF), spy_at_decision=T.spot.round(2), planned_hold_min=T.hold, exit_rule=T.exit.map(EXN),
                          minutes_held=T.minutes, exit_time=(T.minute + 2 + T.minutes).map(hm), premium_paid_usd=(T.risk * 100).round(0),
                          return_pct=(T.r * 100).round(1), result_usd=(T.r * T.risk * 100).round(2)))
    if "why" in T:
        D["why_closed"] = T.why
    return D


A = tidy(f"{OUT}/L5O_trades_singles_policyA_v1.csv", "A: held to its own exit")
B = tidy(f"{OUT}/L5O_trades_singles_policyB_v1.csv", "B: can change its mind")
ALL = pd.concat([A, B], ignore_index=True)
ALL.to_csv(f"{OUT}/L5O_single_option_trades_readable_v1.csv", index=False)


def summ(g):
    return pd.Series(dict(trades=len(g), median_min=g.minutes_held.median(), mean_min=round(g.minutes_held.mean(), 1), winners_pct=round((g.result_usd > 0).mean() * 100, 1),
                          mean_return_pct=round(g.return_pct.mean(), 1), median_return_pct=round(g.return_pct.median(), 1), usd_per_trade=round(g.result_usd.mean(), 2),
                          total_usd=round(g.result_usd.sum(), 0), mean_premium_usd=round(g.premium_paid_usd.mean(), 0)))


pd.set_option("display.width", 250)
for nm, D in (("POLICY A (held to its own exit)", A), ("POLICY B (can change its mind)", B)):
    P(f"\n================ {nm}: {len(D)} single-option trades, {D.date.nunique()} days")
    P(summ(D).to_frame().T.to_string(index=False))
    P(f"minutes held: 10th pct {D.minutes_held.quantile(0.1):.0f}, 25th {D.minutes_held.quantile(0.25):.0f}, median {D.minutes_held.median():.0f}, 75th {D.minutes_held.quantile(0.75):.0f}, "
      f"90th {D.minutes_held.quantile(0.9):.0f}, longest {D.minutes_held.max():.0f}; winners median {D[D.result_usd > 0].minutes_held.median():.0f}, losers median {D[D.result_usd <= 0].minutes_held.median():.0f}")
    P("\nby option"); P(D.groupby("option").apply(summ).to_string())
    P("\nby entry hour (New York)"); P(D.groupby("entry_hour").apply(summ).to_string())
    P("\nby planned hold"); P(D.groupby("planned_hold_min").apply(summ).to_string())
    P("\nby exit rule"); P(D.groupby("exit_rule").apply(summ).to_string())
    P("\nby year"); P(D.groupby("year").apply(summ).to_string())
    if "why_closed" in D:
        P("\nby reason closed"); P(D.groupby("why_closed").apply(summ).to_string())
    cols = ["date", "entry_time", "option", "strike", "premium_paid_usd", "minutes_held", "exit_time", "return_pct", "result_usd"]
    P("\n5 best"); P(D.sort_values("result_usd", ascending=False).head(5)[cols].to_string(index=False))
    P("\n5 worst"); P(D.sort_values("result_usd").head(5)[cols].to_string(index=False))
    P("\nlast 10 trades in the data"); P(D.sort_values(["date", "entry_time"]).tail(10)[cols].to_string(index=False))
    P("\n12 picked at random (seed 3)"); P(D.sample(12, random_state=3).sort_values(["date", "entry_time"])[cols].to_string(index=False))
P("\nwritten", f"{OUT}/L5O_single_option_trades_readable_v1.csv", len(ALL), "rows")
