# Check of Antigravity's exit-model v2 hand-back (Dip-buy calls v2.0, sales at any minute)

Written 25 Nov 2026, 15:35 AEST, by the Claude session that ran the crypto red-team and the 0DTE price map (not the session that
wrote the brief). Read-only: nothing of Antigravity's or of the dip-buy session was edited. Script `claude_check_ag_exit_v2.py`,
output `claude_check_ag_exit_v2.out`. Checked: `AG_REPORT_2026-11-25_exit-model_v2.md`, `ag_exit_model_v2.py`,
`ag_exit_trades_v2.csv`, `ag_exit_summary_v2.json`, `PREREG_2026-11-25_antigravity-exit-model_v2.md`.

## Verdict: the report stands. Keep the simple exits.

## What was checked, and the result

| Check | Result |
|---|---|
| Every reported sale (85 trades x baseline and 3 models = 340 sales) looked up in the raw quote file: the bid, the day, the minute, the return | 340 of 340 match; none on the entry day, none after the last allowed day |
| Fill timing: each sale during the day is at the first positive bid at least one minute after its 5-minute decision bar, with a positive bid at the decision bar | 0 problems |
| Headline table rebuilt from the per-trade file (winners, mean, money a year in each half, without the 2 best, 1 minute late, minutes held; A, B, C alone) | every figure reproduces |
| The profit + give-back rule (F3) written again from the brief, with its own leave-one-year-out choice of settings | 85 of 85 trades identical to Antigravity's; same settings picked in every year |
| Placebo (shuffled holding times) with other random numbers, 2,000 runs | F1 beats 31% (AG 38%), F2 18% (19%), F3 75% (76%): none near the 98.3% needed |
| Code read for look-ahead: inputs at bar T use SPY bars and quotes through T only; running highs are highs so far; settings fitted on the nine training years | none found |
| Step 0.4 figures and the named trades (30 Sep 2021, 23 Mar 2020, 2 Oct 2019, 19 Jul 2021, 12 Jun 2020, 19 Dec 2024) | match |

## What the report does not say, and should be read with it

1. **F1 and F2 are clearly worse; F3 is a wash, not a proven loser.** Model minus the simple exits on the same 39 A+B trades, paired,
   money a year at 10% sizing:

   | Model | Difference a year | 90% range (trade bootstrap) | Trades better / worse | Years better / worse |
   |---|---|---|---|---|
   | F1 optimal stopping | -9.70 | -20.65 to +0.96 | 16 / 21 | 4 / 6 |
   | F2 logistic | -10.07 | -19.57 to -0.64 | 15 / 24 | 3 / 7 |
   | F3 profit + give-back | -3.19 | -9.66 to +2.85 | 11 / 10 | 2 / 6 |

   F3 changed 21 trades and improved 11 of them; its shortfall is three trades (23 Mar 2020, 2 Oct 2019, 19 Jul 2021) where it sold a
   call that went on to +296% to +414%. That is the cost of any profit-taking rule on this book: the few very large winners carry it.
2. **With hindsight the F3 idea is still nothing.** Choosing the two thresholds on all 39 trades at once (no held-out year), the 16
   settings give +14.0 to +17.3 a year against the baseline's +16.29; one of 16 is above the baseline in both halves, by +0.7 and
   +0.06. So there is no setting that was missed.
3. **"74% of trades were up 50% or more at some minute" is hindsight.** The best bid is known only afterwards. F3 is the test of
   whether it can be caught, and it cannot be caught without giving up the large winners.
4. **One sentence is too wide.** "Filling 1 minute later changed returns by less than 0.2% a year" is true of F3 (-0.19). F1 and F2
   moved by +0.33 and +0.54 (later was better, which is noise).
5. **Second look at the same 85 trades today** (v1 at 13:42 on closing bids, v2 at 15:22 on minute quotes). The v2 plan was written
   before the v2 fit, but not blind to these trades. For a "nothing found" result that does not matter.
6. Small: the plan calls the ridge penalty of 200 "strong"; against about 30,000 rows it is weak. No effect on the verdict.

## Not checked

- The entry list, the baseline exit days and the last allowed days come from `build_real` / `base_k` (the dip-buy session's code, run
  by `exec`); they were taken as given.
- Selling half on a spike and holding half (not one of the three families; the brief forbids a fourth idea after results).
