# PREREG: total profit decides - S1-base, M2 and "either model clears" read forward (7 Dec 2026, ~15:20 AEST, Claude) - written before any forward window is scored with M2 or the either rule

**Owner, 7 Dec:** "do an independent review on this. I don't care if it trades ... half or so often. The only key is that it makes more profit."

## What the independent review found (`REVIEW_2026-12-07_m2-scorecard-blend-independent_v1.md`; its own code, both models retrained, no leakage found)
- Every number of the M2 result reproduces. But the swap rule judged profit per trade; the owner's test is TOTAL profit. On the 18 days, four coins,
  margin 0.03, units = sum of returns per $1 staked:
  - S1-base 500 trades +55.9 units; M2 277 trades +50.5 units. $50 fills: +37.9 against +39.4. $100 fills: +24.8 against +31.6.
    No gap is distinguishable from zero (paired by window t -0.26 / +0.08 / +0.35).
  - The 298 trades only S1-base takes made money: +8.7% a trade, +26.0 units (by-window t 1.11; XRP and the last week slightly negative).
  - The 75 trades only M2 takes: +25.8% a trade, +19.4 units (t 2.33, all three weeks positive).
  - "Either model clears": 575 trades, +13.1% a trade, **+75.2 units** ($50 fill +54.6, $100 fill +39.4); against S1-base alone +19.4 units (by-window t 2.06).
- **So the swap to M2 alone is not supported by the owner's test. It was my rule that was wrong for his question, not the arithmetic.**
- The either rule was built AFTER seeing this sample (by the reviewer). It is the union of two rules that each passed on SOL / XRP, but as a rule it is unproven.

## Rule E (the dry run's order rule from v1.8)
- For each model (S1-base snapshot, M2 snapshot): its side, cap = floor((p_side - 0.0175 - 0.03) x 100) / 100, never above 0.60; the model "clears" if the
  best ask of its side is at or below its cap.
- Order if at least one model clears: that side, limit = min(best ask + 1c, the larger cap of the clearing models). If the two clear OPPOSITE sides: no order
  (1 window in the old sample). Late guard, token check, one order per coin per window, stops: unchanged.

## Forward read (same rows and dates as `PREREG_2026-12-07_crypto-newrule-realask-rule_v1.md`: interim on or after 14 Dec 11:00 AEST, decision on or after 21 Dec)
- From the recorded rows (inputs, both chances, both books, actual settlements), four coins, fee 0.07 p (1 - p), $10 fill from the recorded book
  (best ask and $50 fill and the published fee shown): total and per-day profit of S1-base, M2 and E; each window counted once for t; by-day bootstrap.
- Two questions decide the order rule, by group of trades:
  - "S1-base only" (S1-base clears, M2 does not) and "M2 only" (M2 clears, S1-base does not).
  - A group is DROPPED from the order rule when it has at least 60 trades and a mean at or below -2% a trade.
  - A group is CONFIRMED at 100 trades or more with mean at least +4% and by-window t at least 1.5.
  - Otherwise it stays and the read repeats every 14 days. Rule E as a whole is judged by the real-ask PREREG's PASS / FAIL lines (model A's lines).
- Honest size of the job: the direct S1-base against M2 gap has a standard error of about 20 units per 18 days; two weeks will not separate them.
  The group questions are the ones that can be answered.

## Expected, written first
- Forward returns smaller than the old sample: E +3 to +7% a trade. Chance that a group is dropped by 21 Dec: S1-base only about 20%, M2 only about 15%.
  Chance E passes the real-ask lines on 21 Dec: about 35%.

## Addition (7 Dec 2026, ~15:47 AEST): win rate, profit and worst drop on the same 18 days (owner's question; descriptive, after the fact, no decision)
`crypto_realask_either_drawdown_v1.py`. Units of stake, flat stake, trades of one window summed, worst drop = largest fall from a peak of the running total.
- Either model, margin 0.03: 574 trades, 59.4% won, +13.3% a trade, total +76.2, worst drop 18.5, worst day -13.4, 16 of 19 days up, longest losing run 6.
  (One trade and one unit different from the review's 575 / +75.2: handling of a single window.)
  - SOL + XRP alone: 306 trades, 59.5%, +14.0%, total +42.8, worst drop 11.7. BTC + ETH: 268, 59.3%, +12.5%, +33.5, drop 11.0.
  - By coin: BTC +8.0% (180), ETH +21.6% (88), SOL +18.8% (148), XRP +9.5% (158).
- Stricter margin does not buy win rate, it costs profit: 0.04 314 trades 58.6% total +40.6 drop 9.0; 0.05 163 trades 62.6% +35.0 drop 7.0;
  0.06 88 trades 60.2% +15.6. Looser: 0.02 957 trades 55.7% +52.6 drop 25.6. Margin 0.03 sits on the peak of this sample (a selection warning).
- Win rate follows the price paid, not the profit: asks 0.45-0.50 win 57.6% and make +17.5% a trade; asks 0.55-0.61 win 64.4% and make +10.9%.
- Ways to cut the drop: M2 alone +50.5 total, drop 9.0 (total / drop 5.6 against 4.1 for either); both models clear +30.9, drop 7.2; S1-base alone
  +55.9, drop 17.6; no XRP +61.2, drop 12.5 (a coin picked after the fact); at most 1 / 2 orders a window +35.3 / +57.4 with drop 15.6 / 19.4 (worse);
  stake in proportion to edge +81.4, drop 18.7 (no help on the drop).
- The forward reads report total, worst drop and worst day for: either, S1-base alone, M2 alone, both clear. Reported only; the decision lines above stand.

## Addition (7 Dec 2026, ~15:49 AEST): the owner's criterion is the highest Sharpe ratio - written before the Sharpe ratios are computed
**Owner, 7 Dec:** "The highest Sharpe ratio, like I always say." (asked: either model for most profit, or the blend alone for half the drop)
- Candidates, fixed before computing: the four rules already named at the tested margin 0.03 - either model, S1-base alone, M2 alone, both models clear.
  The margin is NOT chosen by Sharpe (0.03 already sits on this sample's peak; choosing it again would be a second selection). Other margins shown only.
- Sharpe ratio = mean of the daily profit / its standard deviation, flat stake, fee 0.07 p (1 - p), best ask, 19 calendar days, x sqrt(365). Also shown:
  the same on 15-minute windows (windows without a trade count 0), at the $10 fill, and with the published fee.
- The rule with the highest daily Sharpe takes the dry run's order rule. A tie within 0.1 of annualised Sharpe goes to the rule with more total profit.
- Known before computing: the review gave t of daily totals 2.17 for S1-base alone and 2.74 for M2 alone; either and both-clear are not known.
- The forward reads rank the same four rules by Sharpe. The group lines above (dropped / confirmed) stay as written. With 19 days the ratios will not be
  statistically separable; the choice is the owner's criterion applied to the evidence there is.

## RESULT of the Sharpe addition (7 Dec 2026, ~15:50 AEST): a tie between either model and M2 alone; by the tie rule either model keeps the order rule
`crypto_realask_sharpe_v1.py`, 19 days, four coins, margin 0.03, flat stake. Annualised daily Sharpe (per-day mean / sd in stakes):
- Either model: **12.0** (+4.01 / 6.41), total +76.2; on 15-minute windows 13.1; $10 fill 11.4; published fee 13.7.
- M2 alone: **12.0** (+2.66 / 4.23), total +50.5; windows 12.9; $10 fill 11.6; published fee 13.4.
- S1-base alone: 9.5 (+2.94 / 5.91), total +55.9. Both models clear: 9.1 (+1.63 / 3.40), total +30.9.
- Shown only: either at 0.04 10.2, at 0.05 11.5; M2 at 0.02 7.1, at 0.04 7.3.
- Resampling the 19 days 20,000 times: either model has the highest Sharpe in 51% of resamples, M2 alone in 46%, the other two in 3%.
  90% range of each ratio about 4.5 to 23: the two leaders cannot be told apart; both are clearly ahead of S1-base alone (highest in 0.6%).
- **Tie within 0.1, so the rule with more total profit keeps the order rule: either model (v1.8 as deployed, no change).**
- A Sharpe of 12 on 19 in-sample days is not a forecast: the margin sits on this sample's peak and the rule was built on it. The forward reads rank the
  four rules by Sharpe on new windows.

## Addition (7 Dec 2026, ~15:54 AEST): do the orders actually fill - real evidence so far, and a recorder (written before it has recorded anything)
**Owner, 7 Dec:** "this sounds too good to be true. Did you check that the orders will actually get traded under the current system?"
- Real orders through this order path (old pilot, `data/live_pilot/intents.csv`, 24 Nov - 4 Dec): 56 intents; 5 refused by the vault ("Daily BUY cap
  $30.00 reached"), 2 blocked by the loss stop; 49 reached the exchange, 44 filled in full (90%), 5 not filled (the price ran away while the order
  travelled, with 0 - 4c of room). Fill price minus the ask at decision: 32 at 0, 8 better by 1 - 2c, 4 worse by 1c; all 44 within ask + 1c (the new
  rule's limit). 44 fills: $128.13 staked, 30 won, +$28.28 (fee by formula, not a charged amount).
- The backtest assumes every signal fills. The vault's daily BUY cap, if still $30, would refuse about two-thirds of this rule's orders at a $3 stake.
- Recorder `newrule_after_rec.py` (records only): both tokens' books 3.5, 2.5 and 1.5 s before the open for every window, four coins.
- Reading, on or after 14 Dec 11:00 AEST with the other reads (earlier counts are information only): for every row where rule E signals,
  "still there" = the side's best ask 2.5 s before the open is at or below min(ask at decision + 1c, cap). Reported: share still there (and at 3.5 /
  1.5 s), and the return of the signals that are still there against those that are not. If fewer than 80% are still there, or the ones that vanish
  return 10 points more than the ones that stay, the forward totals are restated on the still-there signals only and that figure is the one quoted.
- Expected, written first: 85 - 92% still there; the vanished ones somewhat better than the rest.

## Addition (7 Dec 2026, ~19:21 AEST): order limit = the cap, not ask + 1c (owner: "go all approved"), written before any forward profit is scored
- First evening, information only: 5 signals in 16 windows; at send time 4 would fill, 1 would miss; of 4 with after-decision books the ask was still
  inside ask + 1c on 3 about 1 s later and on 2 about 2 s later (asks rose 1 - 2c in 3 of 4).
- From v1.9 the order's limit is the cap itself (the larger cap of the clearing models: p_side - 1.75c - 3c, rounded down, never above 0.60), as the old
  pilot did. An order is still sent only if the best ask at decision is at or below the cap. A fill above the decision ask is still at a price that
  keeps 3c by the model's own chance, but it is NOT a price the backtest scored: the forward reads value every signal at the price the recorded books
  say it would fill at (send-time book for the dry run, after-decision books beside it), never at the decision ask when that ask was gone.
- Reported with the reads: share of signals filling at the decision ask, above it but within the cap, and not at all; return of each group.

## Addition (7 Dec 2026, ~20:18 AEST): tightening on the model's confidence (owner's question; descriptive, same 18 days, no decision)
`crypto_realask_confidence_v1.py`, the 574 either-model trades, by the trading model's chance for its side:
- 0.50-0.54: 146 trades, 54.8% won at ask 0.459, +14.9% a trade; 0.54-0.56: 110, 58.2%, +15.0%; 0.56-0.58: 88, 56.8%, +8.5%; 0.58-0.60: 80, 57.5%,
  +5.6%; 0.60 and up: 148, 67.6% at ask 0.556, +18.0%.
- Filters "only when the chance is at least X": 0.54 total +54.5 Sharpe 9.7; 0.56 +38.0 / 8.3; 0.58 +30.6 / 8.5; 0.60 +26.1 / 8.1 - all below
  the unfiltered +76.2 / 12.0. The win rate rises (59.4% to 67.3%) while profit and Sharpe fall: the profit is in the gap between chance and price.
- Stake weights at the same total staked: in proportion to chance above 50% +74.4 / Sharpe 10.4; in proportion to edge +81.4 / 12.5; 1.5 when the
  other model also gives 53%+, else 0.75: +75.5 / 11.5. Only edge-weighting is ahead, and by less than this sample can show.
- The forward reads also report the edge-weighted stake (weight = edge / mean edge of the read's trades) beside the flat stake, by Sharpe. Reported only.

## Addition (7 Dec 2026, ~20:27 AEST): how the backtest's trades lost, and the pilot's stops on that history (owner's question; descriptive)
`crypto_realask_failures_v1.py`, the 574 either-model trades, $3 stake, days in AEST.
- 341 won, 233 lost (40.6%); a win pays +0.91 of a stake on average, a loss -1.00. By coin, share lost: BTC 42.8%, ETH 36.4%, SOL 37.8%, XRP 43.0%.
- Losing runs: 60 single losses, 36 runs of two, 21 of three, 8 of four, 1 of six. Two coins lost in the same window 32 times; three or four never.
- Down days: 4 of 19 (19 Nov -7.0 stakes, 20 Nov -6.9, 25 Nov -2.5, 29 Nov -4.1). Lowest point below the starting balance -$18.62 (in the first days);
  deepest fall from a peak $55.56; end +$228.69.
- The pilot's stops on this history (a new order is blocked once the loss so far + 3 would pass 10):
  - daily $10 stop: hit on 10 of the 19 days; 6 of those days would have ended up without it; total +$163.58 with the stop against +$228.69.
  - total $10 stop: starting on each of the 19 days, the budget ran out from 11 of them, as soon as 3 trades (1 hour) and typically within 3 - 15 hours.

## Addition (7 Dec 2026, ~20:33 AEST): the 233 losses by category, and a factor analysis (owner's request; descriptive, same 18 days, no decision)
`crypto_realask_loss_factors_v1.py` (categories fixed in the script before the run; token price by minute from Polymarket).
- **How they lost:** never ahead 127 (55%, median miss 23.7 bp); led then reversed 43 (18%, 14.7 bp); back and forth 30 (13%); late flip (favoured with
  three minutes left) 19 (8%, 4.7 bp); no minute history 14 (6%). Size of the miss: under 2 bp 17 (7%), 2 - 10 bp 61, 10 - 30 bp 78, over 30 bp 77.
  The mirror: 43 of the 341 winners were behind at minute 12, and 22 won by under 2 bp. Late luck ran in our favour, not against.
- **Each of 23 factors alone** (turned to the side bought): none passes the many-tests line (p < 0.0022). Smallest p: the other coin's 5-minute return
  toward the side (p 0.010: loss rate 33% / 32% / 40% / 54% / 43% by fifths), M2's chance (p 0.019), own 1-minute return toward the side (p 0.022:
  28% / 44% / 38% / 50% / 43%), own 5-minute return (p 0.053). Coin, side, which model cleared, hour of day, weekend: no difference (p 0.18 - 1.00).
- **All factors together**, fitted on some days and tried on the others: AUC 0.516; loss rate 39% / 40% / 41% / 42% by predicted-risk quarter, return
  +0.13 in every quarter. The losses cannot be told from the wins in advance with these inputs.
- **Factor analysis (5 factors, varimax):** (1) confidence and price together (both chances, ask, head start / vol): loss 45% / 40% / 37% by third,
  return flat (+0.14 / +0.14 / +0.11); (2) disagreement between the models: nothing; (3) hour-scale trend toward the side: nothing; (4) 5-minute
  momentum toward the side (own and the other coin's): chasing it loses more (46% / 41% / 35%, return +0.04 / +0.14 / +0.22, p 0.058);
  (5) volatility and range: nothing.
- Reading: one hint only - trades that chase the last 1 - 5 minutes do worse than trades that go against them. p 0.01 - 0.06 among 23 looks is what luck
  gives; it is NOT acted on. The forward reads report signals split by the sign of the own 5-minute return toward the side; a rule is considered only
  if the forward gap is at least 10 points of loss rate on at least 100 trades.

## Addition (9 Dec 2026, 21:24 AEST): deflated Sharpe of the live rule on the 19 backtest days (owner: "Deflated sharpe"; descriptive, no decision)
`crypto_deflated_sharpe_v1.py` (train2, Bailey & Lopez de Prado 2014). Either model, margin 0.03: daily SR 0.626 (annualised 12.0), skew -0.46,
kurtosis 4.49. Chance the true Sharpe is above 0 with no selection (PSR) 0.981. Deflated for the number of rules tried:
- 20 tried (4 rules x margins 0.02-0.06), spread of those 20: luck bar 5.7 annualised, DSR 0.863. Same 20 with the no-skill spread 1/(T-1): bar 8.6, DSR 0.723.
- 50 tried: bar 10.3, DSR 0.617. 200 tried (the crypto failed-ideas ledger): bar 12.5, DSR 0.466. 1000 tried: bar 14.7, DSR 0.319.
- Reading: on 19 days the rule is not shown to beat luck once the whole crypto search is counted (DSR under 0.95 at every count). The live
  rule is fixed since 7 Dec, so forward days carry no selection: the 14 Dec and 21 Dec reads also report PSR of the forward daily totals.

## OBSERVED in the live pilot (10 Dec 2026, 18:24 AEST, owner "analyse failure" after a 47% day) - DECIDES NOTHING; the 14 Dec read and its rules stand
`crypto_pilot_loss_slices_v1.py` (VPS, read-only), 68 settled live trades 7 - 10 Dec, real fills after fees, with the 3 exchange-confirmed 06:30 rows.
- Cleared by M2 only (S1-base did not): 9 trades, won 1 (11%), -$20.87. S1-base only: 41, 56%, +$13.54. Both: 18, 72%, +$23.46.
  Without the M2-only trades: 59, won 61%, +$37.00 (today 25, 56%, +$6.99).
- Also seen, smaller: 12:00 - 18:00 AEST 14 trades won 36%, -$12.10; XRP today 1 of 6.
- About 30 slices were looked at; 1 of 9 is about a 1-in-100 event at a true 55%, so roughly a 1-in-4 chance that one slice looks this bad by luck.
  Suggestive, not proof. The 14 Dec read already reports either / S1-base alone / M2 alone / both on the whole forward book; that is the test.
- Peek on every recorded paper window since 7 Dec (`crypto_m2only_peek_v1.py`, 18:30 AEST; recorded best ask, fee 0.07 p (1 - p), no fill misses):
  83 windows with a clear. Both 25, won 68%, +36% a trade. S1 only 48, 58%, +12%. **M2 only 10, won 20%, -60% a trade, -6.0 stakes, t -2.08.**
  S1-base rule (S1 only + both) 73, 62%, +20%, +14.7 stakes, against either 83, 57%, +10%, +8.7. The paper sample is barely bigger than the live one.
- Against it: in the 19-day backtest the M2-only trades ADDED about +20 stakes (either +76.2 against S1-base alone +55.9), and S1-base alone had the
  highest Sharpe in only 0.6% of resamples. Forward 10 trades against backtest 19 days: not settled either way.

## ERRATUM to the 14 Dec read script (10 Dec 2026, ~20:25 AEST by the VPS clock, before the read; found by the independent review of the M2 switch)
`crypto_forward_read_1214_v1.py` did not do what this file says: it never ranked S1-base alone / M2 alone / both clear (only "either"), its A4 label
counted a trade as "both" only when EVERY model cleared (recorded-only M3 included), and its HOLD would mix days of the old rule with days of v1.16
(from 10 Dec 19:32 AEST orders go by S1-base alone). `crypto_forward_read_1214_v2.py` (train2; v1 kept unchanged) fixes these three only: the four rules
are ranked as written above, "both" means S1-base and M2, and HOLD is also shown split by the rule in force. Rules and bars unchanged. Mechanics checked
with --dry (coin-flip outcomes) on the 8 Dec export only; no real outcome was looked at. The 14 Dec read runs v2.
