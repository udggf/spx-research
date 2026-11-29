# Stage 4 CMB: combining strategies and using each one under the right conditions (Claude, 23 Nov 2026, 17:25 AEST)
**Owner:** "look at the combination of strategy ... and identify how we can improve those strategies. Or the better utilization of
different strategies under [different conditions]".
- Fixed BEFORE any outcome is touched.
- No model is refitted: it uses only the SAVED out-of-sample predictions of the 6 strategy-menu models (`stage4_menu_out_v1/`) and
  P2 (`stage4_P2_out_v1/`).
- Each saved prediction for a row in test years (a, b) came from a model trained without those years, so the rules below, which have
  no fitted parameters, are out-of-sample.

## Conditions (causal at row m, no labels; from the local minute matrix)
| Dimension | Buckets |
|---|---|
| Time of day | AM = 599 / 629 / 659 / 689; MID = 719 / 749 / 779 / 809; PM = 839 / 869 / 899 |
| Volatility | R_volratio = `L1_rv60_bp` / its median at the same minute over the previous 20 sessions (as in the menu); terciles |
| Trend efficiency | R_er_60 = abs(close_m - close_{m-60}) / the sum of abs(1-minute moves) over those 60 minutes; terciles |
| VIX | `L4_vix_pct252_prev`; terciles |
| Gap | abs(`B_gap_bp`) / `L1_atr_bp_daily`; terciles |
Terciles are cut over all decision rows (label-free).

## Part A: conditional map (EXPLORATORY; no pass rule, nothing claimed from it)
- **Cells:** for each strategy (S1 trend, S2 VWAP fade, S3 opening-range breakout, S4 level reversal, S5 flow to the close, S6 kit
  setups) x each of the 15 condition buckets.
- **Reported per cell:** rows; win rate; mean net (bp) with a 95% day-block interval; the meta-model's AUC.
- **Also reported:** how many of the 90 cells have a mean-net interval above 0, against about 2 expected by chance.
- **What it is for:** a cell that looks good is a HYPOTHESIS for the 2024-25 lockbox or forward paper, never a result on 2016-23.

## Part B: chooser (the owner's "use the right strategy at each decision point")
- **B1 best-probability chooser.** At every 30-minute decision point with at least one armed strategy:
  - pick the armed strategy with the highest saved out-of-sample win probability;
  - score = that probability; label = that strategy's trade won (net > 0).
- **Reported:**
  - pooled AUC with a 97.5% day-block interval (2,000 resamples);
  - years > 0.50;
  - share of decision points and mean net when the score > 0.5;
  - which strategies it picks.
- **Control:** a random armed strategy at each decision point (200 draws, seeds 0-199); the AUC of its probability against its own
  outcome.
- **B1 PASS:**
  - AUC >= 0.60;
  - interval lower end > 0.50;
  - >= 7 / 8 years > 0.50;
  - above the control's 95th percentile.

## Part C: combination (the strategies vote on direction, P2 included)
- **Rows:** P2's 8 decision times. Labels are P2's C2 long and short (hold to the flat bar, $0.029).
- **Components:**
  - P2's direction (p_long - p_short);
  - each armed menu strategy's vote, side x (2p - 1).
- **Combining:** each component is divided by its standard deviation over all rows where it exists (label-free); then
  D = the sum of the available components (unarmed = 0).
- **Heads:** long scores D; short scores -D.
- **Reported:**
  - AUC with a 97.5% interval;
  - years;
  - the paired Delta vs P2 alone (p_long for the long head, p_short for the short head) with a day-block interval.
- **C PASS (per head):**
  - AUC >= 0.60;
  - interval lower end > 0.50;
  - >= 7 / 8 years;
  - paired Delta interval lower end > 0.

## Ledger and prior
- **Ledger:** B1 +1, C +2: strict N 428,627 -> 428,630. Part A is exploratory and is not counted, because nothing is selected from it.
- **Prior:**
  - B1 0.53-0.55: the menu models' regime inputs carried only 3-8% weight, and trend / fade were below 0.5 out of sample.
  - C 0.55-0.56: a blend can cut noise but cannot add information.
  - 0.60 is unlikely.

## RESULT (23 Nov 2026, 17:30 AEST; train2, saved predictions only; `stage4_cmb_out_v1/`): FAIL. Combining or switching strategies does not help.
**Part A, conditional map (exploratory):**
- **No cell makes money:** of 90 strategy x condition cells, **0** have a mean-net interval above 0 (about 2 expected by chance), and **40** are below 0.
- **By strategy:** in every time-of-day, volatility, trend, VIX and gap bucket, each of the six strategies loses after costs (-0.0 to -5 bp a trade). The exceptions are a few cells near 0 with intervals that include 0.
- **Meta-model AUC by cell:** 0.44-0.57. The best are the opening-range breakout in high volatility (0.568) and the AM (0.560), and flow to the close on mid-size gaps (0.562). That is what the maximum of 90 noisy cells looks like; nothing is claimed.

**Part B, best-probability chooser:**
- **Score:** AUC **0.520** [0.504, 0.535], 7 / 8 years.
- **Against the control:** BELOW the random-strategy control (mean 0.529, 95th percentile 0.533).
- **Why:** picking the most confident model favours the over-confident ones.
- **Picks:** flow 51%, level 19%, kit 13%, breakout 9%, trend 6%, fade 2%. Mean net when score > 0.5: -1.0 bp.

**Part C, combination vote with P2:**
- **Score:** long **0.532** [0.514, 0.549], short **0.534** [0.516, 0.550], both WORSE than P2 alone (Delta -0.004 / -0.014).
- **Why:** the price-based strategies' votes are close to uncorrelated with P2 (-0.05 to 0.32) because they carry noise, not a second signal. Adding them dilutes P2's flow information.

**Reading:**
- Using the strategies "under the right conditions" does not work on 2016-23. There is no condition in which any of the six price-bar strategies earns after costs.
- A chooser picks worse than random.
- A vote of all strategies scores below the flow model alone.
- The only direction information remains the options flow (P2 / C2f, and TSLA's own flow).

**Ledger:** +3 -> strict N 428,630.
