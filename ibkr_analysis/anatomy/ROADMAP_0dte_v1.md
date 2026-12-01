# 0DTE / 1DTE roadmap: objective, direction, audit (v1, 1 Dec 2026, Claude; owner: "grind with clear objectives, clear direction and independent audit review")

This page says what we are trying to reach, in numbers; which directions are open and in what order; when a direction is closed; and who checks whom. `CYCLE_LOG_0dte_v1.md` stays the record of each test. This page is changed only by a dated line at the bottom.

## 1. Objective, in numbers

**Goal (owner):** a consistent same-day / next-day option strategy that turns $5,000 into $50,000 in a year. Never abandoned; see the global `CLAUDE.md`.

**What that needs (arithmetic, not a forecast):**

| Trades a day | Net gain needed per trade, after all costs | SPY move needed in the trade's direction (15-minute hold) | Share of account per trade |
|---:|---:|---:|---:|
| about 5 | about +3% of premium | about 12 cents (0.018% of the index) | about 10% |
| about 1 | about +5% to +6% of premium | about 17 cents | 25% or more (too rough to rely on) |

- Break-even is about 5.7 cents (0.008%) for a 15-minute hold, commission included (Antigravity's cost map, cycle A4). A random side loses about 3.5% of premium all-in.
- So the working target is **12 cents per trade on several trades a day**, or one period of the day that pays more than that.

**Where we are (1 Dec, 14:30 AEST):** best repeatable lean found is about 3 cents (order flow, mean of 4 runs). Nothing has reached break-even on data it had not seen.

## 2. Milestones (each one is a yes / no)

| | Milestone | Test | Status |
|---|---|---|---|
| M1 | A signal at or above break-even (5.7 cents) on the index, found on one period and confirmed on another | yardstick, two periods | not reached |
| M2 | The same at or above 12 cents, or 5.7+ cents with a hold / contract whose cost is lower | yardstick + cost map | not reached |
| M3 | Positive on real option quotes after spread and commission, with the four controls, on the period it was chosen on | quote replay | not reached |
| M4 | The frozen rule passes ONE read of data it has never seen | sealed data | not reached |
| M5 | 20 trading days of forward paper at real quotes agree with M4 | paper | not reached |

"Progress" means moving up this ladder. A failed test is recorded as a failed test; it is not progress and is not called progress.

**Dated checkpoints for the owner:** Mon 8 Dec and Mon 15 Dec, one page each: which milestone is reached, by which track, and the reviewer's verdict.

## 3. Direction: the open tracks, in order

Order is by (evidence so far) × (chance the cost can be beaten) ÷ (work). Each track has one decisive test and a closing rule written before the test runs.

| # | Track | Why it might work | Decisive test | Closes when |
|---|---|---|---|---|
| 1 | Order-flow sequence model | The only input whose lean had the same sign in every training (6 of 6); the lean seems to grow with the hold | Cycle 19 (16-run mean, strongest tenth; gate 0.012% of the index, about 8 cents) and its 30 / 60-minute rows | Cycle 19 misses its gate AND no hold beats its cost with t ≥ 2.5. Reopens only with more per-second history |
| 2 | Lean map by period of the day (owner's "one strategy per period") | Costs and leans differ by time of day; plain signals were never crossed with period and hold on a find / confirm split | Cycle 21 (252 cells, found on 2019-23, confirmed on 2024-26) | No cell confirms |
| 3 | Option-chain inputs as leads | Never fed to a direction test at minute level: four years of 1-minute full-chain bars (2022-25) with per-contract volume; call-against-put volume, skew and its speed | Yardstick on 2022-24, confirm on 2025, one design | The confirm year fails |
| 4 | Lower the cost, not raise the lean | Cost map: next-day options decay almost nothing over 60 minutes; SPX is cheapest all-in at mid-day | Re-score tracks 1-3's best lean against the cheapest contract and hold before calling it dead | Applied inside the other tracks; has no test of its own |
| 5 | Rare, large setups as same-day or next-day options | The only buy-side rules that passed clean tests (dip-buy, fear dip) are multi-day in shares; about 9 trades a year | One design: the rule's entry day and the morning after, with the cheapest contract from the cost map | Fails on its sealed years. Cannot reach the goal alone (too few trades); it is a second leg, not the plan |

**Closed (do not reopen without new information):** chart / candle / moving-average direction at 15 minutes (cycles 0-3, 9c, 13, 18, 20); follow-or-fade switches (13); last half-hour fade (15); day-type signal with a call (16); mid-price fills (7); opening drive (12); calendars (11, A3); credit spreads same-day and multi-day (10, A5); debit spreads after a strong move (A1); at-the-money iron butterflies (5b); buying the move (4).

**Rule against drifting:** a track gets its decisive test and at most TWO rescue variants. Each variant must name the new information it adds (new data, new horizon, new contract). "Same data, different threshold" is not a variant. After that the track is closed and the next track starts.

## 4. Audit and review: who checks whom

| Check | When | Who | What |
|---|---|---|---|
| Design before numbers | every cycle | whoever runs it | rule, data, pass bars written to the log first, with the clock time |
| Yardstick before quotes | every direction idea | whoever runs it | signed SPY move against the cost of that hold; under cost = no quotes |
| Pricing rule | every quote test | whoever runs it | sold leg: missing bid = $0; bought leg: finite ask only; every drop counted |
| **Result audit** | any PASS, QUALIFIER or LEAD, before quotes or unseen data are spent on it | the OTHER agent (Antigravity audits Claude, Claude audits Antigravity) | re-run from the files, look for leaks, dropped trades, selection; verdict logged |
| **Direction review** | after every 5 cycles, and at each owner checkpoint | an independent reviewer that ran none of the tests | reads the log cold and answers: (1) is any open track a dead end we are refusing to see; (2) is any closed track closed for a bad reason; (3) what is the single most valuable next test. Report filed as `REVIEW_INDEPENDENT_<date>.md`, unedited |
| Disagreement | whenever a reviewer and a runner disagree | settled by a test, not by argument | the cheaper of the two proposed tests runs first; the owner decides if they cost the same |
| Unseen data | one read per frozen rule | owner told before, result logged whatever it is | list of sealed sets is kept in Antigravity's handover, section 3 |

## 5. What the owner sees

- After each review: the milestone table of section 2 with today's status, three lines on what changed, and the reviewer's three answers.
- Never: a result described as better than its pass bars say; a figure in basis points; a suggestion to stop the search.

---
Changes:
- v1, 1 Dec 2026 14:30 AEST: first version. First independent direction review started the same hour.
- **v1.1, 1 Dec 2026 14:50 AEST, after `REVIEW_INDEPENDENT_2026-12-01_v1.md` (read it; it is blunt and mostly right). These lines override the text above where they differ.**
  - **Errors in v1, corrected:**
    - Track 3 (option-chain inputs) was NOT untested. It was tested on 26 Nov (SPY chain, 15-minute AUC 0.504) and 27 Nov (SPX quotes, 0.49-0.52, closed), plus option trade flow. Track 3 is **closed**.
    - Track 2 (lean map): cycle 21 found 0 of 221 cells. **Closed.**
    - Track 4 (lower the cost): the cost map answered it; no contract halves the hurdle. **Closed as a track**; the cost map stays a tool.
    - The goal line at the top of `CYCLE_LOG_0dte_v1.md` ("2 trades a day at 30-50% of the account, +2 points") is wrong: with the real swing of a 15-minute option trade that sizing shrinks the account. The table in section 1 above (about 5 trades a day, about 10% each, about +3% net) is the one that holds.
    - Option results in cycles 0-9c carried no commission; they were 1.2 to 1.6 points too kind. Every figure from now on includes commission and a one-minute entry delay.
    - "May - Oct 2026 unread" is true only per frozen rule. Those months were read by other tests on 26 Nov (including an order-book test on the same one-second feed, which found nothing beyond a minute). No untouched SPY or SPX intraday quote history is left; forward paper is the only fully clean confirmation.
  - **Scoreboard added (reviewer's point E):** each leg is scored as N × q², where N is its separate trades a year and q is its net edge per trade divided by its swing per trade. Ten times in a year needs a total of about 4.6 (about 6 at a safer bet size). Shown to the owner at each checkpoint, with each leg's status: seen data only / confirmed on unseen / days on paper.
  - **Tracks now, in order:**
    1. **Day-level signal, one position a day, next-day contract held to the close** (reviewer's first choice). First test: the frozen close-drift signal (CD45) scored on Nov 2025 - Oct 2026, where it has never been scored, on the index, against the next-day option's measured cost to the close (13.7 cents). Run as a measurement with its expected t written first; it updates the ledger and does not close on a miss.
    2. **Order-flow, strongest forecasts only** (cycle 19). After the review was written it gave +3.79% a trade after commission on real Mar - Apr quotes for the strongest 5%, 3 of 4 controls met, threshold picked after the fact. The reviewer has been asked to re-judge it; its one out-of-sample read is frozen and run only after that answer and Antigravity's audit.
    3. Rare large setups (fear dip, dip-buy) as second legs.
  - **Process rules added from the review:** every design names the nearest earlier test and why this one differs; every design states the t expected if the effect equals the target (under 2 = a measurement, never a pass / fail, never a closure); one ledger of every read of every dataset; a result called a qualifier is audited by the other agent BEFORE the owner is asked to approve spending data on it; forward paper starts the day a lead appears, with the day count fixed; rescue variants are counted per family (15-60 minute direction is ONE family and it has used its variants, except the order-flow lead above).
  - **For the owner to confirm (reviewer could not check):** whether the account is a cash account (option proceeds settle next day, so the premium bought in a day cannot exceed settled cash; fits about 5 trades a day at 10%) or a margin account under US$25,000 (the pattern-day-trader rule may limit day trades); and the broker's minimum fee per order ($1.40 a round trip assumes it).
