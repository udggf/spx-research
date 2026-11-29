# Pre-registration: Stage 5 L5-O, the model chooses among real SPY same-day-expiry option trades (v1)

**Written 23 Nov 2026, about 23:18 AEST (uploaded to train2 at 23:19), before any option outcome was computed.** At this time the quote download is still
running (about 150 of 1,207 days on disk); the only things looked at are data-quality counts of the first 12 days (rows,
spreads, quotes present). No option trade result, label or model score exists yet.

Owner's instructions this builds on: "the model chooses the strategy" (no hand-built strategy menus; it also chooses the
holding time and exit), "need more variation", "it can change mind and sell now", "we can't hold to close" (short holds
only), and 23 Nov 23:10 AEST: "start full backtest for spy options".

## 1. Data

- **Option quotes (new, bought):** Databento OPRA.PILLAR `cbbo-1m`, SPY options expiring the same day, calls and puts,
  integer strikes from floor(day low) - 2 to ceil(day high) + 2, 2016-01-01 .. 2023-12-29, 1,207 days
  (`~/mm/in/opra_0dte/`, pull script `databento_opra_0dte_v1.py`). Each row is the best bid / ask at the END of its minute
  (stamps 09:31 .. 15:59 New York).
- **Everything else is L5-M v2's:** the 57 inputs (41 layer inputs, the free option order-flow inputs, 4 intraday regime
  inputs), the decision points (every 30 minutes, 10:00 .. 15:00; early-close days 10:00 .. 12:00), the SPY minute panel.
- **Sealed:** nothing after 2023-12-31 is read. The 2024-25 lockbox and the Massive holdout stay sealed.
- A decision day counts only if it is one of the 1,207 days and its quote file is on disk.

## 2. Timing (strictly causal)

A decision is made at the close of bar m (clock time T = m + 1 minutes).

- Inputs use only data stamped <= T (the layer inputs as in L5-M; option quotes stamped <= T).
- **Entry:** at the quotes stamped T + 1 minute (one minute of latency). Long legs pay the ask, short legs receive the bid.
- **Exit:** at the quotes stamped at the exit time. Long legs receive the bid, short legs pay the ask.
- A quote is usable only if bid and ask are both present, ask > 0 and ask >= bid >= 0.
- **Commission:** $0.70 a contract a side (every leg, both ways).
- Strikes are fixed at entry: ATM = the integer strike nearest SPY's close of bar m (halves round up).

## 3. The trade space: 13 instruments x 4 holds x 4 exits = 208 trade types

Instruments (one unit each; strikes relative to ATM):

| Code | Legs | Kind |
|---|---|---|
| C0, C1, C2 | long call at ATM, +1, +2 | debit |
| P0, P1, P2 | long put at ATM, -1, -2 | debit |
| STD | long call + long put at ATM (straddle) | debit |
| STG | long call +1 and long put -1 (strangle) | debit |
| CV | long call ATM, short call +2 | debit |
| PV | long put ATM, short put -2 | debit |
| CCV | short call ATM, long call +2 | credit, defined risk |
| PCV | short put ATM, long put -2 | credit, defined risk |
| IFLY | short call + short put ATM, long call +2, long put -2 | credit, defined risk |

- **Capital at risk:** debit trades: the debit paid; credit trades: 2.00 minus the credit received. A trade type is not
  available at a decision if any entry quote is unusable, or the debit (or the credit, or the risk) is under $0.05 a share.
- **Return r** = (exit value - entry cost - commissions) / capital at risk.
- **Holds:** 15, 30, 60, 120 minutes after entry. No hold to the close.
- **Exits:** T (time only); TP (out at the first minute r >= +0.5, else time); SL (out at the first minute r <= -0.5, else
  time); TPSL (both). The trigger is tested on each minute's exit-side quotes and filled at those quotes.
- A trade type has a label at a decision only if its time exit could be filled (usable quotes at entry + hold).
- **Label:** win = r > 0.

## 4. Model and validation (unchanged from L5-M v2 / P2)

- One model per trade type: logistic regression (C 0.005) + LightGBM (depth 2, 4 leaves, min child 150, 100 trees,
  rate 0.03, lambda 25), averaged; inputs scaled by training median / IQR, clipped to +/- 4.
- Training weights: |r| / training median |r|, capped at 3, raked to equal mass per decision minute and per class.
- **Inputs (primary):** the 57 L5-M inputs + 12 option-quote inputs known at T: ATM straddle price in bp of SPY; the
  same per square root of time left; its ratio to the last hour's realized move; its 30-minute change (fixed strike); put
  minus call price one strike out, and the two-strike wings, both relative to the straddle; the ATM quoted spread relative
  to the straddle; the put-call parity gap; 15-minute changes of the ATM call and put; bid-ask size imbalance of the ATM
  call and put.
- Purged calendar-year CPCV: 8 years, k = 2, 28 splits, 7 paths; each row's score is the mean of its 7 out-of-sample
  predictions. The label ends the same day.

## 5. Judging

**Per trade type (the owner's bar):** PASS only if all four hold:
1. out-of-sample AUC >= 0.60;
2. day-block bootstrap interval (2,000 resamples, level 1 - 0.05 / 208) lies above 0.50;
3. AUC > 0.50 in at least 7 of the 8 years;
4. in-sample AUC minus out-of-sample AUC <= 0.05.

**The backtest (run whatever the gate says, reported with the gate's status beside it):**
- Probability used for money: the prior-corrected one (L5-M Amendment 2): odds x pi / (1 - pi), with pi, the mean win and
  the mean loss taken from the training years only. EV = p x mean win - (1 - p) x mean loss, per $ at risk.
- **Policy A (fixed exit):** at each decision take the available trade type with the highest EV if EV > 0, one unit, held to
  its own exit. Positions may overlap.
- **Policy B (change of mind):** one position at a time. At each decision: if the open position's instrument is no longer
  the model's best choice (or nothing has EV > 0), it is sold at the quotes stamped T + 1 and the new choice, if any, is
  opened; if it is still the best choice it runs to its own exit.
- Reported for each: trades, win rate, mean r, dollars per one-unit trade and per year, by year, which instruments / holds /
  exits were chosen, average minutes held.
- **Controls:** (a) random choice: the same number of trades (A) or the same flat share (B) with trade types drawn at
  random from those available, 200 draws; the policy must beat the 95th percentile to count as skill; (b) each
  instrument's "take it every time" mean r.
- **Sensitivity (reported, not judged):** the same choices filled with no latency (entry at the quotes stamped T).
- **Money verdict rule:** a policy result is a money result only if at least one chosen trade type passes section 5's bar
  AND the policy beats the random control's 95th percentile AND at least 6 of 8 years are positive. Otherwise it is
  reported as "no edge shown", whatever its total.

**Secondary (does the bought data add information?):** the 52 time-exit trade types re-fitted on the 57 inputs without
the 12 option-quote inputs; reported: the mean AUC difference with a day-block 95% interval.

**Explanation logging:** for every Policy A trade, the contribution of each input family (layers L1 / L2 / L3a / L4,
base, order flow, regime, option quotes) and the top 5 inputs, saved per decision.

## 6. Counting and discipline

- Strict trial ledger: 428,726 + 208 trade types + 52 secondary + 2 policies + 1 sensitivity = **428,989**.
- Nothing in sections 2 to 5 is changed after results are seen. Any later variant is a new numbered test.
- Playbooks B and E are not part of this test and stay parked (no qualifying score).
- Not answered by this test: next-day expiries, days without a same-day expiry, naked short options.

## Amendment 1 (23 Nov 2026, 23:59 AEST, before any result exists)

Owner, about 23:57 AEST: "Especially buy single option put or call." At this time the download is at about 620 of 1,207 days
and no test has started.

- **Added: a singles-only view.** Policies A and B are run a second time with the choice restricted to the six single
  long options (C0, C1, C2, P0, P1, P2): 96 of the 208 trade types. The scores are the same models (no refit) and the bar
  per trade type is unchanged.
- Control: random choice among the available singles, 200 draws. The money verdict rule is applied within the singles.
- The write-up reports the singles view first.
- Strict trial ledger: + 2 policies, so this test ends at **428,991**.


## RESULT (24 Nov 2026, 01:21 AEST; run on train2, `~/mm/out/L5O/`; 1,204 days, 13,206 decisions; 40 minutes)

**Verdict by the written rule: no edge shown** for Policy A and Policy B, for all trade types and for single calls / puts only.

**Singles only (buy one call or one put), reported first**
- 53 of the 96 single trade types pass the four conditions of the bar, all of them 1 or 2 strikes out of the money.
  At the money: none (call 0.54-0.56, put 0.57-0.58).
- Policy A (fixed exit): 3,577 trades, 37.2% winners, mean return -3.05% of the money at risk, -$4.24 a one-contract trade,
  -$15,155 over the 8 years; 2 of 8 years positive (2017, 2018). Random choice among singles: -14.8% (95th percentile -13.0%).
- Policy B (change of mind): 2,061 trades, 39.7% winners, -3.09%, -$8,236; 2 of 8 years positive; 61% sold early.

**All 208 trade types**
- 80 pass the bar: 1-out and 2-out calls / puts (53), strangle (13), iron butterfly (12), put spread (2). None of: ATM call, ATM put,
  straddle, call spread, either credit spread.
- Out-of-sample AUC, time exit, holds 15 / 30 / 60 / 120 min: ATM call 0.556 / 0.558 / 0.555 / 0.539; ATM put 0.572 / 0.583 / 0.582 /
  0.572; call 1 out 0.619 / 0.608 / 0.596 / 0.577; call 2 out 0.639 / 0.628 / 0.610 / 0.579; put 1 out 0.627 / 0.627 / 0.625 / 0.614;
  put 2 out 0.650 / 0.647 / 0.640 / 0.611; iron butterfly 0.787 / 0.778 / 0.702 / 0.630.
- Policy A: 3,898 trades, 39.3% winners, -3.03%, -$16,305; 2 of 8 years positive. Policy B: 2,261 trades, -3.22%, -$9,623; 2 of 8.
  Both beat random choice (-12.7% / -12.1%) and still lose.
- Sensitivity, no latency: -2.89% (so the one-minute delay is not the cause).

**Why the AUCs are high without money (the main lesson)**
- "Win after costs" is rare and structural. Iron butterfly, 15 minutes: 1.9% winners, almost all at the 15:00 decision. Call 2 out,
  30 minutes: 15-18% winners in 2016-17, 33% in 2022. The model ranks WHEN a trade is less hopeless (more volatility, later in the day).
  That is the volatility the layers already predict well (0.81), and the option price charges for it.
- Taking every trade loses for every instrument, per trade, of the money at risk: ATM call -6.4% to -7.0%; ATM put -6.5% to -11.8%;
  1 out -12% to -18%; 2 out -16% to -21%; straddle -6% to -8%; credit spreads -3.5% to -4.8%; iron butterfly -15% to -17%.
- Diagnostic (not a rule): the fifth of Policy A trades with the highest predicted value did WORST (-9.4%; singles -10.1%).
- So the 0.60 bar on a "win after costs" label does not mean what it means on direction. Option tests from here carry a money
  check beside the AUC (added to OPT-1 as its Amendment 1).

**Secondary: do the option-quote inputs add information?** Yes: mean AUC 0.597 with them against 0.585 without, difference +0.012
(95% interval 0.010 to 0.014), better on 49 of 52 trade types. Most frequent top input of the chosen trades: the price of the wings
against the straddle.

Strict ledger: 428,991. Playbooks B and E: not part of this test, still parked.


## DIAGNOSTIC after the result (24 Nov 2026, 08:21 AEST; descriptive, no model fitted, not a test)

Script `diag_L5O_cost_split_v1.py`, output `~/mm/out/L5O/diag_cost_split.log` and `L5O_diag_cost_split_v1.json`. Each single-option
trade's return per $ at risk is split exactly into: gross (mid at exit minus mid at entry), spread paid (half-spread in, half-spread
out), commission. Check: the rebuilt net return equals the recorded return on all 3,577 + 2,061 policy trades (largest difference 0.00000).

- **Policy A singles (3,577 trades):** gross +1.26%, spread 2.50%, commission 1.81%, net -3.05%. In $ a one-contract trade: gross
  -$0.53, spread $2.31, commission $1.40. Gross positive in 5 of 8 years (2017 and 2018 carry it). Policy B: gross +1.03%, spread 2.33%,
  commission 1.79%, net -3.09%.
  So the model's picks are about break-even BEFORE costs; the whole loss is cost, about 4.3% of the money at risk, $3.71 a contract.
- **Take every time, at the money, 30-minute hold:** call gross -0.6%, spread 3.3%, commission 3.1%; put gross -2.2%, spread 3.3%,
  commission 3.0%. One strike out: costs 12%; two out: 16-17%. Mean ask: $0.79 at the money, $0.49 one out, $0.36 two out.
- **By hour (at the money, 30 minutes):** costs 4.5-5% of the money at risk at 9:30-11:00, 7.5% at 13:00, 8.8% at 14:00; gross is worst
  at 14:00 (call -2.5%, put -5.0%).
- **The model's top fifth by out-of-sample probability, time exit:** gross is above the take-every-time gross in 23 of 24 single trade
  types. At-the-money call: gross -0.2% / +1.3% / +2.6% / +5.0% at 15 / 30 / 60 / 120 minutes, net -4.0% / -2.7% / -1.8% / -0.15%
  (positive-gross years 4 / 6 / 7 / 6 of 8). At-the-money put: gross +1.1% / +0.5% / +0.5% / +2.6%, net -3.0% / -3.6% / -3.7% / -1.9%.
  No interval was computed; part of the ranking is time of day (the bottom fifth is the late, cheap, fast-decaying options).
- **What it says for the next design:** (1) the label "win after costs" lets the model score by ranking the cost share, which is known
  at the decision; predict the price move (mid to mid) and subtract the known cost instead; (2) the hurdle is a fixed ~$3.7 a contract,
  so only larger expected moves can clear it (gross of the top fifth rises with the hold); (3) nothing here is a money result.


## DIAGNOSTIC 2: holding to the end of the day (24 Nov 2026, 08:36 AEST; descriptive, no model fitted, not a test)

Prompted by the owner lifting "no hold to the close" (24 Nov). Script `diag_L5O_hold_to_close_v1.py`, output
`~/mm/out/L5O/diag_hold_to_close.log` and `L5O_diag_hold_to_close_v1.json`. v1's 30-minute decision rows; at-the-money single bought
at the ask one minute after the decision, sold at the bid at the quote stamped 15:55. "With the trend" = call if SPY is above the
day's open at the decision, put if below; strength = thirds of the size of that move at each decision time (full-sample thirds, so a
description, not a tradable rule). Intervals: day-block bootstrap.

- **Take every time, hold to 15:55:** calls -7.7% to -20.1% after costs by entry hour (before costs -0.4% to -9.6%); puts -16.5% to
  -20.4% (before costs -6.9% to -12.3%).
- **With or against the move since the open (decisions 10:00-14:00), before costs:** with the trend: weak -8.7%, middle -1.1%, strong
  +6.2% [-3.7%, +16.0%]; against the trend: -12.4%, -10.2%, -15.5% [-24.2%, -6.0%]. After costs, with the trend and strong: -1.1%
  [-10.5%, +8.3%], 4 of 8 positive years, -$6.14 a contract.
- **Same trades by exit:** 60 minutes +2.6% before costs [+0.1%, +5.1%], -1.6% after; 120 minutes +3.9% [-0.5%, +8.5%], -0.4% after;
  15:55 +6.2% [-3.7%, +16.0%], -1.1% after. The mean before costs rises with the hold; the uncertainty rises faster.
- **Still in the outer fifth of the day's range:** +7.4% before, 0.0% after [-9.4%, +9.3%], 5 of 8 years (calls +2.4% after, puts
  -3.2%); strong but pulled back from the extreme: -3.7% after, -$13.93 a contract.
- **Shape of the hold-to-15:55 trade (with the trend, strong):** median -52%, half of the trades lose more than half the premium,
  19% at least double, 10th / 90th percentile -101% / +176%. By year after costs: 2016 +41%, 2017 -83% (47 trades), 2018 +13%,
  2019 -31%, 2020 0%, 2021 -5%, 2022 +4%, 2023 -3%.
- **Reading:** trend continuation shows in the ranking (with the trend beats against it by about 21 points before costs on strong
  moves), but buying and holding to 15:55 is break-even after costs with very wide swings. A few large winners pay for many losers,
  so the value has to come from the exit decision. Nothing here is a money result.
