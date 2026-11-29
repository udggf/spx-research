# PREREG — Stage 5 L5-O v4: buy one call or put, hold while it runs (model decides each minute; latest exit 15:55)

Written 24 Nov 2026, 09:53 AEST, on the laptop. **Before** any outcome of this test exists and **before** OPT-1 produced a result
(OPT-1 was in Step A, 880 of 990 fits; nothing of it had been read). Earlier results that were known are listed in section 9.

Why: (1) L5-O v1's single-option picks were about break-even before costs and -3% after; the loss is cost. (2) Its label ("win
after costs") let the model score by ranking the cost share. (3) v3's in-sample gap grew with the hold (overlapping rows). (4) Owner,
24 Nov: holding a single call or put to the end of the day is fine while the trend continues; get out when time decay bites or
momentum stops. (5) Owner, 24 Nov: option trades are judged by money, not by the 0.60 score.

## 1. Data

As L5-O v1 to v3: SPY 1-minute bars and the layer blocks 2016-2023, Databento OPRA 1-minute quotes of SPY same-day-expiry options
(`~/mm/in/opra_0dte`, 1,204 days), option-flow extract. Nothing after 2023-12-31. The 2024-25 lockbox and the Massive holdout stay sealed.

## 2. What is traded

One contract of one same-day-expiry SPY call or put. Entry candidates at a decision: the at-the-money strike (`floor(spot + 0.5)`) and
the strikes 1 and 2 dollars in the money, for the call and for the put (6 candidates). Out-of-the-money strikes are not entry
candidates (v1: costs of 12-17% of the premium).

Fills as before: buy at the ask stamped one minute after the decision; sell at the bid stamped one minute after the decision to sell;
$0.70 a contract a side; no trade below a $0.05 premium. One position at a time. Latest exit: the bid stamped 15:55.

## 3. What the model predicts

For an option (call or put, a given strike) at decision minute T: its **price move from here**, mid to mid, as a share of its mid at
the entry stamp (T + 1 minute):

- `R30`: over the next 30 minutes;
- `RC`: to the quote stamped 15:55.

Four heads: call / put x R30 / RC. The target is clipped to [-1, +3] for fitting; results are reported unclipped. Costs are NOT in the
target: the spread and commission are known at the decision and are subtracted afterwards (section 5).

Rows of a head: (minute, strike) pairs. Strikes, as dollars from the at-the-money strike, in-the-money side negative for calls:
-8, -6, -4, -3, -2, -1, 0, +1, +2 (mirrored for puts), so that options a trend day leaves deep in the money are covered. A row needs a
valid quote at the entry stamp and at the target's end stamp and a mid of at least $0.05.

- **Fitting rows:** a rotating 30-minute grid (minute offset = day index mod 30), 10:00-15:45 for RC, 10:00-15:24 for R30. Thirty
  minutes apart = one R30 hold apart.
- **Scored rows:** every minute 10:00-15:45, every trained strike.

## 4. Inputs, model, validation

- **Market inputs (primary):** the 69 inputs of v1 **plus** the indicator-by-timeframe groups that OPT-1's nested selection chose for
  the matching target and test year (`OPT1_selection_v1.csv`: `CALL_close` / `PUT_close` for the RC heads, `CALL_30m` / `PUT_30m` for
  the R30 heads). The selection for test year k used only the other seven years, so nothing here sees a test year. If OPT-1 leaves no
  selection file, the primary is the 69.
- **Market inputs (reference, same rows):** the 69 only.
- **The option's own inputs (4), known at the decision:** how far in the money it is, in units of the at-the-money straddle price; its
  mid as a share of the straddle; its cost share ((ask - bid) + 2 x $0.007) / mid; the log change of its mid over the last 15 minutes.
- **Model:** the average of (a) a ridge regression with penalty = half the number of fitting rows (strong shrinkage, set from the
  expected signal size, not tuned) and (b) LightGBM regression (L2; depth 2, 4 leaves, 100 trees, learning rate 0.03, lambda 25,
  row and column sampling 0.8, at least 1,500 rows a leaf: ten times v1's 150, because each minute appears with 9 strikes).
  Inputs scaled by the fitting rows' median and interquartile range, clipped to +-4, missing = 0 (as v1). Equal row weights.
- **Validation:** leave one calendar year out, 8 folds. Every scored row is predicted by a model fitted on the other seven years.
- **Fits:** 4 heads x 8 years x 2 input sets = 64, added to the strict ledger.

## 5. Step 1: can it rank what an option does next? (the owner's gate)

Per head, on out-of-sample predictions of the 5-minute grid 10:00-15:00, entry candidates only:

- the **top fifth** by prediction within each year: mean price move before costs (mid to mid over the head's horizon), day-block 95%
  interval (2,000 resamples), number of positive years; the same after costs (ask in, bid out, commission);
- the bottom fifth and the rank correlation between prediction and outcome, for context.

**Gate (owner, 24 Nov):** top fifth above zero before costs, 95% interval above zero, at least 6 of 8 positive years.
The same table is reported for the in-the-money rows (-8 to -3), the options a trend day would be holding.

## 6. Step 2: the policy

Each minute T from 10:00 to 15:00 while flat: for each of the 6 candidates, `edge = max(R30, RC predicted) - cost share`. Buy the
candidate with the largest edge if that edge is above zero; otherwise stay out.

While holding, each minute up to 15:45: take the predictions for the **held strike** at that minute (the nearest trained strike if it
has moved outside -8 .. +2). **Keep holding while max(R30, RC predicted) is above zero**, that is, while the option is still expected
to gain over at least one of the two horizons. Otherwise sell. (After 15:24 only RC exists.) Anything still held is sold at 15:55.
After a sale the model may enter again. If the sale's quote is missing, sell at the next valid bid; none by 15:59 counts as zero.

This is the owner's description as a rule: the cost has to be earned to get in; once in, stay as long as the expected move still
beats time decay.

**References on the policy's own entries** (each entry re-priced, overlaps allowed):
- (a) sell after 120 minutes, or at 15:55 if sooner (v1's longest hold);
- (b) hold every trade to 15:55.

**Random-entry control:** each entry moved to a random day of the same year (same minute, side and strike distance), then managed by
the same hold rule; 100 draws.

**Trend-day test rule (a test rule, not a playbook; for the exit question only):** on the 30-minute grid 10:00-14:00, buy the
at-the-money option in the direction of the move since the open when that move is in the top third for that time of day (thirds from
the other seven years). Each entry priced with the model's hold rule, with (a) and with (b).

## 7. Verdict rules (fixed now)

- **Money result:** the policy's mean return per trade after costs is above zero with its day-block 95% interval above zero; at least
  6 of 8 years are positive in dollars; it beats the 95th percentile of the random-entry control; and at least one head passes the
  Step 1 gate. Anything else: **no edge shown**. Fewer than 200 trades in the eight years: **too few trades to judge**.
- **The exit decision adds value** (a separate, smaller claim): on the policy's entries, the model's exit beats BOTH reference exits,
  each difference in mean return per trade after costs having a day-block 95% interval above zero. Reported for the trend-day test
  rule as well.
- Reported first: the policy itself (it only buys single calls and puts). Then the primary-against-69 comparison.
- A pass is a result on data already used many times. The next step would be the sealed 2024-25 lockbox, once, with the owner's
  approval. It is not a go-live decision.

## 8. Outputs

`train2:~/mm/out/L5O_V4/`: `L5OV4.log`, `L5OV4_summary_v4.json`, `L5OV4_trades_v4.csv` (every trade: date, entry and exit time, call /
put, strike, premium, minutes held, why it was sold, result). Script `stage5_L5O_v4_hold_while_it_runs.py`; a smoke mode on made-up
outcomes and a check mode on the real files (no fit) are run before the real run.

## 9. What was known when this was written (disclosure)

L5-O v1's full result and its three descriptive tables (cost split; hold to the close: with the trend and a strong move, +6.2% before
costs, -1.1% after, 4 of 8 years; trade durations), and v3's partial scores (160 of 208, none pass). These shaped the design: predict
the price move, subtract the known cost, no out-of-the-money entries, horizons of 30 minutes and the close, rows a hold apart.
No outcome of this test and no result of OPT-1 was known. The thresholds (edge above zero to enter, expected move above zero to hold)
are the natural ones and are not tuned.


## Amendment 1 (24 Nov 2026, 10:02 AEST; before any real run of this test, before OPT-1's result)

What prompted it: the smoke test (every 6th day, outcomes shuffled across rows within each year, so no real relation can be fitted).
With shuffled outcomes the Step 1 table still showed the top fifth of puts-to-15:55 losing much less than the bottom fifth (-6.8%
against -16.3%). Cause: the three entry candidates were pooled, and a deeper in-the-money option simply loses less per dollar than an
at-the-money one. Pooled, the model can score by ranking the STRIKE, not the moment: the same kind of structural pass as v1's.

- **Step 1 and the gate now take the top fifth within each year AND strike distance** (at the money, 1 in, 2 in the money separately),
  then pool. That measures timing only. On the same shuffled outcomes the difference disappears (-11.1% against -9.9%, all -11.1%).
- The pooled figure, as first registered, is still printed beside it and is not used for the gate.
- Nothing else changes. The policy (section 6) is as written; it may still choose the strike, and its verdict is on money.

Disclosure: the smoke test also printed, for every 6th day (198 days), what the reference exits earn on entries that do not involve a
fitted relation (for example the trend-day test rule held to 15:55: +10.2% after costs, interval -10.2% to +33.4%, 5 of 7 years).
These are descriptive figures of the kind already recorded in the v1 pre-registration's DIAGNOSTIC 2; no rule here was set from them.
A dry run takes 47 seconds; the full run is expected to take 10 to 20 minutes.


## RESULT (24 Nov 2026, 10:28 AEST; train2 `~/mm/out/L5O_V4/`; 414,487 decision minutes on 1,198 days; check mode passed, then 256 seconds; 64 fits)

**Verdict by the written rule: no edge shown.** The exit decision does not add value. Both hold for the primary input set (the 69 plus
OPT-1's nested selection, 168 inputs) and for the 69-input reference.

**The policy (primary), reported first: it only buys single calls and puts**
- 3,415 trades on 954 days (1,980 calls, 1,435 puts; 2 dollars in the money 2,119, 1 dollar 1,064, at the money 232). A positive edge
  was seen on 23% of entry minutes.
- Winners 35.2%; mean return after costs -1.72% [-2.83%, -0.52%]; -$2.89 a trade; -$9,869 over the eight years; 2 of 8 years positive.
- Held: median 14 minutes, mean 49, 90th percentile 152. Sold by the model 3,135 times, at the end of the day 280 times.
- Random-entry control (same hold rule): mean -2.32%, 95th percentile -1.63%. The policy does not beat it.

**The exit question, on the policy's own entries**
- Sold after 120 minutes: -2.08% [-5.89%, +1.83%], -$2.96 a trade. Held to 15:55: -0.45% [-7.39%, +7.05%], +$1.03 a trade.
- The model's exit minus 120 minutes: +0.36% [-3.01%, +3.68%]; minus hold to 15:55: -1.27% [-8.33%, +5.12%]. No difference shown.
- Trend-day test rule (not a playbook; 3,607 at-the-money trades with a strong move since the open): the model's exit -0.87%
  [-4.14%, +3.04%] (median hold 4 minutes); 120 minutes -0.33% [-4.79%, +4.08%]; held to 15:55 -0.29% [-9.64%, +9.51%] (median trade
  -50%). Differences -0.53% [-4.62%, +3.92%] and -0.58% [-9.36%, +8.18%].

**Step 1, the gate (top fifth within each year and strike distance; before costs / after costs)**
- Call, to 15:55: primary +12.2% [+3.4%, +22.0%] 7 of 8 years / +5.8% [-2.5%, +15.0%] 5 of 8; the 69: +10.8% [+2.6%, +20.1%] 7 of 8 /
  +4.5% [-3.2%, +13.2%] 4 of 8. **Gate passed.** Bottom fifth before costs: -9.9% / -13.4%.
- Call, 30 minutes: primary +1.4% [+0.5%, +2.4%] 7 of 8 / -2.5%; the 69: +1.7% [+0.7%, +2.7%] 7 of 8 / -2.2%. **Gate passed.**
- Put, 30 minutes and to 15:55: gate not passed (+1.0% [-0.2%, +2.2%] and -1.1% [-9.5%, +7.7%] before costs).

**The 69-input reference:** 2,774 trades, -2.02% [-3.18%, -0.78%], -$4.22 a trade, 1 of 8 years; exit differences -0.42% and -0.80%,
neither different from zero.

**Reading**
1. The model can rank WHEN a call does well to the close (before costs, a second model type and row set agree with OPT-1), but the
   policy built on "edge above zero" trades far too often (23% of minutes) and loses the cost.
2. The minute-by-minute hold rule sells after a median of 14 minutes and is no better than a fixed 2 hours or holding to the close.
   On this evidence the model cannot tell, minute by minute, which open trade will keep running.
3. Holding to 15:55 is the least bad exit on every entry set here, and the widest in outcome.

Strict ledger: + 64 fits. Playbooks B and E are with the owner's second session.
