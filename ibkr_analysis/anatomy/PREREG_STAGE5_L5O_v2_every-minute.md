# Pre-registration: Stage 5 L5-O v2, the model assesses every minute (same-day-expiry SPY options)

**Written 23 Nov 2026, about 23:47 AEST (uploaded to train2 at 23:48).** At this time no result of any option test exists: the quote download is still
running and L5-O v1 (30-minute decisions) has not started. Nothing here was chosen after seeing an outcome.

**Owner's decision, about 23:40 AEST:** "I would stick with minute because I think a real trader would do that. They can decide
not to trade, but assessing is important because opportunities don't wait."

Everything not listed below is exactly `PREREG_STAGE5_L5O_options-model-chooses_v1.md` (data, timing, the 13 instruments x
4 holds x 4 exits = 208 trade types, prices, commission, capital at risk, labels, model, weights, validation, the bar per
trade type). L5-O v1 still runs as written and is the 30-minute comparison.

## 1. What changes

- **Decision points: every minute from 10:00 to 15:00** (301 a full day; early-close days 10:00 to 12:00), on the same
  days. About 360,000 decisions instead of about 13,000.
- At each minute the model sees the same 69 inputs, updated to that minute, and scores all 208 trade types.
- Fills are unchanged: entry and any "sell now" are filled at the quotes stamped one minute after the decision.
- The secondary test (inputs without option quotes) is not repeated here; v1 answers it.

## 2. Judging per trade type

Unchanged: out-of-sample AUC >= 0.60; day-block bootstrap interval (2,000 resamples of whole days, level 1 - 0.05 / 208)
above 0.50; AUC > 0.50 in at least 7 of 8 years; in-sample minus out-of-sample AUC <= 0.05.
(The bootstrap resamples whole days, so the many near-identical minutes inside a day do not make the interval look tighter
than it is. For speed the resampled AUCs are computed from 1,000-bin score histograms per day; the point AUCs are exact.)

## 3. The backtest: three ways of acting on the every-minute assessment

Probability and EV are v1's (prior-corrected probability; EV per $ at risk). At each minute the "best choice" is the
available trade type with the highest EV; the model "wants to trade" only if that EV > 0. Otherwise it stays out.

- **S (signal quality, a measurement, not an account):** every minute the model wants to trade, one unit of its best
  choice, held to that trade's own exit. Positions overlap. This answers "when the model says go, what does a trade earn?"
- **T1 (strict trader):** one position at a time. When flat, it enters the best choice the minute the model wants to
  trade. While holding, every minute: if the held instrument is no longer the best choice, or the model does not want to
  trade, it sells now; it may enter the new best choice in the same minute.
- **T2 (patient trader):** one position at a time, entered the same way. While holding, every minute: it sells now only if
  the model no longer sees a positive EV in ANY trade type of the held instrument (judged at the current strikes);
  otherwise the trade runs to its own exit. After a sale it is flat and may enter again.

Reported for each: trades, win rate, mean return per $ at risk, dollars per one-unit trade and per year, by year, what
was chosen, minutes held, share sold early.

**Controls (100 draws each):** the same mechanics driven by chance: the same share of minutes "wanting to trade", a
random available trade type, and for T2 a random keep / sell signal with the model's own frequency per instrument.
A policy shows skill only above the control's 95th percentile.

**Sensitivity (reported, not judged):** S's choices filled with no latency.

**Money verdict rule (unchanged):** a policy result is a money result only if at least one chosen trade type passes the
0.60 bar AND the policy beats its control's 95th percentile AND at least 6 of 8 years are positive. Otherwise: "no edge
shown", whatever the total.

**Explanation logging:** for S's trades in trade types holding at least 1% of them (a 1-in-20 sample of those trades per
trade type): input-family contributions and top 5 inputs.

## 4. Known risk, stated before the run

Stage 2 (a model deciding every minute on SPY shares) overfitted: 0.67 in-sample, 0.50 out-of-sample. This test differs in
three ways that were fixed before any result: the heavily regularised P2 model with 69 inputs (not 926), option trades at
real bid / ask, and the model may stay out. Condition 4 of the bar (in-sample minus out-of-sample <= 0.05) is the check on
the same failure.

## 5. Counting

Strict trial ledger: 428,989 + 208 trade types + 3 policies + 1 sensitivity = **429,201**.
Nothing here is changed after results are seen. Playbooks B and E stay parked.

## Amendment 1 (23 Nov 2026, 23:59 AEST, before any result exists)

Owner, about 23:57 AEST: "Especially buy single option put or call." At this time the download is at about 620 of 1,207 days
and no test has started.

- **Added: a singles-only view.** S, T1 and T2 are run a second time with the choice restricted to the six single long
  options (C0, C1, C2, P0, P1, P2): 96 of the 208 trade types. Same models (no refit), same bar per trade type.
- Control: the same mechanics driven by chance among the available singles, 100 draws. The money verdict rule is applied
  within the singles.
- The write-up reports the singles view first.
- Strict trial ledger: this test starts at 428,991 and adds 208 + 3 + 1 + 3 = 215, ending at **429,206**.
