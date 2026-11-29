# PREREG - Layers 1c, 4, 5 and 8 batch, written 21 Nov 2026 BEFORE any run. Owner: "go continue all approval granted to
continue layer after layer".

Context: Layer 3 (PREREG_2026-11-21_layer3-momentum.md, layer3_report.txt) FAILED. Test A (late-day momentum): no variant
had t >= 2.6 on 2022-23 and it lost in 2024-25. Test B (Noise Area, 1x) made +5.9 bp/day 2022-23, +1.8 (t 1.0) 2024-25,
and -2.7 in Nov25-Jul26, which matches the independent replication's decay.

Same data, costs, periods, statistics and pass rules as the Layer 3 prereg and its clarifications:
- SPY shares 1x, $0.0035 + $0.001 per share per side, also 2x cost and MES 0.71 bp.
- DESIGN 2022-23 / CONFIRM Jan 2024 - Oct 2025 / THIRD Nov 2025 - Jul 2026.
- Day-level t.
- PASS needs all of these: mean > 0 in DESIGN and CONFIRM; CONFIRM t >= 2; beats the baseline and the random 95th
  percentile in CONFIRM; still > 0 at 2x cost.
- With N grid variants, the DESIGN pick needs t >= the one-sided Bonferroni z for 0.05/N, or the test stops at DESIGN.

## Test C - overnight gap fade (Layer 4 setup; Gemini prompt 5 setup 1)
Gap g = Open(9:30) / prior close - 1. If |g| >= G, trade AGAINST the gap from the open of bar 9:31. The target is the
prior close: exit at the first 1-minute close at or beyond it. Otherwise exit at time T. 1x, no stop.
Grid: G in {0.25%, 0.50%, 0.75%} x T in {12:00, 15:59} = 6 variants (DESIGN t >= 2.39).
Baselines: random direction on the same days and times; trading WITH the gap (the opposite side).
Note: the cited academic study (S&P 500 1998-2015, vol-targeted "RVS") does not give exact rules in the report, so this
tests the generic setup, not that paper.

## Test D - VWAP trend (Zarattini & Aziz 2023, "VWAP: the Holy Grail for day trading systems", QQQ 1-min; exact, no tuning)
At every 1-minute close from 9:31 to 15:58: long if close > VWAP, short if close < VWAP. The position flips at the next
bar's open. Flat at 15:59. 1x. 5-min and 30-min cadences are information only.
Baselines: buy-and-hold intraday; random direction per trade.
Third look uses the time-weighted mid (no volume), flagged.

## Test E - volatility surprise regime (Layer 1c; Gemini prompt 2 regime 2)
RV30 = sum of squared 1-minute log returns, bars 9:30-9:59. Surprise ratio = RV30 / mean RV30 of the prior 20 full days.
Surprise day = ratio above the top-tercile cut of the DESIGN-period ratios (one fixed cut, no grid).
Rule: on surprise days, trade the direction of the 9:30-10:00 move (sign of close 9:59 / open 9:30 - 1). Entry at the
10:01 open, exit at the 15:59 close.
Reported beside it, not tested: the same rule on non-surprise days.
Baselines: random direction on the same days; always long on the same days.

## Test F - meta-model v2 entries as SPY shares, exit choice (Layers 5 and 8)
Entries are FROZEN: the 219 out-of-sample meta-model v2 trades 2023-25 (spy_bt\meta_model_v2_trades.csv).
- Direction: call = long, put = short.
- Decision at the close of bar m (minutes after 9:30). Entry at the open of bar m+1.
- Third look: the 27 trades on real-quote days (meta_model_v2_bidask_trades.csv), quote at minute m.
- Here DESIGN = 2023 (138 trades) and CONFIRM = 2024-25 (81 trades).
Exit variants on SPY shares (7, DESIGN t >= 2.45):
- F0: the model's own hold (20 or 60 min).
- F1, F2, F3: time exit at 20, 60 or 90 min.
- F4, F5, F6: underlying triple barrier with stop/target (k_s, k_t) in {(1,1), (1,2), (0.5,1.5)} x sigma60, and a time
  exit at 60 min. sigma60 = prior-day VIX/100 / sqrt(252) x sqrt(60/390). Barriers are checked on 1-minute closes and
  filled at that close.
Baselines: random direction on the same entries; always long on the same entries.
The option P&L of the same trades (pnl column, $ per contract) is shown beside, for comparison only.
Day-level t with no-trade days excluded (only entry days count), because entries come from the model, not the calendar.

Any PASS is a candidate for paper trading only; live is the owner's switch.

## RESULT NOTE (after the run): Test F "PASS" is INVALID
The frozen entries came from a meta-model with a look-ahead feature (prev_ret = today's return, see
spy_bt\PREREG_2026-11-21_meta-model.md correction). Test F is re-run on the fixed model's trades (layer4_batch_F_fixed).
Tests C, D and E do not use the model and stand: all FAIL.
