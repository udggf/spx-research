# Do the owner's SPX entries have a direction edge? (filed 2026-11-26 23:55 AEST, clock-read, BEFORE it is run)
Owner 27 Nov: "All approved evaluate strategy or edge from these". Question: do the owner's quick exits make money because the ENTRIES
pick direction (a real edge, which a fixed time stop would capture), or only because trades that worked at once were closed fast and the
rest were held (selection, no edge)? LOCAL ONLY.
Trades: IBKR SPX buys with a chart (`owner_trades_chart_tags_v1.csv`) + moomoo SPX / SPY long options (`moomoo_records`), call = up,
put = down. Underlying = SPY 1-minute closes (`guardrails/spy_chart.load`). Entry price = close of the last completed minute before the
entry; move after h = 1, 5, 15, 30 minutes, signed by the trade's direction, in % of SPY; all bars in the same session or the trade is
dropped for that h.
Controls, 200 draws per trade: (a) same minute of day, same direction, random other days in the data; (b) same day, same direction,
random minute within +/- 60 min. Edge = owner mean signed move above BOTH controls' 95th percentile (of 200 control means) at h = 5 or 15,
in both records separately. Also reported: the same split for trades the owner closed < 15 min vs held, and the hit rate.

## RESULT (2026-11-26 23:56 AEST, clock-read; `owner_entry_edge_v1.py` -> `owner_entry_edge_v1.csv`; robustness `owner_entry_edge_v1_after_fill.py`)
**Disclosure:** the filed entry price (close of the minute BEFORE the entry) lets part of the entry minute's move, before the fill, count
for the owner. The after-fill version (from the close of the entry minute) is the fair one and is read first.
- **After the fill, no direction edge in either record.** SPY move in the trade's direction, % of SPY:
  IBKR (305): 1 min -0.000, 5 min -0.006, 15 min -0.016 (worse than 96% / 98% of the two random controls), 30 min -0.008; hit rate 46-48%.
  moomoo (322): 1 min +0.006 (above control A's 95th, not B's), 5 min -0.004, 15 min -0.009, 30 min -0.017; hit rate 50-54%.
- Filed (pre-fill) version: IBKR the same or worse; moomoo +0.013% at 1 min and +0.010% at 5 min, i.e. the "edge" is the part of the
  entry minute that happened before the fill (the owner bought into a move already under way).
- Quick-exit trades: the SPY move after the fill is about 0 at 1-5 min and negative at 15-30 min (moomoo 15 min -0.035%), yet they made
  money: the profit came from the owner's own early exits on trades that moved right in the first seconds / minute, not from entries that
  predict direction. Held trades: the move kept going against them (IBKR 15 min -0.022%).
- **Reading: no tradable entry edge.** A fixed time stop applied to these entries would earn about the underlying move (0 or negative)
  minus the option's spread and decay, i.e. lose (as the 21 Nov replay also found for 5 / 10 / 15 / 30 min exits). The difference between
  winners and losers in the record is exit behaviour, not entry skill. The guardrail rules cut losses; they cannot create a profit.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
