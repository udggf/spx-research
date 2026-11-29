# PREREG 2026-11-27: exit bot learned from the owner's real moomoo trades, tested on his IBKR trades (v1)

Filed 2026-11-27 23:19 AEST (Python zoneinfo clock), before any model result. Owner: "You do it while i sleep". Research only; his trade
records never leave the laptop.

## Why
`owner_real_trades_decompose_v1` (descriptive): his exit timing beat his own holding times shuffled across trades in 98% of shuffles on
moomoo (2024-25, US hours, real +$17.0k) but only 80% on IBKR (Oct 2025 - Nov 2026, -$16.2k). Question: can a bot learn WHEN he gets out,
and does that exit rule carry over to trades it never saw?

## Data
- Train: moomoo US-hours SPX / SPXW / SPY long-option positions closed within 390 min (from `owner_real_trades_decompose_v1.csv`, src moomoo).
- Test 1 (out of sample, different account and year): IBKR US-hours positions (same file, src IBKR, zone US hours).
- Test 2: random entries: 2,000 random (day, minute, direction) on full days 2023-2025, 10:00-15:00, excluding all desk dates.
- SPY 1-minute closes, highs, lows (moomoo 1m, bad-print wicks clamped with `spy_clean_wicks_v1.clean`); minutes after entry are only used
  up to the minute being decided (no look-ahead).

## Model (fixed now)
Discrete-time exit model: every minute k = 1 .. min(his hold + 30, 120) after a training entry is one row; label 1 at his exit minute,
0 before it (rows after his exit are not used). Inputs at minute k (known at k):
 1. move since entry in the trade's direction (%), 2. best move so far, 3. give-back from the best (best - now), 4. minutes held (log),
 5. last 1m candle body / range signed by direction, 6. 1m close vs its 20-minute middle line, signed, in band units, 7. 1m RSI6 signed (RSI - 50
 times direction), 8. last 3 one-minute closes against the trade (count), 9. 5m close vs its middle line, signed, 10. minutes to 16:00 (log).
L2 logistic regression (numpy, L2 0.1). The bot exits at the first minute where the predicted exit probability is above a threshold set on
the training trades so that the bot's median holding time equals his median holding time; else at 120 min (or 15:59).

## Measures and pass rule
Primary (Test 1, IBKR US-hours entries, his directions): mean SPY move at the bot's exits vs (a) at his own exits, (b) fixed exits at his
median holding time, (c) his holding times shuffled across the trades (500 runs).
**PASS = bot mean > fixed-time mean AND bot mean > 95% of the shuffled runs AND bot mean > 0.**
Test 2 (no verdict on its own; read with care): bot exits on random entries vs fixed exits at the same median time. On a random walk any exit
rule averages zero; a clearly positive result means the exit inputs predict the next move.
Test 3, only if Test 1 passes: the bot's exits on his IBKR SPX entries priced on real SPXW quotes (bid at the bot's exit minute) vs his actual
P&L on the same trades.
Also reported: in-sample (moomoo) bot vs his exits, holding-time distributions, the three strongest inputs.

## RESULT (2026-11-27 23:21 AEST; `exit_bot_v1.py` -> `exit_bot_v1.out`; diagnostic `exit_bot_v1_diag.py` -> `.out`, not pre-registered)
Train 286 moomoo trades (6,173 minute rows, 284 exits); test 86 IBKR trades.
- The model learned almost nothing: all weights near 0 (largest: minutes held -0.09, exits get less likely as a trade ages). With almost no
  penalty the fit still improves the log-likelihood by only 0.003 per row over a constant exit rate.
- Test 1 (IBKR, out of sample): bot +(-0.011)% vs his exits -0.013% vs fixed -0.032%; beats 80% of shuffles (needs 95%) and is below 0.
  **FAIL.** (The threshold search also failed to match his holding time: bot median 3 min on train vs his 12, 1 min on test.)
- Test 2 (random entries): bot -0.005% vs fixed 1-min -0.001% (s.e. 0.004): nothing.
- Diagnostic: his exit rate per minute is 5.2% when the trade is up > 0.03%, 4.4% flat, 4.1% down: only a slight lean to taking profits;
  exits are most likely in the first 5 minutes (7%) and fall to 3-4% after 10 minutes, whatever the chart shows.
Reading: on these inputs his exit timing looks close to random. The moomoo-period exit result (98% vs shuffles) is not something a model can
find in the chart, and it did not carry to the IBKR year. Test 3 (options) not run (Test 1 failed).
