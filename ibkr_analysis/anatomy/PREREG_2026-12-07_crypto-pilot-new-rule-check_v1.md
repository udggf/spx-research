# PREREG 7 Dec 2026: does the CryptoPilot's head-start signal still pay under Polymarket's new settlement rule? (owner: "Do that now")

Written and committed before any outcome of a new-rule market is read.

## Why
- From the 15-minute window starting 4 Dec 2026 16:45 UTC (5 Dec 02:45 AEST) Polymarket's crypto Up/Down markets settle on the 60-second TWAP at the END of
  the window against the 60-second TWAP at the start. Before, they settled on the TWAP of the WHOLE window against the price at the start.
- The pilot's rule check refuses the new wording, so no order has gone since 5 Dec 01:00 AEST. Nothing is changed on the VPS by this check.

## Sample and signal (from the pilot's own decision records, `~/crypto_lab/data/headstart_paper/decisions_*.jsonl`, model headstart_v1.18)
- New-rule sample: BTC and ETH windows with t0 from 4 Dec 2026 16:45 UTC to the last window settled when the script runs; the record has h_bp and n_bars >= 50;
  |H| >= 3 bp (the pilot's MIN_BP). One record per (t0, coin), the first.
- Side = Up if H > 0, else Down (the pilot's rule).
- Outcome: the market's settled result from Polymarket's public market data (outcomePrices of the record's market_id). Unsettled or unclear markets are dropped and counted.

## Price (fixed; no decision-time order book was recorded for these windows)
- Every trade is priced at 0.56 a share (the pilot's cap; its live fills were 0.55-0.56) plus the pilot's fee model 0.07 x p x (1 - p) = 0.01725.
  Break-even win rate 57.7%. Per $1 staked: win = 1 / 0.57725 - 1 = +73.2%, loss = -100%.
- Windows where the favoured side's ask was above 0.56 (the pilot would have skipped) cannot be removed; this is stated in the result.

## Reading (fixed now)
- PRIMARY: BTC + ETH, all qualifying windows. PASS if the win rate > 57.7% AND a one-sided binomial test against 57.7% gives p < 0.10.
  FAIL if the win rate <= 57.7%. Otherwise UNCLEAR (stays refused; more windows are collected).
- Second line: the pilot's ETH-confirmation filter (BTC trades only when ETH's H at the same t0 is >= 3 bp the same way; ETH as primary).
- Context, not the reading: the same rule and pricing on old-rule windows 24 Nov 00:00 - 4 Dec 16:30 UTC; SOL and XRP shown on their own.
- Not applied (fields not recorded once the rule check failed): the late-move filter, the model-lean gate, the vol-based size. This tests the core signal only.
- Live trading resumes only on a PASS and the owner's word; the rule check would then be changed to accept the new wording, reviewed first.

## Expected, written first
- Weaker than under the old rule (the window average carried the head start; the end price carries it less). Most likely FAIL or UNCLEAR.

## RESULT (7 Dec 2026): FAIL - the pilot stays refused
Script `crypto_newrule_check_v1.py` (VPS, read-only; outputs `~/newrule_check_v1/`). Wording check: all 487 new-period markets carry the new text, all 1,312
old-period markets the old text. 4 windows not yet settled were dropped.
- PRIMARY, new rule (BTC + ETH, 4 Dec 16:45 UTC - 6 Dec): 121 of 228 won = 53.1% against the 57.7% break-even; -8.1% per $1 staked; p 0.93. FAIL.
- With the ETH-confirmation filter: 54.4% of 195, -5.8% per $1. BTC 52.1% (119), ETH 54.1% (109); SOL 47.7% (132), XRP 53.5% (127).
- By UTC day: 4 Dec (part) 39% of 38, 5 Dec 52% of 132, 6 Dec 64% of 58.
- Context, old rule (24 Nov - 4 Dec 16:30 UTC, same pricing): 57.3% of 588 (-0.7% per $1); with ETH confirmation 58.1% of 515 (+0.6%). So at a flat 0.56
  the core signal was only about break-even even before the change; the live pilot's +$28 on 44 fills came with its extra filters and its real prices.
- Against what was written first ("weaker; most likely FAIL or UNCLEAR"): as expected.
- Limits: every trade priced at 0.56 (no book recorded); windows the pilot would have skipped (ask above 0.56) are included; the late-move filter, model-lean
  gate and vol sizing are not applied. Two and a quarter days is short, but 53% is below break-even, not near it.
- Next test: an entry inside the window instead of before it, made for the new end-against-start rule (the in-window recorder `ct-inwindow` has logged every
  BTC / ETH window since 25 Nov): prereg first, then a paper book; live only on a pass and the owner's word.
