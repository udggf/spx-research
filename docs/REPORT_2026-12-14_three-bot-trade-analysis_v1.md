# Trade analysis of the three live bots - where the losses came from (data to 14 Dec 08:30 Brisbane)

Written 14 Dec 2026 by Claude (Claude Code session) for the owner and for Duet. Source: the bots' own live ledgers and decision logs, copied read-only from the VPS.
Method: five analysts + one bid/ask analyst each wrote their own scripts; a separate checker then recomputed every number from the raw files without reading the first script.
Checker result: 56 claims confirmed, 16 marked "overstated" (numbers right, sample too small or one cell carrying it), 1 wrong (a proposed next step, corrected below). No bot was changed.
Reading guide: "n / won" = settled filled trades and wins. Under ~30 trades a cell is noise-sized. Break-even win rate is about the price paid plus the fee.

## 1. The whole wallet
| | trades | won | avg price | P&L | note |
|---|---|---|---|---|---|
| All three bots, whole live record | 294 | 174 (59.2%) | 0.57 | **+$27.50** (+-$47) | not distinguishable from zero |
| E2 (15m, before the open) | 125 | 66 (52.8%) | 0.50 | +$18.70 | older model 79 trades -$6.42; current E2 model 46 trades, 27 won, +$25.13 |
| w15 (15m, in the window) | 141 | 93 (66.0%) | 0.65 | +$0.97 | break-even is 65.7%: flat to the cent |
| 5m bot | 28 | 15 (53.6%) | 0.49 | +$7.82 | one day of data |
| Current setup only (since 13 Dec 16:40 Brisbane) | 73 | 46 (63.0%) | 0.56 | +$23.73 (+-$23) | all three positive, each under one standard error |
One day carries the total: 13 Dec +$53.44 (103 trades); every other day together -$25.94 (191 trades). Largest fall of the combined balance: $61.15 (10-12 Dec); the wallet is $19.80 below its 14 Dec 00:30 high. Most money at risk at one moment: $17.37.

## 2. Where the losses came from, largest first (dollars on real trades)
| # | Source | Trades | Result | How firm |
|---|---|---|---|---|
| 1 | **w15: BTC entered after second 300 of the window** | 22, 9 won (41%) | **-$31.38** | suggestive (found by looking; BTC before second 300: 28 trades, 21 won, +$11.95; ETH late: 18, 13 won, +$5.29) |
| 2 | **w15: asks 0.65-0.75 entered after second 300** (largely the same trades as 1) | 22, 9 won | -$32.52 | suggestive (same band before second 300: 21, 18 won, +$17.51) |
| 3 | **E2 under the older model, 10 Dec** | 34, 13 won | -$26.27 | solid as a fact; that model no longer trades |
| 4 | **XRP on E2** (both models) | 28, 10 won (36%) | -$20.65 | suggestive: E2's XRP forecasts over all windows are not worse than other coins; in a wider paper sample XRP won 27 of 48 |
| 5 | **E2 buying at 0.53 or dearer** | 35, 16 won | -$19.28 | suggestive; carried by XRP (1 of 6) and SOL (5 of 12); BTC and ETH were positive there |
| 6 | **5m bot buying at 0.53 or dearer** | 7 live, 1 won | -$15.88 | noise-sized live; on 240 paper signals ask 0.54+ won 29 of 78 (-$82 on paper) while ask under 0.50 won 53 of 90 (+$75) |
| 7 | **w15 version 1.3, its first four hours (12 Dec)** | 17, 9 won | -$13.92 | all of it is 4 trades at seconds 480-600, all XRP |
| 8 | **w15: three or more coins bought the same way in one window, late** | 14, 6 won | -$14.15 | noise-sized; cannot recur with two coins live |
| 9 | **E2 at the new $4 base stake (13-14 Dec)** | 6, 1 won | -$12.15 | noise-sized |
| 10 | **XRP on the 5m bot** | 4, 0 won | -$11.99 | noise-sized (dry-run XRP was break-even to positive) |
| 11 | **E2 partial fills** (thin top of book on BNB, DOGE, $4 SOL) | 16, 6 won | -$7.05 | noise-sized; a 5-share top level cuts the stake |
Not losses but money not made: w15 signals stopped by the old $120 / $240 caps (25 distinct markets, 19 won) and by the 12 Dec pause (13 signals, 11 won, about +$11). The cap is now $400.

## 3. What is NOT a source of loss (checked)
- **Fills are not picking us off.** w15's unfilled orders would have won 16 of 25 (64%), the same as its filled ones (66%). E2: 6 of 12 unfilled vs 52.8% filled.
  (This corrects my 12 Dec note that the missed fills were the better trades: over the whole record they were not.) w15's unfilled rate fell from 18% to 6% (2 of 34) since BTC + ETH only.
- **Slippage:** close to zero on all three bots; w15 pays slightly less than the ask it saw.
- **Latency:** decision to send is a fraction of a second and does not separate filled from unfilled orders. Binance feed 122 ms; decision price fresh in 21 of 21 checked.
- **Paper vs live delay (12 Dec, w15):** the median live entry is 1 second EARLIER than the simulator. The 15-second average came from 25 entries that were 30+ s late
  (they lost 11c a share): the bot refused signals in 9 markets because its Polymarket price feed had stalled, and the caps blocked others.
- **Two bots against each other:** E2 and w15 never held the same coin in the same market. Overlaps (23 of 193 quarter-hours) earned about the same as the rest.
- **Up vs Down, hour of day, book imbalance, spread on its own:** no stable pattern (the two halves of E2's record point opposite ways by hour).
- **Late turnarounds in general:** sides priced 65-85c with five minutes left won as often as priced on 11 and 12 Dec.

## 4. Each factor separately (details and tables in the sections below)
| Factor | E2 | w15 | 5m |
|---|---|---|---|
| Coin | BNB, ETH, BTC carry it; SOL flat; XRP loses | ETH +$18.69 (41, 31 won); BTC -$19.42 (50, 30 won); SOL and XRP slightly positive when switched off | BTC, ETH positive; XRP 0 of 4 |
| Side | Down +$20.03, Up -$1.33 (gap only in the current-model period) | Up better overall; gap gone since 13 Dec | Down better, under two standard errors |
| Day | 10 Dec worst (older model); 13 Dec best | 12 Dec negative, 13 Dec +$25.52 | 13 Dec +$7.50, 14 Dec +$0.33 |
| Hour | no stable pattern | 13 Dec evening block carries the gain | unreadable |
| Price paid (ask) | 0.47-0.50 best (+17.8c, 31); 0.53+ loses (-10.0c, 35) | 55-65 flat; 65-75 loses when late; 75-80 wins | under 0.50 wins, 0.54+ loses (paper) |
| Bid-ask spread | wider spread -> more partial fills (7 of 19), not more misses | bids not recorded by the bot | 3c+ spread: 2 of 8 won (one day) |
| Depth at the best ask | thin (under 2x our size): 11 of 24 won, 10 partials; deep: 16 of 22 won | n/a | always deep |
| Room between limit and ask | ask at the cap (0c room): 28 of 60 won, -$11.61, most short fills; 1c+ room: 38 of 65 won, +$30.32 | limit = ask on every order | 0c room: 4 of 10; 2c+: 8 of 12 |
| Time into the window | n/a (before the open) | before second 300: 55 of 75 won, +$29.40; after: 38 of 66, -$28.44 | n/a |
| Model confidence | calibrated over 1,551 windows; unreadable on 46 trades | over-confident by 4-5 points; a bigger stated edge did not do better | NOT calibrated: stated 0.60+ won 27 of 71 (38%) - those are the dear signals |
| Order size | sized-up trades did no better than base | fixed 5 shares; a loss costs about twice what a win pays | fixed $3 |
| Fill vs miss | 12 unfilled, 6 would have won | 26 unfilled, 16 of 25 would have won | 3 misses, cannot be scored |
| Bots at once | no same-market overlap with w15 | - | only overlaps on BTC with the 15m bots |
| Fees | 1.74c a share before, 0.41c now (1.3c of E2's improvement is fees) | about 0.2c (BTC 5x the others) | BTC break-even 1.2c higher |

## 5. Next concrete checks (rules to be written before scoring; nothing changes live from this report)
1. w15: "no entry at ask 0.65 or higher after second 300" and the plain "no entry after second 300 on BTC", scored on the 13-17 Dec judge days as description and judged on 19-25 Dec.
   (My own screen yesterday found the same direction on older data: entries at 0.70+ after second 480 lost 9.2c on 36 fills.)
2. 5m: two candidate caps, ask under 0.50 and ask under 0.54, scored on fresh days; and the model chance tested inside a fixed ask band (price and chance are tangled).
3. E2: the rule called "3c" works like 5c and has fired on only 56 of 1,587 windows. A looser 3c paper threshold gives 179 windows, 104 won (58.1%), about +6.9c before fees:
   replay the 3-5c band with book depth and fees.
4. E2 XRP: live says 10 of 28; the wider paper sample says 27 of 48. Re-score with depth and fees before deciding XRP either way.
5. E2 thin books: give the limit 1c of room, or cap the order to the size at the best ask, on BNB / DOGE / SOL - test on the decision records first.
6. w15: the Polymarket price-feed stalls (9 markets refused on 12 Dec) - count them per day from the bot log.
7. Re-run this whole report at about 300 trades in the current setup (73 now).

---
# DETAIL - every analyst's tables and findings, with the checker's verdicts

## E2 (15-minute, before the open)

**Checked headline:** E2's whole live record is 125 settled fills, 66 won (52.8% +-4.5) at 0.500 paid per share (fee 1.23c/share, break-even about 51.3%), +$18.70 (+2.5c/share, z about +0.3): not distinguishable from break-even. All the profit is in the 46 E2-decided fills since 11 Dec 14:30 Brisbane (39 distinct windows): 27 won (58.7% +-7.3), +$25.13 (+8.8c/share, z about +1.1), against -$6.42 on the 79 older-model fills (39 won, 49.4%); 1.3c/share of that improvement is lower fees, not the model. Last two Brisbane days: 22 fills, 13 won, +$10.40 = 13 Dec +$20.42 (11 of 15) and 14 Dec to 08:30 -$10.02 (2 of 7, all in the stated-chance 0.57+ / dearer-ask group at the $4 base), both noise-sized. The live rule has fired on only 56 of 1,587 E2 windows, so the fill count, not the paper record, is the binding sample.

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *suggestive* [see checker notes] The whole live record is slightly positive but statistically flat; the gain comes entirely from the E2-decided period, and even that is not yet separated from luck.
  - Numbers: Whole: n 125, won 66 (52.8% +-4.5), avg price 0.500, fee 1.23c/share, break-even ~51.2%, P&L +$18.70 (SE 33.59), +2.5c/share, z +0.36. E2-decided: n 46, won 27 (58.7% +-7.3), price 0.499, fee 0.41c/share, break-even ~50.3%, +$25.13 (SE 21.19), +8.8c/share, z +1.14. Older model: n 79, won 39 (49.4% +-5.6), -$6.42.
  - Next check: Keep the same table running until E2-decided reaches about 150 settled fills; at 58.7% the z would pass 2 near n = 140.
- *solid* [see checker notes] Fees fell sharply between the two periods, which accounts for about 1.3c/share of the improvement independent of the model.
  - Numbers: Fee per dollar filled by Brisbane day: 3.45-3.55% on 7-10 Dec, 2.34% on 11 Dec, 0.51% on 12 Dec, 0.98% on 13 Dec, 1.09% on 14 Dec. Fee per share: older 1.74c, E2-decided 0.41c (BTC E2 trades 1.25c, other coins 0.25c).
  - Next check: Confirm from the fee field per coin why BTC still books 1.25c/share while the other coins book 0.25c.
- *noise-sized* [see checker notes] Profit carriers in the E2-decided period are BNB, ETH and BTC; SOL is flat on the most trades; XRP is the only losing coin. Every coin cell is under 30 trades.
  - Numbers: E2-decided: BNB 8/6 won +11.60; ETH 3/3 +10.89; BTC 7/5 +6.25; DOGE 5/3 +3.11; SOL 14/7 +1.35; XRP 9/3 -8.06. Whole record: ETH 20/12 +14.20; BNB 8/6 +11.60; BTC 23/14 +9.73; DOGE 5/3 +3.11; SOL 41/21 +0.72; XRP 28/10 -20.65.
  - Next check: SOL is the largest cell (41 whole, 14 E2) at exactly break-even: compare SOL fills against SOL all-window calibration (255 windows, 55.7% realised vs 55.0% stated) to see whether the 3c rule selects the weaker SOL windows.
- *noise-sized* [see checker notes] XRP looks the same under E2 as under the older model in live trades, but the sample is 9 trades and the model's XRP forecasts over all windows are not worse than other coins. The live XRP loss is concentrated in UP orders.
  - Numbers: XRP older: 19 trades, 7 won (36.8% +-11.1), -12.59, -11.7c/share. XRP E2-decided: 9 trades, 3 won (33.3% +-15.7), -8.06, -13.8c/share (z -0.96 vs break-even 49.4%). XRP E2 UP 0 of 4 (-12.05), DOWN 3 of 5 (+3.99). XRP whole 28/10, z -1.58. E2 signals passing the rule incl. 5 unsent after switch-off: 16, 6 won (37.5% +-12.1). All 261 XRP windows: E2 stated 54.8%, realised 58.6% +-3.0. E2-decided XRP minus non-XRP win rate: -31.5 pts, SE 17.6, z -1.80.
  - Next check: Keep logging XRP signals in paper (5 since switch-off, 1 won) and re-read at 40+ qualified XRP signals; separately test whether the XRP ask at decision is systematically nearer the true chance than on other coins (qualified XRP signals 37.5% vs all XRP windows 58.6%).
- *suggestive* [see checker notes] E2's stated chance is well calibrated across all 1,551 decision windows; within the 46 traded fills the calibration is unreadable, and the band around 0.57-0.60 underperformed.
  - Numbers: All windows: stated 54.8%, realised 55.8% +-1.3; each band within about one SE (0.57-0.60: 232 windows, 58.3% stated vs 56.0% +-3.3) except 0.64+ (22 windows, 20 won). Traded: stated 56.2% vs realised 58.7% +-7.3 overall; band 0.57-0.60: 13 trades, 5 won (38.5% +-13.5), price 0.520, -12.25; bands under 0.57: 28 trades, 19 won, +35.83.
  - Next check: On the all-window records, compute realised win rate conditional on (stated chance minus ask) >= 3c, by stated band; that isolates whether the 3c filter at higher stated chances selects windows where the market disagrees correctly.
- *suggestive* [see checker notes] Cheaper fills did better than dearer ones; the pattern holds in the same direction in both model periods only for the 0.47-0.499 band.
  - Numbers: Whole: paid 0.47-0.499: 31 trades, 21 won (67.7% +-8.4), +39.87 (SE 16.04), z +2.10 vs break-even 48.9% (one of five bands, so discount for multiple looks). Paid >=0.53: 33 trades, 15 won, -19.00. Older model 0.47-0.499: 18/11 +14.54; E2 0.47-0.499: 13/10 +25.34. Older <0.47: 15/5 -12.88 vs E2 <0.47: 7/5 +10.82 (opposite signs).
  - Next check: Use the decision files' all-window books: for every window where the rule passed, tabulate result by ask band, to get a larger n than the 46 to 125 fills.
- *noise-sized* [see checker notes] Edge-based sizing has not helped so far: the sized-up trades did no better than base-stake trades, and the larger-stake group as a whole lost.
  - Numbers: E2 stake $3.00: 29 trades, 20 won, +32.12, +19.4c/share. Stake >$3: 17 trades, 7 won (41.2% +-11.9), -6.99, -5.9c/share. Of those 17: sized up on edge >=6c: 10 trades, 5 won, +2.29; base raised to $4 (13-14 Dec): 6 trades, 1 won, -12.15; one $4 BNB win. By stated edge: <5c 14/7 -2.19; 5-6c 7/4 +3.60; >=6c 10/5 +2.29. Counterfactual on the 31 trades with a sizing record: actual +3.69 vs flat $3 +5.25.
  - Next check: Test the sizing rule on the all-window paper records: does realised win rate rise with stated edge (p2e_side minus ask)? That gives hundreds of windows instead of 31 trades.
- *noise-sized* [see checker notes] DOWN orders carry the profit in both the whole record and the E2 period; UP orders are at break-even.
  - Numbers: Whole: DOWN 45/26 (57.8% +-7.4) +20.03; UP 80/40 (50.0% +-5.6) -1.33. E2-decided: DOWN 21/14 (66.7% +-10.3) +23.16, +18.0c/share; UP 25/13 (52.0% +-10.0) +1.97. Older: DOWN 24/12 -3.13; UP 55/27 -3.30 (no side difference).
  - Next check: Check on the all-window records whether E2's calibration differs by side (side2e Up vs Down), and whether the market drifted down over 11-14 Dec, which would explain it without any model skill.
- *noise-sized* [confirmed] Hour-of-day blocks show no stable pattern: the E2 period and the older period point in opposite directions.
  - Numbers: E2-decided: 06-12 Brisbane 14/5 -12.77; 12-18 16/11 +19.30; 18-24 9/7 +16.88; 00-06 7/4 +1.71. Older: 06-12 16/10 +11.52; 12-18 14/5 -12.10; 18-24 19/8 -9.62; 00-06 30/16 +3.77. Whole record: all four blocks between 50.0% and 54.1%.
- *noise-sized* [see checker notes] Partial fills did worse than full fills, consistent with thin books on the weaker windows, but the count is small.
  - Numbers: Whole: FILLED 109/60 (55.0% +-4.8) +25.76; PARTIAL 16/6 (37.5% +-12.1) -7.05. E2-decided: FILLED 36/23 +31.02 (+13.3c/share); PARTIAL 10/4 -5.90 (-11.6c/share). E2 fill price minus ask at decision: mean +0.0002; worse in 8 of 46, better in 4.
  - Next check: From the decision-time books, record top-of-book size at the limit for each order and test whether thin size (order not fully covered) predicts a loss across all qualified signals, not just the 16 partials.
- *solid* [see checker notes] Longest losing run is 5 trades in both periods; the worst day of the whole record was under the older model.
  - Numbers: Whole/older: 5 losses on 10 Dec 02:30-03:30 Brisbane, -12.96; worst day 10 Dec, 34 trades, 13 won, -26.27; max drawdown -47.23 (whole). E2-decided: 5 losses 12 Dec 06:15-12:15 Brisbane, -14.86; worst day 14 Dec to 08:30, 7 trades, 2 won, -10.02; max drawdown -16.64.
- *noise-sized* [see checker notes] The last two Brisbane days net positive but swing hard: 13 Dec was the best E2 day and the partial 14 Dec the worst, at the new $4 base stake.
  - Numbers: 13 Dec: 15 trades, 11 won, price 0.500, +20.42 (+21.4c/share). 14 Dec to 08:30: 7 trades, 2 won, price 0.533, -10.02 (-21.8c/share). Combined: 22, 13 won (59.1% +-10.5), +10.40. By coin: ETH 3/3 +10.89; BNB 2/2 +6.11; BTC 6/4 +2.74; SOL 9/4 -2.42; XRP 2/0 -6.92. The 14 Dec trades were paid 3c dearer on average (0.533 vs 0.500).
  - Next check: Check whether the 14 Dec orders were the higher-stated-chance, higher-price kind (0.57-0.60 band) that has underperformed in the traded set; 7 trades cannot say on their own.

**Checker notes on claims not simply confirmed**

- **overstated**: Edge-based sizing has not helped: E2 stake $3: 29/20 +32.12 (+19.4c/sh); stake >$3: 17/7 (41.2%) -6.99 (-5.9c/sh); of the 17: edge>=6c sized 10/5 +2.29; base $4 -> All numbers reproduce: stake $3 29/20 +32.12 (+19.4c/sh); >$3 17/7 -6.99 (-5.9c/sh); edge>=6c 10/5 +2.29; exactly-$4 base trades 6/1 -12.15; one $4 BNB win +2.88 with no sizing record; edge <5c 14/7 -2.19; 5-6c 7/4 +3.60; actual +3.69 vs flat-$3 +5.25 on 31 trades. But the stake-$3-vs-larger contrast is mostly a time split, not a sizing effect: 14 of the 29 $3 trades pre-date the sizing record entirely, and 7 of the 17 larger-stake trades are the $4 base of 13-14 Dec (2 won, -8.41). The pure sizing test is edge>=6c vs the rest, 10 vs 21 trades, a $1.56 difference - no reading either way. On all 54 rule-passed signals (paper, at ask) win rate does rise with p2e minus ask: <5c 13/5 (38.5%), 5-6c 21/12 (57.1%), >=6c 20/13 (65.0%); also noise-sized.
- **overstated**: DOWN orders carry the profit: whole DOWN 45/26 (57.8%) +20.03, UP 80/40 (50.0%) -1.33; E2 DOWN 21/14 (66.7%) +23.16 (+18.0c/sh), UP 25/13 (52.0%) +1.97; older D -> Numbers reproduce exactly (whole DOWN 45/26 +20.03, UP 80/40 -1.33; E2 DOWN 21/14 +23.16 +18.0c/sh, UP 25/13 +1.97; older DOWN 24/12 -3.13, UP 55/27 -3.30). But the side gap exists only in the E2 period (21 vs 25 trades, difference 14.7 pts with SE about 14), and across all 1,575 E2 windows the model's side calibration points the other way: when it picks Up it realised 58.1% +-1.8 against 54.4% stated (742 windows), when it picks Down 53.4% +-1.7 against 55.1% stated (833 windows). So the live DOWN advantage is not supported by the larger sample; 'whole record' DOWN profit is just the E2 cell.
- **overstated**: Partial fills did worse: whole FILLED 109/60 (55.0%) +25.76; PARTIAL 16/6 (37.5%) -7.05; E2 FILLED 36/23 +31.02 (+13.3c/sh); PARTIAL 10/4 -5.90 (-11.6c/sh); fil -> Numbers reproduce: whole FILLED 109/60 +25.76, PARTIAL 16/6 -7.05; E2 FILLED 36/23 +31.02 (+13.3c/sh), PARTIAL 10/4 -5.90 (-11.6c/sh); fill minus decision ask mean +0.0002, worse 8, better 4. The gap is 17.5 pts with SE about 13 (z about -1.3) on 16 partials; the 'thin books on weaker windows' explanation is a guess not tested by anything in the data. Direction only.
- **wrong**: Next checks proposed by the report: use 'all-window' rule-passed records to get 'hundreds of windows' instead of 31-125 fills (ask-band table, edge table, 3c fi -> That larger sample does not exist under the live rule. Of 1,587 E2-decided windows the rule passed (order.side set) on only 56 (3.5%); 54 have results, 51 were sent, 46 became settled fills. The remaining 1,531 were rejected as 'best ask above the cap'. So rule-passed tables give 54 rows, not hundreds. Rule-passed, at decision ask, no fee: 54, 30 won (55.6% +-6.8), avg ask 0.498. By ask: <0.47 9/7; 0.47-0.499 16/11; 0.50 5/3; 0.50-0.53 14/4; >=0.53 10/5. By stated band: <0.54 16/10; 0.54-0.57 18/12; 0.57-0.60 16/5; 0.60+ 4/3. Same pattern as the fills because it is nearly the same set.

**Checker's extra finding:** 1) The rule labelled "real-ask 3c" is in practice about a 5c rule: on the 56 rule-passed E2 windows the cap sits 4.75-5.74c (mean 5.2c) below the stated chance p2e_side, and only 56 of 1,587 windows passed (about 19 a day across six coins). 2) A looser paper threshold gives a much larger and still positive sample: E2 windows where p2e_side minus top-of-book ask on the chosen side is >= 3c: 179 windows with results, 104 won (58.1% +-3.7) at average ask 0.512, about +6.9c/share before fees (z about +1.8 vs the ask). By coin: BTC 29/19, SOL 36/21, BNB 20/12, ETH 19/11, XRP 48/27 (56.2%), DOGE 27/14. By gap: 3-5c 138/79 (57.2%, ask 0.517), 5-6c 21/12, >=6c 20/13. This is paper at the displayed ask (no fill/size check, fees excluded, 0.25c-1.25c/share), but it is the natural next concrete check: replay the 3-5c band (138 windows) with book depth and fees to see whether lowering the cap offset from ~5c toward 3c adds trades at a positive margin. 3) XRP in that looser sample is 48 windows, 27 won (56.2%) versus 16 rule-passed, 6 won (37.5%): the live XRP weakness does not show up in the larger paper sample, so the XRP switch-off rests on 9-16 observations; next check is the same depth-and-fee replay for XRP alone. 4) Side calibration over all 1,575 E2 windows runs opposite to the live result: Up picks realised 58.1% +-1.8 vs 54.4% stated (z about +2.0), Down picks 53.4% +-1.7 vs 55.1% stated; the Up rate of all windows in the period was 52.0%. The live 'DOWN carries the profit' reading is therefore not supported outside the 46 fills. 5) My all-window count is 1,575 E2 windows with results (report 1,551) and XRP 267 (report 261); conclusions unchanged. Script paths: <scratchpad>/bots/work/check_E2/chk.py and <scratchpad>/bots/work/check_E2/chk2.py

**Caveats:** E2-decided is defined from the decision records (order.rule contains "[S1 as E2]" or models == ["E2"]); the first such live row is t0 11 Dec 04:30 UTC (14:30 Brisbane). Decision files only exist from 11 Dec UTC, so the 96 ledger rows of 7-10 Dec have no stated chance and calibration covers the E2 period only. | The E2 stated chance used is p2e_side: stated edge plus ask matches it to within 1.25c on all 31 trades with a sizing record (mean gap -0.44c), while p_side differs by up to 5.8c. | Only 46 E2-decided settled fills exist. Every coin, day, hour, price-band and stake cell inside the E2 period is under 30 trades, so those splits are noise-sized; the SEs shown are simple binomial/sd figures and ignore that coins in the same 15-minute window move together, so true uncertainty is somewhat larger. | Many splits were examined; a single cell at z about 2 (price 0.47-0.499) is expected by chance among this many looks. | Three orders on 9 Dec 20:30 UTC (BTC, ETH, SOL) are POST_UNKNOWN with no fill or P&L booked; all three sides won. If they actually filled, the older-model P&L is understated by roughly three winning $3 trades. This needs checking against the exchange trade history. | P&L is the bot's own booking; it reconciles with shares x outcome minus cost minus fee on every settled row (0 mismatches over 2c), and ledger outcomes agree with outcomes.jsonl wherever both exist (0 mismatches, 2 windows missing from outcomes.jsonl). | The stake >$3 group mixes two things: edge-based sizing above base (10 trades) and the base stake rising from $3 to $4 on 13-14 Dec (7 trades); they are separated in the sizing table. | The all-window calibration and the qualified-signal table are paper quantities at the decision-time ask, not fills; the qualified-signal table omits windows with no official result yet. | 14 Dec Brisbane covers only 00:00-08:30.

### Scopes (settled filled live trades; SE in brackets; P&L SE = sd x sqrt(n))

| scope | n | won | win rate (SE) | avg price | fee/share | P&L $ (SE) | c/share |
|---|---|---|---|---|---|---|---|
| Whole live record (7-14 Dec) | 125 | 66 | 52.8% (4.5) | 0.500 | 1.23c | +18.70 (33.59) | +2.5c |
| Older model (before 11 Dec 14:30 Brisbane) | 79 | 39 | 49.4% (5.6) | 0.501 | 1.74c | -6.42 (25.84) | -1.4c |
| E2-decided | 46 | 27 | 58.7% (7.3) | 0.499 | 0.41c | +25.13 (21.19) | +8.8c |
| E2-decided excl XRP | 37 | 24 | 64.9% (7.8) | 0.501 | 0.45c | +33.19 (18.16) | +14.7c |
| 13 Dec Brisbane | 15 | 11 | 73.3% (11.4) | 0.500 | 0.49c | +20.42 (11.35) | +21.4c |
| 14 Dec Brisbane (to 08:30) | 7 | 2 | 28.6% (17.1) | 0.533 | 0.58c | -10.02 (8.07) | -21.8c |
| 13+14 Dec Brisbane | 22 | 13 | 59.1% (10.5) | 0.510 | 0.52c | +10.40 (15.20) | +7.4c |

### By coin: whole record vs E2-decided only

| coin | whole n | won | win rate (SE) | price | P&L $ | c/share | E2 n | E2 won | E2 win rate (SE) | E2 price | E2 P&L $ | E2 c/share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC | 23 | 14 | 60.9% (10.2) | 0.507 | +9.73 | +7.0c | 7 | 5 | 71.4% (17.1) | 0.508 | +6.25 | +14.0c |
| ETH | 20 | 12 | 60.0% (11.0) | 0.497 | +14.20 | +12.0c | 3 | 3 | 100% | 0.498 | +10.89 | +50.0c |
| SOL | 41 | 21 | 51.2% (7.8) | 0.500 | +0.72 | +0.3c | 14 | 7 | 50.0% (13.4) | 0.497 | +1.35 | +1.5c |
| XRP | 28 | 10 | 35.7% (9.1) | 0.494 | -20.65 | -12.4c | 9 | 3 | 33.3% (15.7) | 0.491 | -8.06 | -13.8c |
| BNB | 8 | 6 | 75.0% (15.3) | 0.514 | +11.60 | +25.9c | 8 | 6 | 75.0% (15.3) | 0.514 | +11.60 | +25.9c |
| DOGE | 5 | 3 | 60.0% (21.9) | 0.485 | +3.11 | +11.7c | 5 | 3 | 60.0% (21.9) | 0.485 | +3.11 | +11.7c |
| ALL | 125 | 66 | 52.8% (4.5) | 0.500 | +18.70 | +2.5c | 46 | 27 | 58.7% (7.3) | 0.499 | +25.13 | +8.8c |

### By side

| scope | side | n | won | win rate (SE) | avg price | P&L $ (SE) | c/share |
|---|---|---|---|---|---|---|---|
| Whole | DOWN | 45 | 26 | 57.8% (7.4) | 0.498 | +20.03 (20.20) | +7.4c |
| Whole | UP | 80 | 40 | 50.0% (5.6) | 0.501 | -1.33 (26.72) | -0.3c |
| E2-decided | DOWN | 21 | 14 | 66.7% (10.3) | 0.495 | +23.16 (13.60) | +18.0c |
| E2-decided | UP | 25 | 13 | 52.0% (10.0) | 0.503 | +1.97 (15.88) | +1.3c |
| Older | DOWN | 24 | 12 | 50.0% (10.2) | 0.501 | -3.13 | -2.2c |
| Older | UP | 55 | 27 | 49.1% (6.7) | 0.500 | -3.30 | -1.1c |
| 13+14 Dec | DOWN | 6 | 4 | 66.7% (19.2) | 0.513 | +6.62 | +16.7c |
| 13+14 Dec | UP | 16 | 9 | 56.2% (12.4) | 0.509 | +3.78 | +3.7c |

### By Brisbane day (whole record; 11 Dec is split between models)

| day | n | won | win rate (SE) | avg price | fee/share | P&L $ (SE) | c/share | model |
|---|---|---|---|---|---|---|---|---|
| 07 Dec | 3 | 1 | 33.3% (27.2) | 0.499 | 1.74c | -2.95 | -16.8c | older |
| 08 Dec | 18 | 10 | 55.6% (11.7) | 0.489 | 1.74c | +5.93 | +5.5c | older |
| 09 Dec | 17 | 12 | 70.6% (11.1) | 0.497 | 1.74c | +21.33 | +22.3c | older |
| 10 Dec | 34 | 13 | 38.2% (8.3) | 0.505 | 1.74c | -26.27 (16.17) | -13.5c | older |
| 11 Dec | 12 | 5 | 41.7% (14.2) | 0.511 | 1.20c | -6.43 | -9.4c | 7 older (3 won, -4.47) + 5 E2 (2 won, -1.95) |
| 12 Dec | 19 | 12 | 63.2% (11.1) | 0.485 | 0.25c | +16.68 | +14.6c | E2 |
| 13 Dec | 15 | 11 | 73.3% (11.4) | 0.500 | 0.49c | +20.42 | +21.4c | E2 |
| 14 Dec (to 08:30) | 7 | 2 | 28.6% (17.1) | 0.533 | 0.58c | -10.02 | -21.8c | E2 |

### By Brisbane hour block

| block | whole n | won | win rate (SE) | P&L $ | c/share | E2 n | E2 won | E2 win rate (SE) | E2 P&L $ | E2 c/share |
|---|---|---|---|---|---|---|---|---|---|---|
| 00-06 | 37 | 20 | 54.1% (8.2) | +5.48 | +2.6c | 7 | 4 | 57.1% (18.7) | +1.71 | +3.7c |
| 06-12 | 30 | 15 | 50.0% (9.1) | -1.25 | -0.7c | 14 | 5 | 35.7% (12.8) | -12.77 | -15.0c |
| 12-18 | 30 | 16 | 53.3% (9.1) | +7.20 | +4.0c | 16 | 11 | 68.8% (11.6) | +19.30 | +20.0c |
| 18-24 | 28 | 15 | 53.6% (9.4) | +7.27 | +4.3c | 9 | 7 | 77.8% (13.9) | +16.88 | +29.5c |

Older model shows the opposite pattern (06-12: 10 of 16 won, +11.52; 12-18: 5 of 14, -12.10; 18-24: 8 of 19, -9.62), so the hour pattern does not repeat across the two halves of the record.

### By price paid band

| price paid | whole n | won | win rate (SE) | avg price | P&L $ (SE) | c/share | E2 n | E2 won | E2 P&L $ | E2 c/share |
|---|---|---|---|---|---|---|---|---|---|---|
| <0.47 | 22 | 10 | 45.5% (10.6) | 0.453 | -2.06 (15.21) | -1.4c | 7 | 5 | +10.82 | +23.9c |
| 0.47-0.499 | 31 | 21 | 67.7% (8.4) | 0.478 | +39.87 (16.04) | +21.0c | 13 | 10 | +25.34 | +30.1c |
| 0.50-0.529 | 39 | 20 | 51.3% (8.0) | 0.510 | -0.11 (18.18) | 0.0c | 17 | 8 | -5.30 | -5.2c |
| 0.53-0.559 | 22 | 10 | 45.5% (10.6) | 0.537 | -12.51 (13.09) | -10.2c | 6 | 2 | -7.99 | -23.0c |
| >=0.56 | 11 | 5 | 45.5% (15.0) | 0.568 | -6.49 (8.84) | -11.0c | 3 | 2 | +2.26 | +13.2c |

Paid under 0.50: whole 53 trades, 31 won; paid 0.50 or more: 72 trades, 35 won.

### Stake size and edge-based sizing

| split | n | won | win rate (SE) | avg price | P&L $ (SE) | c/share |
|---|---|---|---|---|---|---|
| Whole: stake $3.00 | 108 | 59 | 54.6% (4.8) | 0.499 | +25.69 (30.08) | +4.1c |
| Whole: stake >$3 (all E2-decided) | 17 | 7 | 41.2% (11.9) | 0.503 | -6.99 (14.73) | -5.9c |
| E2: stake $3.00 | 29 | 20 | 69.0% (8.6) | 0.496 | +32.12 (14.40) | +19.4c |
| E2: base stake, base $3 (edge under ~6c) | 15 | 10 | 66.7% (12.2) | 0.501 | +13.56 | +15.3c |
| E2: base stake, base $4 (13-14 Dec) | 6 | 1 | 16.7% (15.2) | 0.514 | -12.15 | -30.6c |
| E2: sized up above base (edge >=6c) | 10 | 5 | 50.0% (15.8) | 0.490 | +2.29 (11.57) | +3.2c |
| E2: BNB/DOGE (no sizing record) | 15 | 11 | 73.3% (11.4) | 0.497 | +21.44 | +25.6c |
| E2 by stated edge <5c | 14 | 7 | 50.0% (13.4) | 0.505 | -2.19 | -2.5c |
| E2 by stated edge 5-6c | 7 | 4 | 57.1% (18.7) | 0.505 | +3.60 | +9.0c |
| E2 by stated edge >=6c | 10 | 5 | 50.0% (15.8) | 0.490 | +2.29 | +3.2c |

Counterfactual on the 31 trades with a sizing record: actual +3.69; rescaled to base stake +3.11; rescaled to flat $3 +5.25.

### Calibration: E2 stated chance for its side (p2e_side) vs realised

Traded (46 E2-decided fills):

| stated band | n | mean stated | won | realised (SE) | realised - stated | avg price | P&L $ | c/share |
|---|---|---|---|---|---|---|---|---|
| 0.50-0.54 | 13 | 52.6% | 9 | 69.2% (12.8) | +16.7 pts | 0.467 | +18.48 | +22.0c |
| 0.54-0.57 | 15 | 55.4% | 10 | 66.7% (12.2) | +11.3 pts | 0.490 | +17.35 | +19.0c |
| 0.57-0.60 | 13 | 58.5% | 5 | 38.5% (13.5) | -20.0 pts | 0.520 | -12.25 | -15.2c |
| 0.60-0.64 | 5 | 61.9% | 3 | 60.0% (21.9) | -1.9 pts | 0.561 | +1.55 | +5.5c |
| ALL | 46 | 56.2% | 27 | 58.7% (7.3) | +2.5 pts | 0.499 | +25.13 | +8.8c |

Every decision record since E2 started, traded or not (1,551 windows with an official result, six coins):

| stated band | n windows | mean stated | side won | realised (SE) | realised - stated |
|---|---|---|---|---|---|
| 0.50-0.52 | 362 | 51.0% | 182 | 50.3% (2.6) | -0.7 pts |
| 0.52-0.54 | 381 | 53.0% | 206 | 54.1% (2.6) | +1.1 pts |
| 0.54-0.57 | 446 | 55.5% | 258 | 57.8% (2.3) | +2.4 pts |
| 0.57-0.60 | 232 | 58.3% | 130 | 56.0% (3.3) | -2.3 pts |
| 0.60-0.64 | 108 | 61.4% | 69 | 63.9% (4.6) | +2.5 pts |
| 0.64+ | 22 | 66.8% | 20 | 90.9% (6.1) | +24.1 pts |
| ALL | 1551 | 54.8% | 865 | 55.8% (1.3) | +1.0 pts |

Per coin, all windows (stated vs realised): BTC 261: 54.7% vs 57.1% (3.1); ETH 261: 54.4% vs 53.3% (3.1); SOL 255: 55.0% vs 55.7% (3.1); XRP 261: 54.8% vs 58.6% (3.0); BNB 257: 54.9% vs 56.0% (3.1); DOGE 256: 55.1% vs 53.9% (3.1).

### XRP: older model vs E2-decided, and E2 signals that passed the rule

| split | n | won | win rate (SE) | avg price | P&L $ (SE) | c/share |
|---|---|---|---|---|---|---|
| XRP whole | 28 | 10 | 35.7% (9.1) | 0.494 | -20.65 (16.07) | -12.4c |
| XRP older model | 19 | 7 | 36.8% (11.1) | 0.496 | -12.59 (12.73) | -11.7c |
| XRP E2-decided | 9 | 3 | 33.3% (15.7) | 0.491 | -8.06 (9.79) | -13.8c |
| XRP E2 UP | 4 | 0 | 0% | 0.502 | -12.05 | -50.5c |
| XRP E2 DOWN | 5 | 3 | 60.0% (21.9) | 0.483 | +3.99 | +11.6c |
| non-XRP whole | 97 | 56 | 57.7% (5.0) | 0.502 | +39.35 (29.00) | +6.9c |
| non-XRP older model | 60 | 32 | 53.3% (6.4) | 0.502 | +6.16 (22.29) | +1.8c |
| non-XRP E2-decided | 37 | 24 | 64.9% (7.8) | 0.501 | +33.19 (18.16) | +14.7c |

E2 signals that passed the 3c rule since 11 Dec 04:30 UTC, with official result (includes the 5 XRP signals after XRP was switched off):

| coin | signals | side won | win rate (SE) | avg ask at decision |
|---|---|---|---|---|
| BTC | 7 | 5 | 71.4% (17.1) | 0.513 |
| ETH | 3 | 3 | 100% | 0.513 |
| SOL | 14 | 8 | 57.1% (13.2) | 0.491 |
| XRP | 16 | 6 | 37.5% (12.1) | 0.494 |
| BNB | 7 | 5 | 71.4% (17.1) | 0.503 |
| DOGE | 7 | 3 | 42.9% (18.7) | 0.494 |
| ALL | 54 | 30 | 55.6% (6.8) | 0.498 |
| ALL ex XRP | 38 | 24 | 63.2% (7.8) | 0.500 |

The 5 XRP signals not sent after the switch-off: 1 won of 5.

### Losing runs, worst days, fills

| item | whole record | E2-decided | older model |
|---|---|---|---|
| Longest losing run | 5 trades, 10 Dec 02:30-03:30 Brisbane, -12.96 | 5 trades, 12 Dec 06:15-12:15 Brisbane, -14.86 | 5 trades, same 10 Dec run |
| Max drawdown (trade by trade) | -47.23 | -16.64 | -38.79 |
| Worst Brisbane day | 10 Dec: 34 trades, 13 won, -26.27 | 14 Dec (to 08:30): 7 trades, 2 won, -10.02 | 10 Dec |
| Best Brisbane day | 09 Dec: 17 trades, 12 won, +21.33 | 13 Dec: 15 trades, 11 won, +20.42 | 09 Dec |

| order status | whole n | E2-decided n | settled result (E2-decided) |
|---|---|---|---|
| FILLED | 109 | 36 | 23 won of 36, +31.02, +13.3c/share |
| PARTIAL | 16 | 10 | 4 won of 10, -5.90, -11.6c/share |
| NOT_FILLED | 12 | 3 | side won 1 of 3 (older: 5 of 9) |
| BLOCKED / ERROR | 3 / 4 | 1 / 1 | side won 1 of 1 / 1 of 1 |
| POST_UNKNOWN | 3 | 0 | 9 Dec 20:30 UTC, BTC/ETH/SOL, all three sides won, no fill or P&L booked |

## w15 (15-minute, in the window)

**Checked headline:** w15 live record is flat: 141 settled fills, 93 won (66.0% +-4.0) at an average price of 0.651 (break-even 65.7%), P&L +$0.97 on $465.33 staked (+0.14 c/share, window-clustered SE about +-$31, 88 windows). The BTC+ETH-only period from 13 Dec 06:40 UTC is 32 fills, 23 won (71.9% +-7.9), +$8.10 (+4.97 c/share, SE +-$12.6) - better, but not distinguishable from the earlier record (z = 0.8), and inside it ETH is +$8.69 (14 fills) while BTC is flat at -$0.58 (18 fills, 66.7% won vs 66.7% break-even). The one split that stands out in the whole record is narrower than the report says: the 'late entry' loss is BTC only - BTC entered at s>=300 is 22 fills, 9 won (40.9% +-10.5), -$31.38 +-11.6, while BTC before s 300 is 28 fills, 21 won, +$11.95 and ETH after s 300 is 18 fills, 13 won, +$5.29. It was found by looking on 22 trades, so it needs a test on data not used here (pre-12-Dec w15 paper/backtest, BTC s>=300, cut-off written down first).

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *solid* [see checker notes] The whole live record is break-even to the cent: the win rate sits on the break-even line.
  - Numbers: 141 settled fills, 93 won = 66.0% +-4.0; avg price 0.651, break-even 65.7%; P&L +$0.97 on $465.33 staked, fees $3.77; +0.14 c/share; window-clustered SE of the total +-$30.93; 88 windows, mean +$0.011 per window, t = 0.03.
  - Next check: Keep the same table running; at ~0.65 price a 3-point edge needs roughly 1,000 fills to reach 2 SE, so the useful near-term checks are the sub-splits below, not the total.
- *noise-sized* [see checker notes] The BTC+ETH-only period (from 13 Dec 06:40 UTC) is positive but is not yet distinguishable from the earlier record.
  - Numbers: C: 32 fills, 23 won = 71.9% +-7.9, price 0.657, break-even 66.4%, +$8.10 +-12.38, +4.97 c/share. Earlier BTC/ETH (A+B): 59 fills, 38 won = 64.4% +-6.2, -$8.84. Two-proportion z = 0.72 (BTC/ETH only), 0.80 (vs all earlier fills). 27 windows, t = 0.64.
  - Next check: Re-run work/w15_analysis.py when period C reaches ~100 fills (about 4-5 more days at the current ~17 fills per day).
- *suggestive* [see checker notes] The 13-14 Dec improvement is NOT broad: it is carried by ETH, by early entries (s 60-180) and by one evening block. Removing any one of those leaves period C at or below break-even.
  - Numbers: C ETH 14 fills / 11 won / +$8.69; C BTC 18 / 12 / -$0.58 (66.7% won vs 66.7% break-even). C s 60-180: 16 / 13 / +$11.39; rest of C: 16 / 10 / -$3.29. Sun 13 Dec 18-24 Brisbane: 14 / 12 / +$14.26; Mon 14 Dec: 17 / 11 / -$3.10. W/L sequence in C starts L then 11 straight wins, then 11 of the next 20.
  - Next check: Track C BTC separately from C ETH; BTC is the larger half (18 of 32) and is flat.
- *suggestive* [see checker notes] Entry second is the most consistent split in the record: entries before s 300 make money, entries after s 300 lose it, and the pattern repeats in both periods and inside BTC/ETH alone.
  - Numbers: s<300: 75 fills, 55 won (73.3%), +$29.40. s>=300: 66 fills, 38 won (57.6%), -$28.43, at the same average price (0.646-0.656). A+B: 53/38/+$17.63 vs 56/32/-$24.77. C: 22/17/+$11.77 vs 10/6/-$3.66. Worst cell 480-600: 22 fills, 11 won (50.0% +-10.7) vs break-even 66.0%, -$18.11 +-12.13. A+B BTC/ETH only: s<300 29 fills 22 won +$13.58; s>=300 30 fills 16 won -$22.41.
  - Next check: Difference in win rate is 15.7 points with a combined SE of about 8 (roughly 2 SE) and it was found by looking, so test it on data not used here: replay the s<300 vs s>=300 split on the w15 paper/backtest record from before 12 Dec, with the cut-off written down first.
- *suggestive* [see checker notes] BTC is the losing coin and ETH the winning coin across the whole record; SOL and XRP together were slightly positive when they were switched off.
  - Numbers: BTC 50 fills, 30 won (60.0% +-6.9) vs break-even 67.4%, -$19.42 +-17.17. ETH 41 fills, 31 won (75.6% +-6.7) vs 66.3%, +$18.69 +-13.39. SOL 25 / 17 / +$2.93. XRP 25 / 15 / -$1.23 (XRP was 0 of 4 in v1.3 = -$13.94, then 15 of 21 = +$12.71 under v1.5). SOL+XRP under v1.5 (period B): 44 fills, 30 won, +$13.06 +-18.14.
  - Next check: BTC vs ETH gap is 15.6 points, about 1.6 SE; check whether BTC's loss sits in s>=300 entries (cross coin x second) and compare BTC fee per share (higher in the ledger: ~1.1c vs ~0.2c for ETH on the sample rows) before reading it as a coin effect.
- *noise-sized* [see checker notes] UP trades have beaten DOWN trades overall, but the gap disappears in period C.
  - Numbers: UP 54 fills, 40 won (74.1% +-6.0), +$22.33. DOWN 87 fills, 53 won (60.9% +-5.2), -$21.37. A+B: DOWN 62 / 35 (56.5%) / -$27.58; UP 47 / 35 (74.5%) / +$20.44. C: DOWN 25 / 18 (72.0%) / +$6.21; UP 7 / 5 / +$1.89.
  - Next check: The A+B DOWN loss overlaps with the 3+ same-window cluster below; split DOWN by cluster size to see if it is the same trades.
- *noise-sized* [see checker notes] Windows where three or more coins filled on the same side lost heavily; two-coin windows did best. With two coins live this cell can no longer occur.
  - Numbers: 3+ fills: 27 trades, 12 won (44.4% +-9.6) vs break-even 65.2%, -$28.27 +-17.34 (these are few windows, so highly correlated - effectively ~8-9 independent bets). 2 fills: 48 / 37 (77.1%) / +$28.00. 1 fill: 66 / 44 (66.7%) / +$1.24.
  - Next check: Count the distinct 3+ windows and their side; if the four-coin setup is revisited, test a cap of two same-side fills per window on older paper data.
- *suggestive* [see checker notes] The model's chance (ps) is over-confident by about 4-5 points on average; it ranks trades only at the top. The larger the claimed edge, the worse the result.
  - Numbers: Mean ps 0.706 vs realised 66.0% (n 141); mean price 0.651, so claimed edge 5.4 points, realised 0.3. Bucket ps>=0.80: mean 0.826, 20 of 24 won (83.3%). ps 0.70-0.75: mean 0.723, 18 of 29 (62.1%). ps 0.60-0.65: mean 0.629, 21 of 36 (58.3%). Claimed edge >=7 points: 22 fills, 13 won (59.1%), -$4.78; claimed edge 2-4 points: 29 fills, 21 won (72.4%), +$8.20.
  - Next check: Each bucket is within ~1 SE of its ps, so only the overall 4.6-point gap (about 1.2 SE) is readable; fit one shrink factor on ps (ps toward price) on pre-12-Dec paper data and see whether the >=7-point-edge trades are the ones that the shrink removes.
- *noise-sized* [see checker notes] Price paid vs realised: the only bands clearly above their break-even are 55-60 and 75-80; 70-75 is the worst band, but period C reverses two of these.
  - Numbers: 55-60: 37 fills, 23 won (62.2% +-8.0) vs 57.6%, +$8.33 - but C alone is 5 of 10, -$4.25. 75-80: 21 fills, 18 won (85.7% +-7.6) vs 78.0%, +$8.07 (C: 7 of 8, +$3.66). 70-75: 18 fills, 11 won (61.1% +-11.5) vs 72.5%, -$10.24 (C: 3 of 3). 60-65: 37 / 23 / -$0.49. 65-70: 23 / 15 / -$3.25.
  - Next check: No band has moved more than ~1 SE from break-even; revisit at 60+ fills per band.
- *solid* [see checker notes] Payoff shape: a loss costs about twice what a win pays, so the bot needs ~66% wins just to stand still, and that is exactly where it is.
  - Numbers: Avg win +$1.686 (93), avg loss -$3.247 (48), ratio 0.52; dollar break-even win rate 65.8%, actual 66.0%. Period C: +$1.604 vs -$3.198, break-even 66.6%, actual 71.9%. Slippage is favourable and small: paid 0.23c below the limit on average.
- *suggestive* [see checker notes] Trades the bot signalled but did not take would mostly have won; missed trades, not bad fills, hold the record down. Fill rate improved in period C.
  - Numbers: NOT_FILLED: 26 orders, 16 of 25 with known outcome would have won (64%, about break-even at limit 0.652). HALT-blocked: 13 orders, 11 would have won. Not sent for unhealthy book feed: 26, 20 won (77%). Not sent for $240 daily cap: 16, 15 won. Not sent for $120 cap: 9, 4 won. Fill rate: A 17 of 21 sent, B 92 of 112, C 32 of 34.
  - Next check: These wins are at the decision ask, not at a confirmed fill; for the 26 book-feed skips and 25 cap skips, check from the recorded book whether 5 shares were actually available at the limit before counting them as lost profit.

**Checker notes on claims not simply confirmed**

- **overstated**: Period C improvement is not broad: carried by ETH, by s 60-180 entries, and by one evening block; removing any one leaves C at or below break-even -> Numbers all reproduce: C ETH 14 / 11 / +$8.69; C BTC 18 / 12 / -$0.58 (66.7% vs break-even 66.7%). C s 60-180: 16 / 13 / +$11.39; rest 16 / 10 / -$3.29. Sun 13 Dec 18-24 Brisbane: 14 / 12 / +$14.26 +-7.8; Mon 14 Dec: 17 / 11 / -$3.10. Sequence L, 11 W, then 11 of 20: confirmed (LWWWWWWWWWWWLLWWWLWLWLWLWLWWWWLW). But every one of these cells is 14-18 trades, so 'carried by' is a description of 32 trades, not a finding; and Mon 14 Dec is itself mixed (00-06 Brisbane 6 of 11, -$6.93; 06-08 Brisbane 5 of 6, +$3.83). The three 'carriers' also overlap heavily (same evening trades).
- **overstated**: Entry second: s<300 makes money, s>=300 loses, in both periods and within BTC/ETH -> Totals reproduce: s<300 75 / 55 (73.3% +-5.1) / +$29.40 +-20.7; s>=300 66 / 38 (57.6% +-6.1) / -$28.44 +-20.7; prices 0.648 vs 0.655. A+B 53 / 38 / +$17.63 vs 56 / 32 / -$24.77. C 22 / 17 / +$11.77 vs 10 / 6 / -$3.67. s 480-600: 22 / 11 (50.0% +-10.7), -$18.11 +-12.5. A+B BTC/ETH: 29 / 22 / +$13.58 vs 30 / 16 / -$22.42. z = 1.97 unclustered. However it is NOT a general entry-time effect: it is BTC only. BTC s>=300: 22 fills, 9 won (40.9% +-10.5), -$31.38 +-11.6; ETH s>=300: 18 fills, 13 won (72.2%), +$5.29. SOL+XRP s>=300 together are about -$2.35 (26 fills). So more than 100% of the late-entry loss is 22 BTC trades. The 480-600 cell is also dominated by version v1.3 (period A: 0 of 4, -$14.19); under v1.5 (B) it is 9 of 15, -$3.80. 'Repeats in C' rests on 10 trades.
- **overstated**: Model chance ps over-confident by 4-5 points; larger claimed edge, worse result -> Mean ps 0.706 vs realised 66.0%; mean price 0.652; claimed edge 5.3 points (report 5.4), realised 0.3. Buckets reproduce: ps>=0.80 mean 0.826, 20 of 24 (83.3%); 0.70-0.75 mean 0.723, 18 of 29 (62.1%); 0.60-0.65 mean 0.629, 21 of 36 (58.3%); also 0.65-0.70: 18 of 27 (66.7%) and 0.75-0.80: 12 of 17 (70.6%). Edge vs price paid: >=7 points 22 / 13 (59.1%) / -$4.78 +-13.6; 2-4 points 29 / 21 (72.4%) / +$8.20 +-11.8; 4-7 points 90 / 59 / -$2.45. The 4.6-point gap is about 1.15 SE (confirmed as stated). 'Larger edge, worse result' is 22 vs 29 trades with P&L differences well inside 1 SE; measured against the limit instead of the fill the top bucket is 16 / 10 / -$1.31. Direction only.
- **overstated**: Missed trades would mostly have won: NOT_FILLED 26 (16 of 25), HALT-blocked 13 (11 won), book-feed skips 26 (20 won, 77%), $240 cap 16 (15 won), $120 cap 9 (4 w -> NOT_FILLED: 26, 16 of 25 known won (64% at mean limit 0.652 = break-even; counterfactual at the limit is about -$0.80, i.e. nothing lost there). BLOCKED (HALT): 13, 11 won; 11 of the 13 are in period A. $240 cap: 16 distinct markets, 15 won. $120 cap: 9, 4 won. Fill rates A 17/21, B 92/112, C 32/34 confirmed. WRONG COUNT on the book-feed line: the 26 rows are repeated signals on only 9 distinct coin-windows (up to 6 rows per market, consecutive seconds, e.g. SOL 1797052500 at s 282,283,284,286,397,398) in 7 windows; de-duplicated it is 9 markets, 8 won - not 26 / 20. The report also leaves out 14 signals skipped as 'E2 already traded this market' (8 of 14 won, 57% at mean ask 0.649 - below break-even). De-duplicated skipped signals total 48 markets, 35 won (73%), driven by one run of 15 of 16 under the $240 cap spread over 9 windows. 'Hold the record down' is a counterfactual at the decision ask with no confirmed fill and ~20 independent windows; direction plausible, size not established.

**Checker's extra finding:** 1) The s>=300 loss is a BTC x late-entry cell, not a general time-of-window effect: BTC s>=300 22 fills / 9 won / -$31.38 (window-clustered t = -2.7, but one of ~10+ splits examined, so expect roughly one such cell by chance); ETH s>=300 18 / 13 / +$5.29; BTC s<300 28 / 21 / +$11.95; ETH s<300 23 / 18 / +$13.40. BTC is the larger half of the current two-coin setup, so the next concrete check is BTC s>=300 on the pre-12-Dec paper/backtest record with the 300 s cut-off fixed beforehand. 2) The three 'bad' cells overlap: s>=300 outside 3+ clusters is 52 / 32 / -$14.28, inside 3+ clusters 14 / 6 / -$14.15; A+B DOWN outside 3+ clusters is only -$3.51 (38 / 24). Entries before s 300 outside 3+ clusters are 62 fills, 49 won (79.0% +-5.2), +$43.52 +-16.6 - again found by looking. 3) Version matters for the worst cell: v1.3 (period A, 17 fills) is 9 won, -$13.92, and all of its loss is 4 trades at s 480-600 (0 of 4, -$14.19) which are also XRP 0 of 4; v1.5 with four coins (period B) is 92 / 61 (66.3%) / +$6.79. 4) The report's book-feed skip count is inflated by repeated per-second signals: 9 distinct markets (8 won), not 26 (20 won); and it omits 14 signals skipped because E2 already traded the market (8 of 14 won, below break-even at mean ask 0.649). 5) By Brisbane day: Sat 12 Dec 50 / 29 / -$21.46; Sun 13 Dec 74 / 53 (71.6%) / +$25.52; Mon 14 Dec (to 07:46) 17 / 11 / -$3.10 - the whole record is one losing day and one winning day. Checker script: <scratchpad>/bots/work/check_w15/chk.py and chk2.py.

**Caveats:** Sample is two days: 141 fills in 88 windows. Almost every sub-split is under 30 trades and is marked (n<30); treat those as noise-sized. | Fills in the same window are correlated (coins move together), so the simple win-rate SE is too small; the P&L SE shown is clustered by window and is the one to trust. | The splits by second, coin, side and cluster were all looked at on the same 141 trades with no rule written beforehand; with ~10 splits, one or two 2-SE gaps are expected by chance. | Period C differs from the earlier periods in two ways at once (two coins instead of four, and a different day/market), so its result cannot be credited to dropping SOL and XRP: SOL+XRP were +$13.06 under v1.5 before they were switched off, while BTC+ETH were -$6.27 in the same period. | Periods are assigned by decision time (t0 + s). 13 BLOCKED rows store decided_at as an absolute timestamp instead of seconds from t0; the script corrects this. They carry no P&L. | P&L uses the bot's own pnl column; it was checked row by row against shares x outcome - cost - fee (0 mismatches) and outcome_up was checked against outcomes.jsonl (0 mismatches, all 141 present). One PARTIAL fill is included as a settled trade. | 'Same window, same side' fill count is across coins (the ledger has at most one w15 order per coin per window). | The 80-85 row is two fills at exactly 0.80; the 50-55 row is three fills at 0.52-0.55, outside the five requested bands. | Counterfactual wins for unfilled, blocked and unsent signals are the outcome of the chosen side only; no fill is confirmed for them.

### Whole record and period split (settled fills only; break-even = avg price + fee per share; P&L SE clustered by window)

| split | n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share |
|---|---|---|---|---|---|---|---|---|
| A: v1.3, 4 coins (12 Dec 02:42-06:40 UTC) | 17 (n<30) | 9 | 52.9% +-12.1 | 0.682 | 68.7% | -15.8 | -13.92 +-10.35 | -16.24 |
| B: v1.5, 4 coins (to 13 Dec 06:40 UTC) | 92 | 61 | 66.3% +-4.9 | 0.644 | 64.8% | +1.5 | +6.79 +-25.92 | +1.46 |
| C: v1.5, BTC+ETH only (from 13 Dec 06:40 UTC) | 32 | 23 | 71.9% +-7.9 | 0.657 | 66.4% | +5.5 | +8.10 +-12.38 | +4.97 |
| ALL | 141 | 93 | 66.0% +-4.0 | 0.651 | 65.7% | +0.3 | +0.97 +-30.93 | +0.14 |
| A BTC/ETH | 11 (n<30) | 7 | 63.6% +-14.5 | 0.671 | 67.7% | -4.1 | -2.56 | -4.62 |
| A SOL/XRP | 6 (n<30) | 2 | 33.3% +-19.2 | 0.704 | 70.6% | -37.3 | -11.36 | -37.54 |
| B BTC/ETH | 48 | 31 | 64.6% +-6.9 | 0.664 | 67.1% | -2.5 | -6.27 +-16.81 | -2.59 |
| B SOL/XRP | 44 | 30 | 68.2% +-7.0 | 0.622 | 62.4% | +5.8 | +13.06 +-18.14 | +5.84 |
| A+B BTC/ETH (like-for-like baseline for C) | 59 | 38 | 64.4% +-6.2 | 0.665 | 67.2% | -2.8 | -8.84 +-18.80 | -2.97 |

### By coin (all, then by period)

| split | n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share |
|---|---|---|---|---|---|---|---|---|
| BTC all | 50 | 30 | 60.0% +-6.9 | 0.664 | 67.4% | -7.4 | -19.42 +-17.17 | -7.69 |
| ETH all | 41 | 31 | 75.6% +-6.7 | 0.660 | 66.3% | +9.3 | +18.69 +-13.39 | +8.98 |
| SOL all | 25 (n<30) | 17 | 68.0% +-9.3 | 0.656 | 65.8% | +2.2 | +2.93 +-11.52 | +2.31 |
| XRP all | 25 (n<30) | 15 | 60.0% +-9.8 | 0.607 | 61.0% | -1.0 | -1.23 +-12.96 | -0.96 |
| A BTC | 6 | 4 | 66.7% | 0.702 | 71.2% | -4.5 | -1.36 | -4.53 |
| A ETH | 5 | 3 | 60.0% | 0.634 | 63.7% | -3.7 | -1.21 | -4.74 |
| A SOL | 2 | 2 | 100% | 0.740 | 74.2% | +25.8 | +2.58 | +25.81 |
| A XRP | 4 | 0 | 0.0% | 0.686 | 68.8% | -68.8 | -13.94 | -68.81 |
| B BTC | 26 (n<30) | 14 | 53.8% +-9.8 | 0.660 | 67.1% | -13.2 | -17.48 | -13.34 |
| B ETH | 22 (n<30) | 17 | 77.3% +-8.9 | 0.668 | 67.0% | +10.2 | +11.21 | +10.08 |
| B SOL | 23 (n<30) | 15 | 65.2% +-9.9 | 0.648 | 65.1% | +0.1 | +0.35 | +0.30 |
| B XRP | 21 (n<30) | 15 | 71.4% +-9.9 | 0.592 | 59.5% | +12.0 | +12.71 | +11.87 |
| C BTC | 18 (n<30) | 12 | 66.7% +-11.1 | 0.656 | 66.7% | -0.1 | -0.58 | -0.64 |
| C ETH | 14 (n<30) | 11 | 78.6% +-11.0 | 0.657 | 66.0% | +12.6 | +8.69 | +12.17 |

### By side

| split | n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share |
|---|---|---|---|---|---|---|---|---|
| DOWN all | 87 | 53 | 60.9% +-5.2 | 0.650 | 65.5% | -4.6 | -21.37 +-26.68 | -4.85 |
| UP all | 54 | 40 | 74.1% +-6.0 | 0.653 | 65.8% | +8.2 | +22.33 +-16.59 | +8.14 |
| A+B DOWN | 62 | 35 | 56.5% +-6.3 | 0.646 | 65.1% | -8.6 | -27.58 +-23.92 | -8.80 |
| A+B UP | 47 | 35 | 74.5% +-6.4 | 0.654 | 65.9% | +8.6 | +20.44 +-15.58 | +8.58 |
| C DOWN | 25 (n<30) | 18 | 72.0% +-9.0 | 0.659 | 66.7% | +5.3 | +6.21 +-11.16 | +4.89 |
| C UP | 7 (n<30) | 5 | 71.4% +-17.1 | 0.648 | 65.2% | +6.2 | +1.89 +-5.65 | +5.27 |
| C BTC DOWN | 16 | 11 | 68.8% | 0.654 | 66.5% | +2.2 | +1.42 | +1.75 |
| C BTC UP | 2 | 1 | 50.0% | 0.672 | 68.3% | -18.3 | -2.01 | -19.55 |
| C ETH DOWN | 9 | 7 | 77.8% | 0.669 | 67.1% | +10.7 | +4.79 | +10.48 |
| C ETH UP | 5 | 4 | 80.0% | 0.638 | 64.0% | +16.0 | +3.90 | +15.18 |

### By Brisbane day, and period C by 6-hour Brisbane block

| split | n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share |
|---|---|---|---|---|---|---|---|---|
| Sat 12 Dec | 50 | 29 | 58.0% +-7.0 | 0.659 | 66.4% | -8.4 | -21.46 +-20.89 | -8.48 |
| Sun 13 Dec | 74 | 53 | 71.6% +-5.2 | 0.642 | 64.7% | +6.9 | +25.52 +-20.42 | +6.80 |
| Mon 14 Dec (to 08:30) | 17 (n<30) | 11 | 64.7% +-11.6 | 0.669 | 67.7% | -3.0 | -3.10 +-8.46 | -3.59 |
| C: Sun 13 Dec 12-18 | 1 | 0 | - | 0.550 | 56.2% | - | -3.06 | - |
| C: Sun 13 Dec 18-24 | 14 (n<30) | 12 | 85.7% +-9.4 | 0.650 | 65.6% | +20.1 | +14.26 +-7.45 | +20.00 |
| C: Mon 14 Dec 00-06 | 11 (n<30) | 6 | 54.5% +-15.0 | 0.657 | 66.4% | -11.9 | -6.93 +-7.63 | -12.38 |
| C: Mon 14 Dec 06-12 | 6 (n<30) | 5 | 83.3% +-15.2 | 0.691 | 69.9% | +13.4 | +3.83 +-2.48 | +12.67 |

### By price paid band (all / A+B / C)

| band | ALL n | won | win rate +-SE | avg price | break-even | P&L $ | c/share | A+B n / won / P&L | C n / won / P&L |
|---|---|---|---|---|---|---|---|---|---|
| 50-55 | 3 | 1 | 33.3% (noise) | 0.534 | 54.3% | -3.37 | -20.73 | 2 / 0 / -5.92 | 1 / 1 / +2.55 |
| 55-60 | 37 | 23 | 62.2% +-8.0 | 0.571 | 57.6% | +8.33 | +4.31 | 27 / 18 / +12.57 | 10 / 5 / -4.25 |
| 60-65 | 37 | 23 | 62.2% +-8.0 | 0.618 | 62.4% | -0.49 | -0.26 | 33 / 20 / -3.05 | 4 / 3 / +2.56 |
| 65-70 | 23 (n<30) | 15 | 65.2% +-9.9 | 0.676 | 68.0% | -3.25 | -2.83 | 17 / 11 / -2.86 | 6 / 4 / -0.40 |
| 70-75 | 18 (n<30) | 11 | 61.1% +-11.5 | 0.721 | 72.5% | -10.24 | -11.38 | 15 / 8 / -14.22 | 3 / 3 / +3.98 |
| 75-80 | 21 (n<30) | 18 | 85.7% +-7.6 | 0.775 | 78.0% | +8.07 | +7.68 | 13 / 11 / +4.41 | 8 / 7 / +3.66 |
| 80 (limit 0.80 exactly) | 2 | 2 | 100% (noise) | 0.800 | 80.8% | +1.92 | +19.20 | 2 / 2 / +1.92 | 0 |

### By second of the window at entry (s from the decision record)

| s | ALL n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share | A+B n / won / P&L | C n / won / P&L |
|---|---|---|---|---|---|---|---|---|---|---|
| 60-180 | 51 | 38 | 74.5% +-6.1 | 0.646 | 65.1% | +9.4 | +23.33 +-15.63 | +9.01 | 35 / 25 / +11.94 | 16 / 13 / +11.39 |
| 180-300 | 24 (n<30) | 17 | 70.8% +-9.3 | 0.651 | 65.7% | +5.1 | +6.07 +-11.59 | +5.01 | 18 / 13 / +5.69 | 6 / 4 / +0.38 |
| 300-480 | 44 | 27 | 61.4% +-7.3 | 0.655 | 66.1% | -4.7 | -10.32 +-17.18 | -4.64 | 37 / 23 / -6.78 | 7 / 4 / -3.54 |
| 480-600 | 22 (n<30) | 11 | 50.0% +-10.7 | 0.656 | 66.0% | -16.0 | -18.11 +-12.13 | -16.18 | 19 / 9 / -17.99 | 3 / 2 / -0.12 |
| s < 300 (derived) | 75 | 55 | 73.3% | - | - | - | +29.40 | - | 53 / 38 / +17.63 | 22 / 17 / +11.77 |
| s >= 300 (derived) | 66 | 38 | 57.6% | - | - | - | -28.43 | - | 56 / 32 / -24.77 | 10 / 6 / -3.66 |

### Number of w15 fills in the same window on the same side (across coins)

| fills | ALL n | won | win rate +-SE | avg price | break-even | edge pts | P&L $ +-SE | c/share | C n / won / P&L |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 66 | 44 | 66.7% +-5.8 | 0.655 | 66.1% | +0.6 | +1.24 +-17.82 | +0.37 | 26 / 18 / +4.20 |
| 2 | 48 | 37 | 77.1% +-6.1 | 0.648 | 65.3% | +11.8 | +28.00 +-14.23 | +11.52 | 6 / 5 / +3.91 |
| 3+ | 27 (n<30) | 12 | 44.4% +-9.6 | 0.648 | 65.2% | -20.8 | -28.27 +-17.34 | -20.81 | 0 (not possible with two coins) |

### Calibration: model chance ps vs realised (all 141), and price paid vs realised

| ps bucket | n | mean ps | won | win rate +-SE | avg price paid | P&L $ | c/share |
|---|---|---|---|---|---|---|---|
| <0.60 | 8 (n<30) | 0.594 | 4 | 50.0% +-17.7 | 0.549 | -2.23 | -5.14 |
| 0.60-0.65 | 36 | 0.629 | 21 | 58.3% +-8.2 | 0.578 | -0.33 | -0.18 |
| 0.65-0.70 | 27 (n<30) | 0.674 | 18 | 66.7% +-9.1 | 0.616 | +6.13 | +4.54 |
| 0.70-0.75 | 29 (n<30) | 0.723 | 18 | 62.1% +-9.0 | 0.667 | -7.46 | -5.15 |
| 0.75-0.80 | 17 (n<30) | 0.772 | 12 | 70.6% +-11.1 | 0.724 | -1.88 | -2.21 |
| >=0.80 | 24 (n<30) | 0.826 | 20 | 83.3% +-7.6 | 0.772 | +6.74 | +5.61 |
| ALL | 141 | 0.706 | 93 | 66.0% +-4.0 | 0.651 | +0.97 | +0.14 |
| claimed edge (ps - price) 0.02-0.04 | 29 (n<30) | 0.700 | 21 | 72.4% +-8.3 | 0.662 | +8.20 | +5.56 |
| claimed edge 0.04-0.07 | 90 | 0.705 | 59 | 65.6% +-5.0 | 0.653 | -2.45 | -0.54 |
| claimed edge >=0.07 | 22 (n<30) | 0.714 | 13 | 59.1% +-10.5 | 0.628 | -4.78 | -4.27 |
| period A+B | 109 | 0.705 | 70 | 64.2% +-4.6 | 0.650 | -7.14 | -1.29 |
| period C | 32 | 0.707 | 23 | 71.9% +-7.9 | 0.657 | +8.10 | +4.97 |

### Average win vs average loss (dollars per trade)

| period | n | wins | avg win | losses | avg loss | win/loss ratio | break-even win rate from dollars | actual win rate | total P&L | fees | staked |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ALL | 141 | 93 | +$1.686 | 48 | -$3.247 | 0.519 | 65.8% | 66.0% | +$0.97 | $3.77 | $465.33 |
| A | 17 | 9 | +$1.423 | 8 | -$3.341 | 0.426 | 70.1% | 52.9% | -$13.92 | $0.43 | $58.50 |
| B | 92 | 61 | +$1.756 | 31 | -$3.237 | 0.543 | 64.8% | 66.3% | +$6.79 | $2.19 | $299.78 |
| C | 32 | 23 | +$1.604 | 9 | -$3.198 | 0.501 | 66.6% | 71.9% | +$8.10 | $1.15 | $107.05 |

### Period C (BTC+ETH, 32 fills): what is left when one cell is removed

| removed cell | n left | won | win rate | edge pts | P&L $ |
|---|---|---|---|---|---|
| nothing | 32 | 23 | 71.9% | +5.5 | +8.10 |
| coin = ETH | 18 | 12 | 66.7% | -0.1 | -0.58 |
| coin = BTC | 14 | 11 | 78.6% | +12.6 | +8.69 |
| side = DOWN | 7 | 5 | 71.4% | +6.2 | +1.89 |
| side = UP | 25 | 18 | 72.0% | +5.3 | +6.21 |
| s 60-180 | 16 | 10 | 62.5% | -3.5 | -3.29 |
| s 180-300 | 26 | 19 | 73.1% | +6.3 | +7.72 |
| s 300-480 | 25 | 19 | 76.0% | +9.8 | +11.65 |
| s 480-600 | 29 | 21 | 72.4% | +6.0 | +8.23 |
| band 55-60 | 22 | 18 | 81.8% | +11.1 | +12.35 |
| band 75-80 | 24 | 16 | 66.7% | +4.2 | +4.45 |
| band 70-75 | 29 | 20 | 69.0% | +3.3 | +4.12 |
| day Sun 13 Dec | 17 | 11 | 64.7% | -3.0 | -3.10 |
| day Mon 14 Dec | 15 | 12 | 80.0% | +15.1 | +11.20 |
| same-window fills = 2 | 26 | 18 | 69.2% | +3.7 | +4.20 |

### Orders that did not become trades (outcome of the chosen side looked up in outcomes.jsonl)

| group | n | outcome known | side would have won | note |
|---|---|---|---|---|
| Ledger NOT_FILLED, period A | 4 | 4 | 3 | |
| Ledger NOT_FILLED, period B | 20 | 20 | 13 | |
| Ledger NOT_FILLED, period C | 2 | 1 | 0 | fill rate in C: 32 of 34 orders |
| Ledger NOT_FILLED, all | 26 | 25 | 16 (64%) | avg limit 0.652 |
| Ledger BLOCKED 'HALT file present' | 13 | 13 | 11 | 11 on 12 Dec 04:30-06:00 UTC (period A), 2 on 13 Dec ~03:45 UTC |
| Decision not sent: book feed not healthy (A+B) | 26 | 26 | 20 | |
| Decision not sent: daily cap $240 (A+B) | 16 | 16 | 15 | |
| Decision not sent: daily cap $120 (A+B) | 9 | 9 | 4 | |
| Decision not sent: E2 already traded this market | 14 | 14 | 8 | 12 in A+B (7 won), 2 in C (1 won) |

## 5-minute bot

**Checked headline:** 5m bot live (13 Dec 16:45 to 14 Dec 07:30 Brisbane): 31 orders, 28 filled and settled, 15 won (53.6%, se 9.4 points) at a mean 0.492 paid (break-even 0.499), P&L +$7.82 with a standard error of about $16 - not distinguishable from zero. The bot's 240 scored v3.1 signals (11-14 Dec, Binance proxy that matched 28 of 28 live outcomes) won 119 (49.6%) at a mean ask of 0.510 for about -$9 on paper; the model chance is not calibrated (stated 0.60+ won 27 of 71, 38%). Cheaper signals did better than dearer ones, but the break is not at 0.50: ask 0.50-0.54 was break-even (37 of 72, -$2) and the whole loss sits at ask 0.54 and above (29 of 78, 37.2%, -$82), while ask under 0.50 won 53 of 90 (58.9%, +$75). All of these splits were found after looking, on 2.5 days of data.

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *noise-sized* [see checker notes] The live 5m result is positive but not distinguishable from zero.
  - Numbers: 28 settled fills, 15 won (53.6%, se 9.4 points), avg paid 0.491, break-even 0.499, fees $1.24, P&L +$7.82 (se about $15.94), +4.8c/share on $79.47 staked. Chance of 15 or more wins from 28 with no edge is 42%.
  - Next check: Keep the same table running; at the current pace of about 28 fills per 15 hours, roughly 200 fills (about 4-5 days) brings the win-rate standard error to about 3.5 points.
- *noise-sized* [see checker notes] XRP lost all 4 live trades, but 4 is too few to say XRP is different; the same rule on XRP in the dry-run phase was about break-even to positive.
  - Numbers: Live XRP: 4 fills, 0 won, paid 0.52 / 0.54 / 0.52 / 0.51, P&L -$11.99; model chance of the chosen side 0.555, 0.584, 0.559, 0.549 (two DOWN, two UP). 0 of 4 at a fair coin has a 6% chance, and about 23% that at least one of four coins does it. XRP recorded signals in the dry phase: 30, 17 won (56.7%), +$11.10 on paper; pooled 34, 17 won (50.0%), -$0.96.
  - Next check: Score XRP separately by number of trades in the 30-second input window: the two DOWN losses had only 2 trades behind VWAP35, and p_r1 was missing in 130 of 195 live-phase XRP windows, so test whether signals built on fewer than about 5 trades do worse across all coins.
- *suggestive* [see checker notes] The model chance is not calibrated; a higher stated chance went with a lower realised win rate, because high-chance signals are also the expensive ones.
  - Numbers: Live: chance under 0.54: 8 of 9 won; 0.60+: 1 of 4 won; mean stated chance 0.564 vs realised 0.536. All recorded signals: under 0.54: 42 of 71 (59.2%) at avg ask 0.454, +$60.74; 0.60+: 27 of 71 (38.0%) at avg ask 0.566, -$70.87. Across all 1,983 v3.1 windows with a p_r1, direction accuracy by coin was 49.7-51.4% and the Brier score 0.257-0.261 (a constant 0.5 guess scores 0.250).
  - Next check: Re-fit calibration of p_r1 against the official 5-minute results (not the proxy) on the held-out December books, split by ask level, to see whether p_r1 adds anything once the ask is known.
- *suggestive* [see checker notes] Price paid is the split that repeats in every sample: under 0.50 was profitable, 0.50 and above lost.
  - Numbers: Recorded signals: ask under 0.50: 90, 53 won (58.9%, se 5.2), avg 0.454, +$75.25 (se $31), +12.7c/share; ask 0.50+: 150, 66 won (44.0%, se 4.1), avg 0.540, -$84.22 (se $34), -10.1c/share. Same sign in dry phase (42/73 vs 49/109) and live phase (11/17 vs 17/41), and under-0.50 was positive on each of 12, 13 and 14 Dec (25/44, 21/34, 5/8). Live fills: paid under 0.50: 10 of 14 won, +$21.71; paid 0.50+: 5 of 14 won, -$13.88. The gap in win rate is about 2.3 standard errors, found after looking at several splits.
  - Next check: Write the rule 'ask under 0.50, all coins' down now and score it on the next fresh days of decision records and on the held-out December books; it would have cut the 240 signals to 90 (about 35 per day).
- *suggestive* [confirmed] The owner's 13 Dec rule blocking ETH at an ask of 0.50 or above is supported by the records so far.
  - Numbers: ETH signals at ask 0.50+: 66, 26 won (39.4%, se 6.0), -$51.39 on paper; the 18 blocked in the live phase: 8 won (44.4%), -$8.07. ETH at ask under 0.50: 36, 19 won (52.8%), +$19.23; live ETH fills: 6, 5 won, +$13.61.
  - Next check: Apply the same 0.50 cut to BTC, SOL and XRP on paper as the records grow: BTC at ask 0.50+ is 22 of 46 won (-$20.30), BTC under 0.50 is 20 of 31 (+$33.43).
- *noise-sized* [see checker notes] DOWN signals did better than UP signals, in both live and paper, but the gap is under two standard errors.
  - Numbers: Live: DOWN 9 of 15 (+$8.50), UP 6 of 13 (-$0.68). Recorded signals: DOWN 75 of 140 (53.6%, +$25.32), UP 44 of 100 (44.0%, -$34.30); gap 9.6 points with se about 6.5. UP at ask 0.53+ was the worst cell: 13 of 37 (35.1%), -$41.58.
  - Next check: Check whether the UP shortfall is just these three days' drift (count how many of the 695 recorded windows per coin closed Up) before treating side as a feature.
- *solid* [see checker notes] Paper and live agree closely on the trades that were sent; execution is not where money is lost.
  - Numbers: All 31 ledger rows match a sent decision record and no sent decision is missing from the ledger. 28 of 31 filled (90%); the 3 unfilled would have gone 1 win, 2 losses. Fill vs ask at decision: 8 above, 15 equal, 5 below, mean difference +0.0004. Same 28 trades on paper (full $3 at decision ask): +$9.55 vs +$7.82 live. Proxy outcome matched the official result on 28 of 28.
- *solid* [confirmed] BTC carries about five times the fee of the other coins, which raises its break-even by about 1.2c per share.
  - Numbers: Fee per share: BTC 1.24c (2.45% of stake), ETH 0.24c, SOL 0.24c, XRP 0.25c. BTC live: 15 fills, 9 won, avg 0.506, break-even 0.519, +$7.99; fees $1.06 of the $1.24 total.
  - Next check: Confirm the BTC 5m fee schedule against the 3c-after-fee threshold in the rule text; if the rule uses a lower fee for BTC it is admitting signals with less than 3c of room.
- *noise-sized* [see checker notes] Hour-of-day and day splits in the live ledger are unreadable; the paper record hints at a weak 16-20h Brisbane block.
  - Numbers: Live 4-hour blocks have 6-8 trades each (win rates 50-57%). Recorded signals pooled over days: 16-20h 11 of 30 (36.7%, -$23.37), 08-12h 28 of 46 (60.9%, +$26.42); each is within about 1.5 standard errors of 50%.
  - Next check: Re-run the hour table after another week of decision records; only 2.5 days are in it now, so each block is 2-3 visits.
- *suggestive* [see checker notes] The daily $150 cap in the dry run happened to skip a losing stretch, which flatters the dry-run 'sent' figure.
  - Numbers: Dry phase sent: 78 scored, 41 won (52.6%), +$15.27 on paper. Dry phase cap-blocked: 32, 10 won (31.2%), -$38.23. All dry signals together: 182, 91 won (50.0%), -$3.16.
  - Next check: Judge the rule on all signals (182 + 58), not on sent-only, when comparing versions.

**Checker notes on claims not simply confirmed**

- **overstated**: Price paid is the split that repeats: ask under 0.50 profitable, 0.50 and above lost. -> The numbers reproduce: ask <0.50: 90, 53 won (58.9%, se 5.2), +$75.00 (se $31), +12.6c/share; ask >=0.50: 150, 66 won (44.0%, se 4.1), -$83.79 (se $34), -10.1c/share. Dry 42/73 vs 49/109; live phase 11/17 vs 17/41; by day under-0.50 was 25/44, 21/34, 5/8. Live fills paid <0.50: 10 of 14, +$21.71; paid >=0.50: 5 of 14, -$13.88. But 0.50 is not where the result changes: ask 0.50-0.54 was break-even (37 of 72, 51.4%, -$1.96), and all the loss sits at ask 0.54 and above (29 of 78, 37.2%, -$81.83). Below 0.45 was only 11 of 22. The gain is concentrated in 0.45-0.48 (25 of 36, +$52.98). A cut at 0.51 would have scored 66 of 110 (+$92.40), at 0.55 99 of 176 (+$80.63). So the direction (cheap better than dear) is consistent, the specific 0.50 line is a post-hoc choice.

**Checker's extra finding:** 1) The 0.50 line is not where the signals turn. By ask band (all 240 signals): under 0.40: 3 of 6; 0.40-0.45: 8 of 16 (+$7.20); 0.45-0.48: 25 of 36 (69.4%, +$52.98); 0.48-0.50: 17 of 32 (+$8.37); 0.50-0.52: 20 of 41 (-$5.32); 0.52-0.54: 17 of 31 (+$3.36); 0.54-0.57: 14 of 35 (40.0%, -$28.98); 0.57-0.60: 15 of 43 (34.9%, -$52.85). So the loss is entirely at ask 0.54 and above (29 of 78, 37.2%, se 5.5, -$81.83), and 0.50-0.54 is flat. Next check: preregister two candidate caps (ask under 0.50 and ask under 0.54) and score both on the next fresh days and the held-out December books; pick by Sharpe. 2) The dear signals are also the high-model-chance signals (chance 0.60+ has mean ask 0.567), so price and chance cannot be separated in this sample; a test of p_r1 within a fixed ask band is needed. 3) One ledger row (SOL, t0 1797162600, DOWN) is marked FILLED for $3.00 / 6.25 shares at the 0.48 limit although the post response showed zero matched and the cancel reply says the order could not be cancelled - it filled while resting, 2c above the 0.46 ask seen at decision. It is counted (a win, +$3.23), and it shows fills can arrive after the post reply; worth checking that the bot's reconciliation catches these every time. 4) SOL and XRP produce no model chance in about two thirds of live-phase windows (135 and 130 of 195) because no trades land in the 30-second input window, so their signal count will stay small (live fills: SOL 3, XRP 4).

**Caveats:** The live sample is 28 trades over about 15 hours (13 Dec 16:45 to 14 Dec 07:30 Brisbane). Every per-coin, per-side, per-hour and per-band live cell is under 30 trades and is noise-sized on its own. | The decision records carry no outcomes. Paper results use a proxy: Binance mid about 4 s before this window vs about 4 s before the next one. It matched the official result on all 28 live trades, but it is not the official settlement and could differ on very small moves. 4 of 244 signals had no proxy and were dropped. | Paper P&L assumes a full $3 fill at the best ask seen at decision, with the fee rate per coin taken from the live fills. Live showed a 90% fill rate and near-zero average slippage, so this is close but slightly kind. | The under-0.50 vs 0.50+ price split and the calibration bands were found after looking at the data, across several splits, on 2.5 days. They need a fresh sample before being treated as a rule. | Only v3.1 decision records (from 11 Dec 22:40 Brisbane) were used for paper comparisons; earlier versions on 11 Dec used different rules. The dry-run coin list (ETH, SOL, XRP) differs from the live one (BTC added), and the ETH 0.50 rule exists only in the live phase. | P&L standard errors are the per-trade standard deviation times the square root of n; win-rate standard errors are binomial. The ledger's own pnl column was used for live P&L and it matched shares minus cost minus fee on every trade.

### Live, settled fills: overall, coin, side, day (Brisbane)

| split | n | won | win rate (se) | avg price | break-even | P&L $ (se) | c/share |
|---|---|---|---|---|---|---|---|
| ALL | 28 | 15 | 53.6% (9.4) | 0.491 | 0.499 | +7.82 (15.94) | +4.8 |
| BTC | 15 | 9 | 60.0% (12.6) | 0.506 | 0.519 | +7.99 (11.31) | +9.4 |
| ETH | 6 | 5 | 83.3% (15.2) | 0.451 | 0.454 | +13.61 (6.32) | +37.4 |
| SOL | 3 | 1 | 33.3% (27.2) | 0.458 | 0.460 | -1.79 (5.81) | -10.3 |
| XRP | 4 | 0 | 0.0% | 0.522 | 0.525 | -11.99 | -52.5 |
| BTC+ETH+SOL | 24 | 15 | 62.5% (9.9) | 0.486 | 0.494 | +19.81 (14.26) | +14.3 |
| DOWN | 15 | 9 | 60.0% (12.6) | 0.508 | 0.516 | +8.50 (11.69) | +9.8 |
| UP | 13 | 6 | 46.2% (13.8) | 0.471 | 0.478 | -0.68 (11.15) | -0.9 |
| 13 Dec (16:45-23:59) | 14 | 8 | 57.1% (13.2) | 0.488 | 0.495 | +7.50 (11.21) | +9.2 |
| 14 Dec (00:00-07:30) | 14 | 7 | 50.0% (13.4) | 0.494 | 0.502 | +0.33 (11.68) | +0.4 |

### Live, settled fills: Brisbane 4-hour block and price paid band

| split | n | won | win rate (se) | avg price | break-even | P&L $ (se) | c/share |
|---|---|---|---|---|---|---|---|
| 13 Dec 16-20h | 7 | 4 | 57.1% (18.7) | 0.483 | 0.489 | +3.71 (7.96) | +9.2 |
| 13 Dec 20-24h | 7 | 4 | 57.1% (18.7) | 0.492 | 0.500 | +3.79 (8.53) | +9.2 |
| 14 Dec 00-04h | 8 | 4 | 50.0% (17.7) | 0.520 | 0.528 | -0.81 (8.85) | -1.8 |
| 14 Dec 04-08h | 6 | 3 | 50.0% (20.4) | 0.462 | 0.470 | +1.14 (8.33) | +3.2 |
| paid under 0.47 | 5 | 3 | 60.0% (21.9) | 0.406 | 0.414 | +5.76 (7.16) | +19.5 |
| paid 0.47-0.50 | 9 | 7 | 77.8% (13.9) | 0.482 | 0.488 | +15.95 (7.95) | +29.3 |
| paid 0.50-0.53 | 8 | 4 | 50.0% (17.7) | 0.511 | 0.520 | -0.85 (8.66) | -1.9 |
| paid 0.53+ | 6 | 1 | 16.7% (15.2) | 0.556 | 0.564 | -13.03 (5.03) | -40.6 |

### Calibration: model chance of the chosen side vs realised (live 28, and all 240 recorded signals with proxy outcome)

| model chance of side | live n | live won | live win rate | signals n | signals won | signals win rate (se) | signals avg ask | signals P&L $ |
|---|---|---|---|---|---|---|---|---|
| under 0.54 | 9 | 8 | 88.9% | 71 | 42 | 59.2% (5.8) | 0.454 | +60.74 |
| 0.54-0.57 | 9 | 4 | 44.4% | 52 | 26 | 50.0% (6.9) | 0.496 | +0.51 |
| 0.57-0.60 | 6 | 2 | 33.3% | 46 | 24 | 52.2% (7.4) | 0.515 | +0.64 |
| 0.60+ | 4 | 1 | 25.0% | 71 | 27 | 38.0% (5.8) | 0.566 | -70.87 |
| all | 28 | 15 | 53.6% (mean chance 0.564) | 240 | 119 | 49.6% (3.2) | 0.504 | -8.98 |

### XRP live trades, one by one (all 4 lost)

| Brisbane time | side | ask at decision | paid | shares | P&L $ | p_r1 (chance of Up) | p_n2 (chance of Up) | model chance of side | VWAP35 / last trade (Up price) | trades in the 30 s input window | result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 13 Dec 19:00 | DOWN | 0.51 | 0.52 | 5.76 | -3.01 | 0.445 | 0.521 | 0.555 | 0.455 / 0.46 | 2 | Up won |
| 14 Dec 03:40 | DOWN | 0.54 | 0.54 | 5.45 | -2.96 | 0.416 | 0.419 | 0.584 | 0.460 / 0.46 | 2 | Up won |
| 14 Dec 04:00 | UP | 0.52 | 0.52 | 5.76 | -3.01 | 0.559 | 0.457 | 0.559 | 0.471 / 0.48 | 6 | Down won |
| 14 Dec 07:30 | UP | 0.51 | 0.51 | 5.88 | -3.01 | 0.549 | 0.489 | 0.549 | 0.514 / 0.51 | 7 | Down won |

### Decision records: signals vs orders (v3.1 only; 11 Dec 22:40 to 14 Dec 08:30 Brisbane)

| phase | records (coin-windows) | signals (decision ok) | orders sent | signals not sent, and why |
|---|---|---|---|---|
| dry-run (to 13 Dec 16:15) | 2000 | 186 | 80 (ETH 52, XRP 18, SOL 10) | 106: BTC not in coin list 53, daily $150 cap 34, too late / thin ask 19 |
| live (from 13 Dec 16:20) | 780 | 58 (ETH 30, BTC 18, SOL 6, XRP 4) | 31 (BTC 16, ETH 7, SOL 4, XRP 4) | 27: ETH ask 0.50+ owner rule 18, too late 9 |
| live ledger | 31 rows, all 31 match a sent decision | | 28 filled (1 partial), 3 not filled | |

No-signal reasons, live phase: 444 'ask leaves under 3c after the fee (or above 0.60)', 275 'no R1 chance (inputs or market price missing)' (SOL 135 of 195 windows, XRP 130 of 195, ETH 10, BTC 0).

### Recorded signals scored on paper ($3 at the decision ask, live fee rate per coin, Binance-price proxy outcome)

| split | n | won | win rate (se) | avg ask | break-even | P&L $ (se) | c/share |
|---|---|---|---|---|---|---|---|
| all signals | 240 | 119 | 49.6% (3.2) | 0.504 | 0.510 | -8.98 (47.38) | -0.6 |
| dry phase | 182 | 91 | 50.0% (3.7) | 0.504 | 0.510 | -3.16 (41.23) | -0.3 |
| live phase, all signals | 58 | 28 | 48.3% (6.6) | 0.504 | 0.510 | -5.82 (23.54) | -1.7 |
| live phase, sent | 31 | 16 | 51.6% (9.0) | 0.488 | 0.495 | +6.00 (17.95) | +3.1 |
| live phase, ETH blocked by 0.50 rule | 18 | 8 | 44.4% (11.7) | 0.537 | 0.540 | -8.07 (12.55) | -8.0 |
| BTC | 77 | 42 | 54.5% (5.7) | 0.506 | 0.519 | +13.12 (26.41) | +2.9 |
| ETH | 102 | 45 | 44.1% (4.9) | 0.506 | 0.509 | -32.16 (31.18) | -5.3 |
| SOL | 27 | 15 | 55.6% (9.6) | 0.492 | 0.495 | +11.02 (16.47) | +6.7 |
| XRP | 34 | 17 | 50.0% (8.6) | 0.503 | 0.505 | -0.96 (17.78) | -0.5 |
| XRP dry phase | 30 | 17 | 56.7% (9.0) | 0.501 | 0.503 | +11.10 (16.60) | +6.2 |
| DOWN | 140 | 75 | 53.6% (4.2) | 0.506 | 0.512 | +25.32 (35.90) | +3.1 |
| UP | 100 | 44 | 44.0% (5.0) | 0.502 | 0.507 | -34.30 (30.81) | -5.7 |
| ask under 0.47 | 41 | 26 | 63.4% (7.5) | 0.428 | 0.432 | +54.86 (21.69) | +19.1 |
| ask 0.47-0.50 | 49 | 27 | 55.1% (7.1) | 0.479 | 0.485 | +20.39 (22.03) | +6.6 |
| ask 0.50-0.53 | 58 | 29 | 50.0% (6.6) | 0.509 | 0.515 | -4.91 (22.69) | -1.4 |
| ask 0.53+ | 92 | 37 | 40.2% (5.1) | 0.561 | 0.567 | -79.32 (25.52) | -16.1 |
| ask under 0.50, dry phase | 73 | 42 | 57.5% (5.8) | 0.456 | 0.461 | +54.05 (28.05) | +11.2 |
| ask under 0.50, live phase | 17 | 11 | 64.7% (11.6) | 0.448 | 0.453 | +21.20 (13.60) | +18.6 |
| ask 0.50+, dry phase | 109 | 49 | 45.0% (4.8) | 0.543 | 0.549 | -57.20 (29.20) | -9.5 |
| ask 0.50+, live phase | 41 | 17 | 41.5% (7.7) | 0.532 | 0.538 | -27.02 (18.30) | -11.7 |

### Recorded signals by Brisbane 4-hour block (all days pooled, paper terms)

| block | n | won | win rate (se) | avg ask | P&L $ (se) | c/share |
|---|---|---|---|---|---|---|
| 00-04 | 46 | 23 | 50.0% (7.4) | 0.517 | -2.86 (20.52) | -1.1 |
| 04-08 | 46 | 20 | 43.5% (7.3) | 0.480 | -14.10 (21.67) | -4.9 |
| 08-12 | 46 | 28 | 60.9% (7.2) | 0.518 | +26.42 (20.07) | +9.9 |
| 12-16 | 30 | 16 | 53.3% (9.1) | 0.511 | +4.34 (16.75) | +2.5 |
| 16-20 | 30 | 11 | 36.7% (8.8) | 0.503 | -23.37 (16.49) | -13.1 |
| 20-24 | 42 | 21 | 50.0% (7.7) | 0.500 | +0.59 (20.19) | +0.2 |

## All bots together (wallet)

**Checked headline:** Across all three bots there are 294 settled filled trades, 174 won (59.2% +/-2.9), share-weighted price paid 0.566 (simple average 0.573), $913.82 staked ($927.89 with fees), P&L +$27.50 (+1.70c/share) with a standard error of about +/-$47-48, so the total is not distinguishable from zero. By bot: E2 +$18.70 (125 trades), w15 +$0.97 (141), 5m +$7.82 (28). One day carries it: 13 Dec Brisbane +$53.44 on 103 trades, all other days -$25.94 on 191. Two or more bots held positions together in 23 of 193 fifteen-minute slots (about 3 hours), earning +$10.51 (noise-sized). Peak at risk was $17.37; the largest drawdown was $61.15 (10 Dec 01:30 to 12 Dec 17:30 Brisbane); the wallet is $19.80 below its high of 14 Dec 00:30. In the current setup only (since w15 went to BTC+ETH, 13 Dec 16:40 Brisbane): 73 trades, 46 won (63.0%), +$23.73, SE +/-$23.07.

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *noise-sized* [see checker notes] The combined wallet result is positive but not statistically distinguishable from zero; almost all of it came from one day (13 Dec).
  - Numbers: 294 trades, 174 won (59.2% +/-2.9), avg price 0.566, $927.89 staked, P&L +$27.50, SE +/-$46.55, +1.70c/share. 13 Dec Brisbane: 103 trades, 72 won, +$53.44 (SE +/-25.12). Every other day sums to -$25.94.
  - Next check: Re-run this same script after another 300 settled trades in the current configuration (E2 new model, w15 v1.5 BTC+ETH, 5m); the since-w15-live subset (+$42.35 on 202 trades, SE +/-37.10) is the one to track.
- *suggestive* [confirmed] By coin, ETH carries the wallet and XRP is the drag; BTC is flat because w15's BTC loss offsets E2 and 5m BTC gains.
  - Numbers: ETH 67 trades, 48 won (71.6%), avg price 0.586, +$46.51 (SE +/-19.96), positive in all three bots. XRP 57 trades, 25 won (43.9%), -$33.86 (SE +/-21.39): E2 28 trades 10 won -20.65, 5m 4 trades 0 won -11.99, w15 25 trades 15 won -1.23. BTC 88 trades, 53 won, -$1.71: w15 BTC 50 trades 30 won at 0.664 = -19.42; E2 BTC +9.73 (23); 5m BTC +7.99 (15). SOL 69 trades +1.86.
  - Next check: w15 BTC wins 60% at an average price of 0.664 (break-even near 67%) while w15 ETH wins 75.6% at 0.660: split w15 BTC by entry price band and by v1.3 vs v1.5 to see whether the BTC gap is one bad afternoon (12 Dec) or persists on 13-14 Dec. For the 5m bot, check XRP (0 of 4) again at n >= 30 before reading anything.
- *noise-sized* [see checker notes] The bots overlap rarely, and overlapping periods earned about the same per slot as non-overlapping ones.
  - Numbers: 2+ bots held positions at the same time in 23 of 193 slots with a position (62 positions, avg $8.57 staked per slot, max $16.33): P&L +$10.51, SE +/-22.98, 11 of 23 slots profitable. Other slots since w15 live: 88 slots, +$31.84 (+0.362/slot vs +0.457/slot). Only 2.95 h with two bots and 0.09 h with all three holding, out of 43.7 h since w15 went live. E2+w15 slots: 12 slots, 4 profitable, -$5.51; 5m+w15 slots: 10 slots, 6 profitable, +$13.81.
  - Next check: Keep the E2+w15 slot line (4 of 12 profitable) on watch; at 30+ such slots test whether w15 entering in a window where E2 already holds another coin performs differently from w15 alone.
- *noise-sized* [confirmed] E2 and w15 never held the same coin in the same 15-minute market, so there is no true same-market hedge or double-up between the two 15m bots. All same-coin overlaps involve the 5m bot and BTC.
  - Numbers: E2 x w15 same coin same window: 0 pairs. Same coin overlapping >=30 s: 8 pairs, all BTC, all 13-14 Dec. SAME direction (double-up): 4 pairs, 3 both won, 1 both lost, $26.45 staked, +$6.39 (SE +/-9.91). OPPOSITE direction: 4 pairs, 3 both won, 1 split, 0 both lost, $23.59 staked, +$14.24 (SE +/-5.18). The opposite bets are on different markets (a 5-minute window inside a 15-minute window), so both can win, and 3 of 4 did.
  - Next check: The one double-up loss cost $6.95 in a single slot (14 Dec 02:00, w15 DOWN @0.77 + 5m DOWN @0.60), the worst overlapping slot. At 30+ same-coin pairs, compare 5m results when a 15m bot holds the same coin (so far 8 legs, 6 won, +10.91) against 5m alone (20 trades, 9 won, -3.08).
- *solid* [see checker notes] Peak money at risk has stayed under one fifth of the wallet; the biggest exposures come from w15 holding four coins at once, which can no longer happen now SOL and XRP are off.
  - Numbers: Peak $17.37 at 12 Dec 17:14:55 Brisbane (6 positions; result -12.37). Peak inside one window $16.33 (12 Dec 13:15, 1 E2 + 4 w15, result -5.33). Since the 5m bot went live the peak is $12.52. Above $10 at risk for only 1.01 h in total. Worst slot -12.40 (12 Dec 17:00, four w15 DOWN bets on four coins, all lost).
  - Next check: With w15 on BTC+ETH, E2 on up to several coins and 5m on four coins, the theoretical worst simultaneous stake is higher than what has been seen; compute the configured maximum from each bot's caps and compare it with the $100 wallet.
- *solid* [see checker notes] The largest combined drawdown was $61.15, more than half the wallet size, built from the old E2 model's bad run and w15's first afternoon; under the current setup the largest is about $23, and the wallet is in a drawdown right now.
  - Numbers: All history: +32.37 (10 Dec 01:30) to -28.77 (12 Dec 17:30), 78 trades: E2 55 trades 23 won -28.24; w15 23 trades 10 won -27.87. Since w15 live: $23.15 in 3 hours (12 Dec 14:30-17:30), w15 9 trades 2 won -19.96. Since 5m live: $22.68 (14 Dec 00:30 to 08:30). Current: high +47.30 at 14 Dec 00:30, now +27.50, down $19.80 over 35 trades (17 won, 48.6%): E2 7 trades 2 won -10.02, w15 16 trades 10 won -5.22, 5m 12 trades 5 won -4.56.
  - Next check: The current $19.80 give-back is spread over all three bots with no one cause (each bot's piece is under 20 trades). Check whether 14 Dec 00:30-08:30 Brisbane was a one-directional market stretch by comparing each bot's side mix with the official outcomes for those windows.
- *suggestive* [see checker notes] Same-window bets do move together when they point the same way, but less than the underlying coins do, and the mix of directions across bots has kept slot-level risk close to what independent bets would give.
  - Numbers: Underlying: two coins finish the same way 76.6% of windows (6,209 pairs, correlation +0.53). Bets on different coins, same direction: 82 pairs, same result 66%, correlation +0.30 +/-0.11. Opposite directions: 32 pairs, same result 28%, correlation -0.45 +/-0.18. All pairs together: 114 pairs, +0.09 +/-0.09. E2 x w15 pairs: 24 pairs, -0.37 +/-0.20 (16 of 24 were opposite directions). Slot P&L standard deviation $4.41 vs $4.23 if independent. w15 multi-coin same-direction windows: 29, all won 16, all lost 3, mixed 10.
  - Next check: The risk case is w15 taking the same direction on several coins: the three all-lost windows include the -12.40 slot. With only BTC and ETH now (BTC-ETH agree 84.0% of windows), measure w15 BTC+ETH same-direction windows separately; so far only 5 two-coin windows since the change (3 both won, 0 both lost, +6.42), far too few.
- *suggestive* [overstated] E2's new model is the strongest single line so far, and E2 UP bets across its whole history are flat while its DOWN bets carry the gain; w15 shows the reverse.
  - Numbers: E2 new model: 46 trades, 27 won (58.7% +/-7.3), avg price 0.499, +$25.13 (SE +/-21.19), +8.84c/share; old model 79 trades, 39 won, -6.42. E2 UP 80 trades 40 won -1.33; E2 DOWN 45 trades 26 won +20.03. w15 UP 54 trades 40 won (74.1%) at 0.653 = +22.33; w15 DOWN 87 trades 53 won (60.9%) at 0.650 = -21.37.
  - Next check: w15 DOWN vs UP is a 13-point win-rate gap at the same price (SE about 8 points on the difference): split w15 by side and by day to see whether DOWN lost only on 12 Dec afternoon (the all-DOWN losing windows) or also on 13-14 Dec.

**Checker notes on claims not simply confirmed**

- **overstated**: E2's new model is the strongest single line so far; E2 DOWN carries E2's gain while UP is flat; w15 shows the reverse (UP +22.33, DOWN -21.37). -> Numbers all reproduce: E2 new model 46 trades, 27 won (58.7% +/-7.3), price 0.500, +25.13 (SE 21.19), +8.84c/share; old 79 trades, 39 won, -6.42. All 46 are confirmed E2-decided in the decision records. E2 UP 80/40 won -1.33; E2 DOWN 45/26 won +20.03 (SE 20.20). w15 UP 54/40 won (74.1%) at 0.655 +22.33 (SE 16.53); w15 DOWN 87/53 won (60.9%) at 0.651 -21.37 (SE 22.44). But 'strongest line' is 1.2 SE and cannot be ranked against w15 UP (+22.33, 1.35 SE). Of the +25.13, +14.70 comes from 13 'E2 alone (extra coin)' trades on BNB and DOGE (9 won); the 33 trades on the main coins are 18 won (54.5%), +10.42 (SE 18.96). The w15 side gap is 13.2 points with SE 7.9 (1.7 SE) and is driven by two cells: UP on 13 Dec (30 trades, 25 won, +28.91) and DOWN on 12 Dec (30 trades, 16 won, -18.43). DOWN on 13 Dec was 44 trades, 28 won, -3.39; DOWN on 14 Dec 13 trades, 9 won, +0.45; UP on 12 Dec 20 trades, 13 won, -3.03; UP on 14 Dec 4 trades, 2 won, -3.54. So the 'reverse pattern' is not consistent across days.

**Checker's extra finding:** 1) Current-configuration view the report did not give (trades opened since 13 Dec 16:40:42 Brisbane, w15 on BTC+ETH, 5m live, E2 new model): 73 trades, 46 won (63.0% +/-5.7), price 0.564, +$23.73 (SE 23.07), +5.82c/share. E2 13 trades, 8 won, +7.80; w15 32 trades, 23 won (71.9%) at 0.659, +8.10 (SE 12.44); 5m 28 trades, 15 won, +7.82. All three are positive but each is under ~1 SE; this is the subset to re-run at 300 trades. Largest drawdown inside it is $22.68, which is the current one. 2) E2 new-model gain is concentrated: 13 'E2 alone, extra coin' trades (BNB, DOGE) made +14.70 (9 won), while the 33 main-coin trades made +10.42 (18 won, 54.5%, SE 18.96). Next check: track the extra-coin rule and the main-coin rule as separate lines. 3) w15 by version: v1.3 (first 4 hours) 17 trades, 9 won, -13.92; v1.5 on four coins 92 trades, 61 won (66.3%) at 0.644, +6.79 (SE 22.91); v1.5 BTC+ETH 32 trades, 23 won, +8.10. So w15's flat total is v1.3's loss against a small v1.5 gain. w15 BTC lost on 12 Dec (15 trades, 7 won, -18.14) and again on 14 Dec (11 trades, 6 won, -7.56) with a gain on 13 Dec (24 trades, 17 won, +6.27); next check is w15 BTC by entry-price band at 30+ v1.5 trades. 4) In the current give-back, UP bets did worse than DOWN: UP 15 trades, 6 won, -13.07; DOWN 19 trades, 11 won, -3.66 (both noise-sized). 5) Two 15-minute trades have no row in outcomes.jsonl, so the report's 'all 264 match' is 262 matched plus 2 uncheckable; the ledger's own outcome was used for those. Scripts: <scratchpad>/bots/work/check_cross/chk.py, <scratchpad>/bots/work/check_cross/chk2.py (its last block, the official up-rate during the drawdown, crashed and is not reported), <scratchpad>/bots/work/check_cross/chk3.py.

**Caveats:** Every P&L figure is the bots' own booking in the pnl column; I re-derived it from fill_shares, fill_usd, fee and outcome for all 294 trades with zero mismatches, and the 264 fifteen-minute trades match outcomes.jsonl with zero mismatches. Wallet deposits, withdrawals and the actual on-chain balance were not available, so drawdown is in settled P&L dollars, not as a share of the true balance. | Not counted: rows that did not fill (E2 12 NOT_FILLED, 4 ERROR, 3 BLOCKED, 3 POST_UNKNOWN; w15 26 NOT_FILLED, 13 BLOCKED; 5m 3 NOT_FILLED). The 3 E2 POST_UNKNOWN rows have no fill recorded in the ledger; if any of them actually filled on the exchange, the real wallet differs from these totals. | A position is treated as open from the order send time until the window ends (15 or 5 minutes after t0); actual payout may arrive later, so real cash tied up can be slightly higher than shown. E2 enters about 4 s before its window, so it overlaps the previous window's positions for about 4 s; 43 such pairs were excluded from the overlap counts (only overlaps of 30 s or more are counted), but they are included in the $17.37 peak-at-risk figure. | Dollars at risk = fill_usd + fee of open positions. Days and hours are Brisbane time (UTC+10), by window start. | The SE on P&L treats trades as independent; same-window bets are correlated (+0.30 for same-direction pairs), so the true uncertainty is somewhat wider. Correlation SEs are rough (1/sqrt of pair count) and pairs from the same slot are not independent. | The combined history mixes configurations: E2 old model before 11 Dec 14:30 Brisbane, w15 v1.3 then v1.5, w15 on four coins until 13 Dec 16:40 Brisbane, 5m live for only about 16 hours (28 trades). Anything split below about 30 trades (all same-coin pair results, all 5m coin splits, BNB, DOGE, single days of one bot) is noise-sized. | Scripts and full output: <scratchpad>/bots/work/cross.py, <scratchpad>/bots/work/cross2.py, <scratchpad>/bots/work/out.txt (the same-coin pair table in out.txt still includes the 4-second hand-over pairs; cross2.py prints the corrected one used here).

### Totals by bot and by period (settled filled live trades)

| split | n | won | win rate (SE) | avg price | $ staked | P&L $ | SE of P&L $ | c/share |
|---|---|---|---|---|---|---|---|---|
| E2 | 125 | 66 | 52.8% +/-4.5 | 0.500 | 378.08 | +18.70 | +/-33.59 | +2.53 |
| w15 | 141 | 93 | 66.0% +/-4.0 | 0.651 | 469.10 | +0.97 | +/-28.13 | +0.14 |
| 5m | 28 | 15 | 53.6% +/-9.4 | 0.491 | 80.72 | +7.82 | +/-15.65 | +4.83 |
| ALL | 294 | 174 | 59.2% +/-2.9 | 0.566 | 927.89 | +27.50 | +/-46.55 | +1.70 |
| E2 old model (before 11 Dec 14:30 Bne) | 79 | 39 | 49.4% +/-5.6 | 0.501 | 235.06 | -6.42 | +/-25.84 | -1.41 |
| E2 new model | 46 | 27 | 58.7% +/-7.3 | 0.499 | 143.01 | +25.13 | +/-21.19 | +8.84 |
| ALL since E2 new model | 215 | 135 | 62.8% +/-3.3 | 0.592 | 692.83 | +33.92 | +/-38.68 | +2.92 |
| ALL since w15 live (12 Dec 12:42 Bne) | 202 | 130 | 64.4% +/-3.4 | 0.599 | 655.21 | +42.35 | +/-37.10 | +3.91 |
| ALL since 5m live (13 Dec 16:16 Bne) | 74 | 47 | 63.5% +/-5.6 | 0.565 | 236.37 | +25.23 | +/-23.10 | +6.11 |
| E2 since 5m live | 13 | 8 | 61.5% +/-13.5 | 0.523 | 43.95 | +7.80 | +/-11.45 | +9.40 |
| w15 since 5m live | 33 | 24 | 72.7% +/-7.8 | 0.658 | 111.71 | +9.60 | +/-12.50 | +5.72 |
| 5m since 5m live | 28 | 15 | 53.6% +/-9.4 | 0.491 | 80.72 | +7.82 | +/-15.65 | +4.83 |

### Combined P&L by Brisbane day (day of window start)

| day / bot | n | won | win rate (SE) | avg price | $ staked | P&L $ | SE of P&L $ | c/share |
|---|---|---|---|---|---|---|---|---|
| **7 Dec ALL** (E2 only) | 3 | 1 | 33.3% +/-27.2 | 0.499 | 9.07 | -2.95 | +/-4.97 | -16.77 |
| **8 Dec ALL** (E2 only) | 18 | 10 | 55.6% +/-11.7 | 0.489 | 54.25 | +5.93 | +/-12.80 | +5.54 |
| **9 Dec ALL** (E2 only) | 17 | 12 | 70.6% +/-11.1 | 0.497 | 49.30 | +21.33 | +/-10.53 | +22.25 |
| **10 Dec ALL** (E2 only) | 34 | 13 | 38.2% +/-8.3 | 0.505 | 101.30 | -26.27 | +/-16.17 | -13.54 |
| **11 Dec ALL** (E2 only) | 12 | 5 | 41.7% +/-14.2 | 0.511 | 35.75 | -6.43 | +/-10.00 | -9.40 |
| **12 Dec ALL** | 69 | 41 | 59.4% +/-5.9 | 0.605 | 223.49 | -4.78 | +/-22.34 | -1.30 |
| 12 Dec E2 | 19 | 12 | 63.2% +/-11.1 | 0.485 | 55.54 | +16.68 | +/-12.82 | +14.64 |
| 12 Dec w15 | 50 | 29 | 58.0% +/-7.0 | 0.659 | 167.95 | -21.46 | +/-17.65 | -8.48 |
| **13 Dec ALL** | 103 | 72 | 69.9% +/-4.5 | 0.595 | 331.14 | +53.44 | +/-25.12 | +9.68 |
| 13 Dec E2 | 15 | 11 | 73.3% +/-11.4 | 0.500 | 48.13 | +20.42 | +/-11.35 | +21.41 |
| 13 Dec w15 | 74 | 53 | 71.6% +/-5.2 | 0.642 | 242.81 | +25.52 | +/-19.31 | +6.80 |
| 13 Dec 5m | 14 | 8 | 57.1% +/-13.2 | 0.488 | 40.20 | +7.50 | +/-10.80 | +9.23 |
| **14 Dec ALL** (to 08:30) | 38 | 20 | 52.6% +/-8.1 | 0.573 | 123.61 | -12.79 | +/-17.05 | -6.01 |
| 14 Dec E2 | 7 | 2 | 28.6% +/-17.1 | 0.533 | 24.75 | -10.02 | +/-8.07 | -21.80 |
| 14 Dec w15 | 17 | 11 | 64.7% +/-11.6 | 0.669 | 58.34 | -3.10 | +/-9.41 | -3.59 |
| 14 Dec 5m | 14 | 7 | 50.0% +/-13.4 | 0.494 | 40.51 | +0.33 | +/-11.25 | +0.40 |

Cumulative P&L at the end of each Brisbane day: 7 Dec -2.95, 8 Dec +2.99, 9 Dec +24.32, 10 Dec +1.14, 11 Dec -8.38, 12 Dec -9.94, 13 Dec +37.74, 14 Dec (08:30) +27.50.

### Combined P&L by coin across bots

| coin / bot | n | won | win rate (SE) | avg price | $ staked | P&L $ | SE of P&L $ | c/share |
|---|---|---|---|---|---|---|---|---|
| **BTC ALL** | 88 | 53 | 60.2% +/-5.2 | 0.590 | 286.76 | -1.71 | +/-25.20 | -0.36 |
| BTC E2 | 23 | 14 | 60.9% +/-10.2 | 0.507 | 72.19 | +9.73 | +/-14.32 | +7.05 |
| BTC w15 | 50 | 30 | 60.0% +/-6.9 | 0.664 | 170.38 | -19.42 | +/-17.17 | -7.69 |
| BTC 5m | 15 | 9 | 60.0% +/-12.6 | 0.506 | 44.18 | +7.99 | +/-10.92 | +9.38 |
| **ETH ALL** | 67 | 48 | 71.6% +/-5.5 | 0.586 | 214.84 | +46.51 | +/-19.96 | +12.83 |
| ETH E2 | 20 | 12 | 60.0% +/-11.0 | 0.497 | 60.45 | +14.20 | +/-12.99 | +12.02 |
| ETH w15 | 41 | 31 | 75.6% +/-6.7 | 0.660 | 137.88 | +18.69 | +/-13.39 | +8.98 |
| ETH 5m | 6 | 5 | 83.3% +/-15.2 | 0.451 | 16.51 | +13.61 | +/-5.77 | +37.43 |
| **SOL ALL** | 69 | 39 | 56.5% +/-6.0 | 0.549 | 216.65 | +1.86 | +/-22.93 | +0.48 |
| SOL E2 | 41 | 21 | 51.2% +/-7.8 | 0.500 | 125.40 | +0.72 | +/-19.21 | +0.29 |
| SOL w15 | 25 | 17 | 68.0% +/-9.3 | 0.656 | 83.21 | +2.93 | +/-11.52 | +2.31 |
| SOL 5m | 3 | 1 | 33.3% | 0.458 | 8.04 | -1.79 | +/-4.75 | -10.25 |
| **XRP ALL** | 57 | 25 | 43.9% +/-6.6 | 0.542 | 173.66 | -33.86 | +/-21.39 | -10.71 |
| XRP E2 | 28 | 10 | 35.7% +/-9.1 | 0.494 | 84.05 | -20.65 | +/-16.07 | -12.43 |
| XRP w15 | 25 | 15 | 60.0% +/-9.8 | 0.607 | 77.63 | -1.23 | +/-12.96 | -0.96 |
| XRP 5m | 4 | 0 | 0.0% | 0.522 | 11.99 | -11.99 | n too small | -52.47 |
| **BNB ALL** (E2 only) | 8 | 6 | 75.0% +/-15.3 | 0.514 | 23.09 | +11.60 | +/-6.66 | +25.95 |
| **DOGE ALL** (E2 only) | 5 | 3 | 60.0% +/-21.9 | 0.485 | 12.89 | +3.11 | +/-6.08 | +11.75 |

Since w15 went live only: BTC 71 trades, 43 won, -8.69; ETH 50, 39 won, +43.19 (SE +/-16.00); SOL 40, 25 won, +8.78; XRP 34, 17 won, -15.29; BNB 5, 4 won, +8.57; DOGE 2, 2 won, +5.79.

### 15-minute slots by how many bots held a position

| slots | n slots | positions | slots in profit | avg $ staked/slot | max $ staked/slot | P&L $ | SE | P&L/slot | worst slot |
|---|---|---|---|---|---|---|---|---|---|
| all slots with a position | 193 | 294 | 105 (54%) | 4.81 | 16.33 | +27.50 | +/-48.45 | +0.142 | -12.40 |
| one bot only | 169 | 230 | 94 (56%) | 4.29 | 15.07 | +17.95 | +/-42.61 | +0.106 | -12.40 |
| 2+ bots overlapping in time (>=30 s) | 23 | 62 | 11 (48%) | 8.57 | 16.33 | +10.51 | +/-22.98 | +0.457 | -6.95 |
| ... of which since 5m live | 14 | 34 | 7 (50%) | 7.61 | 9.98 | +6.83 | +/-19.77 | +0.488 | -6.95 |
| other slots since w15 live | 88 | 140 | 55 (62%) | 5.21 | 15.07 | +31.84 | +/-31.50 | +0.362 | -12.40 |
| E2 + w15 together | 12 | 34 | 4 (33%) | 9.17 | 16.33 | -5.51 | +/-13.69 | -0.459 | -6.95 |
| 5m + w15 together | 10 | 25 | 6 (60%) | 7.79 | 9.98 | +13.81 | +/-15.25 | +1.381 | -6.95 |
| 5m + E2 (1 slot) / all three (1 slot) | 2 | 5 | 1 | - | 8.98 | +1.23 | n too small | - | -6.15 |
| 1 position in slot | 122 | 122 | 69 (57%) | 3.09 | 4.10 | +14.38 | +/-31.09 | +0.118 | -4.09 |
| 2 positions | 48 | 96 | 24 (50%) | 6.46 | 7.50 | +16.92 | +/-26.01 | +0.352 | -6.95 |
| 3 positions | 17 | 51 | 10 (59%) | 9.33 | 11.26 | +5.49 | +/-20.58 | +0.323 | -9.53 |
| 4 positions | 5 | 20 | 2 (40%) | 13.05 | 15.07 | -3.95 | +/-15.62 | -0.791 | -12.40 |
| 5 positions | 1 | 5 | 0 | 16.33 | 16.33 | -5.33 | n=1 | -5.333 | -5.33 |

### Cross-bot pairs of positions overlapping in time (>=30 s)

| pair type | n pairs | both won | split | both lost | $ staked (2 legs) | P&L $ (2 legs) | SE | P&L/pair |
|---|---|---|---|---|---|---|---|---|
| same coin, SAME direction (doubling up) | 4 | 3 | 0 | 1 | 26.45 | +6.39 | +/-9.91 | +1.598 |
| same coin, OPPOSITE direction | 4 | 3 | 1 | 0 | 23.59 | +14.24 | +/-5.18 | +3.561 |
| E2 + w15, same coin (same 15m market) | 0 | | | | | | | |
| 5m + E2, same coin, opposite | 1 | 1 | 0 | 0 | 5.97 | +5.13 | n=1 | +5.134 |
| 5m + w15, same coin, same | 4 | 3 | 0 | 1 | 26.45 | +6.39 | +/-9.91 | +1.598 |
| 5m + w15, same coin, opposite | 3 | 2 | 1 | 0 | 17.62 | +9.11 | +/-4.85 | +3.036 |
| different coins, same direction | 11 | 4 | 5 | 2 | 70.70 | +3.37 | +/-14.29 | +0.306 |
| different coins, opposite direction | 21 | 5 | 14 | 2 | 129.74 | +6.40 | +/-15.13 | +0.305 |

All 8 same-coin pairs (all BTC, all involve the 5m bot, Brisbane time):

| slot | 15m leg | 5m leg | type | pair P&L |
|---|---|---|---|---|
| 13 Dec 18:30 | E2 UP @0.54 W +2.48 | 5m 18:40 DOWN @0.51 W +2.65 | OPP | +5.13 |
| 13 Dec 23:45 | w15 DOWN @0.52 W +2.55 | 5m 23:45 UP @0.46 W +3.23 | OPP | +5.78 |
| 14 Dec 00:15 | w15 DOWN @0.57 W +2.12 | 5m 00:20 UP @0.59 W +2.02 | OPP | +4.14 |
| 14 Dec 00:15 | w15 DOWN @0.57 W +2.12 | 5m 00:25 DOWN @0.49 W +2.87 | SAME | +4.99 |
| 14 Dec 02:00 | w15 DOWN @0.77 L -3.89 | 5m 02:05 DOWN @0.60 L -3.06 | SAME | -6.95 |
| 14 Dec 04:45 | w15 DOWN @0.69 W +1.50 | 5m 04:55 DOWN @0.49 W +3.04 | SAME | +4.54 |
| 14 Dec 06:00 | w15 DOWN @0.79 W +1.01 | 5m 06:05 DOWN @0.51 W +2.81 | SAME | +3.82 |
| 14 Dec 06:45 | w15 DOWN @0.62 W +1.84 | 5m 06:50 UP @0.43 L -2.65 | OPP | -0.81 |

### Dollars at risk and drawdowns

| measure | value |
|---|---|
| Largest $ at risk at one moment | $17.37, 12 Dec 17:14:55 Bne, 6 positions (four w15 DOWN bets of the 17:00 window about to settle + two E2 bets entered 4 s early for 17:15); those six positions made -12.37 |
| Largest $ at risk inside a single 15m window | $16.33, 12 Dec 13:15 Bne, 5 positions (1 E2 + 4 w15), P&L -5.33 |
| Peak $ at risk since 5m went live | $12.52 |
| Time with 0 / 1 / 2 / 3 / 4 / 5 open positions (whole history, hours) | 113.95 / 30.18 / 9.16 / 1.94 / 0.68 / 0.09 |
| Time by $ at risk (hours) | $0: 71.9 since first trade incl. gaps; up to $5: 72.3; $5-10: 10.8; $10-15: 0.82; $15-20: 0.19 |
| Hours with 2 bots / 3 bots holding at once (since w15 live) | 2.95 / 0.09 (of 43.7 h) |
| Worst single 15m slot | -12.40 (12 Dec 17:00, four w15 DOWN bets all lost) |
| Slots losing more than $6 / more than $9 | 9 / 2 (slots gaining more than $6: 6) |
| Max drawdown, combined, all history | $61.15: +32.37 (10 Dec 01:30) to -28.77 (12 Dec 17:30), 78 trades; E2 55 trades 23 won -28.24, w15 23 trades 10 won -27.87 |
| Max drawdown, combined, since E2 new model | $29.09: +6.73 (11 Dec 16:00) to -22.35 (12 Dec 17:30), 41 trades |
| Max drawdown, combined, since w15 live | $23.15: 12 Dec 14:30 to 17:30, 12 trades; w15 9 trades 2 won -19.96, E2 3 trades 2 won +2.46 |
| Max drawdown since 5m live | $22.68: 14 Dec 00:30 to 08:30, 35 trades |
| Per-bot max drawdown | E2 $47.23 (10 Dec 01:30 to 12 Dec 12:30, 48 trades); w15 $31.75 (12 Dec 13:00 to 17:30, 21 trades); 5m $9.08 (3 trades) |
| Current state | high +47.30 at 14 Dec 00:30; now +27.50; $19.80 below the high. Since the high: E2 7 trades 2 won -10.02; w15 16 trades 10 won -5.22; 5m 12 trades 5 won -4.56 |
| Worst rolling 1 h / 4 h / 24 h | -17.44 (to 12 Dec 17:30) / -21.50 (to 14 Dec 06:00) / -32.20 (to 11 Dec 01:30) |
| Best rolling 1 h / 4 h / 24 h | +15.15 / +32.28 / +62.34 |
| Longest run of losing trades (combined) | 5 |

### Do same-window bets win and lose together?

| pairs of bets in the same 15m slot | n pairs | both won | split | both lost | same result | win/lose correlation (rough SE) | P&L correlation |
|---|---|---|---|---|---|---|---|
| 15m bots, different coins, all | 114 | 39 | 51 | 24 | 55% | +0.09 +/-0.09 | +0.05 |
| ... both bets the same direction | 82 | 33 | 28 | 21 | 66% | +0.30 +/-0.11 | +0.31 |
| ... bets in opposite directions | 32 | 6 | 23 | 3 | 28% | -0.45 +/-0.18 | -0.51 |
| ... both E2 | 19 | 6 | 8 | 5 | 58% | +0.16 +/-0.23 | +0.23 |
| ... both w15 | 71 | 27 | 27 | 17 | 62% | +0.22 +/-0.12 | +0.17 |
| ... E2 x w15 | 24 | 6 | 16 | 2 | 33% | -0.37 +/-0.20 | -0.38 |
| ... BTC x ETH only | 27 | 9 | 12 | 6 | 56% | +0.10 +/-0.19 | +0.01 |
| 5m bet x 15m bet, same coin | 8 | 6 | 1 | 1 | 88% | +0.59 +/-0.35 | +0.66 |
| 5m bet x 15m bet, different coin | 10 | 3 | 5 | 2 | 50% | -0.01 +/-0.32 | +0.20 |
| 5m x 5m in same slot | 7 | 3 | 4 | 0 | 43% | -0.40 +/-0.38 | -0.49 |

Underlying market (outcomes.jsonl, 656 windows, 6,209 coin pairs): two coins finish the same way 76.6% of the time, correlation +0.53 (BTC-ETH 84.0%, +0.68; BTC-SOL 74.2%; BTC-XRP 74.2%; ETH-SOL 78.5%; SOL-XRP 77.5%).

w15 windows holding 2+ coins: 39, of which 29 all in one direction: all won 16, all lost 3, mixed 10, P&L +5.76. Slots with 2+ positions (71): 46 all one direction (+7.81), 25 mixed directions (+5.31). Standard deviation of slot P&L in multi-position slots: $4.41 actual vs $4.23 if bets were independent.

## Execution quality (fills, slippage, latency)

**Checked headline:** The headline stands as written: no sign the 15-minute bots are missing their winners. w15: 25 settled unfilled orders would have won 16 (64.0%) at avg ask 0.646 for -1.1c/share (SE 10.0) versus 93 of 141 filled (66.0%), -0.04c/share at decision ask (z = -0.19, Fisher two-sided p = 0.82). E2: 6 of 12 unfilled (50.0%, -0.3c/share, SE 15.5) versus 65 of 123 filled (52.8%, +2.3c/share). All recomputed numbers match. Three findings need softer wording: w15's 13 HALT blocks (11 won, +17.5c/share, about +$11.40) sit in only 6 windows and are p = 0.22 against the fills; E2's 10 never-sent orders (8 won) include one 3-coin window counted three times; and the rise in E2 partial fills (6 of 96 to 10 of 51) is entirely BNB, DOGE and $4-stake SOL orders, so it is a new-coin / stake-size effect, not shown to be a model effect.

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *solid* [see checker notes] w15 as a whole is not missing its winners: unfilled orders would have won at about the same rate as the filled ones and earned slightly less per share.
  - Numbers: NOT_FILLED 25 settled, 16 won (64.0%), avg ask 0.646, -1.12c/share (SE 10.0), about -$1.40 at 5 shares each. Filled 141, 93 won (66.0%), avg paid 0.652, booked +0.18c/share (SE 3.9), +$0.97; at decision ask -0.04c/share. Gap -2.0 points, z = -0.19, Fisher one-sided p = 0.67.
  - Next check: Re-run the same comparison once the BTC+ETH-only era has 30+ unfilled orders; it currently has 2 (1 settled, a loss).
- *noise-sized* [see checker notes] Per coin the w15 picture points in opposite directions, and neither side is readable yet: BTC's unfilled orders would mostly have won while its fills lose money; ETH's unfilled orders would mostly have lost while its fills make money.
  - Numbers: BTC: unfilled 6 of 7 won (85.7%), +21.1c/share (SE 14.8) vs filled 30 of 50 (60.0%), -7.56c/share, -$19.42; gap +25.7 points, z = +1.32, Fisher p = 0.19. ETH: unfilled 4 of 9 (44.4%), -24.1c/share (SE 18.0) vs filled 31 of 41 (75.6%), +9.19c/share, +$18.69; gap -31.2 points, z = -1.85. SOL unfilled 5/6 vs filled 17/25; XRP unfilled 1/3 vs filled 15/25.
  - Next check: Keep the BTC split running: at 7 unfilled it is unreadable. Log best_ask_send (empty on all 180 rows) so each BTC miss can be labelled 'ask moved up before send' versus 'ask still there, lost the queue'.
- *noise-sized* [see checker notes] The 13 w15 orders stopped by the HALT file were better than the orders that traded.
  - Numbers: BLOCKED 13, 11 won (84.6%), avg ask 0.666, +17.53c/share (SE 10.3), about +$11.40 at 5 shares. 11 of the 13 fall in 12 Dec 14:30-16:00 Brisbane (v1.3), 2 on 13 Dec 13:45 Brisbane (both won).
  - Next check: List each HALT window with who set it and why, then score the same signals from the decision records over the full halted intervals (not only those that reached the order stage) to see the full cost of each halt.
- *suggestive* [see checker notes] E2 is not missing its winners either; the unfilled group is tiny.
  - Numbers: Whole ledger: NOT_FILLED 12, 6 won (50.0%), avg ask 0.498, -0.25c/share (SE 15.6), about +$1.20 at intended stake. Filled 125 booked: 66 won (52.8%), avg paid 0.502, +1.35c/share (SE 4.5), +$18.70; on formula fee at decision ask 65 of 123, +2.34c/share. Gap -2.8 points, z = -0.19. Current model only: unfilled 1 of 3 won vs filled 27 of 46 (58.7%), +8.25c/share (SE 7.5), +$25.13.
  - Next check: Current-model unfilled count is 3; revisit at 30+. Per coin: BTC 2/2, ETH 0/1, SOL 1/2, XRP 3/5, DOGE 0/2 would have won - all unreadable.
- *noise-sized* [see checker notes] E2 orders that never reached the book because of caps, alarms or a post timeout would mostly have won.
  - Numbers: ERROR + POST_UNKNOWN 7, 6 won (85.7%), +34.0c/share (SE 14.7). BLOCKED 3, 2 won, about +$2.93. XRP alone: 2 blocked + 3 vault-refused, all 5 would have won, while the 28 XRP fills won 10 (35.7%), -$20.65. The 3 POST_UNKNOWN orders (BTC, ETH, SOL at 10 Dec 06:30 Brisbane, all UP, all winning sides) have no recorded fill state or P&L.
  - Next check: Reconcile the 3 POST_UNKNOWN orders against the wallet's trade history for those three markets: if they filled, about $9 of stake and three wins are missing from the booked P&L.
- *suggestive* [see checker notes] On the two bots that vary their limit, every unfilled order had a limit at or 1 cent above the decision ask; orders with 2 cents or more of room always filled.
  - Numbers: E2: cushion 0c 8 of 68 unfilled (plus 14 partials), +1c 4 of 35, +2c or more 0 of 34. 5m: cushion 0c 3 of 13 unfilled, +1c or more 0 of 18. w15 uses 0c on all 167 sent orders: 26 unfilled (15.6%).
  - Next check: Since unfilled orders were not better than filled ones, a wider cushion buys more trades at the same quality but a worse price. Test on the decision records: for w15, price the 25 misses at ask +1c and +2c and compare the added c/share with the fill-rate gain.
- *solid* [see checker notes] Slippage against the decision ask is close to zero on all three bots, and w15 gets a small price improvement.
  - Numbers: E2: mean +0.05c over 125 fills (17 worse, 101 equal, 7 better), worst +5c, total cost $0.47. w15: mean -0.23c over 141 fills (0 worse, 118 equal, 23 better), best -3c, total saving $1.63. 5m: mean +0.04c over 28 fills (8 worse, 15 equal, 5 better), worst +4c, best -5c, total cost $0.08.
  - Next check: best_ask_send is empty on every row of all three ledgers (0 of 358), so the ask move between decision and send cannot be measured. Populate it in the order path.
- *suggestive* [confirmed] Send latency is small and does not separate filled from unfilled orders.
  - Numbers: sent - decided, median / p90 / worst: E2 58 / 89 / 708 ms (current model 9 / 78 / 207 ms); w15 99 / 173 / 332 ms; 5m 12 / 20 / 28 ms. w15 NOT_FILLED median 93 ms vs FILLED 101 ms. w15 decides 0.352 s after the decision second (p90 0.483 s, worst 0.684 s); fill rate 85% (118/139) under 0.45 s lag vs 82% (23/28) at 0.45 s and over.
  - Next check: The single 708 ms E2 send (XRP, 8 Dec 22:45 Brisbane, decided at -3.44 s instead of about -4.6 s) was unfilled; check that window's log for what delayed the decision.
- *suggestive* [overstated] E2 partial fills have risen under the current model and now centre on a 5-share fill.
  - Numbers: Partials: 6 of 96 orders under the older model (6.2%), 10 of 51 under the current one (19.6%). 16 partials filled 76% of stake on average, $12.53 left unfilled in total; 9 of the 16 are exactly 5.0 shares, 4 are 6.0. They cluster in BNB (4 of 8 orders), DOGE (3 of 7) and the $4-stake SOL orders on 14 Dec (3). The 16 partials won 6 and lost $7.05.
  - Next check: Read book depth at the ask from the newrule_paper decision records (books field) for the partial windows to confirm the top level held only 5-6 shares, and compare BNB/DOGE depth with BTC/ETH.
- *noise-sized* [see checker notes] The 5m bot's execution looks clean, but its three misses cannot be scored.
  - Numbers: 31 orders: 27 FILLED (87.1%), 1 PARTIAL (94% of stake), 3 NOT_FILLED (9.7%: ETH 13 Dec 17:40, SOL 20:45, BTC 21:20 Brisbane, all with limit = ask). 28 settled fills: 15 won (53.6%), avg paid 0.492, +3.54c/share (SE 9.9), +$7.82.
  - Next check: There is no 5-minute outcomes file in the folder. Add the three windows' results (or a 5m outcomes.jsonl) and run the same filled-versus-unfilled comparison.

**Checker notes on claims not simply confirmed**

- **overstated**: The 13 w15 HALT-blocked orders were better than the traded ones -> Numbers match: 13 blocked, 11 won (84.6%), avg ask 0.666, +17.53c/share (SE 10.3), ~+$11.39; 11 on 12 Dec 14:30-16:00 Brisbane (v1.3, 9 of 11 won), 2 on 13 Dec 13:45 (both won). But versus filled 93/141 Fisher two-sided p = 0.22 (one-sided 0.14), and the 13 sit in only 6 windows (e.g. 4 orders in the 12 Dec 15:30 window all DOWN, all won), so they are not 13 independent results. Direction true, evidence is n=13 clustered - the report itself labels it noise-sized.
- **overstated**: E2 orders stopped by caps, alarms or post timeout would mostly have won -> Numbers match: ERROR + POST_UNKNOWN 7, 6 won (85.7%), +34.04c (SE 14.7); BLOCKED 3, 2 won, +$2.93; XRP 2 blocked + 3 vault-refused all 5 won; XRP fills 10 of 28 (35.7%), -$20.65. But n = 10 in total, and the 3 POST_UNKNOWN are one window (10 Dec 06:30 Brisbane, BTC/ETH/SOL all UP, all won) - effectively one event - so independent events are about 8. Direction true, sample far too small to call a pattern. The POST_UNKNOWN reconciliation point is valid: those 3 rows have no fill or pnl.
- **overstated**: E2 partial fills have risen under the current model and centre on 5-share fills -> Counts match: 6 of 96 older (6.2%; 6 of 88 sent), 10 of 51 current (19.6%; 10 of 49 sent); mean fill 75.7% of stake, $12.53 unfilled; 9 of 16 exactly 5.0 shares, 4 are 6.0; BNB 4 of 8, DOGE 3 of 7, three $4 SOL on 14 Dec; 16 partials won 6, -$7.05. But 'under the current model' is confounded: all 10 current-era partials are BNB (4), DOGE (3) or $4-stake SOL (3) - coins and a stake size that did not exist in the older era. The older coins at $3 stake show 0 partials in the current era. The rise is a new-coin / larger-stake effect, not shown to be a model effect.

**Checker's extra finding:** Two things the report did not state. (1) w15's unfilled rate dropped in the BTC+ETH-only era: 2 of 34 sent orders unfilled (5.9%) versus 24 of 133 before (18.0%); on BTC and ETH alone it was 15 of 74 (20.3%) before versus 2 of 34 after. n = 34 is still small, but if it holds, the 'unfilled winners' question is shrinking by itself; next check is the same count at 100+ BTC/ETH orders, and whether anything else in the order path changed on 13 Dec 06:40 UTC. w15 unfilled rate does not vary with entry second (10 of 64 at s<200, 9 of 57 at 200-400, 7 of 46 at 400+) or ask band (8 of 44 under 0.60, 11 of 74 at 0.60-0.70, 7 of 46 at 0.70-0.80). (2) All 10 current-era E2 partials are BNB, DOGE or $4 SOL orders, mostly filling exactly 5 shares where 6-8 were wanted; partials as a group won 6 of 16 for -$7.05 while full fills won 59 of 108 at decision-ask basis (+4.0c/share) - noise-sized, but the next check is top-of-book depth on BNB/DOGE/SOL from the decision records, since a 5-share top level caps the stake actually deployed on those coins. Also: the 5m bot sometimes sets limits far above the ask (7 of 31 orders with 4c to 18c of room, e.g. limit 0.54 vs ask 0.36); the worst realised slippage so far is +4c, so no cost yet, but the exposure is there. Checker script and output: <scratchpad>/bots/work/check_execution/chk.py, <scratchpad>/bots/work/check_execution/chk2.py, <scratchpad>/bots/work/check_execution/out.txt

**Caveats:** Counterfactuals assume a full fill at the decision ask. An order that did not fill usually missed because that ask had gone, so these figures are an upper bound on what was missed, not an achievable price. | best_ask_send and book_at are empty on every row of all three ledgers, so 'best_ask_send minus best_ask_decision' could not be computed for any bot. | Unfilled groups are small: w15 25 settled, E2 12, 5m 3. Every per-coin unfilled split is under 10 orders and is noise-sized; standard errors on c/share are 10-35 cents. | E2's ledger contains BNB (8 orders) and DOGE (7 orders) as well as BTC, ETH, SOL and XRP; they are all under the current model. Two E2 orders at 14 Dec 08:15 Brisbane (SOL partial, BNB filled) have no row in outcomes.jsonl yet, and one w15 NOT_FILLED (BTC, 14 Dec 08:30) is unsettled. | The older/current E2 split uses the time cut 11 Dec 04:30 UTC rather than the order.rule field of the decision records. The ledger's own fee rate changes at the same point: older rows were charged 0.07*p*(1-p) on every coin, newer rows 0.05 (BTC) and 0.01 (others). Counterfactuals use the newer formula as instructed, which is why older-model filled orders show -2.67c/share booked but -1.31c/share on the formula. | Ledger outcome_up agreed with outcomes.jsonl on every order where both exist (0 mismatches across E2 and w15). | w15 eras were assigned by decision time (t0 + decided_at) against 12 Dec 06:40:43 UTC and 13 Dec 06:40:42 UTC. BLOCKED rows store decided_at as an absolute unix time; it was converted to seconds from window start. | Filled 'won' counts use booked pnl > 0; partial fills are counted as one trade each at their filled size. | Scripts and raw output: <scratchpad>/bots/work/exec_analysis.py, <scratchpad>/bots/work/e2_extra.py, <scratchpad>/bots/work/exec_out.txt. The scratchpad can be cleared by a reboot.

### Order status by bot (live rows only)

| Bot | Orders | FILLED | PARTIAL | NOT_FILLED | BLOCKED | ERROR | POST_UNKNOWN |
|---|---|---|---|---|---|---|---|
| E2 all (7 Dec 20:30 - 14 Dec 08:15 Brisbane) | 147 | 109 (74.1%) | 16 (10.9%) | 12 (8.2%) | 3 (2.0%) | 4 (2.7%) | 3 (2.0%) |
| E2 older model (before 11 Dec 14:30 Brisbane) | 96 | 73 (76.0%) | 6 (6.2%) | 9 (9.4%) | 2 (2.1%) | 3 (3.1%) | 3 (3.1%) |
| E2 current model | 51 | 36 (70.6%) | 10 (19.6%) | 3 (5.9%) | 1 (2.0%) | 1 (2.0%) | 0 |
| w15 all (12 Dec 12:45 - 14 Dec 08:30 Brisbane) | 180 | 140 (77.8%) | 1 (0.6%) | 26 (14.4%) | 13 (7.2%) | 0 | 0 |
| w15 v1.3 | 32 | 17 (53.1%) | 0 | 4 (12.5%) | 11 (34.4%) | 0 | 0 |
| w15 v1.5, four coins | 114 | 91 (79.8%) | 1 (0.9%) | 20 (17.5%) | 2 (1.8%) | 0 | 0 |
| w15 v1.5, BTC+ETH only | 34 | 32 (94.1%) | 0 | 2 (5.9%) | 0 | 0 | 0 |
| 5m (13 Dec 16:45 - 14 Dec 07:30 Brisbane) | 31 | 27 (87.1%) | 1 (3.2%) | 3 (9.7%) | 0 | 0 | 0 |

### Order status by coin

| Bot / coin | Orders | FILLED | PARTIAL | NOT_FILLED | BLOCKED | ERROR | POST_UNKNOWN |
|---|---|---|---|---|---|---|---|
| E2 BTC | 26 | 23 | 0 | 2 | 0 | 0 | 1 |
| E2 ETH | 22 | 18 | 2 | 1 | 0 | 0 | 1 |
| E2 SOL | 46 | 36 | 5 | 2 | 1 | 1 | 1 |
| E2 XRP | 38 | 26 | 2 | 5 | 2 | 3 | 0 |
| E2 BNB | 8 | 4 | 4 | 0 | 0 | 0 | 0 |
| E2 DOGE | 7 | 2 | 3 | 2 | 0 | 0 | 0 |
| w15 BTC | 62 | 50 | 0 | 8 | 4 | 0 | 0 |
| w15 ETH | 54 | 41 | 0 | 9 | 4 | 0 | 0 |
| w15 SOL | 34 | 25 | 0 | 6 | 3 | 0 | 0 |
| w15 XRP | 30 | 24 | 1 | 3 | 2 | 0 | 0 |
| 5m BTC | 16 | 15 | 0 | 1 | 0 | 0 | 0 |
| 5m ETH | 7 | 5 | 1 | 1 | 0 | 0 | 0 |
| 5m SOL | 4 | 3 | 0 | 1 | 0 | 0 | 0 |
| 5m XRP | 4 | 4 | 0 | 0 | 0 | 0 | 0 |

### Reasons for BLOCKED / ERROR / POST_UNKNOWN

| Bot | Status | Reason | n | Would have won (at decision ask) |
|---|---|---|---|---|
| w15 | BLOCKED | HALT file present (11 on 12 Dec 14:30-16:00 Brisbane, 2 on 13 Dec 13:45) | 13 | 11 of 13 |
| E2 | BLOCKED | daily loss stop ($10) | 2 | 1 of 2 |
| E2 | BLOCKED | edge-loss alarm CUSUM >= 2.0 (XRP, 12 Dec 13:00) | 1 | 1 of 1 |
| E2 | ERROR | vault refused: daily BUY cap $30 reached | 2 | 2 of 2 |
| E2 | ERROR | vault refused: stake above vault hard cap | 1 | 0 of 1 |
| E2 | ERROR | vault refused: stake above crypto cap | 1 | 1 of 1 |
| E2 | POST_UNKNOWN | ReadTimeout on post (BTC, ETH, SOL, all 10 Dec 06:30 Brisbane); fill state not recorded | 3 | 3 of 3 |

### Slippage and latency

| Measure | E2 all | E2 current model | w15 | 5m |
|---|---|---|---|---|
| Fills measured | 125 | 46 | 141 | 28 |
| Paid minus decision ask, mean | +0.05c | +0.02c | -0.23c | +0.04c |
| Paid worse / equal / better than ask | 17 / 101 / 7 | 8 / 34 / 4 | 0 / 118 / 23 | 8 / 15 / 5 |
| Worst case | +5c (BNB 14 Dec 08:15, ask 0.53 paid 0.58) | +5c (same) | 0c (limit always = ask) | +4c (ETH 13 Dec 23:45, ask 0.44 paid 0.48) |
| Next worst | +3c XRP 10 Dec 18:45; +3c SOL 10 Dec 23:30 | +1.1c XRP 12 Dec 13:45 | - | +3c BTC 13 Dec 18:40 |
| Best case | -4c (ETH 13 Dec 08:45) | -4c | -3c (XRP 12 Dec 12:45; BTC 13 Dec 23:45) | -5c (ETH 14 Dec 06:50) |
| Total dollars vs decision ask | +$0.47 cost | +$0.15 cost | -$1.63 saved | +$0.08 cost |
| Latency sent - decided: median / p90 / worst | 58 / 89 / 708 ms | 9 / 78 / 207 ms | 99 / 173 / 332 ms | 12 / 20 / 28 ms |
| Latency of NOT_FILLED orders: median / worst | 64 / 708 ms (n=12) | 65 / 207 ms (n=3) | 93 / 332 ms (n=26) | 8 / 12 ms (n=3) |
| decided_at relative to window start, median | -4.57 s | -4.52 s | +293.6 s (range 66-583) | -2.91 s |
| w15 decided_at minus decision second s: median / p90 / worst | - | - | 0.352 / 0.483 / 0.684 s | - |
| best_ask_send filled in | 0 of 147 rows | 0 | 0 of 180 rows | 0 of 31 rows |

### Fill rate by limit cushion (limit minus decision ask), sent orders only

| Bot | Cushion | Sent | NOT_FILLED | PARTIAL |
|---|---|---|---|---|
| E2 | 0c | 68 | 8 (11.8%) | 14 |
| E2 | +1c | 35 | 4 (11.4%) | (2 across all >= 1c) |
| E2 | +2c or more | 34 | 0 | |
| w15 | 0c (every order) | 167 | 26 (15.6%) | 1 |
| 5m | 0c | 13 | 3 (23.1%) | 0 |
| 5m | +1c or more | 18 | 0 | 1 |

### w15: what unfilled and blocked orders would have done, at decision ask, fee 0.05*p*(1-p) BTC / 0.01*p*(1-p) others

| Slice | Group | n | Won | Win rate | Avg price | c/share (SE) |
|---|---|---|---|---|---|---|
| All coins | Filled, booked | 141 | 93 | 66.0% | 0.652 | +0.18 (3.9), P&L +$0.97 |
| All coins | Filled, at decision ask | 141 | 93 | 66.0% | 0.655 | -0.04 (3.9) |
| All coins | NOT_FILLED | 25 (1 more unsettled) | 16 | 64.0% | 0.646 | -1.12 (10.0) |
| All coins | BLOCKED (HALT) | 13 | 11 | 84.6% | 0.666 | +17.53 (10.3) |
| BTC | Filled, booked | 50 | 30 | 60.0% | 0.665 | -7.56 (6.9), P&L -$19.42 |
| BTC | NOT_FILLED | 7 | 6 | 85.7% | 0.634 | +21.14 (14.8) |
| BTC | BLOCKED | 4 | 4 | 100% | 0.695 | +29.49 (5.4) |
| ETH | Filled, booked | 41 | 31 | 75.6% | 0.662 | +9.19 (6.5), P&L +$18.69 |
| ETH | NOT_FILLED | 9 | 4 | 44.4% | 0.683 | -24.10 (18.0) |
| ETH | BLOCKED | 4 | 3 | 75.0% | 0.613 | +13.52 (23.3) |
| SOL | Filled, booked | 25 | 17 | 68.0% | 0.657 | +2.10 (9.3), P&L +$2.93 |
| SOL | NOT_FILLED | 6 | 5 | 83.3% | 0.642 | +18.94 (16.7) |
| SOL | BLOCKED | 3 | 2 | 66.7% | 0.693 | -2.88 (34.9) |
| XRP | Filled, booked | 25 | 15 | 60.0% | 0.608 | -1.04 (10.4), P&L -$1.23 |
| XRP | NOT_FILLED | 3 | 1 | 33.3% | 0.573 | -24.24 (34.5) |
| XRP | BLOCKED | 2 | 2 | 100% | 0.675 | +32.28 (2.5) |
| v1.3 only | Filled / NOT_FILLED / BLOCKED | 17 / 4 / 11 | 9 / 3 / 9 | 52.9% / 75.0% / 81.8% | 0.684 / 0.595 / 0.678 | -15.91 / +15.02 / +13.58 |
| v1.5 four coins | Filled / NOT_FILLED / BLOCKED | 92 / 20 / 2 | 61 / 13 / 2 | 66.3% / 65.0% / 100% | 0.645 / 0.652 / 0.600 | +1.38 / -0.75 / +39.28 |
| v1.5 BTC+ETH only era | Filled / NOT_FILLED | 32 / 1 | 23 / 0 | 71.9% / 0% | 0.659 / 0.730 | +5.29 / -73.20 |
| v1.5, BTC and ETH orders across both sub-eras | Filled / NOT_FILLED | 80 / 15 | 54 / 9 | 67.5% / 60.0% | 0.662 / 0.667 | +0.56 / -7.32 |

### E2: what unfilled, blocked and errored orders would have done, at decision ask, same fee formula

| Slice | Group | n | Won | Win rate | Avg price | c/share (SE) |
|---|---|---|---|---|---|---|
| Whole ledger | Filled, booked | 125 | 66 | 52.8% | 0.502 | +1.35 (4.5), P&L +$18.70 |
| Whole ledger | Filled, at decision ask (formula fee) | 123 | 65 | 52.8% | 0.501 | +2.34 (4.6) |
| Whole ledger | NOT_FILLED | 12 | 6 | 50.0% | 0.498 | -0.25 (15.6) |
| Whole ledger | BLOCKED | 3 | 2 | 66.7% | 0.503 | +16.08 (32.8) |
| Whole ledger | ERROR + POST_UNKNOWN | 7 | 6 | 85.7% | 0.513 | +34.04 (14.7) |
| Older model | Filled, booked | 79 | 39 | 49.4% | 0.503 | -2.67 (5.7), P&L -$6.42 |
| Older model | NOT_FILLED | 9 | 5 | 55.6% | 0.499 | +5.20 (18.0) |
| Current model | Filled, booked | 46 | 27 | 58.7% | 0.500 | +8.25 (7.5), P&L +$25.13 |
| Current model | NOT_FILLED | 3 | 1 | 33.3% | 0.497 | -16.58 (35.7) |
| BTC (whole) | Filled booked / NOT_FILLED | 23 / 2 | 14 / 2 | 60.9% / 100% | 0.509 / 0.465 | +8.37 / +52.26 |
| ETH (whole) | Filled booked / NOT_FILLED | 20 / 1 | 12 / 0 | 60.0% / 0% | 0.499 / 0.510 | +8.53 / -51.25 |
| SOL (whole) | Filled booked / NOT_FILLED / BLOCKED | 41 / 2 / 1 | 21 / 1 / 0 | 51.2% / 50% / 0% | 0.503 / 0.475 / 0.490 | -0.31 / +2.25 / -49.25 |
| XRP (whole) | Filled booked / NOT_FILLED / BLOCKED / ERROR | 28 / 5 / 2 / 3 | 10 / 3 / 2 / 3 | 35.7% / 60% / 100% / 100% | 0.497 / 0.510 / 0.510 / 0.490 | -15.21 / +8.75 / +48.75 / +50.75 |
| BNB (current model) | Filled booked | 8 | 6 | 75.0% | 0.513 | +23.49 (16.6), P&L +$11.60 |
| DOGE (current model) | Filled booked / NOT_FILLED | 5 / 2 | 3 / 0 | 60.0% / 0% | 0.485 / 0.520 | +11.28 / -52.25 |

### w15 fill rate by condition (sent orders: filled share; win counts filled vs unfilled)

| Split | Sent | Filled | Filled won | Unfilled won |
|---|---|---|---|---|
| BTC | 58 | 50 (86%) | 30/50 | 6/7 |
| ETH | 50 | 41 (82%) | 31/41 | 4/9 |
| SOL | 31 | 25 (81%) | 17/25 | 5/6 |
| XRP | 28 | 25 (89%) | 15/25 | 1/3 |
| Window second 60-179 | 59 | 51 (86%) | 38/51 | 3/7 |
| Window second 180-359 | 48 | 40 (83%) | 26/40 | 6/8 |
| Window second 360-600 | 60 | 50 (83%) | 29/50 | 7/10 |
| Ask under 0.60 | 44 | 36 (82%) | 21/36 | 6/8 |
| Ask 0.60-0.69 | 74 | 63 (85%) | 40/63 | 7/11 |
| Ask 0.70 and up | 49 | 42 (86%) | 32/42 | 3/6 |
| Send latency under 20 ms | 28 | 25 (89%) | 15/25 | 1/3 |
| Send latency 20-80 ms | 36 | 28 (78%) | 20/28 | 6/8 |
| Send latency 80 ms and up | 103 | 88 (85%) | 58/88 | 9/14 |
| Decision lag under 0.45 s | 139 | 118 (85%) | 79/118 | 13/20 |
| Decision lag 0.45 s and up | 28 | 23 (82%) | 14/23 | 3/5 |
| Brisbane 12 Dec | 59 | 50 (85%) | 29/50 | 5/9 |
| Brisbane 13 Dec | 90 | 74 (82%) | 53/74 | 11/16 |
| Brisbane 14 Dec | 18 | 17 (94%) | 11/17 | 0/0 (1 unsettled) |

## Bid / ask (spread, depth, ask level)

**Checked headline:** Bid/ask factor: every figure in the report reproduces from the raw ledgers, but nothing is established yet. On E2's full ledger asks of 0.47-0.50 made +17.8 c/share (20 of 31) and asks of 0.53+ lost 10.0 c/share (16 of 35); that gap is not statistically firm (p about 0.14), the 0.53+ loss comes mostly from XRP and SOL (BTC and ETH were positive there), and the 5m bot's matching pattern is 7 trades per band from one day. What the book clearly does affect is fills, not win rate: on E2, thin best-ask depth produced 10 partials in 26 orders against 0 in 23, wide spreads produced 7 partials in 19 with no extra outright non-fills, and orders with the ask sitting at the limit account for 22 of E2's 28 short fills and all 3 of the 5m non-fills. On w15 the ask move from decision to send cannot be measured (best_ask_send is empty on all 180 rows). The strongest single split is w15 entry time: before second 300, 55 of 75 won (+$29.40); after, 38 of 66 (-$28.44), with early ahead on each of the three days. Next check: re-run the ask-band, depth and room splits per coin on the 1,650 E2 and 3,332 5m paper decision records.

**Findings** (strength as the analyst rated it; checker verdict in brackets)

- *suggestive* [see checker notes] E2 and 5m, ask level: buying at 0.53 or higher lost and buying under 0.50 won, in both bots. This is the only bid/ask pattern that repeats across two bots, and on E2's whole ledger two of its buckets pass n of 30.
  - Numbers: E2 whole ledger: 0.47-0.50 is 20 of 31 won at 0.479 paid, +$33.25, +17.78 c/share; 0.53+ is 16 of 35 won at 0.545, -$19.28, -9.99 c/share; 0.50-0.53 is 19 of 36, +1.52 c/share; under 0.47 is 11 of 23, +1.05 c/share. 5m: 0.53+ is 1 of 7 won, -$15.88; under 0.50 is 10 of 14 won, +$21.49.
  - Next check: Re-run the E2 ask-band split on the paper decision records (1,650 coin-windows, 11-13 Dec, books plus outcomes.jsonl) to see whether 0.53+ also loses on every signal the rule would have taken, not just the 35 live fills; if it does, write a cap of 0.52 down before testing it on the next days.
- *suggestive* [see checker notes] E2, depth at the best ask: when the best ask held less than twice our order, results were worse and the order was usually cut short. All 10 partial fills in the matched set came from books with 5-6 shares at the best ask and no room in the limit.
  - Numbers: Under 2x our size: 11 of 24 won, 0.506 paid, -$6.13, -4.41 c/share, 10 partial + 2 not filled of 26 sent (46% not full). 2x or more: 16 of 22 won, 0.492 paid, +$31.25, +21.50 c/share, 1 of 23 not full. Thin books are almost all SOL/XRP/BNB/DOGE (23 of 24); inside thin, SOL 1 of 5 and XRP 1 of 6 lost while BNB 5 of 7 and DOGE 3 of 5 won.
  - Next check: Test on the paper decision records whether best-ask size under 2x our shares predicts a lower win rate within SOL and XRP separately (hundreds of windows each), so coin and depth are not mixed.
- *noise-sized* [see checker notes] E2, spread: results fell as the spread widened, but every bucket is under 20 trades. Wide spreads did not raise outright non-fills; they raised partial fills.
  - Numbers: 1c: 8 of 12 won, +14.56 c/share. 2c: 9 of 15, +12.69 c/share. 3c+: 10 of 19, +1.44 c/share. Not filled: 1 of 13, 2 of 17, 0 of 19. Partial: 1, 2, 7 (36.8% of 3c+ orders).
  - Next check: Same split on the paper decision records by spread using the simulated fill fields, which gives hundreds of signals per bucket.
- *noise-sized* [see checker notes] 5m, spread: wide-spread orders lost and were not filled more often, but this is 8 settled trades from a single day.
  - Numbers: 1c: 11 of 17 won, 0.504 paid, +$14.26, +14.64 c/share, 1 of 18 not filled. 3c+ (4c to 21c): 2 of 8 won, 0.493 paid, -$10.61, -22.86 c/share, 2 of 10 not filled.
  - Next check: Count wins by spread bucket over all 3,332 5m paper decision records for signals that pass the rule; if 3c+ is still below break-even, add a written spread cap of 2c and score it on the next day's records.
- *solid* [see checker notes] Up ask + Down ask is not a separate factor: the two books mirror each other, so the sum is 1 + spread.
  - Numbers: Sum equals 1 + spread on 49 of 51 E2 orders and 31 of 31 5m orders. Median round-trip cost: 2c on E2, 1c on 5m; worst 18c and 21c.
- *noise-sized* [confirmed] Imbalance showed no consistent direction in either bot.
  - Numbers: E2: below 0.4 +6.95 c/share (n 8), 0.4-0.6 +5.65 (n 13), above 0.6 +11.12 (n 25). 5m: below 0.4 +12.10 (n 8), 0.4-0.6 -25.33 (n 9, 2 won), above 0.6 +23.30 (n 11); all 3 of the 5m non-fills were in the above-0.6 bucket.
  - Next check: Run imbalance as a three-way split on the paper decision records for both bots before giving it any weight.
- *suggestive* [see checker notes] E2 and 5m, room in the limit: orders where the best ask sat exactly at the cap (no room) lost and failed to fill fully most often; orders with 1c or more of room won. This is a model-margin effect as much as a book effect, since ask at the cap means the smallest allowed edge.
  - Numbers: E2 whole ledger: 0c room 28 of 60 won, -$11.61, -3.35 c/share, 22 of 68 not fully filled; 1c room 19 of 31, +9.57 c/share; 2c+ room 19 of 34, +6.20 c/share, 1 of 34 not full. 5m: 0c room 4 of 10 won, -11.80 c/share, 3 of 13 not filled; 2c+ room 8 of 12, +20.77 c/share.
  - Next check: On the paper records, score the rule 'take only when best ask is at least 1c under the model cap' against the current rule, written down first, for both bots.
- *noise-sized* [see checker notes] w15, ask at decision: the two cheapest bands were slightly positive, 65-75 lost, 75-80 won strongly. Only the first two bands pass n of 30 and both are near zero.
  - Numbers: 55-60: 21 of 36, +0.95 c/share. 60-65: 25 of 39, +2.14 c/share. 65-70: 15 of 24, -5.26. 70-75: 12 of 19, -9.16. 75-80: 18 of 20, +11.93. Overall 93 of 141 won at 0.651 paid, +$0.97, +0.14 c/share.
  - Next check: Hold the bands fixed and re-score after the next two days of w15 fills; 65-75 needs about 60 settled trades before a cut there is justified.
- *noise-sized* [see checker notes] w15, model edge: a bigger stated edge did not produce better results. The 6-8c band lost; the model's chance looks about right only at the ends.
  - Numbers: 2-4c: 48 of 72, +0.31 c/share. 4-6c: 32 of 47, +1.85 c/share. 6-8c: 8 of 17, -15.71 c/share. 8c+: 5 of 5, +35.84. By ps: 0.70-0.75 won 62.1% (n 29) and 0.75-0.80 won 70.6% (n 17), both below the band; 0.80+ won 83.3% (n 24).
  - Next check: Check the 17 trades in the 6-8c band for a common cause (decision second, coin, version v1.3 vs v1.5); 11 of 22 late entries (second 480+) lost, which may be the same trades.
- *noise-sized* [see checker notes] w15, decision-to-send: the ask move cannot be measured from these files. Proxies show the limit has no room (limit = ask on all 180), and slower sends were filled less often.
  - Numbers: best_ask_send is empty on 180 of 180 rows. Not filled: 26 of 167 sent (15.6%). By send delay: under 0.05 s 6 of 43 (14.0%), 0.05-0.15 s 13 of 92 (14.1%), 0.15-0.33 s 7 of 32 (21.9%). 23 of 141 fills came 1-3c below the decision ask.
  - Next check: Have the bot record best_ask_send (the field already exists in the ledger) so the next two days give the real move; then compare non-fills against a +1c limit using those records.
- *suggestive* [see checker notes] w15, decision second (not asked, found on the way): entries in the first 300 seconds made money, later entries lost.
  - Numbers: Under 300 s: 55 of 75 won, +$29.40. 300 s and later: 38 of 66 won, -$28.43 (300-480: 27 of 44, -4.64 c/share; 480+: 11 of 22, -16.18 c/share).
  - Next check: This matches the earlier imp13 screen (no entries at 0.70+ after second 480); test a cut at second 300 on the held-out week named in the reserve ledger, rule written first.

**Checker notes on claims not simply confirmed**

- **overstated**: Headline: no book split reaches a trustworthy sample; asks of 0.53+ lose and asks under 0.50 win in both E2 and 5m; E2 full-ledger ask band 0.47-0.50 +17.8 c/sh -> Every number reproduces. E2 (125 settled, 66 won, paid 0.500, +$18.70, +2.53 c/share): 0.47-0.50 is 20 of 31, +$33.25, +17.78 c/share; 0.53+ is 16 of 35, -$19.28, -9.99 c/share. Spread 3c+: 0 not filled, 7 partial of 19 sent. best_ask_send empty on 180 of 180 w15 rows. Overstated part is 'two patterns repeat': on E2 the win-rate gap between 0.47-0.50 and 0.53+ has a Fisher p of 0.14 (under 0.50 vs 0.53+: 31 of 54 vs 16 of 35, p 0.38), the under-0.47 band is flat (11 of 23, +1.05 c/share), and 5m is 28 trades from one UTC day. It is a lead, not an established pattern.
- **overstated**: E2 and 5m, ask level: 0.53+ lost and under 0.50 won in both bots; E2 0.47-0.50 20 of 31 +17.78 c/share, 0.53+ 16 of 35 -9.99, 0.50-0.53 19 of 36 +1.52, under 0. -> All figures match exactly (E2 paid 0.479 / 0.545 / 0.509 / 0.454; 5m 0.53+ paid 0.549, -42.30 c/share, under 0.50 paid 0.457, +25.67 c/share). But the E2 0.53+ loss is concentrated: XRP 1 of 6 (-$12.90) and SOL 5 of 12 (-$9.31) carry it, while BTC 6 of 9 (+$4.47) and ETH 3 of 5 (+$1.27) are positive at 0.53+. Without XRP, 0.53+ is 15 of 29, -$6.38, -3.99 c/share, and 0.50-0.53 becomes 17 of 25, +16.14 c/share, so the smooth 'higher ask is worse' shape disappears. By Brisbane day 0.53+ lost on 5 of 7 days with trades and won on 9 Dec (3 of 4) and 13 Dec (4 of 5). Inside the 46 book-matched trades the bands are under 0.47 6 of 8, 0.47-0.50 9 of 12, 0.50-0.53 7 of 16 (-8.18 c/share), 0.53+ 5 of 10 (-5.35 c/share). 5m is n 7 per band (noise-sized). The proposed paper-record check is the right next step, split by coin.
- **overstated**: E2 depth at best ask: under 2x our size 11 of 24 won, 0.506 paid, -$6.13, -4.41 c/share, 10 partial + 2 not filled of 26 sent; 2x or more 16 of 22, 0.492, +$31. -> Win/P&L/fill counts all reproduce exactly (thin 24: BNB 7, XRP 6, SOL 5, DOGE 5, ETH 1). Two corrections. (1) 'No room in the limit' is wrong for 2 of the 10 partials: 8 had 0c room, one DOGE had 1c and one DOGE had 2c+; best-ask size was 5 shares on 9 and 6 on 1. (2) Both buckets are under 30 and the win-rate gap (16 of 22 vs 11 of 24) has a Fisher p of 0.08; the thin-book loss is entirely XRP (-$12.48) and SOL (-$8.86), while thin BNB and DOGE made +$11.47, so depth and coin are not separated, as the analyst's own caveat says. Fill effect (10 partials of 26 vs 0 of 23) is real and large; the P&L effect is noise-sized.
- **overstated**: w15 model edge: 2-4c 48 of 72 +0.31 c/share; 4-6c 32 of 47 +1.85; 6-8c 8 of 17 -15.71; 8c+ 5 of 5 +35.84. By ps: 0.70-0.75 won 62.1% (n 29), 0.75-0.80 70.6% (n  -> The numbers reproduce only when edge is ps minus ask minus the per-share fee, which the report does not say. With plain ps minus ask the picture changes: 2-4c 25 of 34 (+7.30 c/share), 4-6c 50 of 78 (-1.85), 6-8c 13 of 23 (-8.92), 8c+ 5 of 6 (+19.87). 'Bigger edge did not help' holds under both, but the 6-8c bucket moves from 8 of 17 to 13 of 23, so its loss is definition-sensitive and noise-sized. ps bands confirmed: 18 of 29, 12 of 17, 20 of 24 (22 at 0.80-0.85 + 2 at 0.85+). The suggested overlap with late entries is weak: only 6 of the 23 gross 6-8c trades were at second 480+ (2 of 6 won); 9 were BTC (4 of 9, -$12.01).

**Checker's extra finding:** w15: the loss in the 0.65-0.75 ask band and the loss in late entries are the same trades. Asks of 0.65-0.75 entered at second 300 or later: 9 of 22 won at 0.700 paid, -$32.52, -29.56 c/share (7 of 29 sent not filled). The same ask band entered before second 300: 18 of 21 won at 0.686, +$17.51, +16.68 c/share. Asks of 0.75+ before second 300 were 12 of 12 (+$12.70). Asks under 0.65 were near flat at either time (25 of 42, -$0.80 early; 21 of 33, +$6.79 late). So the report's findings 8 and 11 are one effect, not two; each cell is under 30, so the next check is to score the written rule 'no entry at ask 0.65 or higher after second 300' on the held-out week, alongside the plain second-300 cut. Also by coin on w15: BTC 30 of 50, -$19.42 (-7.69 c/share) against ETH 31 of 41, +$18.69 (+8.98 c/share); and on E2 XRP is 10 of 28, -$20.65 (-12.43 c/share), which is larger than the whole 0.53+ loss, so every E2 book split should be repeated per coin before a price cap is written. Checker scripts: <scratchpad>/bots/work_bidask/check/chk.py and <scratchpad>/bots/work_bidask/check/chk2.py.

**Caveats:** E2 order books exist only for 11-13 Dec: 51 of 147 live orders (46 settled) could be matched. The matched days were much better than the unmatched ones (+8.84 vs -1.41 c/share), so every E2 book split sits on a favourable stretch and no bucket reaches 30 trades. | The 5m bot has one day of live trading (13 Dec): 31 orders, 28 settled. Every 5m bucket is noise-sized. | best_ask_send and the ledger 'books' column are empty on every row of all three ledgers. The w15 ask move between decision and send was not computed; send delay and fill price versus decision ask are stand-ins. | The book's best ask of our side matched the ledger's best_ask_decision on all 51 E2 and all 31 5m orders, so the matching on coin + t0 is sound. Our order size was taken as stake / limit. | Depth within 2c uses the 8 levels recorded per side; imbalance is bid depth / (bid depth + ask depth) on our side's book only. | Factors overlap: on E2, thin best-ask depth, wide spreads and partial fills all sit mostly in SOL/XRP/BNB/DOGE, and 'ask at the cap' overlaps with high ask level. None of these splits isolates one cause. | w15 has 13 BLOCKED orders (HALT file present) excluded from fill rates; w15 mixes versions v1.3 (32 orders) and v1.5 (148). | Win is taken from outcome_up versus side; P&L is the ledger pnl column (fees included); cents per share is total pnl / total filled shares; average paid is share-weighted. | Scripts and full output are in <scratchpad>/bots/work_bidask/ (analysis.py, coin.py, check.py, explore.py, out.txt). Nothing outside that folder was written.

### Coverage and baselines (live mode, settled filled trades)

| Bot | Live orders | With decision book | Settled n | Won | Win % | Avg paid | P&L $ | c/share | Sent / not filled / partial |
|---|---|---|---|---|---|---|---|---|---|
| E2 all ledger (7-13 Dec) | 147 | - | 125 | 66 | 52.8 | 0.500 | +18.70 | +2.53 | 137 / 12 / 16 |
| E2 book-matched (11-13 Dec only) | 51 | 51 | 46 | 27 | 58.7 | 0.499 | +25.13 | +8.84 | 49 / 3 / 10 |
| E2 no book (7-10 Dec) | 96 | 0 | 79 | 39 | 49.4 | 0.501 | -6.42 | -1.41 | - |
| 5m (13 Dec only) | 31 | 31 | 28 (noise-sized) | 15 | 53.6 | 0.491 | +7.82 | +4.83 | 31 / 3 / 1 |
| w15 (12-13 Dec) | 180 | asks only | 141 | 93 | 66.0 | 0.651 | +0.97 | +0.14 | 167 / 26 / 1 (13 blocked by HALT file) |

### Book descriptives at the decision, our side (book-matched live orders)

| Measure | E2 (51 orders) median / mean / range | 5m (31 orders) median / mean / range |
|---|---|---|
| Best ask | 0.50 / 0.501 / 0.45-0.57 | 0.50 / 0.494 / 0.36-0.59 |
| Best bid | 0.48 / 0.472 / 0.30-0.54 | 0.47 / 0.456 / 0.15-0.58 |
| Spread (cents) | 2 / 2.8 / 1-18 | 1 / 3.8 / 1-21 |
| Mid | 0.490 / 0.486 | 0.485 / 0.475 |
| Size at best ask (shares) | 7 / 709 / 5-34,785 | 49 / 195 / 6-904 |
| Our order (shares) | 6.2 / 6.4 / 5.3-8.5 | 5.8 / 5.8 / 5.0-6.4 |
| Best-ask size / our size | median 1.2x, min 0.7x | median 8.3x, min 1.1x |
| Levels needed for our size | 1 level: 35 orders; 2 levels: 16 | 1 level: all 31 |
| Ask depth within 2c | 54 / 779 | 235 / 712 |
| Bid depth within 2c | 74 / 146 | 252 / 570 |
| Imbalance bid/(bid+ask) | 0.60 / 0.58 / 0.02-0.99 | 0.53 / 0.53 / 0.01-0.92 |
| Up ask + Down ask | 1.02 / 1.028 / 1.01-1.18 | 1.01 / 1.038 / 1.01-1.21 |
| Spread counts | 1c:13, 2c:18, 3c:10, 4c:7, 8c:1, 12c:1, 18c:1 | 1c:18, 2c:3, 4c+:10 |

The Down book is the mirror of the Up book (our ask + other side's bid = 1.00 on 49 of 51 E2 orders and 30 of 31 5m orders), so Up ask + Down ask = 1 + spread on 49 of 51 E2 orders and all 31 5m orders. The ask-sum split is therefore nearly the same split as spread, not an independent factor.

### E2 — spread (book-matched, all buckets noise-sized)

| Spread | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|
| 1c | 12 | 8 | 66.7 | 0.509 | +11.48 | +14.56 | 13 | 1 (7.7%) | 1 |
| 2c | 15 | 9 | 60.0 | 0.493 | +12.06 | +12.69 | 17 | 2 (11.8%) | 2 |
| 3c+ | 19 | 10 | 52.6 | 0.497 | +1.59 | +1.44 | 19 | 0 (0%) | 7 (36.8%) |

### E2 — ask level

Book-matched subset (11-13 Dec, all noise-sized):

| Best ask | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|
| under 0.47 | 8 | 6 | 75.0 | 0.461 | +14.46 | +26.58 | 9 | 1 | 1 |
| 0.47-0.50 | 12 | 9 | 75.0 | 0.477 | +21.69 | +28.83 | 12 | 0 | 3 |
| 0.50-0.53 | 16 | 7 | 43.8 | 0.510 | -7.96 | -8.18 | 17 | 1 | 4 |
| 0.53+ | 10 | 5 | 50.0 | 0.546 | -3.07 | -5.35 | 11 | 1 | 2 |

Whole live ledger, using ledger best_ask_decision (7-13 Dec):

| Best ask | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|
| under 0.47 | 23 (noise-sized) | 11 | 47.8 | 0.454 | +1.59 | +1.05 | 25 | 2 | 1 |
| 0.47-0.50 | 31 | 20 | 64.5 | 0.479 | +33.25 | +17.78 | 34 | 3 | 7 |
| 0.50-0.53 | 36 | 19 | 52.8 | 0.509 | +3.15 | +1.52 | 40 | 4 | 6 |
| 0.53+ | 35 | 16 | 45.7 | 0.545 | -19.28 | -9.99 | 38 | 3 | 2 |

### E2 — imbalance, depth at best ask, Up+Down ask sum (book-matched, all noise-sized)

| Factor | Bucket | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|---|
| Imbalance | below 0.4 | 8 | 5 | 62.5 | 0.502 | +3.48 | +6.95 | 9 | 1 | 1 |
| Imbalance | 0.4-0.6 | 13 | 7 | 53.8 | 0.501 | +4.56 | +5.65 | 15 | 2 | 1 |
| Imbalance | above 0.6 | 25 | 15 | 60.0 | 0.497 | +17.09 | +11.12 | 25 | 0 | 8 |
| Depth at best ask | under 2x our size | 24 | 11 | 45.8 | 0.506 | -6.13 | -4.41 | 26 | 2 | 10 |
| Depth at best ask | 2x or more | 22 | 16 | 72.7 | 0.492 | +31.25 | +21.50 | 23 | 1 | 0 |
| Up ask + Down ask | 1.01 or less | 12 | 8 | 66.7 | 0.509 | +11.48 | +14.56 | 13 | 1 | 1 |
| Up ask + Down ask | 1.02 | 16 | 9 | 56.2 | 0.494 | +8.15 | +7.94 | 18 | 2 | 2 |
| Up ask + Down ask | 1.03+ | 18 | 10 | 55.6 | 0.496 | +5.50 | +5.34 | 18 | 0 | 7 |

Depth split by coin group (thin = under 2x our size): BTC+ETH deep 9 trades, 7 won, +22.81 c/share; BTC+ETH thin 1 trade. SOL/XRP/BNB/DOGE deep 13 trades, 9 won, +20.61 c/share; thin 23 trades, 10 won, -7.53 c/share. Inside thin: SOL 1 of 5 won (-31.6 c/share), XRP 1 of 6 (-32.7), BNB 5 of 7 (+21.8), DOGE 3 of 5 (+11.8).

### E2 — room between limit and best ask (extra, whole live ledger)

| Limit minus best ask | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|
| 0c (ask sits at the cap) | 60 | 28 | 46.7 | 0.502 | -11.61 | -3.35 | 68 | 8 (11.8%) | 14 (20.6%) |
| 1c | 31 | 19 | 61.3 | 0.509 | +17.27 | +9.57 | 35 | 4 (11.4%) | 1 |
| 2c or more | 34 | 19 | 55.9 | 0.489 | +13.05 | +6.20 | 34 | 0 | 1 |

### 5m bot — all factors (28 settled trades in total, every bucket noise-sized)

| Factor | Bucket | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled | Partial |
|---|---|---|---|---|---|---|---|---|---|---|
| Spread | 1c | 17 | 11 | 64.7 | 0.504 | +14.26 | +14.64 | 18 | 1 (5.6%) | 0 |
| Spread | 2c | 3 | 2 | 66.7 | 0.419 | +4.17 | +23.18 | 3 | 0 | 1 |
| Spread | 3c+ | 8 | 2 | 25.0 | 0.493 | -10.61 | -22.86 | 10 | 2 (20%) | 0 |
| Ask level | under 0.47 | 7 | 5 | 71.4 | 0.429 | +12.09 | +28.93 | 7 | 0 | 1 |
| Ask level | 0.47-0.50 | 7 | 5 | 71.4 | 0.484 | +9.40 | +22.41 | 8 | 1 | 0 |
| Ask level | 0.50-0.53 | 7 | 4 | 57.1 | 0.509 | +2.21 | +5.45 | 8 | 1 | 0 |
| Ask level | 0.53+ | 7 | 1 | 14.3 | 0.549 | -15.88 | -42.30 | 8 | 1 | 0 |
| Imbalance | below 0.4 | 8 | 5 | 62.5 | 0.509 | +5.51 | +12.10 | 8 | 0 | 0 |
| Imbalance | 0.4-0.6 | 9 | 2 | 22.2 | 0.475 | -12.91 | -25.33 | 9 | 0 | 0 |
| Imbalance | above 0.6 | 11 | 8 | 72.7 | 0.491 | +15.22 | +23.30 | 14 | 3 (21.4%) | 1 |
| Depth at best ask | under 2x our size | 1 | 0 | 0.0 | 0.430 | -2.65 | -44.23 | 2 | 1 | 0 |
| Depth at best ask | 2x or more | 27 | 15 | 55.6 | 0.493 | +10.48 | +6.72 | 29 | 2 | 1 |
| Up ask + Down ask | 1.01 or less | 17 | 11 | 64.7 | 0.504 | +14.26 | +14.64 | 18 | 1 | 0 |
| Up ask + Down ask | 1.02 | 3 | 2 | 66.7 | 0.419 | +4.17 | +23.18 | 3 | 0 | 1 |
| Up ask + Down ask | 1.03+ | 8 | 2 | 25.0 | 0.493 | -10.61 | -22.86 | 10 | 2 | 0 |
| Limit minus ask | 0c | 10 | 4 | 40.0 | 0.512 | -6.80 | -11.80 | 13 | 3 (23.1%) | 0 |
| Limit minus ask | 1c | 6 | 3 | 50.0 | 0.519 | +0.11 | +0.33 | 6 | 0 | 0 |
| Limit minus ask | 2c or more | 12 | 8 | 66.7 | 0.460 | +14.51 | +20.77 | 12 | 0 | 1 |

### w15 — ask at the decision

| Ask (cents) | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled |
|---|---|---|---|---|---|---|---|---|
| 55-60 | 36 | 21 | 58.3 | 0.566 | +1.81 | +0.95 | 44 | 8 (18.2%) |
| 60-65 | 39 | 25 | 64.1 | 0.614 | +4.18 | +2.14 | 44 | 5 (11.4%) |
| 65-70 | 24 (noise-sized) | 15 | 62.5 | 0.672 | -6.31 | -5.26 | 30 | 6 (20.0%) |
| 70-75 | 19 (noise-sized) | 12 | 63.2 | 0.719 | -8.70 | -9.16 | 23 | 4 (17.4%) |
| 75-80 | 20 (noise-sized) | 18 | 90.0 | 0.775 | +11.93 | +11.93 | 23 | 3 (13.0%) |
| 80 exactly | 3 (noise-sized) | 2 | 66.7 | 0.790 | -1.94 | -12.93 | 3 | 0 |

Bands include the lower edge and exclude the upper (0.60 is in 60-65).

### w15 — model edge (ps - ask - fee) and model chance

| Edge band | n | Won | Win % | Avg paid | P&L $ | c/share | Sent | Not filled |
|---|---|---|---|---|---|---|---|---|
| 2-4c (minimum seen is 3.0c) | 72 | 48 | 66.7 | 0.655 | +1.14 | +0.31 | 84 | 12 (14.3%) |
| 4-6c | 47 | 32 | 68.1 | 0.657 | +4.40 | +1.85 | 59 | 12 (20.3%) |
| 6-8c | 17 (noise-sized) | 8 | 47.1 | 0.623 | -13.59 | -15.71 | 19 | 2 (10.5%) |
| 8c+ | 5 (noise-sized) | 5 | 100.0 | 0.636 | +9.02 | +35.84 | 5 | 0 |

Edge distribution over all 180 orders: min 3.0c, quartile 3.5c, median 4.0c, upper quartile 5.3c, max 10.7c.

| Model chance ps | n | Won | Win % | Avg paid | P&L $ | c/share |
|---|---|---|---|---|---|---|
| under 0.65 | 44 | 25 | 56.8 | 0.573 | -2.56 | -1.12 |
| 0.65-0.70 | 27 (noise-sized) | 18 | 66.7 | 0.616 | +6.13 | +4.54 |
| 0.70-0.75 | 29 (noise-sized) | 18 | 62.1 | 0.667 | -7.46 | -5.15 |
| 0.75-0.80 | 17 (noise-sized) | 12 | 70.6 | 0.724 | -1.88 | -2.21 |
| 0.80+ | 24 (noise-sized) | 20 | 83.3 | 0.772 | +6.74 | +5.61 |

### w15 — decision-to-send (best_ask_send is empty on all 180 rows; proxies only)

Limit equals the decision ask on all 180 orders, so any upward ask move before the order lands means no fill.

| Send delay (sent_at - decided_at) | Sent | Filled | Not filled | Not-fill % | Settled n | Win % | c/share |
|---|---|---|---|---|---|---|---|
| under 0.05 s | 43 | 37 | 6 | 14.0 | 37 | 62.2 | -0.43 |
| 0.05-0.15 s | 92 | 79 | 13 | 14.1 | 79 | 70.9 | +3.96 |
| 0.15-0.33 s | 32 | 25 | 7 | 21.9 | 25 (noise-sized) | 56.0 | -11.15 |

Send delay: median 0.099 s, 90th percentile 0.173 s, max 0.332 s.

| Fill price vs decision ask | n | Won | Win % | Avg paid | P&L $ | c/share |
|---|---|---|---|---|---|---|
| Filled at the ask | 118 | 78 | 66.1 | 0.658 | -2.03 | -0.34 |
| Filled 1-3c below the ask | 23 (noise-sized) | 15 | 65.2 | 0.617 | +3.00 | +2.57 |

| Decision second in window | Sent | Not filled | Not-fill % | Settled n | Win % | Avg paid | P&L $ | c/share |
|---|---|---|---|---|---|---|---|---|
| under 120 | 27 | 4 | 14.8 | 23 (noise-sized) | 73.9 | 0.626 | +11.99 | +10.19 |
| 120-300 | 60 | 8 | 13.3 | 52 | 73.1 | 0.657 | +17.41 | +6.63 |
| 300-480 | 56 | 12 | 21.4 | 44 | 61.4 | 0.655 | -10.32 | -4.64 |
| 480+ | 24 | 2 | 8.3 | 22 (noise-sized) | 50.0 | 0.656 | -18.11 | -16.18 |
