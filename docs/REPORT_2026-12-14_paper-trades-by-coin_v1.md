# Paper trades by coin and factor: w15, 5m, E2 (14 Dec 2026)

Every signal each bot's rule produced, whether or not a live order went out (HALT files, caps, budget and feed blocks stopped many), scored at the ask seen at decision time, with fees (0.05 p(1-p) BTC, 0.01 p(1-p) others). Three analysts, one per bot; each number then recomputed from the raw files by an independent checker. All data here is used data (10-14 Dec); every cut below was chosen after seeing it, so each is a candidate for the 19-25 Dec test, not a result.

Format: cents per share +/- standard error (number of trades). A cell under 30 trades is thin. Nothing under 2 standard errors is a finding.

## Summary

**Checker verdicts:** w15 14 confirmed, 1 overstated; 5m 13 confirmed, 2 overstated; E2 9 confirmed, 6 overstated; none wrong.

| Bot | Paper trades | All coins | BTC | ETH | SOL | XRP | Other |
|---|---|---|---|---|---|---|---|
| w15 (bot rule, 12-14 Dec) | 250 | +2.4 +/-2.9 | +1.1 +/-5.0 (83) | +6.7 +/-5.1 (75) | +5.2 +/-6.4 (51), off live | -6.5 +/-8.0 (41), off live | |
| 5m (edge rule + v3.2 caps, 11-14 Dec) | 194 | +11.2 +/-3.6 | +17.1 +/-6.1 (60) | +13.5 +/-6.9 (52) | +4.0 +/-8.1 (41) | +7.1 +/-7.9 (41) | |
| E2 (live rule, 10-14 Dec) | 79 | -2.5 +/-5.7 | +26.8 +/-13.4 (10) | +14.4 +/-20.7 (6) | -6.2 +/-10.7 (23) | -22.1 +/-9.3 (25), off live | BNB +24.1 (8), DOGE -6.8 (7) |

### What still needs a change, by coin

| Bot | Coin | Cell | Paper result | Status | Next test |
|---|---|---|---|---|---|
| w15 | all | a third coin signalling when two already signalled the same side in that window | -17.9 +/-9.2 (31); first coin +5.4 +/-3.7 (150), second +7.8 +/-5.5 (62) | just under 2 se; found by the checker | rule 'skip when 2 coins already signalled this side', fresh week |
| w15 | all | ask 0.70-0.75 | -10.2 +/-8.1 (37) | not a finding | fresh week, by ask band |
| w15 | BTC | v1.6 cut cell (ask >= 0.65 after second 300) | cut -6.5 +/-8.6 (30), kept +5.3 +/-6.1 (53) | direction supports the cut | fresh week (already registered) |
| w15 | BTC | second 420-600 | -14.6 +/-12.3 (17) | thin | fresh week |
| w15 | XRP | whole coin | negative in every build | keep off | re-run at 150+ paper signals |
| w15 | SOL | whole coin, with the dip filter | +5.2 +/-6.4 (51); without the filter -7.0 +/-5.3 (85) | candidate to turn on, not proven | fresh week paper |
| 5m | SOL, XRP | no model chance: no Polymarket trade in the 30 s before the decision | 47% of SOL and 45% of XRP windows; 74% and 67% on 13 Dec; signals fell from about 30 a day to 5-6 | the biggest fix | use the book mid when no trade printed; replay on the logged books |
| 5m | ETH | owner's 0.50 cap removes asks 0.50-0.54 | +7.8 +/-7.6 (42) | neither supported nor refuted | 0.50 vs 0.54 cap on the fresh week |
| 5m | ETH | ask >= 0.54 | -9.9 +/-7.3 (49) | supports the 0.54 cap | fresh week (registered) |
| 5m | all but BTC | model edge 3-6c | +2.4 +/-3.3 (234) vs edge >= 6c +15.0 +/-4.7 (106) | candidate: raise the margin to 6c outside BTC | fresh week |
| 5m | all | UTC 08-12 (Brisbane 18-22) | -11.0 +/-6.3 (62) | under 2 se | fresh week by hour block |
| E2 | XRP | whole coin, worst on Up | -22.1 +/-9.3 (25); Up on the current model 1 win of 8 | keep off; partly one bad day (10 Dec) | re-score on the held-out month by side |
| E2 | all | rule fires rarely: 80 signals in 2,100 coin-windows | asks 1-3c above the cap: +9.0 +/-2.6 (345), positive on each of 11, 12, 13 Dec | largest profit candidate; upper bound, since 144 of 345 had too few shares at the top ask for a $4 order | re-score walking the book, then on the held-out books |
| E2 | DOGE | whole coin | -6.8 (7); wide set +1.7 (50) | weakest extra coin | more paper signals |
| E2 | BNB | whole coin | +24.1 (8); wide set +13.6 (38) | supports on; thin top-of-book (26 of 38) | walk-the-book re-score |

### On the blocked trades

- w15 BTC: the 50 windows filled live made -7.8 +/-6.9; the 33 signals not filled live (cap, HALT, feed) made +14.5 +/-6.4. The blocks removed winners. This is a split made after the fact, so it may be chance.
- w15 fills cost nothing: live fills were 0.22c a share better than the paper ask. 15% of sent orders did not fill.
- E2 was hardly blocked: 74 of 79 signals reached the ledger; unsent or unfilled ones were not better (-12.1c, 13).
- 5m: 32 live orders, paper +6.0c vs live +5.0c a share.

### Limits

- w15 data span: 12 Dec 00:30 to 14 Dec 01:00 UTC. The 250 trades mix four rule versions (18 v1.1, 39 v1.3, 191 v1.5, 2 v1.6).
- Coins in the same window move together; window-clustered standard errors are 10-45% larger than the ones shown.
- Paper assumes a fill at the seen ask at any size.
- Roughly 300-400 cells were examined per bot; a handful beyond 2 se is what chance gives.

---

# w15: analyst

## Summary

1. Data: 780 coin-windows (195 fifteen-minute windows x 4 coins, 12 Dec 05:50 UTC to 14 Dec 06:20 UTC, about 2.1 days). The bot rule gave 250 paper trades (BTC 83, ETH 75, SOL 51, XRP 41); all 250 have an outcome. The looser "cond" rule gave 417, 2 without outcome.
2. No coin total is a finding (all inside 2 se). Paper cents/share: ETH +6.7 +/-5.1, SOL +5.2 +/-6.4, BTC +1.1 +/-5.0, XRP -6.5 +/-8.0; all coins +2.4 +/-2.9 (+$29 at 5 shares).
3. XRP is the only coin with a negative point estimate (wins 56% vs 63% needed). Paper does not support turning XRP on. SOL looks as good as ETH on paper but is not proven (n=51); it is the candidate to turn on, not XRP.
4. SOL depends on the dip filter: without it SOL is -7.0 +/-5.3 (n=85); paired gain from the filter in the same windows +6.9 +/-3.9. For BTC and ETH the filter adds nothing measurable (-1.0 +/-2.5, -1.9 +/-3.1).
5. v1.6 cut (ask >= 0.65 after second 300): the cut trades were -3.2 +/-5.6 (n=66), kept +4.3 +/-3.4 (n=184). Direction supports the cut, mostly from BTC (cut -6.5 +/-8.6, kept +5.3 +/-6.1); for ETH and SOL the cut trades were slightly positive. Not a finding, and the cut was chosen on this same data.
6. BTC is the coin where live and paper disagree most by selection: the 50 live-filled BTC windows were -7.8 +/-6.9, the 33 BTC signals that were not filled live were +14.5 +/-6.4. Blocks (daily cap, HALT) removed winners by chance; fills themselves cost nothing (live beat paper ask by 0.22c).
7. Weak cells that recur across coins: ask 0.70-0.75 (-10.2 +/-8.1, n=37), all four coins signalling the same side (-8.9 +/-9.0, n=28), Down side (-0.6 +/-3.9 vs Up +6.4 +/-4.4), Brisbane 12-18 (-5.1 +/-5.1, n=86). None reaches 2 se.
8. The 5-second persistence in the task does not match the bot: in 250 of 250 windows the bot's decision row is at the FIRST sig second, and 519 of 1107 sig runs last one second. I used the first sig second as the paper trade and show the 5-in-a-row version separately (89 trades, +4.0 +/-4.8).
9. v1.6 has not placed an order yet in these files: all 19 v1.6 decision rows were blocked by "book feed not healthy". That is an operational item, not a strategy one.
10. Every per-coin factor cell is under 30 trades except a handful; about 300 cells were looked at, so the roughly 15 starred cells are what chance alone would give. Nothing here is a confirmed edge or a confirmed leak; the table below lists where to test next.

## Cells that need a change

| coin | factor | evidence | next test |
|---|---|---|---|
| XRP | whole coin (currently off live) | SIG paper 41: 56% wins vs 63% needed, -6.5 +/-8.0 c/share (-$13 at 5 shares); COND 71: -7.6 +/-6.1; v1.6 re-sim 38: -3.1 +/-8.2. Under 2 se, but no version of the rule is positive. | Keep XRP in the paper log only and re-run this script once XRP has 150+ paper signals; in parallel replay the sig rule on stored XRP 15m books from the reserve week (check the reserve ledger first) with an XRP-specific minimum edge of 0.04. |
| XRP | model edge 0.02-0.04 | ~17 trades: 35% wins vs 62% needed, -26.5 +/-12.7 (thin, 2 se, one of ~300 cells). XRP at edge >= 0.04: 24 trades, about +8. | Paper rule 'XRP only when ps - ask - fee >= 0.04' scored on the next 100 XRP paper signals and on the reserve-week replay; pass = mean > 0 and win rate above break-even. |
| XRP | Brisbane 12-18 (UTC 02-08) and 3+ coins same side | Bris 12-18 ~14: 43% vs 67%, -24.4 +/-14.2; three coins same side ~11: 36% vs 66%, -29.2 +/-16.0. Both thin. | Check whether these are the same trades (overlap count), then test the single surviving factor on new XRP paper signals. |
| SOL | on/off (currently off live) | SIG paper 51: 71% vs 65%, +5.2 +/-6.4 (+$13); v1.6 re-sim 46: +6.6 +/-6.9; 13 Dec alone ~13: +19.8 +/-10.9, 12 Dec 38: +0.2 +/-7.7. Positive but not proven. | SOL is the coin to consider turning on, not XRP: replay the current sig rule on stored SOL books from the reserve week; if SOL stays above break-even over 150+ signals, the switch is the owner's call. |
| SOL | dip filter strength (dq close to zero, dm shallow) | SOL without dip filter 85: 56% vs 63%, -7.0 +/-5.3. Within SIG: dq -0.10..0 ~13: 31% vs 67%, -36.7 +/-12.4; dm -0.12..-0.05 ~6: -34.9 +/-21.3; deeper dips dq -0.30..-0.10 ~17: +29.2 +/-5.7. All thin, chosen on used data. | Paper variant for SOL only: require dq <= -0.10 (and dm <= -0.25); score on new SOL paper signals and the reserve-week replay against the current filter, pick by Sharpe. |
| BTC | late entries (s 420-600) and the v1.6 cut cell | s 420-600 ~17: 53% vs 68%, -14.6 +/-12.3 (COND ~17: -26.7 +/-12.3); cut by v1.6 30: -6.5 +/-8.6; kept 53: +5.3 +/-6.1. BTC ask < 0.65 after second 300 is still ~11: -6.7 +/-15.6. | v1.6 already removes the expensive late BTC entries; next test is BTC 'no entry at all after second 420' on new paper signals, compared with v1.6 by Sharpe. |
| BTC | Down side and dip band dm -0.50..-0.25 / dq -0.30..-0.10 | Down 50: 64% vs 67%, -3.5 +/-6.6 (Up 33: +7.9 +/-7.4); dq -0.30..-0.10 31: 55% vs 68%, -13.5 +/-8.8; dm -0.50..-0.25 ~28: -12.7 +/-9.5. The 5% BTC fee puts break-even 2-3 points above the other coins. | Raise BTC minimum edge from 0.02 to 0.04 in paper (edge 0.04-0.06 was ~29: +16.8 +/-6.4, edge 0.02-0.04 was 45: -3.9 +/-7.0) and score on the next 100 BTC paper signals. |
| BTC | live selection: blocks removed winners | Live-filled BTC windows 50: -7.8 +/-6.9 (-$20 live); BTC signals not filled live 33: 85% vs 70%, +14.5 +/-6.4; daily-cap blocks ~11: +21.2 +/-10.0. Fill prices were fine (live 0.24c better than paper). | No rule change implied; re-check after the cap/HALT blocks are gone: compare filled vs unfilled BTC paper P&L over the next 100 signals to confirm the gap was chance. |
| ALL | ask band 0.70-0.75 | 37: 62% vs 72%, -10.2 +/-8.1; still present in trades v1.6 keeps (s <= 300) ~16: 56% vs 72%, -16.2 +/-12.9; SOL ~9: -17.1 +/-17.4, BTC ~6: -23.0 +/-22.7, ETH ~19: +1.4 +/-10.4. The neighbouring bands 0.65-0.70 and 0.75-0.80 are positive, so this may be noise. | Score the 0.70-0.75 band alone on the reserve-week replay and on the E2 bot's paper log for the same 15m markets; only if it is negative there too, test 'no entry at ask 0.70-0.75' for BTC and SOL. |
| ALL | four coins signalling the same side in one window | ~28: 57% vs 66%, -8.9 +/-9.0 (BTC ~7: -25.1 +/-18.4, ETH ~7: -8.4 +/-19.7); three coins 69: -1.2 +/-5.9; one or two coins 153: about +6. | Paper rule 'at most 2 coins per window per side, take the two with the highest edge' scored on new signals; also check on the reserve-week replay whether 3-4-coin windows lose after the move has already happened. |
| ALL | |D| 5-8 and |D| under 3 | |D| 5-8 66: 61% vs 66%, -5.6 +/-6.1 (ETH ~16: -14.1 +/-12.3, XRP ~12: -14.6 +/-15.3); |D| 0-3 32: 53% vs 57%, -4.4 +/-9.0; |D| 3-5 67: +9.6 +/-5.7 and 8-12 52: +7.6 +/-5.6. Non-monotonic, so likely noise. | Model calibration check per coin: bucket ps in 5-point bins against realised win rate on all 415 COND trades plus the reserve-week replay; change the model only if a bin is off by more than 2 se. |
| ALL | Brisbane 12-18 session (UTC 02-08) | 86: 63% vs 68%, -5.1 +/-5.1 (XRP ~14: -24.4 +/-14.2, ETH ~22: -6.7 +/-10.5, SOL ~20: +6.3 +/-9.9); Brisbane 06-12 69: +10.5 +/-5.1. Only two days, so each session is two samples of market regime. | Re-run the session table after 7+ days of seconds logs; test a session rule only if the same block is negative on at least 5 of 7 days. |
| ETH | model edge 0.04-0.06 and expensive asks | ETH overall is the strongest coin (+6.7 +/-5.1) but edge 0.04-0.06 ~28: 61% vs 68%, -7.5 +/-9.4 while edge 0.02-0.04 44: +15.8 +/-5.9; ask 0.65-0.70 ~10: -7.0 +/-16.3. Opposite pattern to BTC, so probably noise. | No ETH change yet; confirm on the next 100 ETH paper signals that higher model edge does not pay less (if it does, the ETH model is over-confident at high ps and needs a per-coin calibration). |
| ALL | book feed not healthy (operational block) | All 19 v1.6 decision rows (2 windows, BTC and ETH) were blocked by 'book feed not healthy'; 12 paper trades in total lost to this reason (+3.3 +/-14.1); v1.6 has no sent order in the files. | Log the feed gap in seconds at each blocked decision and count blocks per day; test a 10 s tolerance in paper to see how many of those signals would still have had a valid ask. |
| ALL | Down side | Down 145: 66% vs 66%, -0.6 +/-3.9; Up 105: 73% vs 67%, +6.4 +/-4.4; COND Down 228: -4.5 +/-3.2 vs Up 187: +5.2 +/-3.4 (XRP Down COND 42: 48% vs 61%, -13.8 +/-7.9). Two days with an upward drift could produce this alone. | Split Up/Down by the sign of the day's net move on the reserve-week replay; if Down loses only on up days it is regime, not a model fault, and no change is needed. |

## Tables

Cell format: `n: win% / break-even% mean cents per share +/- se`. `~` = thin (under 30 trades). `*` = |mean| >= 2 se (with ~300 cells, about 15 stars are expected by chance). Dollars = cents/share x 5 shares.

## A. SIG paper trades (bot rule), by coin
| coin | n | win% | break-even% | c/share | se | $ at 5 sh | v1.6 re-sim n | v1.6 re-sim c/share | v1.6 $ |
|---|---|---|---|---|---|---|---|---|---|
| BTC | 83 | 70 | 69 | +1.1 | 5.0 | +4.39 | 63 | +2.3 +/-5.8 | +7.15 |
| ETH | 75 | 73 | 67 | +6.7 | 5.1 | +24.99 | 60 | +8.8 +/-5.8 | +26.43 |
| SOL | 51 | 71 | 65 | +5.2 | 6.4 | +13.23 | 46 | +6.6 +/-6.9 | +15.07 |
| XRP | 41 | 56 | 63 | -6.5 | 8.0 | -13.22 | 38 | -3.1 +/-8.2 | -5.85 |
| ALL | 250 | 69 | 66 | +2.4 | 2.9 | +29.39 | 207 | +4.1 +/-3.2 | +42.80 |

Comparison builds: COND (no dip filter) ALL 415: 64/64% -0.2 +/-2.3; BTC 123: +2.0 +/-4.1; ETH 136: +6.1 +/-3.9; SOL 85: -7.0 +/-5.3; XRP 71: -7.6 +/-6.1. SIG held 5 seconds in a row (entered at 5th second) ALL 89: 73/69% +4.0 +/-4.8; BTC 45: +2.7 +/-6.7; ETH ~21: +7.4 +/-9.2; SOL ~11: +12.5 +/-13.1; XRP ~12: -5.1 +/-15.7.
Paired SIG minus COND, same windows: ALL +1.3 +/-1.6; BTC -1.0 +/-2.5; ETH -1.9 +/-3.1; SOL +6.9 +/-3.9; XRP +4.6 +/-3.3.

## B. Side
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| Down | 145: 66/66% -0.6+/-3.9 | 50: 64/67% -3.5+/-6.6 | 44: 70/67% +3.3+/-7.0 | ~26: 73/66% +6.7+/-8.9 | ~25: 52/61% -9.4+/-10.3 |
| Up | 105: 73/67% +6.4+/-4.4 | 33: 79/71% +7.9+/-7.4 | 31: 77/66% +11.5+/-7.6 | ~25: 68/64% +3.6+/-9.5 | ~16: 62/64% -1.9+/-13.0 |

## C. Ask band
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0.55-0.60 | 64: 66/58% +8.1+/-6.0 | ~15: 53/59% -5.4+/-13.3 | ~20: 75/57% +18.2+/-9.8 | ~15: 73/58% +15.8+/-11.9 | ~14: 57/57% -0.2+/-13.7 |
| 0.60-0.65 | 62: 65/62% +2.2+/-6.1 | ~19: 74/63% +10.5+/-10.3 | ~12: 67/61% +5.2+/-14.3 | ~13: 62/62% -0.8+/-14.1 | ~18: 56/62% -6.4+/-12.0 |
| 0.65-0.70 | 40: 70/68% +2.2+/-7.3 | ~19: 68/68% +0.2+/-10.9 | ~10: 60/67% -7.0+/-16.3 | ~8: 75/68% +6.8+/-16.2 | ~3: 100/66% +34.1+/-0.7* |
| 0.70-0.75 | 37: 62/72% -10.2+/-8.1 | ~6: 50/73% -23.0+/-22.7 | ~19: 74/72% +1.4+/-10.4 | ~9: 56/73% -17.1+/-17.4 | ~3: 33/71% -37.2+/-33.5 |
| 0.75-0.80 | 47: 83/78% +4.7+/-5.6 | ~24: 83/79% +4.4+/-7.7 | ~14: 86/77% +8.4+/-9.7 | ~6: 100/77% +22.8+/-0.8* | ~3: 33/79% -45.5+/-33.7 |

## D. Decision second band
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 60-120 | 40: 70/64% +5.6+/-7.1 | ~14: 79/66% +12.2+/-10.6 | ~7: 100/65% +35.3+/-3.0* | ~10: 50/66% -16.2+/-16.4 | ~9: 56/59% -3.4+/-17.3 |
| 120-180 | 41: 71/67% +3.7+/-7.2 | ~13: 69/71% -1.8+/-13.0 | ~18: 67/67% +0.1+/-11.6 | ~5: 100/65% +35.0+/-2.5* | ~5: 60/60% -0.2+/-25.1 |
| 180-240 | ~19: 68/65% +3.3+/-11.3 | ~9: 78/66% +11.9+/-15.3 | ~8: 62/65% -2.6+/-18.8 | ~1: +40.8 | ~1: -63.2 |
| 240-300 | 31: 71/67% +3.9+/-8.2 | ~6: 83/66% +17.1+/-15.8 | ~10: 80/70% +10.2+/-13.2 | ~9: 67/65% +1.2+/-16.5 | ~6: 50/66% -15.9+/-23.1 |
| 300-420 | 59: 71/68% +3.3+/-5.8 | ~24: 71/72% -0.9+/-9.3 | ~15: 73/65% +8.3+/-11.4 | ~15: 73/67% +6.7+/-11.6 | ~5: 60/62% -2.4+/-22.6 |
| 420-600 | 60: 63/66% -2.8+/-6.4 | ~17: 53/68% -14.6+/-12.3 | ~17: 71/68% +2.6+/-11.4 | ~11: 73/64% +9.0+/-14.4 | ~15: 60/64% -4.2+/-13.8 |

## E. v1.6 cut (ask >= 0.65 AND s > 300), and ask x time
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| CUT by v1.6 | 66: 70/73% -3.2+/-5.6 | 30: 67/73% -6.5+/-8.6 | ~17: 76/73% +3.0+/-10.5 | ~13: 77/72% +5.2+/-11.6 | ~6: 50/73% -22.5+/-23.1 |
| kept by v1.6 | 184: 68/64% +4.3+/-3.4 | 53: 72/66% +5.3+/-6.1 | 58: 72/65% +7.7+/-5.9 | 38: 68/63% +5.2+/-7.8 | 35: 57/61% -3.7+/-8.5 |
| ask<.65, s<=300 | 73: 66/60% +5.7+/-5.6 | ~23: 70/61% +8.4+/-9.6 | ~17: 76/58% +18.1+/-10.8 | ~15: 67/60% +6.3+/-12.5 | ~18: 50/60% -10.0+/-12.2 |
| ask<.65, s>300 | 53: 64/60% +4.5+/-6.7 | ~11: 55/61% -6.7+/-15.6 | ~15: 67/59% +7.9+/-12.4 | ~13: 69/59% +10.2+/-13.8 | ~14: 64/60% +4.3+/-13.1 |
| ask>=.65, s<=300 | 58: 76/73% +2.5+/-5.7 | ~19: 84/76% +8.6+/-8.8 | ~26: 73/72% +0.9+/-8.7 | ~10: 70/73% -3.0+/-15.3 | ~3: 67/70% -3.5+/-37.3 |

Kept-by-v1.6 trades by ask band: 0.65-0.70 ~19: +16.5+/-8.5; 0.70-0.75 ~16: 56/72% -16.2+/-12.9 (ETH ~11: +0.3+/-14.1, SOL ~4: -47.5+/-25.4, BTC ~1: -73.0); 0.75-0.80 ~23: +4.1+/-8.0.
v1.6 re-simulation (a cut first signal can be replaced by a later allowed signal in the same window): 23 such later entries, ~23: 65/63% +2.4+/-10.2.

## F. Model edge (ps - ask - fee); no signal has edge under 0.02
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0.02-0.04 | 128: 68/66% +1.9+/-4.1 | 45: 64/68% -3.9+/-7.0 | 44: 82/66% +15.8+/-5.9* | ~22: 73/65% +7.7+/-9.8 | ~17: 35/62% -26.5+/-12.7* |
| 0.04-0.06 | 92: 73/67% +5.4+/-4.6 | ~29: 86/69% +16.8+/-6.4* | ~28: 61/68% -7.5+/-9.4 | ~23: 70/66% +3.8+/-9.7 | ~12: 75/64% +10.9+/-13.2 |
| 0.06-0.10 | ~29: 59/65% -6.1+/-9.5 | ~9: 44/69% -24.8+/-18.4 | ~2: -8.2+/-47.0 | ~6: 67/65% +1.3+/-21.2 | ~12: 67/62% +4.6+/-14.1 |
| >=0.10 | ~1: +29.8 | - | ~1: +29.8 | - | - |

## G. |D| band
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0-3 | 32: 53/57% -4.4+/-9.0 | ~8: 50/58% -7.6+/-18.8 | ~12: 75/57% +17.5+/-13.0 | ~3: 0/57% -57.2+/-1.2* | ~9: 44/57% -13.0+/-17.7 |
| 3-5 | 67: 70/61% +9.6+/-5.7 | ~16: 56/63% -6.4+/-12.9 | ~23: 78/60% +17.8+/-8.6* | ~13: 77/58% +18.4+/-12.6 | ~15: 67/60% +6.6+/-12.5 |
| 5-8 | 66: 61/66% -5.6+/-6.1 | ~26: 65/66% -1.0+/-9.8 | ~16: 56/70% -14.1+/-12.3 | ~12: 67/62% +4.8+/-14.6 | ~12: 50/65% -14.6+/-15.3 |
| 8-12 | 52: 81/73% +7.6+/-5.6 | ~15: 87/74% +12.9+/-9.3 | ~20: 80/75% +5.4+/-9.2 | ~13: 77/70% +6.6+/-12.4 | ~4: 75/73% +2.1+/-27.6 |
| 12-20 | ~29: 79/77% +2.7+/-7.6 | ~15: 87/78% +8.3+/-9.2 | ~3: -7.5+/-32.9 | ~10: 80/75% +5.3+/-12.9 | ~1: -78.2 |
| >=20 | ~4: 75/80% -4.7+/-25.1 | ~3: -13.5+/-33.2 | ~1: +21.8 | - | - |

## H. Dip size: dm (n/a = 18 trades before the dip fields were logged, v1.1)
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| dm < -0.50 | 38: 66/66% -0.1+/-8.0 | ~12: +3.9+/-13.9 | ~8: -13.7+/-18.7 | ~8: +13.1+/-16.3 | ~10: -4.4+/-17.3 |
| -0.50..-0.25 | 86: 71/65% +5.7+/-4.9 | ~28: 54/66% -12.7+/-9.5 | ~21: +10.2+/-9.5 | ~21: 90/66% +24.8+/-6.8* | ~16: +7.0+/-11.8 |
| -0.25..-0.12 | 63: 67/67% -0.7+/-5.7 | ~25: +1.8+/-8.6 | ~20: +9.3+/-9.5 | ~12: 50/67% -17.4+/-14.2 | ~6: -11.1+/-23.5 |
| -0.12..-0.05 | 45: 67/68% -1.3+/-7.1 | ~14: 86/68% +18.0+/-10.3 | ~20: +4.9+/-10.1 | ~6: 33/68% -34.9+/-21.3 | ~5: 20/60% -40.0+/-20.0* |

## I. Dip size: dq
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| dq < -0.30 | 66: 70/66% +3.7+/-5.7 | ~24: +5.4+/-9.1 | ~17: -6.5+/-11.9 | ~11: +19.7+/-12.2 | ~14: +0.9+/-13.7 |
| -0.30..-0.10 | 84: 71/67% +4.4+/-5.0 | 31: 55/68% -13.5+/-8.8 | ~27: 81/68% +13.8+/-7.8 | ~17: 94/65% +29.2+/-5.7* | ~9: -9.7+/-18.1 |
| -0.10..0 | 59: 61/66% -5.2+/-6.2 | ~19: +11.3+/-9.4 | ~19: +6.6+/-10.1 | ~13: 31/67% -36.7+/-12.4* | ~8: -21.4+/-18.7 |
| 0..0.05 | ~23: 70/66% +3.5+/-10.0 | ~5: +12.3+/-20.1 | ~6: +0.1+/-22.1 | ~6: -4.7+/-21.8 | ~6: +7.8+/-20.2 |

## J. Coins signalling the same side in the same window
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 1 | 91: 71/67% +4.8+/-4.8 | 38: 74/69% +4.8+/-7.1 | 30: 77/66% +10.4+/-8.2 | ~12: 58/66% -7.2+/-15.0 | ~11: 64/62% +2.0+/-14.6 |
| 2 | 62: 74/66% +7.8+/-5.5 | ~19: +3.7+/-10.0 | ~19: +6.1+/-9.7 | ~12: 83/64% +19.3+/-11.4 | ~12: +5.8+/-14.7 |
| 3 | 69: 65/66% -1.2+/-5.9 | ~19: +0.5+/-11.3 | ~19: +6.8+/-10.5 | ~20: +5.0+/-10.6 | ~11: 36/66% -29.2+/-16.0 |
| 4 | ~28: 57/66% -8.9+/-9.0 | ~7: 43/68% -25.1+/-18.4 | ~7: -8.4+/-19.7 | ~7: +2.8+/-17.0 | ~7: -4.9+/-19.8 |

## K. Time: UTC 4-hour block, Brisbane session (UTC+10), UTC day
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| UTC 00-04 | 68: 65/65% -0.4+/-5.8 | ~17: -8.2+/-11.7 | ~20: +5.3+/-10.3 | ~18: 83/65% +18.7+/-9.1* | ~13: 38/64% -25.4+/-14.6 |
| UTC 04-08 | 47: 66/68% -2.3+/-6.8 | ~17: +0.0+/-10.6 | ~11: -2.4+/-14.8 | ~11: -4.0+/-15.2 | ~8: -4.8+/-18.7 |
| UTC 08-12 | 31: 74/68% +6.5+/-8.5 | ~11: +1.8+/-15.0 | ~13: +9.6+/-13.0 | ~4: +9.3+/-27.8 | ~3: +6.4+/-31.3 |
| UTC 12-16 | 30: 63/65% -1.2+/-9.1 | ~9: +10.7+/-15.7 | ~10: -5.6+/-16.7 | ~6: -13.4+/-22.7 | ~5: +1.0+/-24.6 |
| UTC 16-20 | 34: 71/67% +4.0+/-7.7 | ~11: 45/66% -21.0+/-15.4 | ~9: +7.4+/-13.7 | ~7: +17.1+/-12.9 | ~7: +26.0+/-14.3 |
| UTC 20-24 | 40: 78/67% +10.5+/-6.5 | ~18: 89/70% +19.0+/-7.8* | ~12: 92/68% +23.8+/-9.2* | ~5: -20.6+/-24.9 | ~5: -20.4+/-24.0 |
| Bris 00-06 | 43: 72/67% +5.6+/-6.8 | ~15: -7.1+/-12.8 | ~11: +3.6+/-13.5 | ~9: +9.8+/-14.2 | ~8: +27.4+/-12.4* |
| Bris 06-12 | 69: 75/65% +10.5+/-5.1* | ~22: +12.7+/-8.1 | ~21: 90/66% +24.4+/-6.7* | ~14: +4.5+/-13.6 | ~12: -10.7+/-14.7 |
| Bris 12-18 | 86: 63/68% -5.1+/-5.1 | 30: 67/69% -2.5+/-8.3 | ~22: -6.7+/-10.5 | ~20: +6.3+/-9.9 | ~14: 43/67% -24.4+/-14.2 |
| Bris 18-24 | 52: 67/66% +1.2+/-6.8 | ~16: -0.6+/-12.8 | ~21: +4.5+/-10.5 | ~8: -1.5+/-18.8 | ~7: -1.8+/-20.0 |
| 12 Dec | 166: 68/67% +1.4+/-3.6 | 47: 77/70% +6.4+/-6.3 | 45: 71/67% +4.1+/-7.0 | 38: 66/66% +0.2+/-7.7 | 36: 56/63% -7.3+/-8.6 |
| 13 Dec | 84: 70/66% +4.2+/-4.9 | 36: 61/67% -6.0+/-7.9 | 30: 77/66% +10.5+/-7.5 | ~13: 85/65% +19.8+/-10.9 | ~5: -0.0+/-24.6 |
(14 Dec: 5 windows logged, no signal.)

## L. Bot version running at the time (the logged sig is the rule of that version)
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| v1.1 | ~18: 78/66% +11.3+/-10.4 | ~4: +25.0+/-2.6* | ~6: +18.6+/-19.4 | ~4: +14.3+/-23.5 | ~4: -16.5+/-29.9 |
| v1.3 | 39: 62/68% -6.8+/-7.7 | ~12: +3.7+/-12.3 | ~8: -0.9+/-17.2 | ~10: +1.8+/-15.7 | ~9: 33/69% -35.4+/-16.2* |
| v1.5 | 191: 70/66% +3.7+/-3.3 | 66: 68/68% +0.4+/-5.7 | 60: 73/67% +6.2+/-5.8 | 37: 70/65% +5.1+/-7.6 | ~28: 64/60% +4.3+/-9.2 |
| v1.6 | ~2: -29.0+/-50.8 | ~1: -79.8 | ~1: +21.8 | - | - |

## M. Sent live vs paper-only, and reason
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| sent live (all) | 181: 67/66% +1.4+/-3.5 | 62: 66/68% -1.7+/-6.0 | 55: 71/66% +4.5+/-6.0 | 34: 71/66% +4.6+/-7.8 | 30: 60/62% -1.5+/-9.3 |
| paper-only (all) | 69: 72/68% +4.8+/-5.5 | ~21: 81/72% +9.1+/-8.8 | ~20: 80/68% +12.5+/-9.9 | ~17: 71/64% +6.4+/-11.6 | ~11: 45/65% -19.9+/-15.4 |
| sent: FILLED | 141: 66/66% -0.0+/-3.9 | 50: 60/68% -7.8+/-6.9 | 42: 76/66% +9.8+/-6.4 | ~25: +2.1+/-9.3 | ~24: -3.3+/-10.7 |
| sent: NOT_FILLED | ~26: 65/66% -0.3+/-9.7 | ~8: +21.1+/-12.8 | ~9: 44/69% -24.1+/-18.0 | ~6: +18.9+/-16.7 | ~3: -24.2+/-34.5 |
| sent: BLOCKED (HALT file) | ~13: 85/67% +17.5+/-10.3 | ~4: +29.5+/-5.4* | ~4: +13.5+/-23.3 | ~3: -2.9+/-34.9 | ~2: +32.3+/-2.5* |
| sent: PARTIAL | ~1: +41.8 | - | - | - | ~1: +41.8 |
| paper: daily cap | ~25: 76/68% +7.6+/-9.1 | ~11: 91/70% +21.2+/-10.0* | ~10: +1.8+/-16.2 | ~2: -18.2+/-56.0 | ~2: -12.2+/-48.0 |
| paper: E2 already traded | ~15: 53/65% -11.4+/-12.6 | ~3: -5.7+/-27.3 | ~1: +25.8 | ~7: +9.5+/-18.4 | ~4: 0/61% -61.5+/-1.4* |
| paper: book feed not healthy | ~12: 75/72% +3.3+/-14.1 | ~2: -29.8+/-50.0 | ~4: +4.3+/-27.5 | ~4: +5.3+/-26.1 | ~2: +30.3+/-8.5* |
| paper: dry-run mode | ~17: 82/66% +16.0+/-9.8 | ~5: +6.8+/-18.3 | ~5: +37.8+/-3.6* | ~4: +14.3+/-23.5 | ~3: -2.9+/-37.7 |

## N. Live-filled trades vs the paper trade in the same (coin, window)
| coin | n | live c/share | paper c/share | mean fill price | mean paper ask | live minus paper c/share | live $ total | paper $ at live shares |
|---|---|---|---|---|---|---|---|---|
| ALL | 142 | +0.5+/-3.9 | +0.3+/-3.9 | 0.652 | 0.654 | +0.22+/-0.05 | +3.22 | +1.60 |
| BTC | 50 | -7.6+/-6.9 | -7.8+/-6.9 | 0.665 | 0.667 | +0.24+/-0.09 | -19.42 | -20.04 |
| ETH | 42 | +10.0+/-6.4 | +9.8+/-6.4 | 0.660 | 0.661 | +0.16+/-0.06 | +20.94 | +20.59 |
| SOL | 25 | +2.1+/-9.3 | +2.1+/-9.3 | 0.657 | 0.657 | +0.04+/-0.04 | +2.93 | +2.88 |
| XRP | 25 | -1.0+/-10.4 | -1.5+/-10.4 | 0.608 | 0.613 | +0.48+/-0.16 | -1.23 | -1.83 |

Paper trades in live-filled windows vs the rest: filled 142: +0.3+/-3.9; not filled live 108: 72/67% +5.1+/-4.4 (BTC 33: 85/70% +14.5+/-6.4*, ETH 33: +2.6+/-8.5, SOL ~26: +8.2+/-9.1, XRP ~16: -14.2+/-12.6). Outcome in the live ledger and in outcomes.jsonl agree on all 142.

## O. COND build (no dip filter), main cuts
| level | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| Down | 228: 60/65% -4.5+/-3.2 | 68: -3.2+/-5.7 | 72: -0.2+/-5.6 | 46: -4.7+/-7.2 | 42: 48/61% -13.8+/-7.9 |
| Up | 187: 70/64% +5.2+/-3.4 | 55: +8.3+/-5.9 | 64: 78/65% +13.2+/-5.2* | 39: -9.6+/-8.0 | ~29: +1.4+/-9.4 |
| ask 0.55-0.60 | 154: 57/57% -0.1+/-4.0 | 38: -5.6+/-8.2 | 47: +11.2+/-6.8 | 39: 46/57% -11.0+/-8.1 | 30: +3.1+/-9.1 |
| ask 0.60-0.65 | 94: +0.5+/-5.0 | 30: +10.4+/-8.1 | ~24: +4.3+/-9.8 | ~15: -1.8+/-13.1 | ~25: -13.8+/-10.1 |
| ask 0.65-0.70 | 57: +1.2+/-6.2 | ~17: +2.1+/-11.4 | ~18: -0.2+/-11.4 | ~10: +12.6+/-13.4 | ~12: -7.6+/-14.9 |
| ask 0.70-0.75 | 59: +2.2+/-5.7 | ~18: +10.7+/-9.0 | ~27: +9.1+/-7.7 | ~11: -17.8+/-15.7 | ~3: -37.9+/-33.8 |
| ask 0.75-0.80 | 51: 73/78% -5.6+/-6.3 | ~20: -4.3+/-10.0 | ~20: -2.5+/-9.9 | ~10: -6.8+/-15.1 | ~1: -79.2 |
| s 420-600 | 64: 55/64% -9.5+/-6.4 | ~17: 41/68% -26.7+/-12.3* | ~18: -3.4+/-12.0 | ~12: -2.0+/-15.0 | ~17: -4.1+/-12.8 |
| CUT by v1.6 | 56: 64/72% -8.1+/-6.6 | ~24: -11.5+/-10.2 | ~15: -6.1+/-12.8 | ~9: -5.4+/-16.3 | ~8: -5.1+/-19.5 |
| kept by v1.6 | 359: 64/63% +1.1+/-2.5 | 99: +5.2+/-4.5 | 121: +7.6+/-4.1 | 76: 55/62% -7.2+/-5.7 | 63: 52/60% -7.9+/-6.4 |
| dip filter never passed in window | 165: 61/63% -2.1+/-3.7 | 40: +1.7+/-7.5 | 61: +3.0+/-5.9 | 34: 47/62% -14.8+/-8.4 | 30: -2.9+/-9.2 |

Full output with every COND factor table: <scratchpad>/paper/work_w15/out.md

## Definitions

Files read: w15_paper/seconds_20261212/13/14.jsonl.gz (444,580 rows; 780 coin-windows; each window has seconds 30-600), w15_paper/decisions_20261212/13.jsonl (284 rows, 250 coin-windows), w15_live/intents.csv (181 rows), newrule_paper/outcomes.jsonl. orders_audit.jsonl was inspected but not needed (intents.csv carries the same fills).

Paper trade (SIG, the main view): for each (coin, t0), the FIRST second with sig = true; side and ask of that row; one trade per (coin, t0) - that is the dedup rule. I did NOT require 5 consecutive sig seconds, because the data shows the bot does not: in 250 of 250 windows the first decisions row is at exactly the first sig second, and sig runs are mostly 1-4 seconds long (519 of 1107 runs last 1 second, 149 last 5 or more). Any persistence is therefore already inside sig. The 5-in-a-row version is given as a comparison only (entered at the 5th second's ask, no look-ahead): 89 trades.
COND trade: first second with cond = true per (coin, t0). The first cond second is never the first sig second (0 of 250).
v1.6 cut: trade flagged CUT if ask >= 0.65 and s > 300 at the first sig second. "v1.6 re-sim" = first sig second that does not meet that condition (so a later, allowed signal in the same window can replace a cut one; 23 cases). Whether the real v1.6 re-arms this way is an assumption - only 2 v1.6 windows exist in the files.
Outcome: outcomes.jsonl "up" by (coin, t0). Coverage: SIG 250/250; COND 415/417 (2 without outcome, dropped); 0 disagreements with outcome_up in intents.csv over 142 filled rows.
P&L per share: win = 1 - ask - fee, loss = -ask - fee, fee = rate x ask x (1-ask), rate 0.05 BTC and 0.01 others (matches the fee field in decisions). Break-even win rate = mean(ask + fee). se = sample sd / sqrt(n). Dollars = per-share P&L x 5 shares (the live orders are 5 shares, about $3-4).
Factors: side = sign of the row's side; ps = p if Up else 1-p; edge = ps - ask - fee; |D| = abs(D) as logged (units not stated in the files); dm, dq = dip-filter inputs as logged at the entry second (missing for the first 8 windows, before v1.3). Same-side count = number of SIG paper trades with the same t0 and same side (1-4). Hours from t0 in UTC; Brisbane = UTC+10. Version = by time from the decisions rows (v1.1 before t0 1797042600, v1.3 to 1797058200, v1.5 to 1797202500, v1.6 after); the logged sig is whatever rule that version used, so the pre-v1.3 rows are not the current dip filter and cannot be recomputed (no dm/dq there). Sent/blocked = from the decisions rows for that (coin, t0) (sent in live mode -> status from intents.csv; else the "why" text; "dry-run" = sent in dry-run mode).
Live vs paper: intents.csv rows with status FILLED or PARTIAL (142), live cents/share = pnl / fill_shares, compared with the paper trade of the same (coin, t0); all 142 matched.
Cannot be computed from these files: the dip-filter thresholds themselves (sig and non-sig rows overlap fully on dm and dq alone, so the rule uses more than those two cut-offs), book depth/spread at decision, the HALT/cap state for windows with no signal, and anything before 12 Dec 05:50 UTC.
All cuts and bands here are looked at on data the bot versions (including the v1.6 cut) were already tuned on; about 300 cells were examined, so isolated starred cells are expected by chance.

# w15: independent checker

PLAIN SUMMARY
1. Every one of the analyst's 15 headline numbers reproduces from the raw files with my own script (count, win rate, break-even, cents/share, se all within rounding). 14 CONFIRMED, 1 OVERSTATED (c14, precision only).
2. All coins, 250 paper trades: 68.8% wins vs 66.4% needed, +2.4 +/-2.9 c/share (+$29 at 5 shares). Not different from zero. No coin is individually beyond 2 se.
3. By coin: ETH +6.7 +/-5.1 (75), SOL +5.2 +/-6.4 (51), BTC +1.1 +/-5.0 (83), XRP -6.5 +/-8.0 (41). XRP is the only negative coin in every build (SIG, COND, v1.6 re-sim, 5-in-a-row) - paper supports keeping XRP off. SOL is the one to consider, but its dip filter matters (without it SOL is -7.0 +/-5.3, n=85) and SOL is unproven (under 1 se).
4. v1.6 cut: removed trades -3.2 +/-5.6 (66), kept +4.3 +/-3.4 (184). Direction supports the cut, mostly BTC (cut -6.5 +/-8.6 n=30, kept +5.3 +/-6.1 n=53); ETH and SOL cut cells are positive but thin (17, 13). The cut was chosen on this same data.
5. Live fills were 0.22c/share better than paper ask (23 of 142 fills improved, the rest equal) - paper is not flattering on price. Live fee rates check out: exactly 0.05 BTC, 0.01 others.
6. BTC: the 50 live-filled windows are -7.8 +/-6.9, the 33 unfilled are +14.5 +/-6.4. Real numbers, but a post-hoc split; treat as chance until repeated.
7. New from my check: the "coins on the same side" factor as built by the analyst uses look-ahead (it counts coins that signal LATER in the window). Rebuilt with only what was known at decision time: being the 3rd coin to signal the same side is 31 trades, 48% wins vs 66% needed, -17.9 +/-9.2 (about 2 se; cluster se 8.9); 1st coin 150: +5.4 +/-3.7; 2nd coin 62: +7.8 +/-5.5. This is a stronger and executable version of the analyst's four-coin point - still on used data, one of ~300 cells.
8. Standard errors treat coins in the same window as independent. Clustering by window raises all-coin se slightly (2.9 -> 3.2), and for the four-coin cell from 9.0 to 13.1 (only 7 windows).
9. Next concrete tests: (a) paper rule 'skip a coin if 2 coins already signalled the same side this window' on new signals and the reserve-week replay; (b) SOL-only replay on reserve-week books with dq <= -0.10; (c) BTC min edge 0.04 and no entry after s 420 on the next 100 BTC signals; (d) XRP stays paper-only until 150+ signals.

KEY TABLES (cents/share +/- se, n; * = |mean| >= 2 se; THIN = n < 30). Full ~300-cell output: <scratchpad>/paper/check_w15/out.txt

| Build | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| SIG (first sig second) | +2.4 +/-2.9 (250) wr 68.8/be 66.4 | +1.1 +/-5.0 (83) 69.9/68.8 | +6.7 +/-5.1 (75) 73.3/66.7 | +5.2 +/-6.4 (51) 70.6/65.4 | -6.5 +/-8.0 (41) 56.1/62.5 |
| COND (no dip filter) | -0.2 +/-2.3 (415) | +2.0 +/-4.1 (123) | +6.1 +/-3.9 (136) | -7.0 +/-5.3 (85) | -7.6 +/-6.1 (71) |
| v1.6 re-sim | +4.1 +/-3.2 (207) | +2.3 +/-5.8 (63) | +8.8 +/-5.8 (60) | +6.6 +/-6.9 (46) | -3.1 +/-8.2 (38) |
| 5 sig seconds in a row | +4.0 +/-4.8 (89) | +2.7 +/-6.7 (45) | +7.4 +/-9.2 (21 THIN) | +12.5 +/-13.1 (11 THIN) | -5.1 +/-15.7 (12 THIN) |
| Paired SIG minus COND, same windows | +1.3 +/-1.6 (250) | -1.0 +/-2.5 | -1.9 +/-3.1 | +6.9 +/-3.9 | +4.6 +/-3.3 |

| v1.6 | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| CUT (ask>=0.65 & s>300) | -3.2 +/-5.6 (66) | -6.5 +/-8.6 (30) | +3.0 +/-10.5 (17 THIN) | +5.2 +/-11.6 (13 THIN) | -22.5 +/-23.1 (6 THIN) |
| KEPT | +4.3 +/-3.4 (184) | +5.3 +/-6.1 (53) | +7.7 +/-5.9 (58) | +5.2 +/-7.8 (38) | -3.7 +/-8.5 (35) |

| Side | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| Up | +6.4 +/-4.4 (105) | +7.9 +/-7.4 (33) | +11.5 +/-7.6 (31) | +3.6 +/-9.5 (25 THIN) | -1.9 +/-13.0 (16 THIN) |
| Down | -0.6 +/-3.9 (145) | -3.5 +/-6.6 (50) | +3.3 +/-7.0 (44) | +6.7 +/-8.9 (26 THIN) | -9.4 +/-10.3 (25 THIN) |

| Ask band | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0.55-0.60 | +8.1 +/-6.0 (64) | -5.4 +/-13.3 (15) | +18.2 +/-9.8 (20) | +15.8 +/-11.9 (15) | -0.2 +/-13.7 (14) |
| 0.60-0.65 | +2.2 +/-6.1 (62) | +10.5 +/-10.3 (19) | +5.2 +/-14.3 (12) | -0.8 +/-14.1 (13) | -6.4 +/-12.0 (18) |
| 0.65-0.70 | +2.2 +/-7.3 (40) | +0.2 +/-10.9 (19) | -7.0 +/-16.3 (10) | +6.8 +/-16.2 (8) | +34.1 (3) |
| 0.70-0.75 | -10.2 +/-8.1 (37) | -23.0 +/-22.7 (6) | +1.4 +/-10.4 (19) | -17.1 +/-17.4 (9) | -37.2 +/-33.5 (3) |
| 0.75-0.80 | +5.7 +/-5.7 (43) | +2.2 +/-8.8 (21) | +8.4 +/-9.7 (14) | +22.8 (6) | -28.2 (2) |
(all per-coin ask cells THIN)

| Model edge | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0.02-0.04 | +1.9 +/-4.1 (128) | -3.9 +/-7.0 (45) | +15.8 +/-5.9 (44) * | +7.7 +/-9.8 (22) | -26.5 +/-12.7 (17) * THIN |
| 0.04-0.06 | +5.4 +/-4.6 (92) | +16.8 +/-6.4 (29) * THIN | -7.5 +/-9.4 (28) | +3.8 +/-9.7 (23) | +10.9 +/-13.2 (12) |
| 0.06-0.08 | -13.0 +/-10.4 (25 THIN) | -42.0 +/-19.0 (7) * | -8.2 (2) | +1.3 +/-21.2 (6) | -2.2 +/-16.1 (10) |
Note: BTC edge 0.06-0.08 is 2 of 7 wins - a 'BTC min edge 0.04' rule keeps that bad cell; edge >= 0.04 BTC total = 38 trades.

| Decision second | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 60-120 | +5.6 +/-7.1 (40) | +12.2 +/-10.6 (14) | +35.3 (7) | -16.2 +/-16.4 (10) | -3.4 +/-17.3 (9) |
| 120-180 | +3.7 +/-7.2 (41) | -1.8 +/-13.0 (13) | +0.1 +/-11.6 (18) | +35.0 (5) | -0.2 +/-25.1 (5) |
| 180-240 | +3.3 +/-11.3 (19) | +11.9 +/-15.3 (9) | -2.6 +/-18.8 (8) | n<=1 | n<=1 |
| 240-300 | +3.9 +/-8.2 (31) | +17.1 +/-15.8 (6) | +10.2 +/-13.2 (10) | +1.2 +/-16.5 (9) | -15.9 +/-23.1 (6) |
| 300-420 | +3.3 +/-5.8 (59) | -0.9 +/-9.3 (24) | +8.3 +/-11.4 (15) | +6.7 +/-11.6 (15) | -2.4 +/-22.6 (5) |
| 420-600 | -2.8 +/-6.4 (60) | -14.6 +/-12.3 (17) | +2.6 +/-11.4 (17) | +9.0 +/-14.4 (11) | -4.2 +/-13.8 (15) |

| Coins already on same side at decision (no look-ahead) | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 1st | +5.4 +/-3.7 (150) | +7.4 +/-5.4 (60) | +6.3 +/-7.0 (44) | +1.4 +/-10.2 (24) | +2.4 +/-10.2 (22) |
| 2nd | +7.8 +/-5.5 (62) | +3.0 +/-11.3 (17) | +11.9 +/-8.3 (23) | +18.2 +/-9.5 (13) | -8.3 +/-18.6 (9) |
| 3rd | -17.9 +/-9.2 (31) | -68.8 (4, 0 wins) | -19.7 +/-20.3 (6) | +4.4 +/-13.3 (13) | -27.5 +/-19.4 (8) |
| 4th | -21.6 +/-20.3 (7 THIN) | -67.1 (2) | +33.8 (2) | none | -11.7 (2) |

| Brisbane session | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 00-06 | +5.6 +/-6.8 (43) | -7.1 +/-12.8 (15) | +3.6 +/-13.5 (11) | +9.8 +/-14.2 (9) | +27.4 +/-12.4 (8) |
| 06-12 | +10.5 +/-5.1 (69) * | +12.7 +/-8.1 (22) | +24.4 +/-6.7 (21) * | +4.5 +/-13.6 (14) | -10.7 +/-14.7 (12) |
| 12-18 | -5.1 +/-5.1 (86) | -2.5 +/-8.3 (30) | -6.7 +/-10.5 (22) | +6.3 +/-9.9 (20) | -24.4 +/-14.2 (14) |
| 18-24 | +1.2 +/-6.8 (52) | -0.6 +/-12.8 (16) | +4.5 +/-10.5 (21) | -1.5 +/-18.8 (8) | -1.8 +/-20.0 (7) |

| UTC day | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 12 Dec | +1.4 +/-3.6 (166) | +6.4 +/-6.3 (47) | +4.1 +/-7.0 (45) | +0.2 +/-7.7 (38) | -7.3 +/-8.6 (36) |
| 13 Dec | +4.2 +/-4.9 (84) | -6.0 +/-7.9 (36) | +10.5 +/-7.5 (30) | +19.8 +/-10.9 (13) | 0.0 +/-24.6 (5) |

| Version | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| v1.1 (dry-run) | +11.3 +/-10.4 (18) | +25.0 (4) | +18.6 (6) | +14.3 (4) | -16.5 (4) |
| v1.3 | -6.8 +/-7.7 (39) | +3.7 +/-12.3 (12) | -0.9 +/-17.2 (8) | +1.8 +/-15.7 (10) | -35.4 +/-16.2 (9) * |
| v1.5 | +3.7 +/-3.3 (191) | +0.4 +/-5.7 (66) | +6.2 +/-5.8 (60) | +5.1 +/-7.6 (37) | +4.3 +/-9.2 (28) |
| v1.6 | 2 windows only (BTC loss, ETH win), both blocked by book feed | | | | |

| Sent / blocked (all coins) | n | wr / be | c/share |
|---|---|---|---|
| live FILLED+PARTIAL | 142 | 66.2 / 65.9 | +0.3 +/-3.9 |
| live NOT_FILLED | 26 | 65.4 / 65.7 | -0.3 +/-9.7 |
| live BLOCKED (intents) | 13 | 84.6 / 67.1 | +17.5 +/-10.3 |
| daily cap ($240 text) | 16 | 93.8 / 66.2 | +27.5 +/-6.1 * |
| daily cap ($119 text) | 9 | 44.4 / 72.2 | -27.8 +/-18.0 |
| E2 already traded | 14 | 57.1 / 65.2 | -8.1 +/-13.0 |
| book feed not healthy | 12 (11 live + 1 dry) | 75.0 / 71.7 | +3.3 +/-14.1 |
| dry-run sent | 17 | 82.4 / 66.4 | +16.0 +/-9.8 |
Filled vs not filled by coin: BTC -7.8 +/-6.9 (50) vs +14.5 +/-6.4 (33)*; ETH +9.8 +/-6.4 (42) vs +2.6 +/-8.5 (33); SOL +2.1 +/-9.3 (25) vs +8.2 +/-9.1 (26); XRP -1.5 +/-10.4 (25) vs -14.2 +/-12.6 (16).

|D|, dq and dm tables match the analyst's cells exactly (e.g. |D| 5-8: -5.6 +/-6.1 n=66; SOL dq -0.10..0: -36.7 +/-12.4 n=13; SOL dq -0.30..-0.10: +29.2 +/-5.7 n=17; BTC dq -0.30..-0.10: -13.5 +/-8.8 n=31; BTC dm -0.50..-0.25: -12.7 +/-9.5 n=28); see out.txt.

Needs-change evidence spot-checked and reproduced: XRP edge>=0.04 24: +7.7 +/-9.5; XRP Brisbane 12-18 (14) and three-coin (11) overlap in 6 trades - partly the same trades; BTC s>300 & ask<0.65 11: -6.7 +/-15.6; ask 0.70-0.75 within kept 16: -16.2 +/-12.9; BTC daily-cap blocks 11: +21.2 +/-10.0; one-or-two coins 153: +6.0 +/-3.6; all 19 v1.6 decision rows blocked by book feed (2 windows).

DEFINITIONS USED
- Paper trade (SIG): per (coin, t0) the first seconds-log row with sig = true; side and ask from that row; one trade per coin-window. I confirmed the bot does not wait 5 seconds: 250/250 first decisions rows sit on the first sig second with the same ask; sig runs: 519 of 1107 are 1 s long, 150 are 5 s or more (analyst said 149 - trivial). 5-in-a-row comparison enters at the 5th second's ask.
- COND: first row with cond = true. v1.6 cut flag: ask >= 0.65 and s > 300. v1.6 re-sim: first sig row not meeting that (23 windows get a later replacement, 43 drop out).
- Outcome: newrule_paper/outcomes.jsonl 'up' by (coin, t0); no duplicate or conflicting keys; SIG 250/250 covered, COND 415/417 (2 dropped); 0 disagreements with intents.csv outcome_up on 142 fills; 0 side mismatches.
- P&L per share: win 1 - ask - fee, loss -ask - fee, fee = rate*ask*(1-ask), 0.05 BTC, 0.01 others; matches the fee field in all 250 decisions rows and the realised fee in intents.csv. se = sample sd / sqrt(n); 'clse' in out.txt = se clustered by window t0. Dollars = c/share x 5 shares.
- Factors: ps = p if Up else 1-p; edge = ps - ask - fee; |D|, dm, dq as logged at entry (dm/dq missing for 18 v1.1 trades); Brisbane = UTC+10 from t0; version and block reason from the first decisions row of the window; filled = intents status FILLED or PARTIAL.
- Data: 444,580 second rows, 780 coin-windows (195 consecutive windows x 4 coins, no gaps, no duplicate seconds), 284 decision rows, 181 intents, 131 distinct windows carry at least one SIG trade.
- Cannot be computed: dip-filter thresholds, book depth/spread, HALT/cap state in windows with no signal, anything before 12 Dec 05:50 UTC, decisions for 14 Dec (no file; seconds for 14 Dec hold no sig row).
- All bands and cuts are looked at on data the versions were tuned on; ~300 cells, so about 15 starred cells are expected by chance.

Script: <scratchpad>/paper/check_w15/check.py (loader: check_w15/load.py, exploration: check_w15/explore.py, output: check_w15/out.txt). Run: py -I check_w15/check.py . check_w15 from the paper folder.

| claim | verdict | checker's numbers | note |
|---|---|---|---|
| c1 | CONFIRMED | n=250, 68.8% wins vs 66.4% break-even, +2.4 +/-2.9 c/share (+$29 at 5 shares); window-clustered se 3.2 | Not different from zero, as the analyst says. |
| c2 | CONFIRMED | ETH n=75, 73.3% vs 66.7%, +6.7 +/-5.1 | 1.3 se; 'best coin' is a ranking among four overlapping estimates, not a finding. |
| c3 | CONFIRMED | BTC n=83, 69.9% vs 68.8%, +1.1 +/-5.0 |  |
| c4 | CONFIRMED | SOL n=51, 70.6% vs 65.4%, +5.2 +/-6.4 | Under 1 se. 12 Dec alone is +0.2 +/-7.7 (38); the positive comes from 13 trades on 13 Dec. |
| c5 | CONFIRMED | XRP n=41, 56.1% vs 62.5%, -6.5 +/-8.0 | Under 1 se; negative in all four builds. v1.5-era XRP alone is +4.3 +/-9.2 (28, thin); the loss sits in v1.3 (9 trades, -35.4 +/-16.2). |
| c6 | CONFIRMED | n=66, 69.7% vs 72.9%, -3.2 +/-5.6 | Cut was chosen on this data. By coin: BTC -6.5 (30), ETH +3.0 (17), SOL +5.2 (13), XRP -22.5 (6). |
| c7 | CONFIRMED | n=184, 68.5% vs 64.1%, +4.3 +/-3.4 (clustered se 3.9) | 1.3 se by plain se, 1.1 by clustered se. |
| c8 | CONFIRMED | BTC cut n=30, 66.7% vs 73.2%, -6.5 +/-8.6; BTC kept n=53, +5.3 +/-6.1 | Difference 11.8 +/-10.5 - about 1.1 se. |
| c9 | CONFIRMED | SOL COND n=85, 56.5% vs 63.4%, -7.0 +/-5.3; paired SIG-COND in 51 SOL windows +6.9 +/-3.9 | Paired gain is 1.8 se. The 85 include 34 windows the filter rejected outright. |
| c10 | CONFIRMED | XRP COND n=71, 53.5% vs 61.1%, -7.6 +/-6.1 |  |
| c11 | CONFIRMED | n=37, 62.2% vs 72.3%, -10.2 +/-8.1 (clustered 8.5) | 1.2 se, neighbours positive - most likely noise, as the analyst says. |
| c12 | CONFIRMED | BTC live-filled windows n=50, 60.0% vs 67.8%, -7.8 +/-6.9 (-$19.5 paper, -$19.4 live); BTC not filled n=33, 84.8% vs 70.4%, +14.5 +/-6.4 | Gap 22.3 +/-9.4 (2.4 se) but a post-hoc split, one of many; ETH shows the opposite sign. Treat as chance until repeated. |
| c13 | CONFIRMED | paper ask minus fill_avg = +0.225c +/-0.048 over 142 fills (23 fills improved, 119 equal); live c/share minus paper c/share +0.223c | Does not cover the 26 sent-but-NOT_FILLED orders (15% of sent); their paper P&L is -0.3 +/-9.7, so no sign that non-fills hide winners or losers. |
| c14 | OVERSTATED | n=28, 57.1% vs 66.0%, -8.9; plain se 9.0 but window-clustered se 13.1 (28 trades = 7 windows; window sums in cents: -170, +137, -246, +99, +27, -44, -53) | Mean reproduces; precision is overstated and the factor uses look-ahead (counts coins that signal later). Decision-time version: 3rd coin on the same side 31 trades, 48.4% vs 66.3%, -17.9 +/-9.2; 4th coin 7 trades -21.6 +/-20.3. |
| c15 | CONFIRMED | n=89, 73.0% vs 69.1%, +4.0 +/-4.8 | Runs of 5+ seconds: I count 150, analyst 149. |

## Construction problems and limits

No look-ahead in the trade itself, no double counting, outcome join and fee are right (checked against decisions fee in 250/250 rows and realised live fees: exactly 0.05 BTC / 0.01 others). Problems found:
1. Look-ahead in one FACTOR: 'coins signalling the same side in the window' counts signals that arrive after the trade's own decision second. Not usable as a rule as built. Decision-time rebuild (coins whose first sig on that side came at or before this second) gives a different and sharper picture: 3rd coin -17.9 +/-9.2 (31), 1st +5.4 +/-3.7 (150), 2nd +7.8 +/-5.5 (62). The analyst's next test ('take the two with the highest edge') also needs look-ahead; the testable form is 'skip when 2 coins already signalled this side'.
2. Standard errors assume independent trades, but up to 4 coins trade the same window and move together: 250 trades sit in 131 windows. Clustered se is 3.2 vs 2.9 overall, 13.1 vs 9.0 for the four-coin cell, 4.6 vs 3.9 for Down. Per-coin cells are unaffected.
3. Paper assumes a fill at the seen ask. 26 of 168 live-sent orders (15%) did not fill. Their paper P&L is -0.3 +/-9.7, so no visible bias, but paper trade count overstates what live can capture by about 15%.
4. Mixed rules in one table: the 250 trades span four rule versions (18 dry-run v1.1 trades with a different sig and no dm/dq, 39 v1.3, 191 v1.5, 2 v1.6). Coin totals are not a test of the current rule; v1.5-only is +3.7 +/-3.3 (191), with XRP +4.3 +/-9.2 (28) there - the XRP loss is concentrated in v1.3.
5. v1.6 re-sim assumes the bot re-arms later in the window after a cut signal (23 replacements); cannot be verified - only 2 v1.6 windows exist and both were blocked.
6. Only two days of data (166 trades on 12 Dec, 84 on 13 Dec); session and day cells are two samples of regime each. 14 Dec has a seconds file but no sig rows and no decisions file.
7. Minor: 'daily cap' appears with two texts ($119 and $240 sent); the two groups have opposite paper results (-27.8 +/-18.0 n=9 vs +27.5 +/-6.1 n=16) - pooling them hides that; both are thin and post-hoc. Analyst's sig-run count is 149 runs of 5+, mine 150.
8. Whether logged sig is independent of HALT/cap state cannot be proven from the files; supporting evidence is that every sig window has a decisions row (250/250) and blocks happen at the order step.

---

# 5m bot: analyst

## Summary

Data: 3,464 coin-windows, 11 Dec 01:10 to 14 Dec 01:15 UTC (12-13 Dec was a weekend). 2,603 had a side and an ask and an outcome (set a); 340 pass the bot's 3c edge rule (set b); 194 also pass the v3.2 live rules (set c). All cuts below were chosen on this used data.
1. Edge-rule trades (b) made +6.37c/share (se 2.71, n 340, +$144 at $3). With v3.2 rules (c): +11.24c (se 3.55, n 194, +$142). Clustering by window raises the se to 3.17 and 4.08; both still above 2 se.
2. BTC is the only coin that clears 2 se on its own: (b) +11.65c (se 5.14, n 89); (c) +17.07c (se 6.12, n 60). ETH (c) +13.48c (se 6.88, n 52) is just under 2 se. SOL (c) +3.95c (se 8.05, n 41) and XRP (c) +7.14c (se 7.87, n 41) are noise.
3. Biggest thing that needs a change: SOL and XRP lose their signal. "No R1 chance" hit 47.2% of SOL windows and 44.8% of XRP windows (BTC 0.7%, ETH 6.1%), rising 14% -> 50% -> 74% (SOL) and 16% -> 51% -> 67% (XRP) over 11/12/13 Dec. Cause in the log: no Polymarket trade in t0-35..t0-5 s. Rule-passing signals fell from 32 to 6 a day (SOL) and 28 to 5 (XRP).
4. Using the N2 chance as a fallback in those windows gives only 30 rule-passing trades in 850 windows, +4.95c (se 9.22): noise, not a fix yet.
5. ETH: ask >= 0.54 lost -9.88c (se 7.26, n 49) - direction supports the 0.54 cap, not yet 2 se. ETH 0.50-0.54 made +7.75c (se 7.64, n 42): the 0.50 cap is neither supported nor refuted; by t-value ETH ask <= 0.54 (+11.39c, se 4.81, n 104, t 2.4) beats ask < 0.50 (t 2.0).
6. ETH trades where N2 agrees on side but N2's own edge is under 3c lost -14.06c (se 7.22, n 49, ensemble versions); the other ETH trades made +13.85c (se 5.65, n 73). Candidate filter, ETH only.
7. Edge size: all coins 3-6c edge +2.44c (se 3.28, n 234) vs >= 6c edge +15.04c (se 4.73, n 106). True for ETH, SOL, XRP; BTC is the reverse (3-6c +13.83c, se 6.23, n 58).
8. UTC 08-12 (Brisbane 18-22) is the weak block: -10.96c (se 6.34, n 62), ETH -20.55c (se 10.01, n 23 thin). Not 2 se all-coin.
9. Calibration: model is not over-confident on any coin (won minus predicted +1 to +6 pts all-coin); the favoured side at ask > 0.60 is where XRP loses (-6.10c, se 3.11, n 243) - the rule already rejects those.
10. Live vs paper on the 32 live orders: paper +6.01c/share, live +5.02c/share on 29 fills, fill within 0.05c of decision ask; XRP live 0 of 4 won (thin).
11. Dozens of cells were tested; a few 2-se cells are expected by chance, and se treats same-window trades across coins as independent unless stated.

## Cells that need a change

| coin | factor | evidence | next test |
|---|---|---|---|
| SOL | Missing R1 input (no Polymarket trade in t0-35..t0-5 s) | 409 of 866 windows (47.2%) have no R1 chance; 13.9% on 11 Dec, 50.3% on 12 Dec, 74.0% on 13 Dec, 23 of 28 under v3.2. Rule-passing signals fell 32 -> 18 -> 6 a day. Set c is +3.95c (se 8.05, n 41): noise. | Rebuild the R1 chance for the 409 no-R1 windows with the logged book mid in place of the missing last trade and VWAP35, score at the logged best ask with the same 3c rule, and compare with the N2 fallback (+20.55c, se 15.32, n 10, thin). Also check whether a 60-90 s trade lookback fills the gap. |
| XRP | Missing R1 input (no Polymarket trade in t0-35..t0-5 s) | 388 of 866 windows (44.8%) have no R1 chance; 16.1% -> 50.7% -> 67.0% over 11/12/13 Dec. Rule-passing signals fell 28 -> 19 -> 5 a day. Set c +7.14c (se 7.87, n 41): noise. N2 fallback with edge >= 3c: -4.61c (se 13.43, n 14, thin). | Same book-mid R1 rebuild as SOL on the 388 windows; report signals per day and c/share against the current 5 a day. |
| ETH | Ask cap (0.50 owner rule vs 0.54) | ask < 0.50: +13.48c (se 6.88, n 52, t 2.0). 0.50-0.54: +7.75c (se 7.64, n 42). ask <= 0.54 cumulative: +11.39c (se 4.81, n 104, t 2.4, +$74 vs +$47). ask >= 0.54: -9.88c (se 7.26, n 49). The 0.50 cap removes a slice that was not losing; chosen on used data. | Score the ETH 0.50-0.53 slice on the reserve / next held-out book days as a paper-only cell; lift the ETH cap to 0.54 only if that slice is above zero there with n >= 60. |
| ETH | R1 vs N2 agreement (N2 same side but N2 edge under 3c) | -14.06c (se 7.22, n 49, win 40.8% vs break-even 54.9%) in ensemble versions; other ETH signals +13.85c (se 5.65, n 73). Difference about 28c, t about 3.0, chosen on used data. BTC shows no such effect (+8.28c, se 8.47, n 33). | Pre-register 'ETH: skip when N2 edge for the chosen side is under 3c' and score it on held-out days; check overlap with the ask >= 0.54 cell first (mean ask 54.9c in this cell) so the two cuts are not the same trades. |
| ETH | Edge band 3-6c | 3-6c: -0.57c (se 5.07, n 101). >= 6c: +14.30c (se 7.58, n 42). The 3-4c band alone is -6.27c (se 8.04, n 41). ETH set b overall is only +3.79c (se 4.24, n 143). | Test an ETH-only 6c edge threshold on held-out days, alongside the N2-edge filter, and keep whichever has the higher Sharpe. |
| ETH | UTC 08-12 (Brisbane 18-22) | -20.55c (se 10.01, n 23, thin, 30.4% wins); other ETH hours +8.46c (se 4.57, n 120). 12 Dec was ETH's only negative day (-7.14c, se 7.47, n 48). | Split ETH UTC 08-12 by day (11/12/13 Dec) to see whether one day drives it; then check the same block on the reserve days before any hour rule. |
| SOL | Ask band 0.48-0.54 and edge band 3-6c | 0.50-0.54: -18.00c (se 14.29, n 12, thin). 0.48-0.50: -11.25c (se 18.35, n 8, thin). Edge 3-6c: -3.75c (se 7.82, n 42); edge >= 6c: +26.61c (se 12.43, n 14, thin). Best cap by t: ask <= 0.47, +22.28c (se 10.45, n 21, thin). | After the missing-input fix restores signal count, re-run the SOL ask sweep and the 6c edge threshold on the larger sample; a SOL 0.50 cap is the first candidate. |
| SOL | Best ask holds less than the stake | -27.47c (se 14.65, n 9, thin, 2 of 9 won). The bot already blocks these; the block looks right. | Extend the size factor to 'best ask holds under 2x stake' ($3-10 cell is +14.75c, se 9.93, n 25) on held-out days to see whether thin SOL books are stale quotes. |
| XRP | Ask >= 0.50 and edge band 3-6c | 0.50-0.54: -1.69c (se 12.13, n 18, thin). Edge 3-6c: -0.49c (se 8.85, n 33); edge >= 6c: +20.33c (se 10.77, n 19, thin). Live: 4 of 4 fills lost (-52.5c/share, thin). All signals at ask > 0.60: -6.10c (se 3.11, n 243), correctly rejected. | Test an XRP 6c edge threshold and a 0.50 cap on held-out days once the missing-input fix raises n; track the next 20 XRP live fills against paper. |
| BTC | Ask >= 0.54 | +0.43c (se 9.20, n 29, thin): no edge left above 0.54, while ask < 0.54 is +17.07c (se 6.12, n 60). 0.54-0.57 alone is -19.51c (se 15.25, n 11, thin). The 0.54 cap costs BTC nothing on this data. | Keep the 0.54 cap for BTC and re-score the >= 0.54 cell on held-out days; BTC's 3-4c edge band (+14.25c, se 8.49, n 31) suggests testing a 2c threshold for BTC only (rejected 1.5-3c band: +7.77c, se 5.58, n 74). |
| ALL | Edge threshold shape (3c line) | Rejected 1.5-3c band: +9.41c (se 3.08, n 235, t 3.1). Accepted 3-6c band: +2.44c (se 3.28, n 234). Accepted >= 6c: +15.04c (se 4.73, n 106). Edge is not monotone in profit, so the model's edge number is not ranking trades well in the middle. | Fit profit against (ask, chance) jointly on these signals with an interaction-only model and test on held-out days whether 'ask < 0.50, or edge >= 6c' beats the flat 3c rule by Sharpe. |
| ALL | Daily cap ordering | Signals blocked by the $150 cap: -12.67c (se 8.00, n 38); ETH -27.83c (se 12.99, n 12, thin). Cap blocks fall late in the 24 h window, overlapping UTC 08-12. | Check the timestamps of the 38 cap-blocked signals against the UTC 08-12 block to see whether this is the same weak-hour effect; if so, test one hour rule and drop this cell. |
| ALL | v3.2 as logged | Only 8 rule-passing signals since 13 Dec 23:00: -4.25c (se 19.11, thin). ETH 6 signals -20.75c (se 21.54). Cannot judge the new version from its own rows yet. | Re-run this script when v3.2 has 100+ rule-passing signals and compare its set c cells with the back-applied set c here (+11.24c, se 3.55, n 194). |

## Tables

Cell format: c/share ±se (n). `*` = |mean| >= 2 se. `†` = thin (n < 30). Dollars are at a $3 stake (shares = 3/ask). Full per-cell tables with win%, break-even% and $ for all 13 factors x 5 coins x 3 sets are in `<scratchpad>/paper/work_m5/out/set_A.md`, `set_B.md`, `set_C.md`, `extras.md` (same folder).

### 1. Nested rule sets by coin (all versions)
| coin | (a) all signals | win/BE % | (b) edge rule | win/BE % | $ (b) | (c) v3.2 rules | win/BE % | $ (c) |
|---|---|---|---|---|---|---|---|---|
| ALL | +0.92 ±0.96 (2603) | 60.5/59.6 | +6.37 ±2.71 (340)* | 57.6/51.3 | +143.84 | +11.24 ±3.55 (194)* | 59.3/48.0 | +142.40 |
| BTC | +2.26 ±1.66 (858) | 61.1/58.8 | +11.65 ±5.14 (89)* | 64.0/52.4 | +63.44 | +17.07 ±6.12 (60)* | 66.7/49.6 | +63.47 |
| ETH | +1.90 ±1.70 (811) | 60.0/58.2 | +3.79 ±4.24 (143) | 55.2/51.5 | +40.78 | +13.48 ±6.88 (52) | 59.6/46.1 | +46.84 |
| SOL | +0.69 ±2.29 (457) | 61.5/60.8 | +3.84 ±6.81 (56) | 53.6/49.7 | +16.62 | +3.95 ±8.05 (41) | 51.2/47.3 | +13.48 |
| XRP | -2.91 ±2.25 (477) | 59.3/62.2 | +7.12 ±6.94 (52) | 57.7/50.6 | +23.01 | +7.14 ±7.87 (41) | 56.1/49.0 | +18.62 |

Ensemble versions only (v3.0-v3.2): (b) ALL +5.88 ±2.99 (279), BTC +11.39 ±5.43 (80)*, ETH +2.64 ±4.60 (122), SOL +6.73 ±8.50 (35), XRP +4.11 ±7.76 (42). (c) ALL +10.80 ±3.95 (156)*, BTC +15.72 ±6.47 (55)*, ETH +13.23 ±7.51 (44), SOL +4.97 ±10.75 (23)†, XRP +3.66 ±8.68 (34).
Rule-rejected signals (a minus b): ALL +0.11 ±1.02 (2263), BTC +1.17 ±1.75 (769), ETH +1.49 ±1.86 (668), SOL +0.25 ±2.43 (401), XRP -4.14 ±2.38 (425).

### 2. Ask band, set (b)
| ask | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| <0.45 | +16.76 ±9.21 (29)† | -0.79 ±20.00 (7)† | +31.49 ±13.73 (11)†* | +31.05 ±17.66 (7)† | -17.99 ±24.92 (4)† |
| 0.45-0.48 | +15.43 ±6.43 (58)* | +22.87 ±11.48 (17)† | -1.47 ±12.09 (18)† | +17.89 ±13.26 (14)† | +31.31 ±14.75 (9)†* |
| 0.48-0.50 | +13.34 ±6.72 (53) | +25.17 ±13.07 (12)† | +16.58 ±10.17 (23)† | -11.25 ±18.35 (8)† | +11.35 ±16.36 (10)† |
| 0.50-0.52 | +1.89 ±7.06 (51) | +14.75 ±12.62 (15)† | +1.96 ±11.77 (19)† | -13.00 ±18.37 (8)† | -6.47 ±17.62 (9)† |
| 0.52-0.54 | +7.15 ±7.37 (45) | +13.09 ±16.67 (9)† | +12.53 ±10.13 (23)† | -28.00 ±24.92 (4)† | +3.08 ±17.58 (9)† |
| 0.54-0.57 | -2.47 ±6.94 (53) | -19.51 ±15.25 (11)† | -5.06 ±10.04 (26)† | +8.12 ±15.21 (11)† | +25.15 ±19.85 (5)† |
| 0.57-0.60 | -1.13 ±7.94 (40) | +9.35 ±12.01 (16)† | -11.38 ±13.43 (15)† | +8.09 ±33.67 (3)† | -8.08 ±22.44 (6)† |
| 0.60 | -14.96 ±15.69 (11)† | +38.80 (2)† | -22.74 ±18.30 (8)† | -60.24 (1)† | none |

Ask band, set (a) all signals (shows what the rule rejects): >=0.60: ALL -0.17 ±1.44 (1075), BTC +2.60 ±2.77 (280), ETH +4.49 ±2.64 (299), SOL -3.89 ±3.16 (232), XRP -5.10 ±2.98 (264). 0.57-0.60: ALL -2.86 ±2.38 (436), XRP -8.29 ±6.30 (64). 0.52-0.54: XRP -11.32 ±9.29 (29)†.

### 3. Ask cap test, set (b)
| cell | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| ask < 0.50 | +14.91 ±4.12 (140)* | +19.04 ±7.90 (36)* | +13.48 ±6.88 (52) | +13.03 ±9.37 (29)† | +14.06 ±10.34 (23)† |
| 0.50 <= ask < 0.54 | +4.35 ±5.08 (96) | +14.13 ±9.84 (24)† | +7.75 ±7.64 (42) | -18.00 ±14.29 (12)† | -1.69 ±12.13 (18)† |
| ask < 0.54 | +10.62 ±3.21 (236)* | +17.07 ±6.12 (60)* | +10.92 ±5.09 (94)* | +3.95 ±8.05 (41) | +7.14 ±7.87 (41) |
| ask >= 0.54 | -3.28 ±4.93 (104) | +0.43 ±9.20 (29)† | -9.88 ±7.26 (49) | +3.55 ±13.20 (15)† | +7.03 ±15.37 (11)† |
| cap with highest t (used data) | <=0.48: +17.04 ±4.48 (116), t 3.8 | <=0.50 to <=0.53: t 2.8 (+20.22 ±7.29 n41; +17.07 ±6.12 n60) | <=0.54: +11.39 ±4.81 (104), t 2.4 | <=0.47: +22.28 ±10.45 (21)†, t 2.1 | <=0.48: +16.86 ±11.24 (19)†, t 1.5 |
| cap with highest $ | <=0.54: +$172.66 | <=0.53: +$63.47 | <=0.54: +$74.18 | <=0.48: +$31.93 | <=0.58: +$26.02 |

Verdict: the 0.54 cap is supported in direction by ETH only (ask>=0.54 -9.88c, t -1.4) and is neutral for BTC, SOL, XRP (all inside 1 se of zero). ETH's 0.50 cap is not supported and not refuted: the 0.50-0.54 slice it removes made +7.75c ±7.64. SOL and XRP look better with a 0.50 cap (0.50-0.54: -18.00c n12, -1.69c n18) but both are thin noise.

### 4. Chance minus ask minus fee
| edge | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| < -3c (rejected) | -2.73 ±1.62 (885) | +0.97 ±3.10 (234) | +1.33 ±3.30 (206) | -7.50 ±3.42 (206)* | -5.73 ±3.18 (239) |
| -3 to 0c (rejected) | -0.17 ±1.78 (750) | -1.83 ±2.78 (316) | +0.92 ±3.12 (243) | +5.95 ±4.88 (95) | -3.53 ±5.02 (96) |
| 0-1.5c (rejected) | +2.45 ±2.63 (342) | +5.90 ±4.15 (134) | -3.64 ±4.49 (119) | +13.27 ±7.24 (41) | -1.37 ±7.27 (48) |
| 1.5-3c (rejected) | +9.41 ±3.08 (235)* | +7.77 ±5.58 (74) | +14.26 ±5.17 (78)* | +10.49 ±6.96 (48) | +0.56 ±8.14 (35) |
| 3-6c, set (b) | +2.44 ±3.28 (234) | +13.83 ±6.23 (58)* | -0.57 ±5.07 (101) | -3.75 ±7.82 (42) | -0.49 ±8.85 (33) |
| >= 6c, set (b) | +15.04 ±4.73 (106)* | +7.57 ±9.14 (31) | +14.30 ±7.58 (42) | +26.61 ±12.43 (14)†* | +20.33 ±10.77 (19)† |
| (c) and >= 6c | +20.11 ±5.62 (71)* | +17.15 ±9.99 (23)† | +21.34 ±11.94 (17)† | +25.29 ±13.35 (13)† | +18.97 ±11.30 (18)† |

Edge is not monotone: the rejected 1.5-3c band (+9.41c) beat the accepted 3-6c band (+2.44c). The 3c threshold itself is not shown to be the right line.

### 5. Calibration: chance the bot used vs won, set (a)
| chance band | ALL pred/won (n) | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 0.50-0.52 | 51.0/52.1 (413) | 51.0/48.4 (126) | 51.0/55.7 (122) | 51.1/54.0 (87) | 51.0/50.0 (78) |
| 0.52-0.54 | 53.0/56.2 (425) | 53.0/62.1 (145)* | 53.0/51.9 (129) | 53.0/54.7 (75) | 53.0/53.9 (76) |
| 0.54-0.56 | 55.0/59.2 (368) | 55.0/61.1 (113) | 54.9/54.5 (121) | 54.9/58.1 (62) | 55.1/65.3 (72) |
| 0.56-0.58 | 56.9/58.8 (313) | 56.9/53.8 (117) | 56.9/55.7 (97) | 57.0/67.3 (49) | 56.9/68.0 (50) |
| 0.58-0.60 | 59.0/64.9 (296)* | 59.0/68.5 (89) | 59.0/64.5 (93) | 59.0/68.6 (51) | 59.0/57.1 (63) |
| 0.60-0.65 | 62.3/64.5 (533) | 62.3/65.2 (187) | 62.3/67.7 (167) | 62.1/65.9 (88) | 62.1/56.0 (91) |
| >= 0.65 | 70.0/71.8 (255) | 68.6/71.6 (81) | 69.8/72.0 (82) | 71.6/68.9 (45) | 71.2/74.5 (47) |

se of each won% is 2-3 pts all-coin and 4-7 pts per coin. Raw direction accuracy of the Up chance on all windows: p_r1 59.8% (se 1.0, n 2310): BTC 60.9, ETH 59.1, SOL 59.9, XRP 59.1. p_n2 59.2% (se 0.8, n 3437): BTC 60.3, ETH 59.1, SOL 60.1, XRP 57.4. The model is calibrated or slightly under-confident on every coin; XRP 0.60-0.65 (-6.1 pts, se 5.2) is the only band below prediction by more than 1 se. The market ask sits about 1-5c above the model's chance in SOL and XRP (mean ask 54.5-66.3 vs chance 51-62), so few signals pass.

### 6. R1 vs N2 agreement, set (b), ensemble versions
| N2 state | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| N2 favours the other side | +16.80 ±7.55 (44)* | +24.67 ±14.46 (11)† | +31.68 ±12.55 (13)†* | -0.43 ±16.42 (11)† | +6.75 ±17.84 (9)† |
| N2 same side, N2 edge < 3c | -2.62 ±4.78 (113) | +8.28 ±8.47 (33) | -14.40 ±7.00 (52)* | +1.50 ±13.01 (16)† | +13.00 ±14.58 (12)† |
| N2 same side, N2 edge >= 3c | +7.00 ±4.24 (133) | +10.18 ±8.24 (36) | +9.01 ±6.21 (61) | -3.02 ±13.93 (13)† | +2.36 ±10.49 (23)† |
| v1.x rows (N2 was the only model) | +15.80 ±6.88 (50)* | +13.99 ±16.69 (9)† | +19.40 ±11.50 (17)† | +14.69 ±12.86 (16)† | +12.38 ±18.81 (8)† |

(The first three rows include v2.x; restricted to v3.x, ETH "N2 same side, edge < 3c" is -14.06 ±7.22 (49) vs the rest +13.85 ±5.65 (73).)

### 7. Side, set (b)
| side | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| Down | +6.88 ±3.71 (182) | +13.82 ±6.62 (54)* | +4.09 ±5.88 (74) | +9.59 ±10.50 (24)† | -0.92 ±9.33 (30) |
| Up | +5.78 ±3.97 (158) | +8.30 ±8.23 (35) | +3.48 ±6.16 (69) | -0.47 ±9.02 (32) | +18.07 ±10.12 (22)† |

No side effect on any coin above 2 se of the difference. Set (a) XRP Down -4.83 ±3.01 (271).

### 8. UTC 4h block, set (b) (Brisbane = UTC+10)
| UTC | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 00-04 | +3.25 ±6.95 (55) | +4.60 ±14.72 (12)† | -9.97 ±10.47 (25)† | +16.42 ±17.06 (9)† | +24.98 ±15.70 (9)† |
| 04-08 | +14.25 ±6.25 (61)* | +30.49 ±13.02 (11)†* | +20.99 ±10.24 (21)†* | +5.34 ±12.61 (17)† | +0.17 ±14.89 (12)† |
| 08-12 | -10.96 ±6.34 (62) | -7.79 ±15.89 (11)† | -20.55 ±10.01 (23)†* | +5.44 ±12.85 (16)† | -17.33 ±14.20 (12)† |
| 12-16 | +18.10 ±6.76 (49)* | +24.45 ±12.67 (13)† | +16.63 ±9.62 (25)† | -29.45 ±20.88 (5)† | +50.08 ±1.71 (6)†* |
| 16-20 | +5.17 ±7.05 (51) | -1.68 ±12.73 (16)† | +3.51 ±10.22 (25)† | +51.42 ±6.23 (3)†* | +6.89 ±20.58 (7)† |
| 20-24 | +10.42 ±6.15 (62) | +16.95 ±9.06 (26)† | +13.34 ±10.00 (24)† | -19.58 ±20.91 (6)† | +0.42 ±21.68 (6)† |

Brisbane sessions, ALL: 00-06 +8.99 ±5.75 (74); 06-12 +7.09 ±5.40 (85); 12-18 +11.73 ±5.11 (93)*; 18-24 -2.20 ±5.43 (88). Excluding UTC 08-12: ALL +10.23 ±2.95 (278)*.

### 9. Day (UTC), set (b), and signal counts
| day | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| 11 Dec (Fri) | +9.97 ±4.42 (124)* | +10.27 ±9.89 (24)† | +8.43 ±7.86 (40) | +4.28 ±9.22 (32) | +18.43 ±8.94 (28)†* |
| 12 Dec (Sat) | +2.19 ±4.58 (123) | +11.21 ±8.04 (38) | -7.14 ±7.47 (48) | +9.59 ±11.81 (18)† | +0.70 ±11.71 (19)† |
| 13 Dec (Sun) | +8.04 ±5.23 (90) | +13.50 ±9.37 (27)† | +11.79 ±6.82 (52) | -15.75 ±20.90 (6)† | -31.85 ±20.41 (5)† |
| 14 Dec (75 min) | -21.58 ±34.74 (3)† | none | -21.58 ±34.74 (3)† | none | none |

Set (a) by day shows the SOL/XRP decay: SOL 11 Dec +7.52 ±3.09 (236)*, 12 Dec -0.46 ±4.17 (143), 13 Dec -18.65 ±5.44 (75)*; XRP +1.35 ±3.20 (230), -3.53 ±4.15 (142), -10.69 ±5.04 (95)*. On 13 Dec the only SOL/XRP windows with an R1 chance were those with recent trades, where the mean ask was 66.5-66.7c.

### 10. Version, set (b)
| version | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| v1.x (N2), 11 Dec 01:10-07:20 | +15.80 ±6.88 (50)* | +13.99 ±16.69 (9)† | +19.40 ±11.50 (17)† | +14.69 ±12.86 (16)† | +12.38 ±18.81 (8)† |
| v2.x (R1), 07:20-10:20 | -24.16 ±14.27 (11)† | none | -27.25 ±25.71 (4)† | -51.05 ±1.16 (5)†* | +49.25 ±3.50 (2)†* |
| v3.0 | +0.55 ±16.92 (10)† | none | -4.75 ±52.50 (2)† | +4.25 ±52.50 (2)† | +1.08 ±22.11 (6)† |
| v3.1 | +6.40 ±3.08 (261)* | +10.52 ±5.54 (78) | +4.00 ±4.74 (114) | +6.87 ±8.73 (33) | +4.61 ±8.40 (36) |
| v3.2 (from 13 Dec 23:00) | -4.25 ±19.11 (8)† | +45.26 ±1.49 (2)†* | -20.75 ±21.54 (6)† | none | none |

v3.2 has 8 rule-passing signals in the files: too few to judge the new version as logged; set (c) applies its rules to all earlier signals instead.

### 11. Sent live vs paper-only and blocking reason, set (b), all coins
| status | c/share ±se (n) | win/BE % | $ |
|---|---|---|---|
| dry-run, order rule passed (no block) | +10.06 ±4.24 (138)* | 60.9/50.8 | +92.25 |
| dry-run, coin not in live list (BTC only) | +9.69 ±6.71 (53) | 62.3/52.6 | +30.65 |
| dry-run, daily cap $150 reached | -12.67 ±8.00 (38) | 39.5/52.1 | -28.34 |
| dry-run, too late | +26.42 ±9.73 (21)†* | 76.2/49.8 | +35.79 |
| dry-run, best ask holds under the stake | -11.19 ±11.93 (18)† | 38.9/50.1 | -11.49 |
| LIVE order FILLED | +3.29 ±9.85 (28)† | 53.6/50.3 | +8.59 |
| LIVE order NOT_FILLED | +15.08 ±33.71 (3)† | 66.7/51.6 | +2.70 |
| LIVE order PARTIAL | +54.75 (1)† | | +3.65 |
| live period, blocked: ETH ask >= 0.50 (owner rule) | +11.14 ±10.17 (23)† | 65.2/54.1 | +14.51 |
| live period, blocked: too late | +2.22 ±14.16 (13)† | 53.8/51.6 | +1.34 |
| live period, blocked: best ask under the stake | -21.50 ±24.42 (4)† | 25.0/46.5 | -5.81 |

Per coin highlights: ETH daily-cap block -27.83 ±12.99 (12)†*; XRP no-block +20.95 ±8.26 (31)*; XRP live filled -52.25 (4 of 4 lost)†; SOL best-ask-under-stake -27.47 ±14.65 (9)†. All "too late" 34 signals: +17.2c weighted, paper only, because the ask at t0-1.5 s may not be buyable.

Live orders vs paper in the same 32 windows:
| coin | orders | filled | paper c/share (all orders) | live c/share (fills) | paper $ | live $ | fill minus decision ask |
|---|---|---|---|---|---|---|---|
| ALL | 32 | 29 | +6.01 | +5.02 | +14.94 | +11.32 | +0.05c |
| BTC | 17 | 16 | +6.46 | +10.30 | +7.53 | +11.49 | -0.17c |
| ETH | 7 | 6 | +40.18 | +38.09 | +19.45 | +13.61 | +0.17c |
| SOL | 4 | 3 | +2.51 | -12.58 | +0.01 | -1.79 | +0.67c |
| XRP | 4 | 4 | -52.25 | -52.50 | -12.06 | -11.99 | +0.25c |

3 unfilled orders: ETH Up 0.48 (would have won), SOL Down 0.54 (won), BTC Down 0.51 (lost). All four coins thin. No live order lacked a paper row.

### 12. Missing-input windows ("no R1 chance" / "no N2 chance")
| coin | all | 11 Dec | 12 Dec | 13 Dec | 14 Dec | v3.1 | v3.2 | worst UTC block |
|---|---|---|---|---|---|---|---|---|
| BTC | 6/866 = 0.7% | 2.2% | 0% | 0% | 0% | 0/700 | 0/28 | 04-08: 2.8% |
| ETH | 53/866 = 6.1% | 5.8% | 7.6% | 5.2% | 0% | 6.9% | 3.6% | 12-16: 9.7% |
| SOL | 409/866 = 47.2% | 13.9% | 50.3% | 74.0% | 81.2% (13/16) | 53.0% | 82.1% (23/28) | 12-24: 54-56% |
| XRP | 388/866 = 44.8% | 16.1% | 50.7% | 67.0% | 31.2% (5/16) | 51.6% | 60.7% (17/28) | 20-24: 61.8% |

Logged cause: "no trade in t0-35 .. t0-5 s" 841 times (SOL 405, XRP 385, ETH 51); "LAST ambiguous at the cut" 12 times; N2 inputs missing 3 times. 11 Dec's low rate is partly because v1.x (first 6 h) used N2, which needs no market trade.
Shadow test, N2 chance as fallback in no-R1 windows at the logged best ask (N2-favoured side): all such windows -8.26 ±1.70 (850)*; with N2 edge >= 3c and ask <= 0.60: ALL +4.95 ±9.22 (30), SOL +20.55 ±15.32 (10)†, XRP -4.61 ±13.43 (14)†, ETH +11.35 ±25.63 (5)†.

### 13. Other factors, set (b)
| factor | ALL | BTC | ETH | SOL | XRP |
|---|---|---|---|---|---|
| spread < 1.5c | +10.93 ±4.11 (142)* | +12.01 ±5.25 (85)* | +8.90 ±7.20 (49) | +11.75 ±25.11 (5)† | +12.42 ±34.84 (3)† |
| spread 1.5-2.5c | -0.61 ±5.60 (82) | -45.73 (2)† | +2.14 ±7.17 (51) | +2.05 ±12.59 (17)† | -8.58 ±14.77 (12)† |
| spread 2.5-3.5c | +2.26 ±6.24 (67) | none | -11.97 ±8.94 (32) | +16.47 ±11.45 (18)† | +13.99 ±12.16 (17)† |
| spread >= 3.5c | +10.43 ±7.09 (49) | +53.76 (2)† | +34.57 ±10.83 (11)†* | -10.93 ±12.98 (16)† | +9.90 ±11.16 (20)† |
| best ask holds < $3 | -13.07 ±10.52 (22)† | none | -3.43 ±15.80 (11)† | -27.47 ±14.65 (9)† | -1.25 ±50.00 (2)† |
| best ask $3-30 | +7.56 ±3.54 (202)* | +18.7 (9)† | +6.17 ±5.10 (100) | +10.24 ±7.5 (45) | +5.88 ±7.3 (48) |
| best ask >= $300 | +27.32 ±7.12 (34)* | +27.32 ±7.12 (34)* | none | none | none |
| unfavoured side with own edge >= 3c (shadow, not a bot trade) | -2.24 ±3.05 (237) | -3.82 ±5.63 (67) | -0.52 ±5.51 (72) | -1.33 ±7.40 (44) | -3.32 ±6.48 (54) |

Decision latency (t_decided), ALL: -3.5 to -3.0 s +3.59 ±4.99 (103); -3.0 to -2.5 s +4.49 ±4.17 (143); -2.5 to -2.0 s +9.79 ±8.92 (32); later than -2.0 s +15.86 ±15.19 (10)†. No latency effect above noise.

### Cannot be computed from these files
- Whether the ask seen at decision time was still there ~0.3 s later for paper-only signals (only the 32 live orders show a fill).
- What R1 would have said in the no-R1 windows with a book-mid price in place of the missing last trade (needs the model, not in the files).
- Live blocking by HALT files, budget or book-feed health: the decision log shows only daily cap, too late, ask size, coin list and the ETH 0.50 rule.
- Any out-of-sample check: every cut here was picked on these 3 days.

## Definitions

Source rows: m5_paper/decisions_20261211..14.jsonl, 3,464 rows, one per (coin, t0), no duplicates found, so no dedup was needed (key would be coin+t0). Range 11 Dec 01:10 to 14 Dec 01:15 UTC.

Decision dict keys seen: ok, why (all rows); side, p_side, ask, size (2,608 rows); limit (318 rows). Order dict keys: rule, sent, mode, side, limit, sent_at.

Paper trade (set a): every row whose decision has a side and an ask, whatever "why" says, and whose (coin, t0) is in m5_paper/outcomes.jsonl. 2,608 rows have side+ask; 5 have no outcome yet (BTC 2, ETH 2, XRP 1) and are dropped, leaving 2,603. Entry price = decision.ask, which I checked equals the logged book's best ask on that side in all 2,603 rows. Side = decision.side, which is always the side the model favours (p_side >= 0.50), not the side with the larger edge.

Outcome: outcomes.jsonl field "up" (1/0); 3,456 keys, no conflicting duplicates. Win = (up==1) for Up, (up==0) for Down.

P&L per share: win 1 - ask - fee, loss -ask - fee, fee = rate*ask*(1-ask), rate 0.05 BTC, 0.01 others. Break-even % = mean(ask + fee). se = sample sd / sqrt(n). t = mean/se. Dollars = sum of (3/ask)*pnl_per_share ($3 stake for every trade, including v3.2's $4 period). "Cluster se" in the summary groups trades by t0.

Chance used: decision.p_side. It equals p_n2 (or 1-p_n2) in v1.x rows and p_r1 (or 1-p_r1) in v2.x and v3.x rows (checked on every row). Versions: v1/v1.1/v1.2 = N2 rule; v2.0-v2.7 = R1 rule; v3.0-v3.2 = enhanced R1 ensemble with VWAP35 input. Mode switched from dry-run to live at 13 Dec 06:20; v3.2 from 13 Dec 23:00.

Set (b), bot's edge rule: p_side - ask - fee >= 0.03 and ask <= 0.60, recomputed from the fields. It matches the log exactly: all 2,268 rows with why = "ask leaves under 3c after the fee (or above 0.60)" fail it and all other 340 side+ask rows pass it (why empty 170, coin not in live list 53, daily cap 38, too late 34, ETH ask >= 0.50 23, best ask holds under the stake 22). So set (b) includes signals blocked by cap, lateness, coin list, ask size and the ETH rule.

Set (c), v3.2 live rules: set (b) and ask < 0.54 (i.e. <= 0.53 on a 1c tick) and, for ETH, ask < 0.50. The limit cap of 0.53 does not remove any paper trade because entry is at the decision ask, already <= 0.53. Lateness, daily cap and ask-size blocks are not applied in (c).

Factor definitions: ask bands are half-open [lo, hi). Edge = p_side - ask - fee. R1 vs N2 (v2.x/v3.x rows only): N2's chance for the chosen side < 0.50 = "N2 favours the other side"; otherwise split on N2 chance - ask - fee >= 3c. UTC block from t0; Brisbane = UTC+10. Spread = best ask Up + best ask Down - 1. Best-ask dollars = price*size at the chosen side's best ask. Latency = t_decided (missing in v1.x). Sent status: joined to m5_live/intents.csv on (coin, t0); 32 intents, all matched (28 FILLED, 3 NOT_FILLED, 1 PARTIAL). Live c/share = intents pnl / fill_shares.

Missing-input windows: decision.why contains "no R1" or "no N2"; cause read from last_note. Shadow N2 fallback: in no-R1 windows with p_n2 and both books present, side = N2-favoured side, ask = that side's best ask in the logged book, same fee and edge rule. Shadow unfavoured side: the opposite side's best ask and (1 - p_side).

Caveats: 3 days, two of them a weekend; one market regime. Per-coin se treats trades as independent; trades in the same window across coins are correlated (all-coin cluster se is about 15% larger). About 400 cells were looked at, so several 2-se cells are expected by chance. Every cut and cap named here was chosen on this used data.

# 5m bot: independent checker

PLAIN SUMMARY
1. I rebuilt every paper trade from the raw files with my own script. All 15 headline numbers reproduce to the cent (n, c/share, se). No arithmetic error found in the analyst's work.
2. Three claims are worded more strongly than the data allow (C10, C13, and partly C1/C2): the means are right but the significance is weaker than stated.
3. All coins, bot's own edge rule (set b): +6.37c/share, se 2.71, n 340, cluster se 3.17 (t 2.0). But 50 of those trades are from the old v1.x N2 model (+15.80c). Current-family model only (v2/v3): +4.74c, se 2.94, n 290, t 1.6 - under 2 se.
4. With the v3.2 caps back-applied (set c): +11.24c, se 3.55 (cluster se 4.08, t 2.75), n 194, +$142 at $3. The caps were chosen on overlapping data, so this is in-sample.
5. BTC needs no change: set c +17.07c (se 6.12, n 60), positive on all 3 days. BTC ask >= 0.54 is flat (+0.43c, n 29 thin) - cap costs nothing.
6. ETH: ask < 0.50 is +13.48c (se 6.88, n 52, t 1.96). The 0.50-0.54 slice the owner's cap removes is +7.75c (se 7.64, n 42) - not losing, not proven. Ask >= 0.54 is -9.88c (se 7.26, n 49). The 0.54 cap is supported in direction; the 0.50 cap is neither supported nor refuted.
7. NEW: the ETH "N2 edge under 3c" loser cell (C10) is mostly the same trades as ETH ask >= 0.54: 29 of its 49 trades have ask >= 0.54 and those lose 26.21c (se 8.77); the 20 with ask < 0.54 are +3.55c (se 11.42, thin). Under the current 0.54 cap the N2 filter adds nothing yet.
8. SOL and XRP: the main problem is confirmed - no R1 chance in 47.1% (SOL) and 44.8% (XRP) of windows, 74.0% / 67.0% on 13 Dec, cause "no trade in t0-35..t0-5 s". Rule-passing signals fell to 6 and 5 a day. Their set c results are noise (SOL +3.95c se 8.05; XRP +7.14c se 7.87, n 41 each).
9. UTC 08-12 is the only negative block in every coin under set c (BTC -7.5, ETH -21.6, SOL -3.3, XRP -26.4; all thin). Combined set b: -10.96c, se 6.34, n 62 - under 2 se. 21 of the 38 daily-cap-blocked signals sit in that block, so C11 and C14 are partly the same trades.
10. The model's edge number does not rank trades: rejected 1.5-3c band +9.41c (se 3.08, n 235) beats accepted 3-6c band +2.44c (se 3.28, n 234). BTC is the reverse of the other coins (3-6c +13.83c; >=6c +7.57c).
11. Every cut here was picked on these same 3 days (two weekend days). About 400 cells were looked at; several 2-se cells are expected by chance.
12. Next tests: (a) SOL/XRP R1 rebuild with book mid for the no-trade windows; (b) ETH 0.50-0.53 slice and ETH ask >= 0.54 on held-out days; (c) UTC 08-12 block on reserve days before any hour rule; (d) per-coin edge threshold (BTC 2c, others 6c) on held-out days, pick by Sharpe.

TABLES (my recomputation; c/share, se, t, win %, break-even %, $ at $3)

Sets by coin
| Coin | Set | n | c/sh | se | t | win | b/e | $ |
|---|---|---|---|---|---|---|---|---|
| ALL | a all signals | 2603 | +0.92 | 0.96 | 1.0 | 60.5 | 59.6 | +177.14 |
| ALL | b edge rule | 340 | +6.37 | 2.71 | 2.4 | 57.6 | 51.3 | +143.84 |
| ALL | c v3.2 rules | 194 | +11.24 | 3.55 | 3.2 | 59.3 | 48.0 | +142.40 |
| BTC | a | 858 | +2.26 | 1.66 | 1.4 | 61.1 | 58.8 | +110.25 |
| BTC | b | 89 | +11.65 | 5.14 | 2.3 | 64.0 | 52.4 | +63.44 |
| BTC | c | 60 | +17.07 | 6.12 | 2.8 | 66.7 | 49.6 | +63.47 |
| ETH | a | 811 | +1.90 | 1.70 | 1.1 | 60.0 | 58.2 | +84.38 |
| ETH | b | 143 | +3.79 | 4.24 | 0.9 | 55.2 | 51.5 | +40.78 |
| ETH | c | 52 | +13.48 | 6.88 | 2.0 | 59.6 | 46.1 | +46.84 |
| SOL | a | 457 | +0.69 | 2.29 | 0.3 | 61.5 | 60.8 | +35.85 |
| SOL | b | 56 | +3.84 | 6.81 | 0.6 | 53.6 | 49.7 | +16.62 |
| SOL | c | 41 | +3.95 | 8.05 | 0.5 | 51.2 | 47.3 | +13.48 |
| XRP | a | 477 | -2.91 | 2.25 | -1.3 | 59.3 | 62.2 | -53.34 |
| XRP | b | 52 | +7.12 | 6.94 | 1.0 | 57.7 | 50.6 | +23.01 |
| XRP | c | 41 | +7.14 | 7.87 | 0.9 | 56.1 | 49.0 | +18.62 |

Ask slices, set b
| Coin | Slice | n | c/sh | se | t |
|---|---|---|---|---|---|
| BTC | < 0.50 | 36 | +19.04 | 7.90 | 2.4 |
| BTC | 0.50-0.54 | 24 thin | +14.13 | 9.84 | 1.4 |
| BTC | >= 0.54 | 29 thin | +0.43 | 9.20 | 0.0 |
| ETH | < 0.45 | 11 thin | +31.49 | 13.73 | 2.3 |
| ETH | 0.45-0.48 | 18 thin | -1.47 | 12.09 | -0.1 |
| ETH | 0.48-0.50 | 23 thin | +16.58 | 10.17 | 1.6 |
| ETH | 0.50-0.52 | 19 thin | +1.96 | 11.77 | 0.2 |
| ETH | 0.52-0.54 | 23 thin | +12.53 | 10.13 | 1.2 |
| ETH | 0.50-0.54 | 42 | +7.75 | 7.64 | 1.0 |
| ETH | >= 0.54 | 49 | -9.88 | 7.26 | -1.4 |
| SOL | < 0.50 | 29 thin | +13.03 | 9.37 | 1.4 |
| SOL | 0.50-0.54 | 12 thin | -18.00 | 14.29 | -1.3 |
| SOL | >= 0.54 | 15 thin | +3.55 | 13.20 | 0.3 |
| XRP | < 0.50 | 23 thin | +14.06 | 10.34 | 1.4 |
| XRP | 0.50-0.54 | 18 thin | -1.69 | 12.13 | -0.1 |
| XRP | >= 0.54 | 11 thin | +7.03 | 15.37 | 0.5 |
| ALL | < 0.50 | 140 | +14.91 | 4.12 | 3.6 |
| ALL | 0.50-0.54 | 96 | +4.35 | 5.08 | 0.9 |
| ALL | >= 0.54 | 104 | -3.28 | 4.93 | -0.7 |

Best cumulative cap by t (used data): BTC ask <= 0.53 (+17.07, t 2.8; <= 0.50 is +20.22, t 2.8, n 41); ETH ask <= 0.54 (+11.39, se 4.81, n 104, t 2.4, $74) vs <= 0.49 (+13.48, t 2.0, $47); SOL ask <= 0.47 (+22.28, se 10.45, n 21 thin); XRP ask <= 0.48-0.50 (+14 to +17, t 1.5, thin).

Edge bands (ask <= 0.60)
| Coin | 1.5-3c (rejected) | 3-6c | >= 6c |
|---|---|---|---|
| BTC | +8.17 (5.98, n 66) | +13.83 (6.23, n 58) | +7.57 (9.14, n 31) |
| ETH | +18.27 (5.63, n 62) | -0.57 (5.07, n 101) | +14.30 (7.58, n 42) |
| SOL | +14.54 (7.24, n 42) | -3.75 (7.82, n 42) | +26.61 (12.43, n 14 thin) |
| XRP | -1.73 (9.54, n 27 thin) | -0.49 (8.85, n 33) | +20.33 (10.77, n 19 thin) |
| ALL | +11.35 (3.36, n 197) | +2.44 (3.28, n 234) | +15.04 (4.73, n 106) |
(The analyst's 1.5-3c n 235 / +9.41 includes asks above 0.60; I reproduce that too.)

Calibration (all signals, predicted vs won %, se about 4-6 points per cell): BTC 51.0/48.4, 53.0/62.1, 55.0/61.1, 57.8/60.2, 62.3/65.2, 68.6/71.6. ETH 51.0/55.7, 53.0/51.9, 54.9/54.5, 57.9/60.0, 62.3/67.7, 69.8/72.0. SOL 51.1/54.0, 53.0/54.7, 54.9/58.1, 58.0/68.0, 62.1/65.9, 71.6/68.9. XRP 51.0/50.0, 53.0/53.9, 55.1/65.3, 58.1/61.9, 62.1/56.0, 71.2/74.5. All coins: won is 1-4 points above predicted in every band. The model is not over-confident; SOL/XRP lose in set a because their mean ask sits 3-5c above the model chance (wide books), not because the chance is wrong.

Side, set b: BTC Down +13.82 (6.62, n 54) / Up +8.30 (8.23, n 35). ETH Down +4.09 (5.88, n 74) / Up +3.48 (6.16, n 69). SOL Down +9.59 (10.50, n 24 thin) / Up -0.47 (9.02, n 32). XRP Down -0.92 (9.33, n 30) / Up +18.07 (10.12, n 22 thin). No side effect above 2 se.

Day, set b all coins: 11 Dec +9.97 (4.42, n 124); 12 Dec +2.19 (4.58, n 123); 13 Dec +8.04 (5.23, n 90); 14 Dec -21.58 (n 3 thin). Set c by coin and day: BTC +13.6/+16.1/+21.5; ETH +15.1/+10.0/+17.2; SOL +6.8/+12.5/-28.1 (n 5); XRP +17.3/+0.0/-26.3 (n 4) - all thin.

UTC block, set b all coins: 00-04 +3.25 (6.95, n 55); 04-08 +14.25 (6.25, n 61); 08-12 -10.96 (6.34, n 62); 12-16 +18.10 (6.76, n 49); 16-20 +5.17 (7.05, n 51); 20-24 +10.42 (6.15, n 62). ETH 08-12 -20.55 (10.01, n 23 thin), by day -19.8 (n 6) / -31.8 (n 10) / -5.3 (n 7): not one day only.

Version, set b: v1.2 +27.88 (6.76, n 40); v1/v1.1 n 10, 2 wins; v2.x -24.16 (14.27, n 11 thin); v3.0 +0.55 (n 10 thin); v3.1 +6.40 (3.08, n 261); v3.2 -4.25 (19.11, n 8 thin).

Blocking reason, set b: no block (why empty) +9.30 (3.84, n 170); BTC not in live list +9.69 (6.71, n 53); daily cap -12.67 (8.00, n 38); too late +17.17 (8.22, n 34); ETH ask >= 0.50 +11.14 (10.17, n 23 thin); best ask under stake -13.07 (10.52, n 22 thin; SOL 9 of them -27.47).
Sent live vs paper only, set b: sent +6.01 (9.15, n 32); paper only +6.40 (2.84, n 308). Per coin sent: BTC +6.46 (n 17), ETH +40.18 (n 7), SOL +2.51 (n 4), XRP -52.25 (n 4, all lost) - all thin.

R1 vs N2 (v2/v3 rows, set b): N2 favours other side +16.80 (7.55, n 44); N2 same side, N2 edge >= 3c +7.00 (4.24, n 133); N2 same side, edge < 3c -2.62 (4.78, n 113). ETH v3 only: -14.06 (7.22, n 49) vs rest +13.85 (5.65, n 73).

Missing R1 input: BTC 5/866 (0.6%); ETH 52/866 (6.0%); SOL 408/866 (47.1%; by day 13.5 / 50.3 / 74.0 / 81.2%); XRP 388/866 (44.8%; 16.1 / 50.7 / 67.0 / 31.2%). Under v3.2: SOL 23 of 28, XRP 17 of 28. N2 fallback at edge >= 3c: +4.95 (9.22, n 30) from 850 usable windows; SOL +20.55 (n 10 thin), XRP -4.61 (n 14 thin).

Factors that cannot be computed from the files: fill probability for paper-only signals (no order was sent, so queue and the 150 ms taker delay are unobserved); whether the logged best ask was still there at send time for dry-run rows (best_ask_send is empty in intents.csv even for live rows).

DEFINITIONS USED
Paper trade: every decisions row whose decision dict has side and ask and whose (coin, t0) is in outcomes.jsonl; entry = decision.ask; one row per (coin, t0), 0 duplicates in 3,464 rows, so no dedup. 2,608 side+ask rows, 5 without outcome, 2,603 trades. Win = (up == 1) for Up, (up == 0) for Down. P&L and fee exactly as in the task brief. se = sample sd / sqrt(n). Cluster se groups by t0. Dollars = sum of (3/ask) x P&L per share.
Set b = why does not start with "ask leaves under 3c"; my recomputed rule (p_side - ask - fee >= 0.03 and ask <= 0.60) matches the logged why on all 2,603 rows. Set c = set b and ask < 0.54 and (ETH: ask < 0.50).
Ask bands half-open [lo, hi). UTC block from t0. N2 agreement from p_n2 for the chosen side against the same ask and fee.

Script: <scratchpad>/paper/check_m5/chk.py (extras: <scratchpad>/paper/check_m5/chk2.py; full output: <scratchpad>/paper/check_m5/out.txt)

| claim | verdict | checker's numbers | note |
|---|---|---|---|
| C1 | CONFIRMED | n 340, +6.37c, se 2.71, cluster se 3.17 (t 2.01), win 57.6% vs b/e 51.3%, +$143.84 | Numbers exact. Caveat: set b mixes models. 50 trades are v1.x (N2 rule) at +15.80c (se 6.88). v2/v3 only: +4.74c, se 2.94, n 290, t 1.6 (cluster se 3.29) - under 2 se. v3 only: +5.88c, se 2.99, n 279, t 1.97. Next test: score set b on held-out days with v3.1/v3.2 rows only. |
| C2 | CONFIRMED | n 194, +11.24c, se 3.55, t 3.17, cluster se 4.08 (t 2.75), +$142.40 | Numbers exact. The caps (ETH 0.50 on 13 Dec, 0.54 on 14 Dec) were chosen from data overlapping these days, so this is in-sample. v3-era only: +10.80c, se 3.95, n 156. Set c also still contains cap/late/thin-book blocked signals; without them +16.66c (se 4.07, n 139). |
| C3 | CONFIRMED | BTC set c n 60, +17.07c, se 6.12, t 2.79; ETH t 1.96, SOL 0.49, XRP 0.91 | BTC positive on all three days (+13.6, +16.1, +21.5, each thin). 53 of BTC's 89 set-b signals were paper-only because BTC was not in the live list (+9.69c, se 6.71). |
| C4 | CONFIRMED | ETH ask < 0.50: n 52, +13.48c, se 6.88, t 1.96, win 59.6% vs b/e 46.1%, +$46.84 | Just under 2 se, as stated. |
| C5 | CONFIRMED | ETH 0.50-0.54: n 42, +7.75c, se 7.64, t 1.0 | Sub-bands: 0.50-0.52 +1.96 (n 19 thin), 0.52-0.54 +12.53 (n 23 thin). Noise; cap neither supported nor refuted. Next test: this slice on held-out days, n >= 60. |
| C6 | CONFIRMED | ETH ask >= 0.54: n 49, -9.88c, se 7.26, t -1.36 | Under 2 se as stated. Inside it, the loss is entirely the 'N2 edge under 3c' trades (-26.21c, se 8.77, n 29); the other 15-20 are positive (+23.82c, n 15 thin, v3 only). So C6 and C10 are largely one effect. |
| C7 | CONFIRMED | SOL set c n 41, +3.95c, se 8.05. No R1: 408 of 866 (47.1%); 13 Dec 213 of 288 (74.0%) | I count 408 'no R1' rows plus 1 'no N2' row = 409; the analyst's 409 includes the N2 row. Immaterial. By day 13.5 / 50.3 / 74.0 / 81.2%; 23 of 28 under v3.2. Cause in last_note: no trade in t0-35..t0-5 s (218 windows with 0 trades seen). |
| C8 | CONFIRMED | XRP set c n 41, +7.14c, se 7.87. No R1: 388 of 866 (44.8%); 13 Dec 193 of 288 (67.0%) | By day 16.1 / 50.7 / 67.0 / 31.2%; 17 of 28 under v3.2. |
| C9 | CONFIRMED | >= 6c: n 106, +15.04c, se 4.73, t 3.18. 3-6c: n 234, +2.44c, se 3.28 | All-coin numbers exact, but not uniform by coin: BTC is the reverse (3-6c +13.83c se 6.23 n 58; >= 6c +7.57c se 9.14 n 31). Excluding v1.x: >= 6c +11.85c (se 5.33, n 85, t 2.2). The 6c line was picked on this data. A flat 6c threshold for BTC is not supported. |
| C10 | OVERSTATED | ETH v3, N2 same side and N2 edge < 3c: n 49, -14.06c, se 7.22, t -1.95. Rest: n 73, +13.85c, se 5.65 | Numbers exact, but (1) the cell itself is under 2 se, (2) it is one of about 400 cells, (3) it overlaps the ask cap: 29 of 49 have ask >= 0.54 and lose 26.21c (se 8.77); the 20 with ask < 0.54 are +3.55c (se 11.42, thin); with ask < 0.50 only 3 trades. Under the live 0.54 cap this filter currently removes nothing harmful. Next test: on held-out days, score ETH ask >= 0.54 split by N2 edge to see which of the two cuts carries the loss. |
| C11 | CONFIRMED | UTC 08-12: n 62, -10.96c, se 6.34, t -1.73. Other hours: n 278, +10.23c, se 2.95 | Under 2 se as stated; block chosen after the fact from 6. Negative in all four coins under set c (all thin). 21 of the 38 daily-cap-blocked signals are in this block. |
| C12 | CONFIRMED | n 30 of 850 usable windows, +4.95c, se 9.22 | All N2-fallback signals without the edge rule: -8.26c (se 1.70, n 850) - blind fallback loses; only the edge-filtered 30 are near zero. |
| C13 | OVERSTATED | XRP rejected at ask > 0.60: n 243, -6.10c, se 3.11, t -1.96 | Numbers exact but under 2 se, so 'lose' is not established. Same cell in other coins: BTC +1.83 (3.00, n 239), ETH +5.20 (2.83, n 253, t 1.8), SOL -3.09 (3.28, n 213). All coins -0.41 (1.53, n 948): the above-0.60 rejection is break-even overall, not clearly right or wrong. Next test: ETH ask 0.60-0.65 with edge >= 3c on held-out days. |
| C14 | CONFIRMED | n 38, -12.67c, se 8.00, t -1.58, win 39.5% vs b/e 52.1% | Under 2 se as stated. 21 of 38 fall in UTC 08-12, 16 in 04-08; overlaps C11. |
| C15 | CONFIRMED | Paper +6.01c on 32 orders (se 9.15); live +5.02c per fill on 29 fills (se 9.63); fill 0.046c above decision ask; live total +$11.32 | Share-weighted live is +6.69c/share. Paper on the same 29 filled windows: +5.07c. Live and paper agree; both are noise at this n. Per coin live: BTC +10.30 (16 fills), ETH +38.09 (6), SOL -12.58 (3), XRP -52.50 (4) - all thin. |

## Construction problems and limits

No material construction error found. Details checked:
1. Look-ahead: decision ask equals the logged book's best ask on the chosen side in all 2,603 trades. Book timestamps are before t0 except 2 rows (BTC and ETH, t0 1797204000, t_book +0.06 s); both are rule-rejected, so sets b and c are unaffected.
2. Outcome join: 3,456 outcome keys, no conflicts, all written >= 596 s after t0. intents.csv outcome_up agrees with outcomes.jsonl on all 32 live rows. Independent check against Binance mid direction between consecutive windows: 2,119 of 2,237 agree (94.7%) where the move exceeded 3 bp - consistent with a different price source, not a join error.
3. Double counting: one row per (coin, t0), 0 duplicates; 32 intents, no duplicate keys, all matched, 0 side mismatches.
4. Fee: 0.05 BTC / 0.01 others applied as specified; reproduces the analyst's cents exactly.
5. Edge rule: my recomputation matches the logged why on every row.
6. Minor count difference: SOL 'no R1' is 408 rows; the analyst's 409 adds the single 'no N2' row.
7. 16 early v1 rows use p_up (p_n2 is null in the file) for p_side; all are rule-rejected.
Limits of the paper view (not errors, but they flatter paper):
a. Set b and set c include 22 signals where the best ask held under $3 (-13.07c, n 22) and 34 'too late' signals (+17.17c, se 8.22, n 34) that could not have been sent in time. The 'too late' group adds about +$37 of the +$144 in set b that was not obtainable.
b. Dollars use $3 at the best ask; walking the logged book for $3 costs only 0.015c more on average, so depth is not an issue at this stake except in the 22 thin-book rows.
c. Paper assumes a fill at the decision ask. Live fills were 0.05c worse on 29 fills and 3 of 32 orders did not fill; the 150 ms taker delay is not modelled for the 308 paper-only signals.
d. Trades in the same window across coins are correlated: cluster se is 17% larger in set b (3.17 vs 2.71) and 15% larger in set c (4.08 vs 3.55).
e. Set b mixes three model generations; the old v1.2 N2 rule contributes +27.88c on 40 trades and lifts the all-version mean.
f. Three days only (two weekend days), every cap and cut chosen on this used data.

---

# E2: analyst

## Summary

1. Window covered: 10 Dec 00:00 to 14 Dec 01:15 UTC, 2,100 decision rows (390 windows each for BTC/ETH/SOL/XRP, 270 each for BNB/DOGE from 11 Dec). The live rule fired only 80 times (79 scored); every per-coin cell is under 30 trades, so nothing per coin is proven.
2. Live rule, all coins: -2.5c per share (se 5.7, n=79, win 48% vs break-even 50.6%). Not different from zero.
3. By coin (live rule): BTC +26.8c (n=10), ETH +14.4c (n=6), BNB +24.1c (n=8), SOL -6.2c (n=23), DOGE -6.8c (n=7), XRP -22.1c (se 9.3, n=25) - XRP is the only coin beyond 2 se, on the losing side.
4. Most of the loss is the old models on 10 Dec: v1.15/v1.16 rows (no E2 model) made -20.7c (se 9.6, n=23). Rows where the voting model is E2 made +5.0c (se 6.8, n=56). XRP on E2 rows alone is still -12.2c (se 12.7, n=16), XRP Up worst (-35.4c, n=14).
5. The 3c margin is not earning anything visible: on E2-model rows, asks 1-3c ABOVE the live cap made +9.8c on 289 trades versus +5.0c on 56 inside the cap. The whole "cap +3c" set made +9.0c (se 2.6, n=345; clustered by window +9.2c, se 3.1). Edge bands are not monotone (0-2c net edge beat 4-6c). This is 3 days of used data, so it is a candidate, not a finding to trade on.
6. Blocking was small for E2 in this window: 74 of 79 signals reached the ledger; 66 filled, 6 not filled, 1 CUSUM block, 1 vault stake-cap error, 5 XRP "no intent" on 13 Dec (XRP off). Unsent/unfilled trades were not better than filled ones (-12.1c, n=13).
7. Slippage is negligible: fill price minus paper ask averages +0.12c (worst +5c, one BNB trade). Paper equals live on price; live XRP fills re-scored: -31.2c (n=16).
8. XRP: paper supports keeping it OFF under the live rule (not proven; wide set is +6.3c). BNB: paper supports ON (+24.1c n=8; wide +13.6c n=38), thin. DOGE: no support either way (-6.8c n=7; wide +1.7c n=50), weakest coin; DOGE Down and DOGE high-volatility are the weak cells.
9. Other weak cells (thin): SOL Down (-3.1c wide), SOL high rv1s60, ETH low zV, DOGE high rv1s60 (-21.9c, n=13), any trade where fewer than 3 of S1/M2/M3 agree (-15c on 38 trades wide set).
10. take_m03 / take_m05 flags fire at high asks (break-even 61-63%); scored at the real ask they made +5.2c (n=292) and +8.4c (n=90), neither beyond 2 se.
11. All cuts above were chosen after seeing this data. Next test for each is listed in needs_change; the main one is scoring "cap +1c/+2c/+3c" for the E2 model on windows before 10 Dec or on the held-out books.

## Cells that need a change

| coin | factor | evidence | next test |
|---|---|---|---|
| XRP | coin on/off under the live rule | Live rule -22.1c (se 9.3, n=25, thin); E2-model rows only -12.2c (se 12.7, n=16); 13 Dec after switch-off: 6 signals, 1 win. Paper supports keeping XRP off for now, not proven. | Score the XRP live rule on E2-model rows from the held-out December books / reserve days; switch back on only if mean > 2 se above zero with n >= 60. |
| XRP | side = Up | Live rule XRP Up -35.4c (se 9.7, n=14, 2 wins); XRP Down -5.2c (se 16.4, n=11). On cap +3c E2 rows Up is +5.2c (n=32), so the effect is not stable. | Pre-register 'XRP Down only' vs 'XRP both sides' and score both on held-out days before any live change. |
| XRP | ask band 0.50-0.56 | Live rule: 0.50-0.53 -41.1c (se 10.1, n=10); 0.53-0.56 -34.2c (se 19.8, n=5); below 0.50 +3c (n=10). Thin. | Test an XRP ask ceiling of 0.50 on held-out books; compare Sharpe with the no-ceiling version. |
| ALL | 3c real-ask margin (cap level) | E2-model rows: inside live cap +5.0c (se 6.8, n=56) vs 1-3c above the cap +9.8c on 289 trades; whole cap +3c set +9.0c (se 2.6, n=345). Net-edge bands are not monotone (0-2c +12.2c n=106 vs 4-6c +4.9c n=59). Used data, 3 days. | Run cap +0/+1/+2/+3c for the E2 model on the reserve days listed in the reserve ledger; pick the highest Sharpe; only then change the live margin. |
| SOL | live rule overall and side = Down | Live rule -6.2c (se 10.7, n=23); E2 rows +3.4c (se 13.6, n=15). Cap +3c: SOL Down -3.1c (se 9.7, n=27) vs SOL Up +14.5c (se 7.6, n=39). | Score SOL Down vs SOL Up separately on held-out days under cap +3c; needs n >= 60 per side. |
| SOL | high rv1s60 tercile and Brisbane 04-10 session | Cap +3c E2 rows: rv1s60 high -3.8c (se 11.7, n=19) vs low/mid +11 to +12c; UTC 18-24 -4.0c (se 10.9, n=21). Thin. | Test a SOL skip when rv1s60 > 0.92 (this sample's upper tercile cut, fixed in advance) on held-out days. |
| DOGE | coin on/off | Live rule -6.8c (se 21.2, n=7); cap +3c +1.7c (se 7.2, n=50); E2 edge >= 0c -1.4c (se 5.5, n=86). No support for on or off. | Keep collecting paper rows and re-score at n >= 30 live-rule signals; in parallel score DOGE on any held-out 15m books. |
| DOGE | high rv1s60 tercile; side = Down | Cap +3c: rv1s60 high -21.9c (se 13.4, n=13) vs low +15.0c (n=21); Down -4.2c (se 10.3, n=25) vs Up +7.6c (n=25). Thin. | Pre-register a DOGE volatility ceiling (rv1s60 > 0.74) and test on the next 30 DOGE signals from held-out data. |
| ETH | low zV tercile; ask 0.47-0.50 | Cap +3c E2 rows: zV low -13.8c (se 13.0, n=15) vs mid/high +20 to +23c; ask 0.47-0.50 -10.6c (se 18.3, n=8). Live rule has only 6 ETH signals. | Test an ETH skip when zV < -0.07 on held-out days; ETH needs a looser cap just to reach a testable count (cap +3c gives 46). |
| BNB | coin on/off; side = Down | Live rule +24.1c (se 16.7, n=8); cap +3c +13.6c (se 7.8, n=38). BNB Down +0.4c (se 10.8, n=23) vs Up +34.0c (se 9.1, n=15). Supports on, thin. Top-of-book size under 6 shares in 26 of 38 signals; worst slippage +5c. | Score BNB Down on held-out books; and compare fills vs paper ask on the next 20 BNB orders to see if the thin top level costs more than the 0.64c seen. |
| BTC | 12 Dec day; thin top of book | Cap +3c E2 rows: +15.5c overall but 12 Dec -7.9c (se 10.8, n=22); top-ask size under 60 shares +0.6c on 28 trades vs 60+ shares +26.0c (se 6.3, n=41). | Test 'BTC only when top-ask size >= 60 shares' on held-out days; check it is not a proxy for time of day. |
| ALL | model disagreement (fewer than 3 of S1/M2/M3 on the side taken) | Cap +3c all versions: 3 of 3 +6.6c (se 2.3, n=448); 2 of 3 -7.7c (se 10.6, n=22); 1 of 3 -35.9c (se 12.1, n=8). Mostly v1.15 rows. | Add 'all recorded models agree' as a pre-registered gate and score on held-out days for the E2 model. |
| ALL | old models (v1.15 either-model rule, M2 votes) | Live rule v1.15 -37.4c (se 10.4, n=9); cap +3c v1.15 -17.3c (se 6.2, n=59); M2-voted trades -38.7c (se 13.4, n=7). Already replaced by E2 in v1.17+. | No rule change needed now; confirm by re-scoring 10 Dec with the E2 model chance (needs p2e back-filled for the v1.15/early v1.16 rows). |
| ALL | momentum against the side taken (r15m) | Live rule: against side -6.4c (se 6.4, n=63) vs with side +7.5c (se 13.7, n=14). Cap +3c: against +3.0c (se 2.6, n=359) vs with +11.2c (se 4.4, n=121). Difference under 2 se. | Test an interaction term (r15m sign x side) inside the E2 model on held-out days rather than a hard filter. |
| ALL | Brisbane 16-22 and 10-16 sessions (UTC 00-12) | Cap +3c all versions: UTC 00-04 -0.2c (n=73), 04-08 -3.7c (n=74), 08-12 +2.3c (n=95) vs 12-24 UTC +9 to +16c. Live rule UTC 18-24 is the worst instead (-19.3c, se 9.6, n=25), so the two sets disagree. | Score hour blocks on held-out days with the block boundaries fixed now (00-12 vs 12-24 UTC); act only if both the live-cap and cap +3c sets agree. |
| ALL | blocking reasons (HALT, daily cap, budget, book feed, restarts) | Cannot be split for E2 from these files: decision rows record only 'no intent' (5 XRP rows); ledger shows 1 CUSUM block, 1 vault stake-cap error, 6 not filled. 74 of 79 signals reached the ledger. | Have ct-newrule write the block reason into order.why for every unsent signal, then re-run this script on the next files. |

## Tables

All cells: c/share = mean P&L in cents per share; se = sd/sqrt(n); $ = sum at a flat $4 stake (4/ask shares). "thin" = n<30. "2se" = |mean| >= 2 se. Full per-coin x 17-factor tables (about 2,900 lines, every cell) are in <scratchpad>/paper/work_e2/e2_out.md

### A. Rule sets by coin

**A1. LIVE rule (order.side set), all versions**

| coin | n | c/share | se | win% | break-even% | $ at $4 | flags |
|---|---|---|---|---|---|---|---|
| BTC | 10 | +26.8 | 13.4 | 80% | 53.2% | +20.93 | thin |
| ETH | 6 | +14.4 | 20.7 | 67% | 52.2% | +6.38 | thin |
| SOL | 23 | -6.2 | 10.7 | 43% | 49.7% | -10.28 | thin |
| XRP | 25 | -22.1 | 9.3 | 28% | 50.1% | -42.64 | thin, 2se |
| BNB | 8 | +24.1 | 16.7 | 75% | 50.9% | +15.74 | thin |
| DOGE | 7 | -6.8 | 21.2 | 43% | 49.7% | -2.42 | thin |
| ALL | 79 | -2.5 | 5.7 | 48% | 50.6% | -12.28 | |

**A2. LIVE rule, E2-model rows only (v1.17 "S1 as E2" onward + extra coins; drops 10 Dec old-model rows)**

| coin | n | c/share | se | win% | break-even% | $ at $4 | flags |
|---|---|---|---|---|---|---|---|
| BTC | 7 | +18.9 | 18.8 | 71% | 52.5% | +10.83 | thin |
| ETH | 3 | +48.4 | 2.3 | 100% | 51.6% | +11.42 | thin (3 trades) |
| SOL | 15 | +3.4 | 13.6 | 53% | 49.9% | +5.53 | thin |
| XRP | 16 | -12.2 | 12.7 | 38% | 49.7% | -14.46 | thin |
| BNB | 8 | +24.1 | 16.7 | 75% | 50.9% | +15.74 | thin |
| DOGE | 7 | -6.8 | 21.2 | 43% | 49.7% | -2.42 | thin |
| ALL | 56 | +5.0 | 6.8 | 55% | 50.4% | +26.64 | |

**A3. Looser sets: same voting model, ask allowed k cents above the live cap (all versions | E2-model rows only)**

| coin | +1c all | +2c all | +3c all | +1c E2 rows | +2c E2 rows | +3c E2 rows |
|---|---|---|---|---|---|---|
| BTC | +20.2 (8.7) n27 2se | +11.7 (6.1) n61 | +12.3 (4.6) n107 2se | +27.6 (10.3) n16 2se | +12.6 (7.6) n39 | +15.5 (5.6) n69 2se |
| ETH | -3.0 (13.7) n14 | +6.5 (7.8) n39 | +3.2 (5.7) n76 | +14.9 (21.3) n6 | +12.1 (10.3) n22 | +10.0 (7.1) n46 |
| SOL | +1.5 (7.7) n44 | -1.9 (6.0) n71 | +3.9 (4.7) n111 | +14.7 (9.0) n29 | +2.5 (7.7) n43 | +7.3 (6.0) n66 |
| XRP | -11.7 (7.3) n46 | -2.2 (5.8) n75 | +0.2 (4.9) n104 | -0.8 (9.0) n32 | +5.3 (6.9) n53 | +6.3 (5.7) n76 |
| BNB | +9.1 (13.1) n15 | +9.3 (10.3) n23 | +13.6 (7.8) n38 | same | same | +13.6 (7.8) n38 |
| DOGE | +5.2 (13.3) n16 | -1.7 (9.6) n30 | +1.7 (7.2) n50 | same | same | +1.7 (7.2) n50 |
| ALL | +1.6 (3.9) n162 | +2.8 (2.9) n299 | +5.4 (2.2) n486 2se | +10.1 (4.6) n114 2se | +6.2 (3.4) n210 | +9.0 (2.6) n345 2se |

Clustered by window (coins in the same 15 minutes are correlated): +3c all = +6.0c, se 2.6, 266 windows; +3c E2 rows = +9.2c, se 3.1, 190 windows; live rule = -2.2c, se 6.0, 63 windows.

**A4. Recorded flags and uniform E2 net-edge sets (side2e, p2e - ask - true fee), entered at real best ask**

| set | BTC | ETH | SOL | XRP | BNB | DOGE | ALL |
|---|---|---|---|---|---|---|---|
| take_m03 (be 60.8%) | +11.5 (6.2) n55 | +8.5 (7.0) n45 | +1.7 (6.6) n53 | +3.4 (6.6) n54 | +9.3 (6.7) n48 | -5.4 (8.1) n37 | +5.2 (2.8) n292 |
| take_m05 (be 62.7%) | +20.3 (9.8) n16 | +19.7 (9.7) n16 | +1.6 (12.1) n16 | +13.0 (11.6) n13 | -2.5 (12.5) n16 | -2.8 (13.6) n13 | +8.4 (4.7) n90 |
| take_ask_m05 | +9.4 (17.8) n8 | +8.0 (23.6) n5 | -5.8 (15.9) n11 | -11.3 (15.3) n11 | none | none | -2.1 (8.5) n35 |
| E2 edge >=5c | +44.8 n1 | +47.8 n1 | +0.2 (17.2) n10 | +10.6 (16.7) n10 | +49.6 n5 | +26.5 (26.6) n4 | +17.8 (8.7) n31 2se |
| E2 edge >=4c | -3.5 (29.0) n4 | +14.9 (21.3) n6 | +16.4 (10.7) n21 | -0.2 (10.4) n24 | +9.0 (16.6) n10 | +7.9 (15.6) n12 | +7.8 (5.7) n77 |
| E2 edge >=3c | +19.6 (14.4) n11 | +9.5 (13.8) n13 | +9.2 (8.4) n35 | +5.5 (7.5) n44 | +11.6 (11.3) n19 | +1.0 (11.0) n23 | +7.9 (4.1) n145 |
| E2 edge >=2c | +15.6 (9.2) n26 | +17.4 (8.3) n30 2se | +5.1 (6.8) n53 | +3.3 (6.2) n66 | +12.5 (9.2) n28 | +0.9 (8.6) n36 | +7.5 (3.2) n239 2se |
| E2 edge >=1c | +16.2 (6.2) n54 2se | +8.8 (6.0) n66 | +6.2 (5.2) n91 | +7.7 (5.1) n94 | +8.2 (7.3) n46 | +5.0 (6.2) n64 | +8.3 (2.4) n415 2se |
| E2 edge >=0c | +9.0 (5.1) n93 | +3.9 (4.7) n109 | +5.4 (4.5) n119 | +2.6 (4.6) n118 | +6.7 (5.8) n70 | -1.4 (5.5) n86 | +4.3 (2.0) n595 2se |

### B. LIVE rule, all coins, by factor (n=79)

| factor | cell | n | c/share | se | win% | be% | flags |
|---|---|---|---|---|---|---|---|
| side | Down | 39 | +5.8 | 8.1 | 56% | 50.6% | |
| side | Up | 40 | -10.6 | 7.9 | 40% | 50.6% | |
| ask band | <0.47 | 14 | +4.4 | 13.8 | 50% | 45.6% | thin |
| ask band | 0.47-0.50 | 18 | +18.6 | 11.4 | 67% | 48.0% | thin |
| ask band | 0.50-0.53 | 26 | -13.0 | 9.7 | 38% | 51.5% | thin |
| ask band | 0.53-0.56 | 16 | -16.9 | 12.4 | 38% | 54.4% | thin |
| ask band | >=0.56 | 5 | +3.0 | 24.4 | 60% | 57.0% | thin |
| headroom | ask = cap | 42 | -8.0 | 7.8 | 43% | 50.9% | |
| headroom | 1c under | 17 | +1.0 | 12.4 | 53% | 52.0% | thin |
| headroom | 2c under | 9 | -5.4 | 18.3 | 44% | 49.8% | thin |
| headroom | 3c+ under | 11 | +15.6 | 15.1 | 64% | 48.1% | thin |
| E2 net edge | 2-4c | 3 | +48.8 | 2.3 | 100% | 51.2% | thin |
| E2 net edge | 4-6c | 35 | -5.1 | 8.7 | 46% | 50.8% | |
| E2 net edge | 6c+ | 18 | +17.3 | 11.6 | 67% | 49.4% | thin |
| E2 net edge | no p2e in row (10 Dec) | 23 | -20.7 | 9.6 | 30% | 51.1% | thin, 2se |
| agreement S1/M2/M3 | 3 of 3 | 74 | -1.0 | 5.9 | 50% | 51.0% | |
| agreement | 0-2 of 3 | 5 | -25.6 | 20.1 | 20% | 45.4% | thin |
| zV tercile | low | 16 | +18.3 | 12.1 | 69% | 50.5% | thin |
| zV tercile | mid | 21 | -12.1 | 10.9 | 38% | 50.2% | thin |
| zV tercile | high | 19 | +12.7 | 11.8 | 63% | 50.5% | thin |
| rv1s60 tercile | low | 20 | +15.1 | 11.1 | 65% | 49.9% | thin |
| rv1s60 tercile | mid | 19 | +1.8 | 11.9 | 53% | 50.9% | thin |
| rv1s60 tercile | high | 17 | -3.2 | 12.7 | 47% | 50.3% | thin |
| r15m vs side | against | 63 | -6.4 | 6.4 | 44% | 50.8% | |
| r15m vs side | with | 14 | +7.5 | 13.7 | 57% | 49.6% | thin |
| r60m vs side | against | 61 | -5.1 | 6.5 | 46% | 51.0% | |
| r60m vs side | with | 18 | +6.4 | 12.1 | 56% | 49.1% | thin |
| Brisbane session | 10-16 (UTC 00-06) | 15 | +18.1 | 12.6 | 67% | 48.6% | thin |
| Brisbane session | 16-22 (UTC 06-12) | 26 | -4.4 | 9.9 | 46% | 50.6% | thin |
| Brisbane session | 22-04 (UTC 12-18) | 13 | +10.1 | 14.5 | 62% | 51.5% | thin |
| Brisbane session | 04-10 (UTC 18-24) | 25 | -19.3 | 9.6 | 32% | 51.3% | thin, 2se |
| day | 10 Dec | 23 | -20.7 | 9.6 | 30% | 51.1% | thin, 2se |
| day | 11 Dec | 14 | -6.7 | 14.0 | 43% | 49.6% | thin |
| day | 12 Dec | 21 | +16.9 | 10.7 | 67% | 49.7% | thin |
| day | 13 Dec | 21 | +0.8 | 11.3 | 52% | 51.5% | thin |
| version | v1.15 | 9 | -37.4 | 10.4 | 11% | 48.5% | thin, 2se |
| version | v1.16 | 14 | -10.0 | 13.8 | 43% | 52.8% | thin |
| version | v1.18+v1.20 | 2 | +52.8 | - | 100% | 47.2% | thin |
| version | v1.21 | 54 | +3.2 | 6.9 | 54% | 50.5% | |
| ledger status | FILLED | 55 | +2.1 | 6.8 | 53% | 50.6% | |
| ledger status | PARTIAL | 11 | -14.2 | 15.7 | 36% | 50.5% | thin |
| ledger status | NOT_FILLED | 6 | -17.6 | 22.1 | 33% | 50.9% | thin |
| ledger status | paper-only "no intent" (XRP, 13 Dec) | 5 | -29.6 | 20.1 | 20% | 49.6% | thin |
| ledger status | BLOCKED CUSUM alarm | 1 | +44.8 | - | 100% | 55.2% | thin |
| ledger status | ERROR vault stake cap | 1 | +51.8 | - | 100% | 48.2% | thin |
| size at best ask | <6 shares | 16 | -13.0 | 12.9 | 38% | 50.5% | thin |
| size at best ask | 6-20 | 31 | -2.0 | 9.1 | 48% | 50.4% | |
| size at best ask | 20-60 | 24 | -0.2 | 10.5 | 50% | 50.2% | thin |
| size at best ask | 60+ | 8 | +9.6 | 18.5 | 62% | 52.9% | thin |

UTC 4h blocks (live rule): 00-04 +14.8 (15.0) n11; 04-08 -0.7 (14.0) n14; 08-12 +0.3 (12.8) n16; 12-16 +8.2 (16.7) n10; 16-20 -6.9 (16.1) n11; 20-24 -21.1 (11.5) n17. All thin.

### C. LIVE rule, SOL and XRP detail (the two coins with 20+ signals; all cells thin)

| coin | factor | cell | n | c/share | se | win% |
|---|---|---|---|---|---|---|
| SOL | side | Down | 9 | -4.2 | 17.4 | 44% |
| SOL | side | Up | 14 | -7.5 | 14.1 | 43% |
| SOL | day | 10 Dec | 8 | -24.4 | 16.5 | 25% |
| SOL | day | 11 Dec | 2 | -46.7 | 0.5 | 0% |
| SOL | day | 12 Dec | 7 | +22.5 | 18.8 | 71% |
| SOL | day | 13 Dec | 6 | -2.1 | 23.2 | 50% |
| SOL | version | v1.15+v1.16 | 8 | -24.4 | 16.5 | 25% |
| SOL | version | v1.21 | 15 | +3.4 | 13.6 | 53% |
| SOL | ask band | <0.47 | 6 | -12.1 | 21.1 | 33% |
| SOL | ask band | 0.47-0.50 | 7 | +23.5 | 18.4 | 71% |
| SOL | ask band | 0.50-0.53 | 6 | -18.4 | 21.1 | 33% |
| SOL | ask band | >=0.53 | 4 | -31.3 | 24.7 | 25% |
| SOL | ledger | FILLED | 17 | +3.6 | 12.4 | 53% |
| SOL | ledger | PARTIAL | 4 | -52.5 | 1.8 | 0% |
| SOL | ledger | NOT_FILLED | 2 | +2.3 | 52.5 | 50% |
| XRP | side | Down | 11 | -5.2 | 16.4 | 45% |
| XRP | side | Up | 14 | -35.4 | 9.7 | 14% (2se) |
| XRP | day | 10 Dec | 9 | -39.7 | 11.3 | 11% (2se) |
| XRP | day | 11 Dec | 3 | +18.1 | 34.2 | 67% |
| XRP | day | 12 Dec | 7 | -7.1 | 20.6 | 43% |
| XRP | day | 13 Dec | 6 | -33.2 | 16.8 | 17% |
| XRP | version | v1.15+v1.16 | 9 | -39.7 | 11.3 | 11% |
| XRP | version | v1.18+v1.21 | 16 | -12.2 | 12.7 | 38% |
| XRP | ask band | <0.47 | 4 | +5.0 | 28.4 | 50% |
| XRP | ask band | 0.47-0.50 | 6 | +1.8 | 22.4 | 50% |
| XRP | ask band | 0.50-0.53 | 10 | -41.1 | 10.1 | 10% (2se) |
| XRP | ask band | 0.53-0.56 | 5 | -34.2 | 19.8 | 20% |
| XRP | ledger | FILLED | 16 | -30.9 | 10.5 | 19% (2se) |
| XRP | ledger | paper-only no intent | 5 | -29.6 | 20.1 | 20% |
| XRP | ledger | NOT_FILLED / CUSUM / vault | 4 | +22.8 | 29.5 | 75% |

### D. Wider set "live cap +3c", E2-model rows only (n=345), coin x factor

**D1. coin x side**

| coin | Down | Up |
|---|---|---|
| BTC | +21.1 (8.6) n25 thin 2se | +12.3 (7.2) n44 |
| ETH | +4.6 (9.8) n26 thin | +16.9 (10.3) n20 thin |
| SOL | -3.1 (9.7) n27 thin | +14.5 (7.6) n39 |
| XRP | +7.1 (7.5) n44 | +5.2 (8.9) n32 |
| BNB | +0.4 (10.8) n23 thin | +34.0 (9.1) n15 thin 2se |
| DOGE | -4.2 (10.3) n25 thin | +7.6 (10.1) n25 thin |

**D2. coin x distance from the live cap**

| coin | inside live cap | 1-3c above live cap |
|---|---|---|
| BTC | +18.9 (18.8) n7 thin | +15.1 (5.9) n62 2se |
| ETH | +48.4 (2.3) n3 thin | +7.3 (7.5) n43 |
| SOL | +3.4 (13.6) n15 thin | +8.4 (6.8) n51 |
| XRP | -12.2 (12.7) n16 thin | +11.2 (6.3) n60 |
| BNB | +24.1 (16.7) n8 thin | +10.9 (8.9) n30 |
| DOGE | -6.8 (21.2) n7 thin | +3.0 (7.7) n43 |
| ALL | +5.0 (6.8) n56 | 1c above +15.0 (6.2) n58 2se; 2c above +1.6 (5.1) n96; 3c above +13.2 (4.1) n135 2se |

**D3. coin x day**

| coin | 11 Dec | 12 Dec | 13 Dec |
|---|---|---|---|
| BTC | +32.0 (7.4) n22 2se | -7.9 (10.8) n22 | +21.6 (8.9) n25 2se |
| ETH | +1.3 (13.4) n15 | -0.4 (15.4) n11 | +22.2 (9.8) n20 2se |
| SOL | -10.8 (12.6) n15 | +13.4 (10.1) n23 | +11.9 (9.2) n28 |
| XRP | +16.7 (10.3) n22 | +11.6 (9.8) n25 | -6.1 (9.4) n29 |
| BNB | +2.6 (14.6) n13 | +18.0 (11.4) n17 | +22.3 (16.5) n8 |
| DOGE | +3.6 (12.0) n18 | +7.8 (13.3) n15 | -5.8 (13.5) n15 (+14 Dec: -5.7, n2) |
All cells thin.

**D4. coin x Brisbane session (UTC block in brackets)**

| coin | 10-16 (00-06) | 16-22 (06-12) | 22-04 (12-18) | 04-10 (18-24) |
|---|---|---|---|---|
| BTC | +11.1 (13.4) n14 | +12.4 (12.6) n15 | +7.8 (11.7) n18 | +26.7 (8.4) n22 2se |
| ETH | +11.9 (15.5) n11 | +10.1 (15.2) n11 | -2.3 (17.2) n10 | +17.1 (11.7) n14 |
| SOL | +13.0 (13.6) n14 | +13.0 (10.6) n20 | +11.1 (15.3) n11 | -4.0 (10.9) n21 |
| XRP | -8.0 (13.6) n14 | -8.2 (10.5) n23 | +37.0 (8.3) n17 2se | +6.8 (10.8) n22 |
| BNB | +8.6 (25.1) n5 | +11.0 (15.4) n11 | +22.6 (16.6) n8 | +12.4 (13.0) n14 |
| DOGE | +8.5 (19.2) n8 | -4.6 (11.7) n19 | +10.8 (18.7) n8 | +1.0 (13.3) n15 |
All cells thin.

**D5. coin x ask band**

| coin | <0.47 | 0.47-0.50 | 0.50-0.53 | 0.53-0.56 | >=0.56 |
|---|---|---|---|---|---|
| BTC | +52.8 n1 | +8.8 (14.9) n12 | +16.1 (10.9) n19 | +22.2 (9.1) n22 2se | +7.8 (12.5) n15 |
| ETH | none | -10.6 (18.3) n8 | +27.5 (11.4) n14 2se | -1.0 (13.3) n15 | +19.4 (14.7) n9 |
| SOL | +14.2 (24.7) n5 | -5.5 (13.7) n14 | +4.1 (9.7) n27 | +23.6 (14.6) n9 | +14.8 (14.2) n11 |
| XRP | +54.3 n2 | +8.6 (11.1) n21 | -1.5 (8.6) n34 | +14.8 (13.4) n13 | +7.9 (21.4) n6 |
| BNB | none | +37.5 (14.1) n7 2se | +8.8 (13.1) n15 | -0.2 (14.5) n13 | +42.4 n3 |
| DOGE | +53.8 n2 | +2.0 (18.9) n8 | +1.3 (11.8) n19 | -1.2 (13.3) n15 | -8.1 (22.4) n6 |
All cells thin except XRP 0.50-0.53.

**D6. coin x volatility terciles (terciles cut per coin over all decision rows)**

| coin | rv1s60 low | rv1s60 mid | rv1s60 high | zV low | zV mid | zV high |
|---|---|---|---|---|---|---|
| BTC | +13.1 (8.8) n30 | +15.5 (11.2) n17 | +18.7 (9.7) n22 | +31.9 (8.8) n16 2se | +10.0 (10.0) n24 | +11.0 (9.0) n29 |
| ETH | +15.5 (13.5) n13 | +8.4 (11.8) n18 | +7.0 (12.7) n15 | -13.8 (13.0) n15 | +23.0 (12.5) n12 | +20.5 (10.3) n19 |
| SOL | +11.0 (11.0) n21 | +12.4 (9.3) n26 | -3.8 (11.7) n19 | -2.9 (15.0) n12 | +9.5 (8.5) n33 | +9.6 (10.8) n21 |
| XRP | +0.1 (9.3) n29 | +7.7 (10.8) n22 | +12.3 (9.9) n25 | +10.9 (10.4) n22 | +1.8 (8.4) n36 | +9.6 (12.1) n18 |
| BNB | +12.3 (12.0) n17 | +26.5 (13.5) n10 | +4.1 (15.8) n11 | -6.6 (16.2) n11 | +20.8 (11.7) n15 | +23.3 (12.9) n12 |
| DOGE | +15.0 (10.5) n21 | +3.3 (13.1) n16 | -21.9 (13.4) n13 | -7.3 (11.5) n20 | +13.0 (13.2) n14 | +3.0 (13.0) n16 |
Nearly all thin.

**D7. coin x r15m momentum vs the side taken**

| coin | against side | with side |
|---|---|---|
| BTC | +17.0 (6.2) n53 2se | +10.4 (12.5) n16 thin |
| ETH | +3.6 (8.6) n33 | +26.1 (11.8) n13 thin 2se |
| SOL | +9.4 (7.4) n42 | +0.0 (11.5) n20 thin |
| XRP | +2.3 (6.3) n63 | +23.3 (12.9) n12 thin |
| BNB | +11.5 (8.5) n33 | +27.6 (20.5) n5 thin |
| DOGE | -2.8 (8.0) n40 | +16.0 (17.2) n9 thin |

**D8. coin x size at the best ask**

| coin | <6 sh | 6-20 sh | 20-60 sh | 60+ sh |
|---|---|---|---|---|
| BTC | -5.2 (49.0) n2 | -1.9 (18.4) n8 | +1.6 (12.3) n18 | +26.0 (6.3) n41 2se |
| ETH | none | +30.3 (14.3) n7 | +6.8 (10.1) n25 | +5.4 (13.4) n14 |
| SOL | +4.6 (12.7) n16 | +1.4 (9.2) n30 | +17.2 (10.8) n19 | +39.8 n1 |
| XRP | +5.6 (12.9) n16 | +3.1 (8.8) n33 | +12.9 (9.5) n26 | -50.2 n1 |
| BNB | +5.5 (10.0) n26 | +28.1 (13.1) n10 | +52.8 n1 | +41.8 n1 |
| DOGE | +12.5 (10.5) n22 | -10.5 (15.4) n12 | -7.6 (14.3) n13 | +11.1 (32.2) n3 |

**D9. All coins, all versions, cap +3c (n=486): other factors**

| factor | cell | n | c/share | se | flags |
|---|---|---|---|---|---|
| version | v1.15 (old models, 10 Dec) | 59 | -17.3 | 6.2 | 2se |
| version | v1.16 | 74 | +8.8 | 5.7 | |
| version | v1.17 | 8 | -14.1 | 17.9 | thin |
| version | v1.18 | 13 | +10.1 | 14.0 | thin |
| version | v1.21 | 330 | +9.0 | 2.7 | 2se |
| voting model | S1-base slot | 391 | +5.8 | 2.5 | 2se |
| voting model | E2 (extra coins) | 88 | +6.8 | 5.3 | |
| voting model | M2 (v1.15 only) | 7 | -38.7 | 13.4 | thin, 2se |
| agreement | 3 of 3 | 448 | +6.6 | 2.3 | 2se |
| agreement | 2 of 3 | 22 | -7.7 | 10.6 | thin |
| agreement | 1 of 3 | 8 | -35.9 | 12.1 | thin, 2se |
| agreement | 0 of 3 | 8 | +14.4 | 18.3 | thin |
| E2 net edge | 0-2c | 106 | +12.2 | 4.6 | 2se |
| E2 net edge | 2-4c | 162 | +7.4 | 3.8 | |
| E2 net edge | 4-6c | 59 | +4.9 | 6.6 | |
| E2 net edge | 6c+ | 18 | +17.3 | 11.6 | thin |
| E2 net edge | no p2e in row | 141 | -3.4 | 4.2 | |
| r15m | against side | 359 | +3.0 | 2.6 | |
| r15m | with side | 121 | +11.2 | 4.4 | 2se |
| r60m | against side | 350 | +5.2 | 2.6 | |
| r60m | with side | 134 | +6.7 | 4.2 | |
| UTC block | 00-04 | 73 | -0.2 | 5.9 | |
| UTC block | 04-08 | 74 | -3.7 | 5.9 | |
| UTC block | 08-12 | 95 | +2.3 | 5.1 | |
| UTC block | 12-16 | 78 | +16.3 | 5.3 | 2se |
| UTC block | 16-20 | 70 | +7.2 | 6.0 | |
| UTC block | 20-24 | 96 | +9.5 | 4.8 | |
| day | 10 Dec | 132 | -3.1 | 4.3 | |
| day | 11 Dec | 114 | +8.4 | 4.6 | |
| day | 12 Dec | 113 | +7.5 | 4.6 | |
| day | 13 Dec | 125 | +9.8 | 4.3 | 2se |

### E. Live fills vs paper entry (same windows, live rule)

| coin | signals | ledger rows | filled/partial | not filled | error/blocked | mean paper ask | mean fill price | mean slip c | worst slip c |
|---|---|---|---|---|---|---|---|---|---|
| BTC | 10 | 10 | 10 | 0 | 0 | 0.520 | 0.517 | -0.30 | 0.0 |
| ETH | 6 | 6 | 6 | 0 | 0 | 0.520 | 0.515 | -0.50 | +1.0 |
| SOL | 23 | 23 | 21 | 2 | 0 | 0.497 | 0.499 | +0.20 | +3.0 |
| XRP | 25 | 20 | 16 | 2 | 2 | 0.494 | 0.497 | +0.29 | +3.0 |
| BNB | 8 | 8 | 8 | 0 | 0 | 0.506 | 0.513 | +0.64 | +5.0 |
| DOGE | 7 | 7 | 5 | 2 | 0 | 0.484 | 0.485 | +0.07 | +0.3 |
| ALL | 79 | 74 | 66 | 6 | 2 | 0.502 | 0.503 | +0.12 | +5.0 |

The ledger's best_ask_decision equals the paper ask in every filled window (difference 0.00c). Live fills re-scored at the real fill price: ALL -0.7c (se 6.2, n=66); BTC +27.1 (13.3) n10; ETH +14.9 (21.0) n6; SOL -7.3 (11.1) n21; XRP -31.2 (10.5) n16; BNB +23.5 (16.6) n8; DOGE +11.3 (25.6) n5. Paper P&L of filled windows -0.6c (n=66) vs not filled / not sent / error -12.1c (se 14.3, n=13). Book depth: in 24 of 79 live-rule signals less than $4 was on offer at or under the cap; walking the book for $4 inside the cap costs +0.06c on average.

### F. Could not be computed from these files
- HALT files, daily-cap, budget, "already traded this market", book-feed-not-healthy and restart blocks: the E2 decision rows carry only order.sent / order.why. The only non-sent reason present is "no intent" (5 XRP rows, 13 Dec). Ledger-side blocks present: 1 CUSUM edge-loss alarm, 1 vault stake-cap error. No decision rows are missing (390 of 390 windows per main coin), so restarts did not drop windows in this period; 16 rows are "skip: bars missing" (9 SOL) with no model output.
- The definition of take_m03 / take_m05 / take_ask_m05 is not in the files; they are scored as recorded booleans.
- Model chance for the old S1-base model (v1.15/v1.16) cannot be matched to the recorded cap, so the E2 net-edge band is "n/a" on those 10 Dec rows.
- Before 10 Dec: no decision files were in scope, so the ledger rows from 7-9 Dec are not analysed.

## Definitions

Data: newrule_paper/decisions_20261210..14.jsonl (2,100 rows, no duplicate coin+t0; dedup rule = keep the last row per coin+t0), newrule_paper/outcomes.jsonl (field "up": 1 = Up won), newrule_live/intents.csv. Period 10 Dec 00:00 to 14 Dec 01:15 UTC.

Fields found: order.side + order.cap = the live rule's decision (null when no voting model's best ask is at or under its cap); order.models = per-model {side, cap, best, ok, vote}; order.sent = handed to the live sender; order.why = reason when not sent. books[side].asks[0] = best ask and size about 4.5 s before the window opens (books.at). The rule text is "real-ask 3c": cap is roughly model chance - 3c - 1.75c (a worst-case fee allowance), rounded down to the cent. Voting model by version: v1.15 S1-base or M2; v1.16 S1-base; v1.17 onward the S1 slot runs the E2 model ("S1 as E2", chance = p2e); BNB/DOGE "E2 alone".

Paper trade (LIVE rule): every row with order.side set, entered at books[order.side].asks[0] price, whether or not sent. If ask > cap it would count as no fill: 0 such cases. 80 signals, 1 has no outcome yet, 79 scored.

Looser sets "cap +k c" (k=1,2,3): first voting model (order.models with vote not false) whose recorded best ask <= its cap + k cents; side = that model's side; entry = best ask of that side. "E2-model rows only" = rows whose rule text contains "S1 as E2" or "E2 alone". Uniform E2 sets: side2e, entered when p2e_side - ask - fee >= threshold, only rows that carry p2e (1,652). take_m03 / take_m05 / take_ask_m05: recorded booleans, side = field "side" (S1 model), entered at that side's real best ask.

P&L per share: win = 1 - ask - fee; loss = -ask - fee; fee = rate x ask x (1 - ask), rate 0.05 BTC, 0.01 other coins. Break-even win rate = mean(ask + fee). se = sample sd / sqrt(n). Dollars = sum of (4 / ask) x P&L per share, flat $4 stake (the bot's current stake; stake_by_edge sizing not applied). "thin" = n < 30. Window-clustered se = se of per-window mean P&L.

Factors: ask band on the entry ask; headroom = cap - ask in cents; E2 net edge = p2e (on the side taken) - ask - fee; agreement = how many of side, side2, side3 equal the side taken; zV and rv1s60 terciles cut per coin over all decision rows of that coin; r15m / r60m from feats, "with side" when the sign matches the side taken; UTC 4h block and Brisbane (UTC+10) 6h session from t0; day = UTC date of t0; ledger status = last intents.csv row for coin+t0; size at best ask = shares at the top ask level.

Slippage = intents fill_avg - paper best ask, FILLED and PARTIAL rows only.

All bands, cuts and the "cap +k" comparison were chosen on this same data (used data). Nothing here is a held-out result.

Script: <scratchpad>/paper/work_e2/e2_paper.py ; full output with every cell: <scratchpad>/paper/work_e2/e2_out.md

# E2: independent checker

Independent rebuild from the raw files (own script, stdlib only) reproduces the analyst's numbers almost exactly: 2,100 rows, no duplicate coin+t0, 80 live-rule signals, 79 scored, 0 with ask above cap. 9 claims CONFIRMED, 6 OVERSTATED, 0 WRONG. All bands and cuts here are chosen on used data (4 days, 10-14 Dec); nothing is held out.

Plain summary:
1. Live rule, all coins: -2.5c/share (se 5.7, n=79), win 38/79 = 48.1% vs break-even 50.6%. Not different from zero.
2. By coin (all thin, n<30): BTC +26.8 (se 13.4, n=10), BNB +24.1 (16.7, n=8), ETH +14.4 (20.7, n=6), SOL -6.2 (10.7, n=23), DOGE -6.8 (21.2, n=7), XRP -22.1 (9.3, n=25). Only XRP passes 2 se, and it is the worst of 6 coins picked after the fact (about 2.4 se; after correcting for 6 coins roughly p = 0.1).
3. The XRP loss is not purely an old-model effect: XRP Up on E2-model rows is 1 win in 8 (-37.2c, se 12.6), XRP Down on E2 rows is 5 of 8 (+12.9c, se 18.9). Still thin.
4. "Old models carry the loss" (E2-4) cannot be separated from "10 Dec was a bad day": every no-E2 row is on 10 Dec and every 10 Dec live signal is an old-model row. Same 23 trades.
5. Cap +3c on E2-model rows: +9.0c (se 2.6, n=345), window-clustered +9.2c (se 3.1, 190 windows). Confirmed, positive on each of 11, 12, 13 Dec (+9.8, +7.5, +9.8). But k=3 is the best of 4 tried, and 144 of 345 trades have top-ask size smaller than a $4 order needs, so the paper price is optimistic for those.
6. v1.15 on cap +3c: -17.3c (se 6.2) per trade, but window-clustered it is -12.3c (se 7.5, 30 windows) = 1.6 se. Not beyond 2 se once same-window trades are grouped.
7. Model-disagreement claim: the 1-of-3 cell is 8 trades, and 5 of the 8 are v1.21, not v1.15, so "mostly v1.15 rows" is incorrect.
8. Slippage: +0.12c mean on 66 filled or part-filled scored signals; 16 non-zero; worst +5c (BNB), best -4c (ETH). Confirmed.
9. Blocking reasons cannot be split for E2 in this period: only 5 "no intent" XRP rows, 1 CUSUM block, 1 vault error, 6 not filled.

Per-coin reading (used data): BTC and BNB support staying on; ETH has too few live-rule signals (6) to judge; SOL flat; DOGE flat with no support either way; XRP paper supports staying off for now but is not proven. Next tests: (a) score cap +0/+1/+2/+3c for the E2 model on reserve days with fill limited to top-ask size, pick highest Sharpe; (b) XRP Up vs XRP Down pre-registered on held-out days; (c) re-score 10 Dec with back-filled E2 chance to split day from model.

Key tables (c/share, se, wins/n, break-even):
Live rule by coin x E2-model: XRP old -39.7 (11.3, 1/9) | XRP E2 -12.2 (12.7, 6/16) | SOL old -24.4 (16.5, 2/8) | SOL E2 +3.4 (13.6, 8/15) | BTC old +45.1 (3/3) | BTC E2 +18.9 (18.8, 5/7) | ETH old -19.6 (1/3) | ETH E2 +48.4 (3/3) | BNB +24.1 (6/8) | DOGE -6.8 (3/7).
Live rule by day: 10 Dec -20.7 (9.6, n=23) | 11 Dec -6.7 (14.0, n=14) | 12 Dec +16.9 (10.7, n=21) | 13 Dec +0.8 (11.3, n=21).
Live rule ask band: <0.47 +4.4 (n=14) | 0.47-0.50 +18.6 (se 11.4, n=18) | 0.50-0.53 -13.0 (9.7, n=26) | 0.53-0.56 -16.9 (12.4, n=16) | >=0.56 +3.0 (n=5). None beyond 2 se.
Live rule side: Down +5.8 (8.1, n=39) | Up -10.6 (7.9, n=40).
Live rule UTC 6h: 00-06 +18.1 (n=15) | 06-12 -4.4 (n=26) | 12-18 +10.1 (n=13) | 18-24 -19.3 (se 9.6, n=25).
Cap +k, E2 rows: +0 +5.0 (6.8, n=56) | +1 +10.1 (4.6, n=114) | +2 +6.2 (3.4, n=210) | +3 +9.0 (2.6, n=345). By cents over cap: 0 +5.0 | 1 +15.0 (6.2, n=58) | 2 +1.6 (5.1, n=96) | 3 +13.2 (4.1, n=135): not monotone.
Cap +3 E2 rows by coin: BTC +15.5 (5.6, n=69) | BNB +13.6 (7.8, n=38) | ETH +10.0 (7.1, n=46) | SOL +7.3 (6.0, n=66) | XRP +6.3 (5.7, n=76) | DOGE +1.7 (7.2, n=50).
Cap +3 E2 rows coin x side: BNB Up +34.0 (9.1, n=15) / Down +0.4 (10.8, n=23); BTC Up +12.3 (n=44) / Down +21.1 (8.6, n=25); DOGE Up +7.6 / Down -4.2 (n=25 each); ETH Up +16.9 (n=20) / Down +4.6 (n=26); SOL Up +14.5 (7.6, n=39) / Down -3.1 (9.7, n=27); XRP Up +5.2 (n=32) / Down +7.1 (n=44).
E2 net edge >= 0 (p2e side): +4.3 (se 2.0, n=595), window-clustered +3.5 (se 2.6, 244 windows) = not beyond 2 se clustered.
take_m03 +5.2 (2.8, n=292, be 60.8%); take_m05 +8.4 (4.7, n=90); take_ask_m05 -2.1 (8.5, n=35).

Definitions used: paper trade = row with order.side set, entered at books[order.side].asks[0] price (book stamped 3.6-4.7 s before open, never after), scored against outcomes.jsonl "up"; fee = rate x ask x (1-ask), 0.05 BTC, 0.01 others; dedup = last row per coin+t0 (no duplicates exist); se = sample sd / sqrt(n); dollars = 4/ask x P&L per share; cap +k = first voting model (vote not false) with recorded best <= cap + k cents; E2-model rows = rule text contains "S1 as E2" or "E2 alone".

Scripts: <scratchpad>/paper/check_E2/chk.py and <scratchpad>/paper/check_E2/chk2.py ; full output: <scratchpad>/paper/check_E2/out.txt

| claim | verdict | checker's numbers | note |
|---|---|---|---|
| E2-1 | CONFIRMED | n=79, -2.5c, se 5.7, win 38/79=48.1%, break-even 50.6%; window-clustered -2.2c se 6.0 (63 windows) | Exact match. |
| E2-2 | OVERSTATED | XRP n=25, -22.1c, se 9.3, win 7/25=28% | Numbers match. It is 2.4 se but the worst of 6 coins chosen after the fact (about p=0.1 after correcting), thin, and 9 of 25 are 10 Dec old-model rows (-39.7c); E2-model XRP rows are -12.2c se 12.7 n=16, under 1 se. Analyst did flag thin. |
| E2-3 | OVERSTATED | XRP Up n=14, -35.4c, se 9.7, 2 wins; E2-model rows only: XRP Up 1/8 (-37.2c, se 12.6), XRP Down 5/8 (+12.9c, se 18.9) | Numbers match; worst of 11 coin-by-side cells, n=14. On cap +3c E2 rows XRP Up is +5.2c (n=32), so not stable. Worth a pre-registered held-out test, not a finding. |
| E2-4 | OVERSTATED | n=23, -20.7c, se 9.6, win 7/23 | Numbers match (2.2 se). But the 23 old-model rows are exactly the 23 live signals of 10 Dec: model and day are fully confounded, so 'old models carry the loss' cannot be told apart from 'one bad day'. v1.16 alone is -10.0c se 13.8 (n=14); only v1.15 (-37.4c, n=9) is strong. |
| E2-5 | CONFIRMED | n=56, +5.0c, se 6.8, win 31/56=55.4%, be 50.4% | Exact match; not significant. |
| E2-6 | CONFIRMED | n=345, +9.0c, se 2.6, win 212/345=61.4%, be 52.5%; clustered +9.2c se 3.1, 190 windows; by day 11 Dec +9.8, 12 Dec +7.5, 13 Dec +9.8 | Exact match. Caveats: k=3 is the best of 4 tried on the same data; by cents over cap it is not monotone (0: +5.0, 1: +15.0, 2: +1.6, 3: +13.2); 144 of 345 trades have top-ask size below the shares a $4 order needs, so best-ask entry is optimistic there. |
| E2-7 | CONFIRMED | BTC n=69, +15.5c, se 5.6, win 48/69=69.6%, be 54.1% | Match, 2.8 se; best of 6 coins (roughly p=0.03 after correction). 12 Dec is -7.9c (n=22), so one of three days is negative. |
| E2-8 | OVERSTATED | XRP above cap n=60, +11.2c, se 6.3 (1.8 se); inside cap n=16, -12.2c, se 12.7 | Numbers match, but +11.2c is under 2 se and the gap between the two (23.4c, se about 14.2) is 1.65 se. 'The margin does not select XRP winners' is a lead, not a finding. |
| E2-9 | CONFIRMED | BNB live n=8, +24.1c, se 16.7, 6/8; cap +3c n=38, +13.6c, se 7.8 | Match; both under 2 se, live cell thin, as the analyst said. 26 of 38 BNB cap +3c signals have under 6 shares at the top ask. |
| E2-10 | CONFIRMED | DOGE cap +3c n=50, +1.7c, se 7.2; live n=7, -6.8c, se 21.2; E2 edge>=0 n=86, -1.4c, se 5.5 | Match. Weakest coin on E2-model rows; on the all-version cap +3c set XRP is lower (+0.2c, n=104). |
| E2-11 | CONFIRMED | 66 scored filled/part-filled signals, mean +0.12c; worst +5c (BNB 1797200100), best -4c (ETH); 16 non-zero; ledger side matches paper side in all | Match. 80 signals: 56 FILLED, 11 PARTIAL (one FILLED is the unscored signal), 6 NOT_FILLED, 5 no ledger row, 1 ERROR, 1 BLOCKED. |
| E2-12 | CONFIRMED | not filled/sent/errored n=13, -12.1c, se 14.3; filled n=66, -0.6c, se 6.2 | Match; thin, difference under 1 se, so 'not better' holds only as 'no evidence of better'. |
| E2-13 | OVERSTATED | v1.15 cap +3c n=59, -17.3c, se 6.2 per trade; window-clustered -12.3c, se 7.5 over 30 windows (1.6 se) | Per-trade numbers match, but the 59 trades sit in 30 windows on a single ~10-hour stretch of 10 Dec; grouped by window it is not beyond 2 se. Model and day are confounded here too. |
| E2-14 | OVERSTATED | 3 of 3 +6.6c (se 2.3, n=448); 2 of 3 -7.7c (se 10.6, n=22); 1 of 3 -35.9c (se 12.1, n=8); 0 of 3 +14.4c (se 18.3, n=8) | Numbers match, but n=8, the 2-of-3 cell is under 1 se, the 0-of-3 cell is positive (not monotone), and the needs_change note 'mostly v1.15 rows' is incorrect: 5 of the 8 one-of-three trades are v1.21 (0 wins in 5), 2 are v1.15. |
| E2-15 | CONFIRMED | take_m03 n=292, +5.2c, se 2.8, win 193/292=66.1%, be 60.8%; clustered +4.5c se 3.7 (136 windows) | Match; 1.9 se per trade, 1.2 se clustered. |

## Construction problems and limits

No look-ahead, double counting, or join errors found. Checks done: (1) 2,100 rows, no duplicate coin+t0; outcomes.jsonl has no conflicting duplicates; outcome agrees with the ledger's outcome_up in 125 of 125 overlapping rows. (2) Every book snapshot is stamped 3.59-4.68 s before the window opens; order.models[].best equals books[side].asks[0] in every row. (3) Cap handling: 0 live signals with ask above cap; cap = floor(p2e_side - 4.75c) in 1,643 of 1,652 E2 rows (9 rows have a lower cap by 1-10c, unexplained, harmless). (4) Fee formula as specified.

Problems and limits to state alongside the results:
a) Fill size. Paper entry is the best ask regardless of size. On the cap +3c E2 set, 144 of 345 trades have fewer shares at the top ask than a $4 order needs (26 of 38 for BNB), so the true average entry would be higher. The +9.0c is an upper bound until re-scored walking the book. Live slippage (+0.12c) was measured only on inside-cap orders with a limit, and 6 of 79 did not fill at all.
b) Standard errors. Per-trade se treats coins in the same window as independent. Window-clustered se is larger: v1.15 cap +3c falls from 2.8 se to 1.6 se; E2 edge>=0 falls from 2.2 se to 1.3 se; take_m03 from 1.9 to 1.2. The headline cap +3c E2 result survives clustering (3.0 se).
c) Confounding of version and day. All rows without an E2 chance are on 10 Dec, and all 10 Dec rows are old-model rows. Claims E2-4 and E2-13 and the 'old models' needs_change item cannot separate model from day.
d) Multiple comparisons. Roughly 100+ cells were looked at; the highlighted ones (XRP, XRP Up, XRP 0.50-0.53, BTC, 1-of-3 agreement, SOL/DOGE high rv1s60, ETH low zV, BTC top-size >= 60) are picked extremes. k=3 for the cap is the best of four.
e) Small differences from the analyst that do not change any verdict: r15m split is 64/15 in my count vs 63/14 (2 rows have r15m exactly 0; tie rule differs); BTC top-ask size under 60 shares is +0.1c in mine vs +0.6c; slippage n is 67 if the one unscored signal is included.
f) Blocking reasons really cannot be split from these files for 10-14 Dec (only 5 'no intent' XRP rows on 13 Dec, 1 CUSUM block, 1 vault error). The ledger's daily-loss-stop and buy-cap blocks all fall on 8-9 Dec, before the decision files start, so they are outside the paper period.
g) Not recomputed by me: zV / rv1s60 tercile cells and Brisbane-session cells in the needs_change list (SOL, DOGE, ETH volatility items). Treat those as unchecked.
