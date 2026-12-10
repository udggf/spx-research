# PREREG (plan item 5): the one read of each reserved year, with its bar, its cost and its power

**Status:** plan. **The bar (section 4) was APPROVED by the owner on 2 Dec 2026, about 23:00 AEST ("all approved").** Antigravity audits it before the read. Claude, 2 Dec 2026, about 22:45 AEST (train2 clock). Nothing is run. No reserved row has been looked at for this plan.
**Owner:** "I want a whole year out of sample this time"; "B, no one year wait"; "2 Dec 2025 to 2026 Dec 2 reserved".

## 1. What is read, and when
- **The design:** the next A-line design, frozen. Frozen means: dataset built to `SPEC_2026-12-02_next-design-target-exits-hygiene-bar_v1.md`, checks A to D passed, the design plan committed, models fitted on allowed rows only (Dec 2018 to 22 Dec 2020; 10 Jan 2022 to 19 Nov 2025), every stopping point and the entry bar set inside those rows, model files hashed and logged. Nothing of it is chosen with a reserved row in view.
- **The two windows:** calendar 2021 (4 Jan to 31 Dec 2021), and 2 Dec 2025 to 25 Nov 2026. The last four sessions of the second reserved year (27 Nov to 2 Dec 2026) are NOT read: the moomoo history ends on 25 Nov 2026, and the Yahoo feed after it was only ever compared with moomoo for the OLD inputs, on dates that are themselves reserved. One vendor for both windows; those four sessions stay reserved and unread.
- **One run, both windows together**, by one script written and audited beforehand, the only script allowed to set `HOLDOUT_READ=1`, after the owner's go. Neither window is seen before the other, so neither can steer the other.
- **One read. No second look after any change.** A design altered after the read is a new design, and it has no reserved year left: only new days from 3 Dec 2026.

## 2. How a trade is counted
- SPY only. Decisions every 5 minutes 09:45 to 15:40. Entry rule exactly as the specification's section 5 (top 2% of the previous 60 scored days, score above cost, one position at a time, no cap, no gap).
- **Warm-up inside each window:** the score history that sets the 2% bar uses days of the window itself, never training days (the model's scores on days it was trained on run high). No trade is counted in the first 20 sessions of a window; the bar uses up to 60 prior sessions once they exist. About 230 counted sessions a window.
- **Unit:** cents of SPY move a trade at a $680 price, as every A-line result. **Cost: 9 cents a trade** (1.3% of the next-day at-the-money SPY option's price, the figure the running books use). Real option quotes are not part of this read.
- **Data:** moomoo one-minute history only, both windows.
- **The benchmark** (fade a strong 15-minute move, no model; `ag_a17d_control_reversal_train2_v1.py`, unchanged) is computed on the same sessions in the same run, with the same warm-up: its own history starts inside the window and its trades count from session 21, so the day-by-day pairing matches session for session. Charging it 9 cents is a little strict on it (it holds 15 minutes and trades about twice as often); that strictness is on the side of not flattering the model.

## 3. What is reported
For each window and for both together:
- trades, mean cents a trade before and after cost, day-clustered t of the mean after cost, winners %, average winner, average loser, break-even win rate, share of each of the eight actions;
- the same without the 2 best days of each window;
- the paired day-by-day difference against the benchmark, each side net of 9 cents a trade (a day with no trade counts as zero), with its t.

## 4. The bar (for the owner to approve)
**PASS, all five:**
1. Both windows together: the mean after cost is above zero with a day-clustered t of at least 2.0.
2. Each window alone: the mean before cost is above the cost (above 9 cents).
3. Without the 2 best days of each window, the mean of both together is still above the cost.
4. The paired difference against the benchmark, both windows together, is above zero. ("Better than the benchmark" is SAID only if its t is at least 2.)
5. At least 30 counted trades in EACH window. With fewer in either window the result is UNCLEAR whatever the means say (added after Antigravity's audit: a score that must clear 9 cents could fire very rarely in a calm year, and a mean of a dozen trades is a coin flip).

**FAIL, either:** both windows together have a mean at or below the cost; or either window alone has a mean at or below zero before cost.
**UNCLEAR:** anything else.

**Why the bar is not lower for the second window even though it is the less clean one:** the old models' results on Dec 2025 to Oct 2026 are known and the fixes were drawn partly from them, so that window flatters a design a little. Condition 2 therefore asks 2021, the window no A-line model was ever tested on, to clear the cost by itself.

## 5. What this read can and cannot show (rough arithmetic, stated before the read)
- A trade swings about 170 cents. At about 1.4 trades a day, 230 sessions give about 320 trades and a standard error near 9.5 cents for one window; both windows, about 640 trades and about 6.7 cents. If trades bunch on the same days the true error is larger.
- **To reach a t of 2.0 the measured mean must be about 13 cents above cost, 22 cents before cost.** A design whose true edge is 22 cents a trade passes condition 1 about half the time; at 28 cents, about four times in five.
- **A design with a true edge near 10 to 12 cents before cost (the size of the old tree's walk-forward figure and of the benchmark) will most likely read UNCLEAR.** It would also earn about nothing after cost. The read cannot confirm an edge that small, and it does not need to.
- **Against the goal** ($5,000 to $50,000 in a year). Rough arithmetic, not a forecast: tenfold in about 350 trades needs the account to grow about 0.66% a trade, compounding. The most a trade can add to growth, at the best possible bet size, is half the square of (edge divided by swing). With a swing of 170 cents that needs an edge of about 20 cents of SPY move a trade AFTER cost (about 29 before), and the bet size that achieves it is near half the account in each option, which is the owner's ceiling and brings very large swings in the account. A design that strong would show a t near 2.9 on both windows together and pass about four times in five. So the bar and the goal ask for the same order of edge: what can reach the goal would most likely pass, and what cannot pass could not reach the goal alone at this trade rate.
- Options are not straight lines (their price also decays and bends), so the cents-to-dollars step above is a guide only. A PASS here is a pass on SPY moves; the option side is judged afterwards on recorded quotes.

## 6. What each outcome leads to
- **PASS:** the design goes to forward paper on new days with real option quotes recorded beside it (the quote recorder runs when the owner's OpenD is logged in). Any real-money step is the owner's decision alone.
- **UNCLEAR:** forward paper on new days only, no claim made. The days from 3 Dec 2026 are already accumulating untouched.
- **FAIL:** the design is closed. The write-up says what failed and names the next test; the next design is judged on new days only, because both reserved years are then spent.
- In every case the benchmark's own result on the two windows is reported: if the plain rule clears the cost where the model does not, the plain rule becomes the candidate.

## 7. How the reserved rows are kept out by code, not by discipline
1. **The training dataset holds allowed rows only.** The build asserts that no decision row is dated in a reserved year (`holdout_2021.in_holdout`), in a margin, or after 19 Nov 2025, and reads no price bar after 19 Nov 2025. Checks A to D and every audit run on that file.
2. **The reserved windows are built once, inside the read script**, after the models are frozen and hashed and the owner has said go. No file with reserved decisions or outcomes exists before then.
3. **The frozen-future test of the new prep runs on allowed dates only** (12 cases between 2024 and 19 Nov 2025). The old test used 10, 18 and 24 Nov 2026, which are now reserved; those dates are not used again.
4. **2021 prices as lookback.** Indicators with long memory (the daily averages up to 250 days, the daily range, the long-run median of the band width) are computed on the continuous price history, so the inputs of early 2022 are built from 2021 prices as lookback, exactly as the inputs of the read windows will be built from the days before them. No 2021 decision row and no 2021 outcome is ever written to the training file. The alternative, restarting every series on 3 Jan 2022, would give the model inputs in 2022 that differ from the ones it meets at the read. (Batch C restarted its series because there it cost nothing.) **This is my reading of the owner's rule; he is told in plain words and can overrule it.**
5. Results of the nightly ledgers of the running books stay unread.

## 8. Changes after Antigravity's audit (2 Dec 2026, about 23:25 AEST)
Its audit: warm-up HOLDS WITH A LIMIT; bar HOLDS WITH A LIMIT; power and goal arithmetic HOLD (bet-size qualifier: with a 50% cap the goal needs slightly more, about 21 to 23 cents after cost); section 7 NEEDED FIXES. Applied: (1) section 7 rewritten: training file with allowed rows only, reserved windows built only in the read script, frozen-future test on allowed dates, the 2021 lookback stated; (2) the Yahoo tail removed (window 2 ends 25 Nov 2026) and the benchmark given the same warm-up; (3) a floor of 30 trades in each window; (4) the slope of the 100-minute average kept within the day (SPEC section 4.4).
