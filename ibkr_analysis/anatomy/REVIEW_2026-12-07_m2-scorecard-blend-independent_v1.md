# REVIEW: M2 scorecard blend against S1-base - independent check, judged on TOTAL PROFIT (7 Dec 2026, ~15:30 AEST, independent reviewer)

**Owner's criterion:** "I don't care if it trades half as often. The only key is that it makes more profit."
**Question:** which of the two models makes more profit in total on the recorded books of 16 Nov - 4 Dec 2026 (four coins, 1,741 windows, 18.1 days).

All numbers below are from my own code (`review_m2_explore.py`, `review_m2_main.py`, `review_m2_retrain.py`, `review_m2_extra.py`, in `train2:~/mm/crypto1s/`).
Nothing existing was changed. No forward row (7 Dec on) and no 2021 / 2022 file was read. The VPS was not touched.
"Units" = sum of returns per $1 staked; units x stake = dollars. Rule everywhere unless said: margin 0.03, fee 0.07 p (1 - p) in the rule.

## Short answer
- **The M2 numbers reproduce exactly.** No leak and no arithmetic error found.
- **M2 does NOT make more total profit than S1-base at a small flat stake.** Best ask: S1-base +55.9 units (500 trades), M2 +50.5 units (277 trades).
  M2 is 5.3 units behind. The paired difference is noise: 95% interval about -45 to +35 units.
- At $50 fills the two are level (M2 +39.4, S1-base +37.9). At $100 fills M2 is ahead (+31.6 against +24.8). Neither gap is distinguishable from zero.
- **The trades M2 drops were profitable:** 298 trades only S1-base takes, 57.7% won, +8.7% a trade, +26.0 units (47% of S1-base's total).
- M2 adds 75 trades S1-base does not take: 64.0% won, +25.8% a trade, +19.4 units.
- So the swap to M2 was a pass on mean return per trade, not on total profit. On total profit this sample does not support the swap.
- The rule with the highest total on this sample is "trade when either model clears the margin": 575 trades, +75.2 units. This is my own after-the-fact
  construction, so it needs a forward test before it counts.

## 1. Reproduction (my code, margin 0.03, best ask, fee 0.07)
- S1-base, four coins: 500 trades, 58.6% won at ask 0.510, +11.17% a trade (t 2.65); one value per window +7.67% (t 1.62, 381 windows). Matches.
- S1-base, SOL + XRP: 259 trades, +11.76% (t 2.00). Matches.
- M2, four coins: 277 trades, 61.4% won at ask 0.502, +18.25% a trade (t 3.21); one value per window +12.21% (t 1.97, 228 windows). Matches.
- M2, SOL + XRP: 164 trades, 60.4% won, +17.74% (t 2.36). M2, BTC + ETH: 113 trades, +18.98% (t 2.17). Matches.
- M2 fills: $10 +17.4%, $50 +14.2% (t 2.59), $100 +11.4% (t 2.12). Published fee +21.2% (t 3.63). Matches.
- Exact order-path rule: M2 269 trades, +17.9% (t 3.09), per window +12.0% (t 1.91). Matches. S1-base 494 trades, +11.9% (t 2.80). Matches.
- Nothing failed to reproduce.

## 2. Look-ahead and leakage: none found
- **Models rebuilt from the panels with my own training code.** November and December models, both designs. Largest difference from the stored
  chances: 0.0 on 6,912 BTC / ETH rows and 0.0 on 3,482 SOL / XRP rows, for S1-base, M2 and the mechanical chance.
- **Training months.** November model: 268,786 rows, last training window opens 31 Oct 23:45 UTC. December model: 274,546 rows, last opens
  30 Nov 23:45 UTC. Every training label is known before the first predicted window.
- **Mechanical chance table.** Built from training rows only (my rebuild from training rows alone gives the stored `p_mech` exactly). For a
  predicted row only the head start and the past volatility enter, never its own outcome.
- **SOL / XRP in training.** Never. The three panels hold BTC and ETH only.
- **Inputs.** Rebuilt from the raw 1-second and 1-minute files for all 3,482 SOL / XRP windows with the data cut off at t0 - 5 s before any
  calculation (1-second bars up to the one opening at t0 - 6 s; 1-minute candles up to the one closing at t0 - 60 s). Largest difference from the
  stored inputs: 0.0 (rounding 1e-14 on three inputs). The BTC head start used as the cross input also matches from raw data.
- **Settlement.** `up_actual` is a real settlement: 6 of 6 markets spot-checked on Polymarket's public market data matched on coin, window start
  and outcome. All 6,964 rows have a settlement; market ids are unique.
- **Ask timing.** The book stamp is 4.72 to 2.74 s before the open (median 4.66 s; 1 row later than 4 s; none at or after the open).
- **Not verified:**
  - The book builder ran on the VPS, which I did not touch. I checked its script and its output, not the raw decision logs.
  - BTC / ETH inputs and the BTC 5-minute return were not rebuilt from raw files (the BTC / ETH 1-minute file may hold 2021 - 22). They come
    from the same code path that matched exactly on SOL / XRP.
  - Whether the recorded size was really available a few seconds later, and the fee actually charged on a fill.
- Design-level note, small: M2 was chosen for this test after its development results were seen, and those include November - December 2026.
  Its design and settings were written before the real-ask scoring.

## 3. Total profit, the owner's criterion
### 3a. Totals over the 18.1 days (units; rule chosen with fee 0.07)
- Best ask, fee 0.07: S1-base +55.86 (+3.08 a day), M2 +50.54 (+2.79 a day). M2 minus S1-base **-5.32**.
- Best ask, published fee: S1-base +68.74, M2 +58.64. Difference **-10.10**.
- $10 fill, fee 0.07: S1-base +52.20 ($522), M2 +48.21 ($482). Difference -3.99. Published fee: $649 against $562.
- $50 fill, fee 0.07: S1-base +37.93 ($1,896), M2 +39.43 ($1,971). Difference **+1.50**. Published fee: $2,489 against $2,344 (S1-base ahead).
- $100 fill, fee 0.07: S1-base +24.79 ($2,479), M2 +31.62 ($3,162). Difference **+6.84**. Published fee: $3,588 against $3,862 (M2 ahead).
- Exact order-path rule, best ask: S1-base +58.57, M2 +48.25. Difference -10.31.

### 3b. Paired comparison, window by window (all 1,741 windows; a window with no trade counts 0; 302 windows differ)
- Best ask, fee 0.07: mean difference -0.0031 a window, t -0.26. Bootstrap by day: 95% -49 to +33 units; chance M2 is ahead 0.41.
  By window: -45 to +35. M2 ahead on 11 of 19 days.
- Best ask, published fee: t -0.48; by day -56 to +30; chance M2 ahead 0.33.
- $50 fill, fee 0.07: t +0.08; by day -39 to +38; chance M2 ahead 0.54.
- $100 fill, fee 0.07: t +0.35; by day -32 to +42; chance M2 ahead 0.65.
- By coin pair, best ask: SOL + XRP -1.35 units (t -0.10); BTC + ETH -3.97 units (t -0.29).
- Reading: the standard error of the difference in totals is about 20 units per 18 days. A 5-unit gap either way is far inside it.

### 3c. Where the totals come from (margin 0.03, best ask, fee 0.07)
- **Both models trade, same side:** 201 trades, 60.2% won, +15.4% a trade, +30.9 units. $50 fill +22.5 units; $100 +16.8.
- **S1-base only (the trades M2 drops):** 298 trades, 57.7% won at ask 0.514, +8.7% a trade (t 1.60; one value per window t 1.11), **+26.0 units**.
  - Published fee +33.2 units. $50 fill +5.5% a trade, +16.4 units. $100 fill +3.0%, +9.0 units.
  - By coin: BTC +3.6% (106), ETH +16.9% (50), SOL +21.5% (71), XRP -2.2% (71). By week: +4.0% / +21.8% / -1.7%.
  - Bootstrap of their total: 95% -6 to +58 units; chance it is above zero 0.945. Profitable on this sample, not proven.
  - M2 picks the same side on 88% of them; its own edge there is mostly +1 to +3 cents, just under the margin.
- **M2 only:** 75 trades, 64.0% won at ask 0.491, +25.8% a trade (t 2.33; per window t 2.03), **+19.4 units**. $50 fill +16.7 units; $100 +14.6.
  - By week: +23.0% (21) / +45.0% (16) / +19.3% (38).
- **Both trade, opposite sides:** 1 window. S1-base lost (-1.0), M2 won (+0.29).
- So M2 gives up 26.0 units and gains 19.4 + 1.3. Net -5.3. The dropped trades were profitable; they lose value fast with size, which is why
  M2 catches up at $50 and passes at $100.
- "Either model clears" (my after-the-fact rule): 575 trades, 59.3% won, +13.1% a trade, **+75.2 units** (+4.15 a day); published fee +90.6;
  $50 fill +54.6; $100 fill +39.4. Against S1-base +19.4 units (window t 2.06; by day +5 to +35). Against M2 +24.7 units (t 1.34; by day -12 to +63).

## 4. Fragility
- **By coin (trades, mean, total).** S1-base: BTC 162, +7.1%, +11.5; ETH 79, +17.6%, +13.9; SOL 126, +20.6%, +26.0; XRP 133, +3.3%, +4.4.
  M2: BTC 74, +14.3%, +10.6; ETH 39, +27.9%, +10.9; SOL 77, +16.3%, +12.6; XRP 87, +19.0%, +16.5. M2 is more even across coins.
- **By week (total units).** S1-base +14.4 / +34.6 / +6.8. M2 +15.1 / +19.8 / +15.6. M2 is more even across weeks.
- **Days.** S1-base positive on 13 of 19, worst day -11.5, best +17.0, t of daily totals 2.17. M2 positive on 14 of 19, worst -7.0, best +9.4, t 2.74.
  M2's total is smaller but steadier.
- **Without the best trades.** S1-base: without best 5 +49.6 units (+10.0%); without best 10 +43.7 (+8.9%); without best 20 +32.3 (+6.7%).
  M2: without best 5 +44.4 (+16.3%); without best 10 +38.7 (+14.5%); without best 20 +27.5 (+10.7%). Neither rests on a handful of trades.
- **Coins in the same window.** One value per window: S1-base t 1.62, M2 t 1.97. Totals with windows as the unit (all 1,741): S1-base t 2.32, M2 t 2.88.
  Most trades are alone in their window (S1-base 284 of 381 windows, M2 189 of 228).
- **Margin sweep, four coins, best ask, fee 0.07 (trades, mean, total units):**
  - 0.00: S1-base 2,030, +1.1%, +23.2. M2 1,504, +2.5%, +38.0.
  - 0.01: S1-base 1,349, +2.3%, +30.9. M2 908, +6.0%, +54.3.
  - 0.02: S1-base 847, +6.3%, +53.4. M2 509, +9.6%, +49.0.
  - 0.03: S1-base 500, +11.2%, +55.9. M2 277, +18.2%, +50.5.
  - 0.04: S1-base 276, +12.1%, +33.4. M2 133, +14.5%, +19.2.
  - 0.05: S1-base 145, +20.2%, +29.2. M2 56, +11.7%, +6.6.
  - 0.06: S1-base 78, +13.5%, +10.6. M2 26, +24.8%, +6.5.
- **The ranking on total profit depends on the margin.** M2 is ahead at margin 0.00 - 0.01 (+15 and +23 units), S1-base at 0.02 - 0.06
  (-4, -5, -14, -23, -4 units). The only paired gap that is clear of zero is at 0.05, in S1-base's favour (t -1.96; by day -41 to -5).
  Reason: M2's chances sit closer to 0.5 (mean distance 0.044 against 0.049), so the same margin is a stricter filter for M2.
- **Equal trade counts.** M2 at 0.03 (277) against S1-base at 0.04 (276): +50.5 against +33.4, difference +17.2 (t 1.07; by day -11 to +46).
  M2 at 0.02 (509) against S1-base at 0.03 (500): +49.0 against +55.9, difference -6.9 (t -0.33). No clear winner either way.
- **Published fee inside the rule (not only in the costing), margin 0.03:** S1-base 934 trades, +6.0%, +56.5 units; M2 566 trades, +13.4%, +76.0 units.
  At $50 fills +24.4 against +53.3. Here M2 is ahead, because the lower fee acts like a lower margin on ETH / SOL / XRP. Not the rule in use.
- **Mean return per trade, M2 minus S1-base** (what the written rule judged): four coins +7.1 points, standard error 5.3, 95% -3.4 to +17.5;
  SOL + XRP +6.0 points, standard error 6.6 to 7.9, 95% about -8 to +20. Chance M2's mean is truly higher: about 0.8 to 0.9. Suggestive, under 1.4 standard errors.
- **Up side.** Both models mostly buy Up (S1-base 64%, M2 71%) in a period when Up settled on 48.3% of rows, and the Up trades earn most of the
  money (S1-base Up +13.8%, Down +6.4%; M2 Up +23.2%, Down +6.0%). Not an error; a pattern that one 18-day period could produce.

## 5. Multiple looks
- **On the BTC / ETH windows before M2 was chosen:** 7 model variants at real asks (frozen v1, S1-base, S1-candle, S1-flow, M1, scorecard alone, M2),
  each at 4 or 5 margins. Two were formal candidates (M2, S1-candle); **both failed the written rule there** (M2 on the count: 113 trades, 150 needed).
- **Earlier, on development (Apr 2025 - Dec 2026, stand-in price):** M2 with its gate lost to S1-base (+4.2% at margin 0.03 on 1,698 trades,
  -1.6% at 0.05). The months include the test period.
- **On SOL / XRP:** S1-base first (4 margins plus one sensitivity), then the two candidates at 4 margins.
- **What had M2 been seen on before the SOL / XRP run:** the BTC / ETH half of the same 18 days at real asks (+19.0%, 113 trades). Those 113
  trades are 41% of the 277 in the four-coin pass line.
- **How the pass lines worked in practice:**
  - The trade-count bar M2 failed on BTC / ETH (150) became 80 for SOL + XRP, written after M2 was known to trade half as often.
  - Line (b), four coins 2 points above S1-base: with the BTC / ETH half already known, it needed only about +9% on SOL + XRP.
  - Line (a) was binding: M2's SOL + XRP mean not below S1-base's +11.8%. If the two models were truly equal, a candidate passes that about
    half the time; with two candidates, at least one passes roughly 60 to 75% of the time. The chance written beforehand was 35%.
- **How independent is SOL / XRP.** Same 1,741 windows and same 18 days. Settlements move together (correlation 0.57 to 0.63 with BTC / ETH).
  At the trade level the overlap is modest for M2: 33 of its 164 SOL / XRP trades are in a window where it also traded BTC or ETH; daily totals of
  the two pairs correlate 0.15. A second sample of trades, not a second period.
- **Discount.** The SOL / XRP result confirms that M2 makes money at real asks there (+29.1 units; t over days 2.20). It does not show M2 is
  better than S1-base: the gap in mean per trade is under one standard error on SOL / XRP, and in total profit M2 is 1.35 units behind on those coins.
  I would read "M2 beats S1-base per trade" as about 4 to 1 on, not established, and "M2 beats S1-base in total" as not supported.

## 6. Other findings
- **Rows.** No duplicate window, no row dropped: 1,741 of 1,741 possible windows per coin, each with a book, both chances and a settlement.
  One SOL / XRP row has no Up ask; neither model wanted that side.
- **Fee.** The books' own fee field says 0.05 (BTC) and 0.01 (ETH, SOL, XRP) on every row that carries it (2,140 of 3,482 per pair; the earlier
  1,342 rows have no fee field). The rule uses 0.07 for all coins, so it is stricter than it needs to be on three coins. Still not checked against a charged fill.
- **Fills.** A $100 order could not be filled from the recorded book on 47 of S1-base's 500 trades and 24 of M2's 277; the scripts price those at
  ask + 5 cents. Skipping them instead: $100 totals S1-base +14.1, M2 +26.8 units. $50: 6 and 3 trades unfillable, no material change.
- **Thin best ask.** Median on offer at the best ask: $13.6 (S1-base trades), $11.0 (M2 trades). Under $5 on offer: 28% and 33% of trades, and
  those are the best-looking ones (S1-base +19.0%, M2 +22.5% at the best ask; +16.7% and +20.3% when $10 is walked through the book).
- **No latency in the test.** The price is the ask seen 4.7 s before the open; an order lands later. Whether the ask is still there is untested.
  This applies to both models equally.
- **The "old rule" label.** Actual settlements in this sample agree with "last 60 s average against the 60 s before the open" on 99.0% of windows
  (BTC 0.990, ETH 0.992, SOL 0.990, XRP 0.991), and with "whole-window average against the start" on only 83 to 85%. The markets' own text names a
  Chainlink 60-second TWAP stream. So the claim "new-rule outcome equals actual settlement on 99%" reproduces, and the outcomes in this sample
  already behaved like the new formula. The project notes' description of the old rule as a whole-window average does not fit these settlements.
  It does not change any return here (actual settlements are used). Whether forward asks are priced like these asks is unverified.
- **Market as a forecaster.** Logloss on all 6,964 rows: market mid 0.68775, S1-base 0.68762, M2 0.68712. Both models are only slightly better
  than the market's own price; the profit comes from the minority of windows where they disagree with it.

## Verdict under "more total profit"
- **This sample does not show that M2 makes more total profit than S1-base.** At the stakes the books support (the dry run's $3, or $10),
  S1-base made about 10% more (+55.9 against +50.5 units; +68.7 against +58.6 at the published fee). M2 is ahead only from about $100 a trade.
  Every gap is well inside the noise.
- **If one of the two must run the order rule on this criterion: S1-base at stakes up to about $50, M2 at $100 and above.** In truth it is
  close to a coin flip, and M2's total is the steadier of the two.
- **Better than either on this sample: trade when either model clears the margin** (+75.2 units against +55.9 and +50.5). The evidence is
  that both "only" groups made money: S1-base-only +26.0 units (298 trades), M2-only +19.4 units (75 trades). M2 alone throws the first group away.
- The written rule that put M2 in was followed correctly. It judged mean return per trade, which is not the owner's criterion.

## The next test, named
- **Forward, on the rows the dry run already records (both chances and both books on every row), written down before any row is scored:**
  total profit per window at the stake to be used ($10 fill and $50 fill), for three rules: S1-base, M2, either-clears.
- Read as two paired questions with a by-day bootstrap:
  1. Do the trades only S1-base takes make money? (either-clears minus M2). If yes, M2 alone costs profit.
  2. Do the trades only M2 takes make money? (either-clears minus S1-base). If yes, S1-base alone costs profit.
- Size of the job, honestly: the direct M2-against-S1-base gap has a standard error of about 20 units per 18 days, so two weeks will not separate
  them unless one is far ahead. Question 2 is the quicker one (standard error about 9 units per 18 days against +19 seen). Question 1 needs about
  six weeks at the rate seen (298 trades gave t 1.1).
- Until then the dry run loses nothing by logging all three rules. No forward data was read for this review.
