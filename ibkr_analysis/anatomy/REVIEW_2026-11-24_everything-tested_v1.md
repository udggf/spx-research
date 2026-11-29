# SPY project: everything tested so far (review copy for the owner, 24 Nov 2026, 17:39 AEST)

Written for reading at home. It covers today's work in full and the earlier days (21 to 23 Nov) in short. Every number comes from
the project log (`SPEC_2026-11-21_trade-anatomy-v1.md`) or the result section of the named file. Figures are back-test arithmetic,
not advice; any money use is your decision.

## 1. The short answer

| Group | What is in it |
|---|---|
| **Confirmed (2)** | **Dip-buy in an uptrend** (Playbook B) and **overnight in an uptrend** (G3). Both are SPY shares, held overnight or for a few days, only while SPY is above its 200-day average. |
| **Positive in both periods, not proven (4)** | Weak close in an uptrend; the day before a Fed decision; volatility-spike bounce; dip-buy below the 200-day average. Too few trades, or not strong enough once the number of tries is allowed for. |
| **Worked once, then faded (4)** | Turn of the month; late-day fade held overnight (Playbook E); the published intraday trend rule; the close-drift model. |
| **Failed** | Every other intraday share rule; every option test at one-contract size, bought or sold; every model that tried to predict direction; most calendar rules. |

Two things to know before commenting:

- **SPY is below its 200-day average right now** (since the 19-20 Nov drop, by the paper tracker). Both confirmed rules are flat until it is back above. Nothing we tested works below the average.
- **No untouched price history is left.** Both sealed periods were opened today. From here a new idea can only be confirmed on paper, going forward.

## 2. How a rule was judged today

- **Written down first.** Each rule and its reason were fixed in a file before it was run. Nothing was tuned afterwards.
- **Two periods.** Test on 2016-23. Then one look at 2024 to mid-2026 without changes.
- **Pass on the test period:** at least 30 trades; average per trade above zero, and still above zero at the low end of its likely range ("the bound"); above zero without its 2 best trades; two-thirds of years positive.
- **FOUND:** passes the test, is still above zero after allowing for every rule tried that day, and the later period is also clear of zero.
- **Costs:** shares $0.009 a share for the round trip, plus $0.01 a share slippage on each market order; options at real bid and ask with $0.70 a contract.

## 3. The two confirmed rules

### 3a. Dip-buy in an uptrend (Playbook B, owned by the other session)

**Rule.** At the close: the 2-day RSI of today plus yesterday adds to less than 35, and SPY is above its 200-day average. Buy at the close. Sell at the close of the first day SPY is back above its 5-day average. No stop.

| Period | Trades | Winners | Per trade | Note |
|---|---|---|---|---|
| 2016-23 (design) | 67 | 73% then 71% | +0.23% (2016-19), +0.52% (2020-23) | In the market 11% of days |
| 2024-25 (sealed, opened once) | 16 | 75% | +0.88% | +0.68% without the 2 best |
| Nov 2025 - Jul 2026 (sealed, opened once) | 8 | 75% | +0.55% | +0.34% without the 2 best |
| Paper catch-up, 10 Jul - 23 Nov 2026 | 5 | 4 of 5 | +0.68% | Last trade -1.4% in the 19-20 Nov drop |

- **Alone it earned** +3.1% a year in 2016-23 and +7.5% a year since 2024, with a largest drop of 11% and 3%.
- **On other funds** (other session, today): QQQ +0.26% then +1.03% a trade; DIA +0.53% then +0.20%; IWM -0.01% then +0.11%. It holds for large-company funds, not small companies.
- **Weak points.** About nine trades a year. In 2016-23 it beat SPY's ordinary drift only modestly (about +0.08% to +0.29% a trade over drift); the two later periods carried it. On 22 Nov the same family of book rules, judged against drift, did not pass.
- **Open work (other session):** B with multi-day calls instead of shares. No result yet.

### 3b. Overnight in an uptrend (G3, found today)

**Rule.** Whenever SPY closes above its 200-day average: buy at the close, sell at the next 09:30 open. Every such night.

| Period | Nights | Winners | Per night | Total |
|---|---|---|---|---|
| 2016-23 | 1,616 | 56.6% | +0.038% | +82% |
| 2024 - mid-2026 | 576 | 60.9% | +0.061% | +41% |
| Paper catch-up, 10 Jul - 19 Nov 2026 | 93 | 59% | +0.064% | +6.0% |

- **Same rule on other funds** (check only, no dividends counted): QQQ +0.055% then +0.122% a night; IWM +0.057% then +0.105%; DIA +0.041% then +0.021% (the last not clear of zero).
- **It needs the uptrend.** Nights below the 200-day average earned -0.005% a night and include a -10.5% night.
- **Weak points.** It earns less than simply holding SPY. It depends on getting the closing and opening auction prices: every extra 0.01% of cost per round trip takes about a quarter of the 2016-23 edge. It trades about 200 nights a year.
- **An observation, found after the fact:** nights after SPY closed near its low earned about 2.5 times an ordinary uptrend night (+0.094% then +0.178%). Not a registered rule.

### 3c. The two together (arithmetic, one account, never more than fully invested in SPY)

| | 2016-23, a year | 2024 - mid-2026, a year | Largest drop | Time in the market |
|---|---|---|---|---|
| Overnight alone | +7.8% | +14.5% | 17% / 9% | 40-45% |
| Dip-buy alone | +3.1% | +7.5% | 11% / 3% | about 10% |
| Both together | +9.5% | +15.3% | 19% / 10% | about half |
| Holding SPY | +13.4% | +21.7% | 34% / 20% | all |

The dip-buy rule's nights are nights the overnight rule already holds, so in one account it adds only its day sessions.

## 4. Positive in both periods, not proven

| Rule | 2016-23 | 2024-26 | Why it is not counted |
|---|---|---|---|
| **Weak close in an uptrend** (J1): at 15:50 the price is in the bottom fifth of the day's range; buy the close, sell the next close | +0.112% a trade, 251 trades, 6 of 8 years | +0.279%, 88 trades | Not above zero once 15 tries are allowed for. Most of it is the night the overnight rule already holds. Drops to +0.015% if the signal waits for the finished daily bar. |
| **Before the Fed** (I3): buy the close before a scheduled decision, sell at 13:55 on the day | +0.18% a meeting, 63 | +0.12%, 20 | Eight trades a year; 5 of 8 years positive (6 needed). A 22 Nov version gave the same picture (+0.42% a meeting, not significant). |
| **Volatility-spike bounce** (G2): VIX 20% above its 10-day average, in an uptrend; buy, sell above the 5-day average | +0.31% a trade, 40 | +0.47%, 21 | Low end of the range below zero in 2016-23. Half its entries are days the dip-buy rule already trades. |
| **Dip-buy below the 200-day average** (F2): the dip-buy trigger when SPY is below the average | +0.53% a trade, 33 | 5 of 5 winners, +15.2% total | One -10.8% trade (March 2020) puts the low end below zero. Only 5 later trades. |

## 5. Worked once, then faded

| Rule | First period | Later | Status |
|---|---|---|---|
| **Turn of the month** (G1): last trading day to the 3rd day of the new month | +0.36% a trade, 95 trades (pass) | +0.03%, 30 trades | Not confirmed. Two other versions on 22 Nov also fell short. |
| **Late-day fade held overnight** (Playbook E): fade an unusual last-10-minute move from the close to the next open | 2016-19 about zero; 2020-23 +0.34% a trade | 2024-25 +0.15% (marginal); Nov 2025 - Jul 2026 -0.10% (fail) | Failed the second sealed period. Its profit came from a few crisis nights (Brexit, March 2020). |
| **Published intraday trend rule** (H1): stay with a day that leaves its normal range, leave when it falls back to VWAP | +5.1% a year, 5 of 8 years | +1.5% a year | Fails. Nearly gone since the paper came out. |
| **Close-drift model** (CD): a model picks days for a move into the close | +9.6 basis points on signal days, 8 of 8 years | 2024-25: same direction, half the size, not clear of zero | Failed on the sealed data. Final. |

## 6. Today's playbook search: all 17 rules

"Per trade" is after costs. Batches F to K are in files named `PREREG_2026-11-24_playbook-<letter>-...md`.

| # | Rule | Situation | 2016-23 per trade (trades) | 2024-26 per trade (trades) | Verdict |
|---|---|---|---|---|---|
| F1 | Rally fade, short | Below the 200-day average | +0.81% (25) | both later trades lost | Fail: too few trades |
| F2 | Dip-buy below the average | Below the 200-day average | +0.53% (33) | +3.0% (5) | Not proven (section 4) |
| F3 | Follow a strong morning to 15:55 | Below the average, intraday | -0.01% (163) | +0.18% (22) | Fail |
| G1 | Turn of the month | Calendar | +0.36% (95) | +0.03% (30) | Faded (section 5) |
| G2 | Volatility-spike bounce | Fear spike in an uptrend | +0.31% (40) | +0.47% (21) | Not proven (section 4) |
| **G3** | **Overnight in an uptrend** | Quiet uptrend | **+0.038% (1,616)** | **+0.061% (576)** | **FOUND** |
| H1 | Published intraday trend rule | Trend days | +0.033% a traded day (1,198 days) | +0.010% (381) | Fail |
| H2 | Overnight below the average | Below the 200-day average | -0.005% (395) | +0.007% (54) | Fail |
| I1 | Follow the day into the last half-hour, every day | The close | +0.003% (2,003) | -0.028% (625) | Fail; negative since 2024 |
| I2 | Same, only after a 1% move | The close on big days | 0.000% (467) | -0.020% (132) | Fail |
| I3 | Before the Fed | Event | +0.18% (63) | +0.12% (20) | Not proven (section 4) |
| I4 | Buy a gap-down open in an uptrend, sell the close | Weak open | -0.01% (159) | -0.03% (55) | Fail |
| I5 | Gold (GLD) overnight above its own 200-day average | Another market | +0.013% (1,142) | +0.141% (504) | Fail on the first period |
| J1 | Weak close in an uptrend, close to next close | One-day dip | +0.112% (251) | +0.279% (88) | Near miss (section 4) |
| J2 | Same signal, next day session only | One-day dip, intraday | +0.015% (251) | +0.100% (88) | Fail |
| K1 | Sell a same-day option butterfly on quiet uptrend days | Quiet days, options | -$9.91 a trade (529) | no data | Fail |
| K2 | Same, every expiry day | Options | -$10.93 a trade (1,196) | no data | Fail |

Not run: K3, the overnight version of option selling. The published overnight premium is about $2.50 to $4 on a one-day pair of
options and the trade costs $11 to $13, so I recommended dropping it. It needs about $1 of data if you want to see it.

**Disclosure.** Turn of the month and the Fed rule had already been tried in other forms on 22 Nov, with the same outcome. I did not
have that in view when I wrote today's versions down.

## 7. Today's option-model work (before the playbook search)

| Test | What it asked | Result |
|---|---|---|
| Model chooses the option trade, every 30 minutes (L5-O v1) | Can a model pick which option to buy and when? | No edge: -3.05% of the money at risk a trade over 3,577 trades. Before costs about break-even; the loss is the cost, about $3.70 a contract round trip. |
| Hold to the close (your voice note) | What did holding a with-trend option to 15:55 earn? | +6.2% before costs, -1.1% after, 4 of 8 years. Typical trade -52%; 19% at least doubled. |
| Trade-length table | How long trades lasted, entry times, outcomes | Built for 5,638 single-option trades (`L5O_single_option_trades_readable_v1.csv`). |
| Every-minute version (v3) | The same choice every minute with all 970 inputs | Paused on your word at 160 of 208 trade types, none passing. Still paused on the training server. |
| Optimisation study (OPT-1) | Which indicator works at which timeframe? | No real improvement. The original 69 inputs were best. 15 minutes was the best timeframe for most indicators; Bollinger bands worked at all timeframes; candle patterns were weakest alone; time of day did not matter. |
| "Hold while it runs" model (v4) | Can a model decide when to exit? | No edge: -1.72% a trade over 3,415 trades. Its exit was no better than a fixed 120 minutes or 15:55. |
| Follow-up digging | Where is the good part? | The best tenth of call moments made +20-25% after costs, but from a handful of days. Out-of-the-money strikes lost even on signal days. A "big move" model lifts the big-day rate from 15% to 25%, not enough for out-of-the-money options. |
| Close-drift signal on the sealed 2024-25 data | Does the best lead hold on unseen data? | Fail (section 5). |

## 8. The other session today (its results; I have not re-run them)

| Work | Result |
|---|---|
| Playbooks B and E on the sealed 2024-25 data | B pass (16 trades, +0.88%). E marginal (+0.15%). High-VIX version of E not supported. |
| The same on the second sealed period (Nov 2025 - Jul 2026) | B pass (8 trades, +0.55%). E fail. |
| Paper tracking | Running daily on the training server with no AI: B, the overnight rule, and the overnight rule on QQQ and IWM as watch lines. |
| B on QQQ, IWM, DIA | QQQ and DIA positive in both periods; IWM not. |
| E with out-of-the-money options in high VIX | Fails the money test: the profit is a few 2020 nights. |
| E weekend version | Its check at VIX 20-25 failed (6 of 6 lost). |
| B with multi-day calls | Written down; no result in the files yet. |
| "Crisis Friday" option study | Written down; data were downloading; no result in the files yet. |

## 9. Earlier days, in short (21 to 23 Nov)

| When | Work | Result |
|---|---|---|
| 21-22 Nov | Layers 0 to 9 of the trade anatomy (regime, levels, candles, volume, setup, trigger, instrument, size, exit, review) | Built and frozen as measurement layers: each identifies what it claims. None is a money result on its own. |
| 22 Nov | Your reversal rule as a costed trade, in shares and with real same-day options | Identifies reversals (pass) but fails as a trade after costs; options did no better than shares. |
| 22 Nov | Engulfing candles; 5 methods from research papers; 9 Connors book rules; 4 Chan setups; 8 calendar, VIX and Davey rules | All fail. The Connors rules reproduce the book's win rates but earn about what SPY earns on an average day. |
| 22 Nov | First large search of intraday setups (57 setups, 72 indicators) | 0 finalists. Intraday 15-minute and 1-hour share setups, flat by the close, do not survive costs. |
| 22 Nov | 24 structural rules (trend, calendar, events, volatility) | 0 of 24 pass. Closest: the late-day fade overnight, which became Playbook E. |
| 22 Nov | Six playbooks through the nine layers (A to F) | 0 of 6 pass. The regime filter mostly removed edge on later data. |
| 22 Nov | Playbooks B and E on their own | B's base rule kept as a candidate. E depended on a few crisis nights. |
| 22-23 Nov | Minute-by-minute model on all layers (Stage 2) | Fail on all three tests. |
| 23 Nov | Direction models at fixed times (Stage 3), with option order flow added | Out-of-sample accuracy score 0.53 to 0.55. Order flow adds a little, into the close only. Your bar is 0.60, so no money test was run. |
| 23 Nov | Strategy menu; dealer-gamma close model; straddle model; clean-inputs model; stand-aside gate | None reaches 0.60. Direction with free data tops out near 0.55. |
| 23 Nov | Model chooses the strategy in shares (92 versions) | 0 of 92 reach 0.60. Its favourite choice was "long SPY for 3-5 days", no better than holding SPY. |

## 10. What the whole body of work says

1. **Where the edge is:** SPY shares held overnight or for a few days, in an uptrend. That is both confirmed rules and most of the near misses.
2. **Where it is not:** intraday direction. Simple rules, book rules, published rules and models all end at or below zero after costs.
3. **Options at one-contract size lose to costs both ways.** Buying costs about $3.70 a contract round trip; selling a four-leg structure costs $11 to $13.
4. **Calendar effects are weak** and usually fade on the later period.
5. **Below the 200-day average nothing works yet**, and there have been too few such days since 2024 to check anything. SPY is there now, so new evidence will build.
6. **The later period was often stronger than 2016-23** for the overnight and dip rules. That is encouraging but is not proof it continues.

## 11. Choices for what to refine next (for your comments)

| Option | What it would involve | My view |
|---|---|---|
| **A. Make the overnight rule practical** | Measure real auction fills and costs; compare SPY, QQQ and IWM; decide the instrument; watch the "after a weak close" nights on paper | Recommended. It is the only rule found today, and it lives or dies on cost. |
| **B. Get more out of the dip-buy rule** | Use it on QQQ and DIA as well for more trades; finish the multi-day calls study (other session) | Recommended, with the other session. |
| **C. Let the four unproven rules earn their place on paper** | Add them to the daily tracker; review after enough new trades (the weak-close rule trades about 35 times a year, the others 8 to 10) | Worth doing; costs nothing to run. |
| **D. Markets below the 200-day average** | SPY is there now. Track the dip-buy-below-the-average rule on paper; no back-test can settle it | Paper only. |
| **E. More intraday or option ideas** | New data or a new kind of idea would be needed | Not recommended on the evidence above. |

Still waiting on you: the paused every-minute run on the training server (end it or continue it).

## 12. Where the files are

Folder `D:\0dte\ibkr_analysis\anatomy`.

- Running log: `SPEC_2026-11-21_trade-anatomy-v1.md`
- Today's playbook batches: `PREREG_2026-11-24_playbook-F-below-200-day_v1.md`, `...-G-three-situations_v1.md`, `...-H-intraday-momentum_v1.md`, `...-I-close-fed-gap-gold_v1.md`, `...-J-weak-close_v1.md`, `...-K-selling-option-premium_v1.md`; each has its RESULT section; trade lists in `playbook_<letter>_out_v1\`
- The two rules together: `diag_playbook_B_plus_G3_combined_v1.py`
- Coverage map of situations: `diag_playbook_coverage_v1.py`
- Option-model work: `PREREG_STAGE5_L5O_options-model-chooses_v1.md`, `PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md`, `PREREG_STAGE5_L5O_v4_hold-while-it-runs.md`, `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`
- Playbooks B and E on the sealed data: `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md`
- Paper tracker (training server): `~/fwdB/out/paper_B_trades.csv`, `paper_G3_trades.csv`, `paper_B_summary.json`
