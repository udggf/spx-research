# Handover for the notebook: how to read this record, what it found, and where to look for what was missed

Written 2 December 2026 by Claude (the AI that ran most of the tests), for a reader who has not seen any of this before. Read this file first. It is a guide to the other files, not a result in itself: where it states a number, the cycle log (`01_CYCLE_LOG`) is the authority.

## 1. What the project is

One person (called "the owner" in every file) wants a consistent short-dated option strategy on SPY or SPX.

- **Goal:** turn US$5,000 into US$50,000 in a year (ten times).
- **Limits he set:** SPY / SPX options; an account of about $5,000; long options and defined-risk trades only; no margin; no naked short options; no standing share position; same-day ("0DTE") or next-day ("1DTE") trades preferred. Later he also ruled out option selling as a strategy.
- **Method:** test one idea at a time, with the pass / fail rule written before the result exists. A failed idea is closed and a new one is named. The search is still open.

## 2. Who wrote what

- **Claude:** most designs, scripts and results. Numbered cycles (cycle 0 to cycle 44) are Claude's.
- **Antigravity:** a second AI agent working in parallel. Its cycles are numbered with an A (A1 to A17), and its files start with `ag_`. Each agent audited the other's work.
- **Independent reviewers:** fresh AI reviewers given only the code and the design. Their reports are quoted in the log as "review" or "audit".
- **The owner:** decisions, approvals of small data purchases, and his own trading ideas. His words are quoted in the log with the time.

Times are Australian Eastern Standard Time unless a line says otherwise.

## 3. How to read a verdict

- **Pre-registration ("prereg"):** the design, the data and the pass / fail rule, written (and from 2 December, committed to version control) before the result. Files named `PREREG_...` and the "design" sections of the log.
- **PASS:** met the rule written first, on data the idea had not been fitted to.
- **LEAD:** positive but not proven; kept for more evidence.
- **FORWARD PAPER:** recorded on new days without money, because no untouched history is left to test it on.
- **FAIL / CLOSED:** did not meet its rule; not to be re-tested in that form.
- **Measurement:** a description with no pass / fail claim.
- **Sealed data:** a period nobody may read until one pre-registered final test. SPY 1-minute bars for May to November 2026 are still sealed. Other sealed sets were opened once and are spent.
- **Pricing rules for options:** buy at the ask, sell at the bid; a missing or zero bid counts as $0; commission is charged; trades that cannot be priced are counted, never dropped silently.
- **The yardstick for intraday tests:** the signed SPY move in cents at a $680 share price. About 5.7 cents over 15 minutes is the cost wall for an at-the-money option; 12 cents was the goal.
- **The scoreboard:** trades a year x (average result / its swing) squared. It measures how much an edge can grow an account. Ten times a year needs about 4.6 in total. The one surviving lead scores about 0.9 to 1.3.
- **t:** how many standard errors the average is from zero. "Day-clustered" means trades on the same day are counted as one piece of evidence.

## 4. The record in phases

| When (2026) | What happened | Where to read it |
|---|---|---|
| 18-20 Nov | An earlier "two-tier" project: many small pre-registered ideas on SPY | `14_TWO_TIER` |
| 21-24 Nov | "Trade anatomy": layers 0 to 9 built a description of a trade from candles, moving averages, momentum, volume and patterns, each layer tested for whether it identifies moves better than chance. A large parameter search (A100) found no finalist. A staged learning model stopped near 0.55 accuracy against a bar of 0.60. Two playbooks came out of it: B (a multi-day dip-buy) and E | `05_LAYERS_0-9`, `04_PREREG_STAGES`, `03_PREREG` |
| 24-27 Nov | The dip-buy became an option strategy (versions v1.0 to v2.0: a call bought after a dip signal and held for days). Two searches for same-day structures (butterflies, spreads, calendars, "Z" tests) found nothing after costs. An inventory of about 75 test families was written on 26 November | `07_PLANS_STRATEGY_INVENTORIES` (the inventory and the two strategy definitions) |
| 27-30 Nov | Attempts to copy the owner's own chart reading and entries with models ("copy" and "method" bots, replay desks). About ten attempts; none held on later days | `03_PREREG`, `10_OTHER_NOTES`, the log |
| 1 Dec | Cycles 0 to 28 in one day: the owner's rules as code, combined-indicator models, sequence models on order flow, straddles, credit spreads, time-of-day effects, a full cost map | `01_CYCLE_LOG` |
| 2 Dec | Cycles 29 to 44 (Claude) and A9 to A17 (the imitation line): the overnight call after a dip signal, then fifteen attempts to add to it | `01_CYCLE_LOG` |

## 5. What was tested, by family, and how it ended

| Family | Examples | Outcome |
|---|---|---|
| The owner's own rules and chart method, written as code | cycle 0, layers 4 and 5-8, "step zero", cycle 31's owner-reading events | About 1 cent a trade against a 5.7 cent cost wall. Closed |
| Copying the owner's real entries or desk calls with a model | the copy / method bots, cycle 28, A8 to A16 | No version held on later days. The tree model of A16 is frozen and judged on new days only |
| Indicators at 1 to 15 minutes, alone or in combination | layers 1-9, cycles 1, 2, 6, 9, 21, 24, 31 | No lead carries from one month to the next (cycle 31) |
| Learned direction models | the staged learner, order-flow sequence models (cycles 3, 8, 17, 19, 22) | Accuracy stops near 0.55. A lean that repeated across training runs (cycle 17) stayed under the cost and did not repeat on months the models never saw (cycles 19, 22). Unproven, not continued |
| Order flow and dealer positioning | cycles 14, 18, 27; the GEX test of 26 Nov | No use for direction |
| Option structures and selling | straddle (cycle 4), iron butterfly (5b), credit spreads (cycle 10), multi-day premium selling (A5), calendars | Fail after real costs; one qualifier failed on its sealed half |
| Time of day | opening drive (12), last half-hour (15), the 10:30 slot (20), A1 | Fail or just under the bar |
| Day types | close-drift signal (16, 23), day types as next-day calls (26) | Fail or unproven |
| **The dip-buy family** | Playbook B, dip-buy calls v2.0, the fear dip over 32 years (25), QQQ and DIA (direction A), the overnight next-day call (29, 30) | **The one thing that holds.** See section 6 |
| More of the same lead | other strikes (33), expiries (36), exit times (38, 39), other instruments (34), other vehicles (35) | None adds edge; some make the path smoother |
| Other inputs | bonds, gold, the dollar, yields, overseas indices, credit, breadth, VIX family (37); the option surface (44) | Nothing persists |
| The calendar and events | weekdays, month-end, expiry week (32), Fed decision eve (41), CPI and jobs eves (41), pre-holiday (42), earnings eves of the largest stocks (43) | Fed eve is a weak lead; the rest nothing |

## 6. What survives, exactly

**The overnight call after a dip-buy signal.** When SPY's daily bars give the dip-buy v2.0 signal (three triggers: a fear dip with VIX at 30 or more, a deep dip, an ordinary dip in an uptrend; defined in `07_PLANS_STRATEGY_INVENTORIES`), buy the next-expiry at-the-money call just after the close and sell it at 15:55 the next session.

- 2022-2026 on SPX quotes: about +43% of premium a trade on 62 trades (t about 2).
- 2016 to April 2022 on SPY quotes, a period it had not seen: about +19% on 43 next-day trades (t 0.9), +24% on all 84.
- Both periods pooled: t about 2.2. The median trade is a loss; a small number of large wins carry it.
- Run through a $5,000 account with whole contracts (cycle 40): about 30% a year at the best stake, with worst drops of 40% to 55%. Higher stakes do worse.
- It is on forward paper from 2 December 2026, recording four strikes and four exit times.

The older multi-day version (a call about a month out, held 5 to 10 days) is the same signal held longer.

**The Fed decision eve** (cycle 41) is the only lead found on other days. It is weak: fragile on the index and +5% a trade as an option.

## 7. Corrections and withdrawn results (do not cite the earlier versions)

- **Cycle 38's "sell at 10:30 next morning is better"** was the best of six alternatives on days already seen. Cycle 39 tested it on older trades and it failed. Withdrawn.
- **"QQQ / DIA dip trades do better when SPY is flat"** (direction A) used information from after the entry. Withdrawn.
- **Cycle 11's qualifier** was voided by an audit. **The mid-price edge of the Z3 calendars** collapsed once missing bids were priced at zero (A3).
- **A12's "timing edge"** came from a target that leaked the day's past. Withdrawn.
- **A8's headline figures** were never reproduced from saved code.
- **Cycle 29's first design** bought five minutes before its signal was final; later cycles use an entry after the close.
- **An early pull of option quotes** chose strikes from the day's final range, which leaks the future; later pulls choose strikes from information known at entry.
- **Timestamps:** the owner's broker export was in Sydney time, not Brisbane time; and Tokyo sessions from the free price feed are labelled one day early. Both were fixed where used.

## 8. Patterns the authors already believe (test these, do not take them as given)

1. **Costs decide.** A next-day at-the-money option costs about 0.3% to 0.45% of the index and its median outcome is a large loss. An edge of 0.1% of the index does not survive it; about 0.4% does.
2. **Several effects were real before about 2021 and are flat since:** the pre-earnings run-up, the drift before Fed decisions, generic "weak close" reversal as an option.
3. **Cutting an effect by conditions (VIX range, trend, time of day) never helped.** It thinned the data and the "best cell" did not repeat.
4. **A form chosen as the best of several on days already seen fails on other days** (cycle 38 then 39). Checks on unseen periods and reviews by a fresh reader caught about twenty faults before results were read.
5. **Where a scheduled event exists, the option already prices it** (the call is about 40% dearer on a Fed decision eve).
6. **The one lead is a market-wide event:** stress, then an overnight rebound. Other stocks show it on the same days, so they add size, not independent bets.

## 9. Where something may have been missed

These are not tested in the record, or only partly. They are candidates, not claims.

- **More days for the same lead:** days when many large stocks give their own dip signal but SPY's rule does not (named as cycle 45, not run).
- **Wider breadth measures** built from all index members (advancers, new lows), not just 14 large names.
- **The put side.** Shorts after strength lose in every test here; puts were never studied as carefully as calls.
- **Holding periods between one night and five days** for the same signal, as one designed comparison.
- **Position sizing rules** beyond a fixed share of the account, and how the overnight call and the multi-day call combine in one account.
- **Entry inside the signal day** (for example the last hour of a dip day) against entry after the close.
- **Options on other asset classes** as the vehicle. Only their daily moves were tested as inputs.
- **Events outside the seven largest stocks,** and index-level events other than the Fed, CPI, jobs and holidays.
- **Whether the fading after 2021 has one cause** (for example the growth of same-day options) that points to where an edge moved to.
- **Whether two failed ideas work together,** for example a weak time-of-day effect only on dip days. Combinations were tried by model (and failed) but rarely by a single designed pairing.
- **Assumption drift:** early tests entered at mid prices or at 15:55, later ones at the ask after the close. An early verdict might change under the later rules, in either direction.

## 10. How to use the files

| File | Use it for |
|---|---|
| `01_CYCLE_LOG` | The authority: each design, result and decision, in order, from 1 December |
| `02_CYCLE_LOG_INDEX` | Finding a cycle by its heading |
| `07_PLANS_STRATEGY_INVENTORIES` | The 26 November inventory (everything tested before December, what was real, what was never tried) and the dip-buy rule definitions |
| `03_PREREG`, `04_PREREG_STAGES` | The exact rule of any test before its result |
| `05_LAYERS_0-9` | The trade-anatomy layers and their reports |
| `06_AUDITS_REVIEWS` | What reviewers found wrong, and what they could not check |
| `11_RUN_OUTPUTS`, `12_RESULT_FILES` | Raw printed results and summary statistics |
| `13_SCRIPT_RULES` | The rule text at the top of each script, when a design document is missing |
| `08`, `09` | Messages between the two agents; Antigravity's own line |
| `14` to `19` | Earlier and side work |

Two cautions. First, documents are in time order within each file, and later ones often correct earlier ones; prefer the later statement and section 7 above. Second, some documents report summary results of the owner's own trading; they are tests of his entries or rules, not advice.

## 11. Questions to put to the notebook

1. List every test that failed for the same underlying reason, group them, and say what each reason rules out that was never tested directly.
2. Which results were only ever read on the data they were found on? Which of those were later checked elsewhere, and what happened?
3. For every effect that was measured in more than one period, tabulate its size by period. Which faded, when, and is there a common date?
4. Find two findings in different files that, taken together, imply a test nobody ran.
5. Which cost, entry-time, exit-time or pass-rule assumptions changed over time? Name early verdicts that could flip under the later assumptions.
6. What does the surviving lead depend on (which trigger, which years, which few trades)? What single fact would most weaken it?
7. Which kinds of input, instrument, holding period or option structure do not appear anywhere in the record?
8. Where do the two agents, or an agent and a reviewer, disagree, and which disagreements were never settled?
9. Which "information only" lines (results printed but not allowed to pass) look strongest, and were any of them tested properly afterwards?
10. If the goal were 30% a year with small drops instead of ten times, which closed ideas would deserve a second look?

## 12. Update, evening of 2 December 2026 (added after the guide above was written; where it differs, this section wins)

**This copy travels with a SMALL pack.** Section 10 describes the full pack of 21 files. The small pack is one digest: this guide; every entry of the cycle log by its heading (each heading states the test and its verdict); the inventory of tests before 26 November; the roadmap; the independent review; Antigravity's ideas; the literature notes. A second, optional file holds every result entry of the cycle log in full. If a question needs detail the digest does not hold, say which entry number you would need.

**Tested since the guide was written:**
- **Cycle 45, the first item of section 9: closed.** Days when at least 5 of 14 large names give their own dip signal and SPY's rule does not: 58 days in 13.5 years; SPY's next day -0.22% against its average (t -1.2). On the same span SPY's own signal days made +0.46% (181 days, t 4.2). "More instruments" is now closed in three forms: their own days, a better vehicle, their signals for SPY.
- **Cycle 46, a measurement, not a strategy.** The hit rate a direction rule needs to break even on an at-the-money SPX option, buying at the ask and selling at the bid: same-day option held 15 minutes 55.2% over all moments, 58.1% in the slowest tenth of markets, 52.5% in the fastest tenth; held 60 minutes 53.4%, and 50.5% in the fastest tenth. Cost rises 1.8 times from slowest to fastest while the move rises 3.6 times. By the rule written first it reads "flat" (one half missed the bar by 0.3 of a point), so no failed test was reopened with a speed filter. Buying both call and put in the fastest tenth still loses.
- **Cycle 47, designed and stopped before any quote was bought:** the surviving lead on April 2013 to December 2015, years no test has touched (35 signal days). The underlying effect was weaker then (+0.16% a day in 2013 to 2019 against +0.68% in 2020 to 2026).
- **Cycle 48, designed and stopped before any result:** off-exchange short-sale volume, published each evening by the market regulator, as an input for the next day's trade.
- **Antigravity's audit of four forward paper books** (models that pick 15-minute direction on SPY, recorded on new days only from 2 December): the scripts were corrected before the first counted day; the pass rule was tightened. They have no result yet.

**Ideas on the table and not tested (Antigravity, 2 December; its own odds in brackets):**
- Buying options the morning after an earnings report, in the direction of a large gap, across about 150 stocks, held 5 to 10 days (15% to 20%). Outside SPY / SPX and outside same-day and next-day options.
- Put spreads on a volatility product after a volatility spike, 7 to 21 days (10% to 15%). Also outside the scope.
- Selling same-day SPX credit spreads at midday, with risk capped (5% to 10% at quoted prices). Inside the scope, but the owner set option selling aside on 26 November.
- A cost map across 178 single stocks, to see whether many names offer the hundreds of separate bets a year that one index cannot.

**The honest position on 2 December:** one lead holds (a next-day call bought after the close on a dip-signal day; about 13 days a year; about 30% a year at its best size, with drops of 40% to 55%). One weaker lead waits for new events (the eve of a Federal Reserve decision). Seventeen routes are closed. The goal needs several more leads of this size on other days. The most useful thing a reader of this record can do is name a kind of input, a kind of day, or a kind of structure that appears nowhere in parts 2 and 3, and say why the reasons for the failures listed there do not rule it out.
