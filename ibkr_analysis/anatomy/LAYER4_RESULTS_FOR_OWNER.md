# Layer 4 results - run automatically overnight 22 Nov 2026 (owner asleep; owner reviews in the morning)

Method for every group: written down before running (PREREG_2026-11-22_layer4*.md), choose on 2016-2019, confirm once on
2020-2023, 2024-2025 locked, edge measured against SPY's normal drift.

| Group | What | Result |
|---|---|---|
| A | Nison patterns at a level, with volume, confirmed, clusters (15m / 1h / 4h / daily) | FAIL - context did not help; on 15m it made things worse (confirmed entries -7 pts). 4h leaned +3 (not significant) |
| B part 1 | Volume sequences (stopping volume, tests, wave divergence, SOT) with the owner's caution checks | FAIL - confirmed entries -3.5 to -4.2 pts on 15m / 1h |
| D | Crabel opening-range breakout | FAIL - "after a quiet day" passed 2016-19 (+6.9 pts, t 2.2) but did not hold in 2020-23 (+2.1, t 0.7) |
| E1 | Pivot-point setup | FAIL |
| E2 | FOMC pre-announcement drift (long close t-2 -> 14:00 on decision day) | PASS (one pre-stated test, 47 meetings 2018-23): +44 bp vs +8 bp normal, t 2.14, 5 of 6 years positive. Fragile (2020 large), 2-day hold |
| C | Shannon AVWAP cross purchase / short sale vs buying the dip | FAIL - 1h leaned the book's way (+3.1 pts vs -0.8 for buying the dip, t 1.2), 15m no |
| B part 2 | Crabel strict 4-rule upthrust / spring (1h, and daily reversed per his S&P warning) | FAIL - +0.2 pts (1h), -1.1 (daily, only 40 cases) |

Common finding: waiting for confirmation (the owner's caution rule) avoids false signals but enters after most of the move,
so on 15m / 1h it lowers results. Owner decision needed: keep confirmation as a risk filter only, or test earlier entries?

Items for the owner's manual review: MANUAL_REVIEW_LIST.md (all failures and parked items, with reasons).

## Bottom line
Of about 25 pre-registered setup claims from the books, only one passed: the FOMC pre-announcement drift, which is a 2-day hold, not intraday, and fragile. Every intraday candle / volume / VWAP / opening-range setup tested so far behaves like chance on SPY 2016-2023 once costs-free direction is measured against SPY's normal drift. Nothing was tuned to make anything pass.

## Decisions for the owner
1. Confirmation rule: keep it as a risk filter, or test earlier entries? It lowered results on 15m / 1h.
2. The 1h / 4h timeframes leaned the books' way several times (4h patterns +3, 1h AVWAP cross +3.1) without reaching significance: worth a pooled 1h + 4h test, or stop here?
3. Whether to test the owner's own confidential reversal strategy in this framework.
4. Manual review list (MANUAL_REVIEW_LIST.md).

## Follow-up 22 Nov (owner: test earlier entries, combined 1h + 4h, owner's rule with momentum / trend support) - layer4F_report.txt
- 12 combinations looked good on 2016-19; none held on 2020-23 (several flipped sign). Support filters (bigger-timeframe trend, MACD momentum) did not survive.
- Earlier entries were not worse than waiting for full confirmation.
- Owner's reversal rule (15m, at the signal close): +3.0 pts on 2016-19 and +1.5 pts on 2020-23 above SPY's drift over the next 90 minutes, day-level t above 2 in both halves - the most consistent reversal signal tested, but small and below the +3 bar.

## Layer 5 + 8 - owner's rule as a real trade (SPY shares / MES, every book exit) - layer58_owner_report.txt
- 2016-19: every entry / exit combination LOST money after costs (losers bigger than winners), best was a 30-minute exit at -0.4 bp per trade.
- 2020-23 with that 30-minute exit: +3.4 bp per trade (t 1.99, just under the bar), but almost all of it from 2020 (+17 bp/trade); 2021 +1.2, 2022 -1.1, 2023 +0.2.
- Verdict: FAIL - not a reliable money-maker on shares / MES. Options not run yet (unit check needed).

## Connors & Alvarez book (22 Nov) - connors_test_v1_report.txt
- 9 of the book's own rules tested on SPY daily, 2016-19 and 2020-23, with costs. All FAIL.
- The book's numbers are real: about 71-75% winners and profit factors of 1.6-1.9. But the rules hold only on 6-27% of days, and on
  those days they earn about what SPY earns on any average day. Example: RSI(2) below 5 made +11.5% over 8 years; simply being long
  SPY on the same number of random days would have made about the same. So the high win rate comes from a rising market, not from the
  signal.
- Nearest miss: buy on a down close in the last week of the month (day 23 onward), hold 5 days. It beat an average day in all 8 years,
  but the strength (t 2.35) is just under the bar (2.54). It is a known turn-of-month effect and needs overnight holding.
- I caught and fixed two mistakes in my own test before showing you (written in the PREREG): with the faulty version 4 rules looked
  like passes.

## Natenberg book (22 Nov) - research\books2\BOOKS2_L5_natenberg_v1.md
- 151 rules extracted; I checked 5 of the book's numbers against the PDF and re-did the maths: all correct.
- Main lesson for Layer 5: if you only have a direction view of a small move, trade SPY shares or MES, not options. An at-the-money
  0DTE option needs SPY to move about 3 bp in 15 minutes just to pay its time decay and spread. Your reversal rule's best result was
  about +3.4 bp a trade, so options would eat almost all of it.

## Chan book (22 Nov) - chan_test_v1_report.txt
- 4 of Chan's setups can be run on our data with his own numbers. None works on SPY 2016-2023.
- Fading big opening gaps: SPY almost never gaps as far as his rule needs (6 times in 8 years) - parked for the A100 search.
- Following opening gaps: 654 trades, about zero after costs; 2016-19 slightly up, 2020-23 down.
- Following a 2% day into the last 15 minutes: slightly positive, not strong enough, and lost in 2021.
- 40-day trend + 30-day pullback (daily): lost in both halves.
- The rest of Chan needs data we do not have (individual stocks, VIX futures, earnings dates, tick data).

## Your reversal rule with real 0DTE options (22 Nov) - layer5_options_owner_v1_report.txt
- Real SPY 0DTE option prices exist only from 2022, so this covers 2022-23 (196 signals); 2024-25 stays locked.
- Buying the at-the-money call or put: 5-minute exit -$0.24 a contract, 20-minute exit (take profit +25%, stop -20%) +$1.39, 60-minute
  exit (+50% / -25%) -$3.09. None is reliable, and a slightly wider spread turns the best one negative.
- 50 SPY shares on the same signals did a little better (+$1 to +$4 a trade) but also not reliably.
- So for this rule, options do not help; if anything, shares / MES.

## Round 2 batch A (22 Nov) - round2_batchA_v1_report.txt
8 rules from the new reading (papers + Davey), SPY daily 2016-2023, dividend-corrected, with costs. All FAIL:
- Turn of the month (last 2 days of the month + first 3): nothing in 2016-19, small plus in 2020-23, not reliable.
- Option-expiry week, and expiry week vs the week after: nothing; 2020-23 negative.
- CPI and jobs-report days: small plus in 2018-19, gone in 2020-23.
- Buying SPY when VIX is in its top 10%: 5-day hold nothing; 20-day hold won in all 6 years it fired but only 23 trades - too few to judge.
- Davey's 48-bar breakout: lost in 2016-19.
- Davey's 2-bar reversal (buy after 2 down closes, sell after 2 up closes): with his stop nothing; without a stop it made money in
  2020-23 but not in 2016-19.
