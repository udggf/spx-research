"""How often did the frozen tree (A16 arm T) lean the same way as the owner's own trades? A DESCRIPTION, not a test (2 Dec 2026,
owner: "Yes, let's please do that"). LOCAL ONLY; prints aggregates only (no account id, no dollar figure).
  - His trades: moomoo SPX / SPXW / SPY option round trips (side = call or put, open time, New York), with the calm / emotional
    markers of PREREG_2026-12-02_owner-fill-cost_v1.md (section 4 and 6b), unchanged.
  - The tree: its preferred side at the last 5-minute decision at or before his entry (09:45-15:40), and its own paper trades,
    exported from the stored A16 prediction files (`exit_style_data/t_sides_2024_2026.parquet`, `t_trades_2024_2026.parquet`).
py -3.14 -I -X utf8 owner_vs_tree_sides_v1.py > owner_vs_tree_sides_v1.out"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from moomoo_trips import split_trips  # noqa: E402

UNIT2 = 2 * 2305.0
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv"))
D = D[D.code.astype(str).str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+$")].copy()
D["t"] = pd.to_datetime(D.create_time, format="mixed"); D = D.sort_values("t", kind="stable").reset_index(drop=True); D["contract"] = D.code.astype(str)
D = split_trips(D); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
rows = []
for code, g in D.groupby("code", sort=False):
    if g.sgn.iloc[0] != 1 or abs((g.sgn * g.qty).sum()) > 1e-9: continue
    cp = g.contract.iloc[0].split("US.")[1].rstrip("0123456789")[-1]
    rows.append(dict(date=g.t.iloc[0].strftime("%Y-%m-%d"), open=g.t.iloc[0], close=g.t.iloc[-1], side=1 if cp == "C" else -1,
                     cost=float((g.qty * g.price * 100)[g.sgn > 0].sum()), pnl=float(-(g.sgn * g.qty * g.price * 100).sum())))
T = pd.DataFrame(rows).sort_values("open").reset_index(drop=True)
T["hold"] = (T.close - T.open).dt.total_seconds() / 60.0; T["oversize"] = T.cost > UNIT2; T["long"] = T.hold > 30.0; T["third"] = False; T["chase"] = False
for d, g in T.groupby("date"):
    for i in g.index:
        done = g[g.close <= T.at[i, "open"]].sort_values("close"); nth = int((g.open < T.at[i, "open"]).sum()) + 1
        if nth >= 3 and len(done) >= 2 and (done.pnl.iloc[-2:] < 0).all(): T.at[i, "third"] = True
        if len(done) and ((done.pnl < 0) & ((T.at[i, "open"] - done.close).dt.total_seconds() <= 300)).any(): T.at[i, "chase"] = True
T["emotional"] = T.oversize | T.long | T.third | T.chase
T["date_int"] = T.date.str.replace("-", "").astype(int); T["m"] = T.open.dt.hour * 60 + T.open.dt.minute
T["tm"] = (T.m // 5) * 5                                   # the last 5-minute decision at or before his entry
T["won"] = T.pnl > 0

R = pd.read_parquet(os.path.join(HERE, "exit_style_data", "t_sides_2024_2026.parquet")); P = pd.read_parquet(os.path.join(HERE, "exit_style_data", "t_trades_2024_2026.parquet"))
for _f in (T, R, P):
    for _c in ("date_int", "tm"):
        if _c in _f: _f[_c] = _f[_c].astype(np.int64)
J = T.merge(R, on=["date_int", "tm"], how="inner")
print("his round trips %d on %d days (%s to %s) | matched to a tree decision (09:45-15:40, days the tree was scored): %d on %d days" % (
    len(T), T.date.nunique(), T.date.min(), T.date.max(), len(J), J.date.nunique()))
print("call share: his matched trades %.1f%% | the tree's preference at those moments %.1f%% | the tree over all its decisions %.1f%%" % (
    100 * (J.side > 0).mean(), 100 * (J.pref_side > 0).mean(), 100 * (R.pref_side > 0).mean()))


def line(name, g):
    if len(g) < 20:
        print("  %-46s trades %4d (too few)" % (name, len(g))); return
    a = float((g.side == g.pref_side).mean()); pc, tc = float((g.side > 0).mean()), float((g.pref_side > 0).mean())
    chance = pc * tc + (1 - pc) * (1 - tc); se = (a * (1 - a) / len(g)) ** 0.5
    # one vote a day, so a day with many trades does not count many times
    dd = g.assign(ag=(g.side == g.pref_side).astype(float)).groupby("date").ag.mean(); sed = float(dd.std(ddof=1) / len(dd) ** 0.5) if len(dd) > 1 else float("nan")
    print("  %-46s trades %4d, days %3d | same side %5.1f%% (by chance %5.1f%%; +/- %.1f) | by day %5.1f%% (+/- %.1f)" % (name, len(g), len(dd), 100 * a, 100 * chance, 100 * se, 100 * float(dd.mean()), 100 * sed))


print("\nSame side = his option (call / put) matches the side the tree preferred at that moment")
line("all matched trades", J); line("calm", J[~J.emotional]); line("emotional", J[J.emotional])
line("his winners", J[J.won]); line("his losers", J[~J.won])
line("tree preference strong (top fifth of its month)", J[J.score_rank >= 0.8]); line("tree preference weak (bottom half)", J[J.score_rank < 0.5])
line("his first trade of the day", J.sort_values("open").groupby("date").head(1))
# does his result differ when the tree agreed? (percent of premium, so no dollar figure is shown)
J["ret"] = J.pnl / J.cost * 100
for nm, g in (("tree agreed", J[J.side == J.pref_side]), ("tree disagreed", J[J.side != J.pref_side])):
    c = g[~g.emotional]
    print("  his result when the %-15s all: %4d trades, winners %4.1f%%, median return %+5.1f%% of premium | calm only: %4d trades, winners %4.1f%%, median %+5.1f%%" % (
        nm + ":", len(g), 100 * g.won.mean(), g.ret.median(), len(c), 100 * c.won.mean() if len(c) else float("nan"), c.ret.median() if len(c) else float("nan")))
# overlap with the tree's own paper trades
P["k"] = 1; ov = T.merge(P, on="date_int", suffixes=("", "_tree")); ov = ov[(ov.m >= ov.ent_m) & (ov.m <= ov.ex_m)]
print("\nhis entries made while the tree itself held a paper position: %d (same side %s)" % (len(ov), ("%.1f%%" % (100 * (ov.side == ov.side_tree).mean())) if len(ov) else "n/a"))
days_both = len(set(T.date_int) & set(P.date_int)); print("days he traded: %d | of those, days the tree also took a paper trade: %d" % (T.date_int.nunique(), days_both))
