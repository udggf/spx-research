# Stage 5 L5-M: the model chooses the strategy (Claude, 23 Nov 2026, 17:43 AEST)
**Owner:** "Layer Five ... the model or the neural network choosing the strategy ... It wasn't me picking it up"; "No need review
you just run".
- Fixed BEFORE any outcome is touched.
- No human strategy, setup or playbook is given. The model reads all the layer information and scores every possible trade; a
  mechanical rule takes the best one.

## Decision points
- Every 30 minutes, 599 .. 899 (11 a day; 599 .. 719 on early closes), 2016-2023.
- Rows with a forward-filled minute at m or m + 1 are skipped (the menu's rows).

## The trade space (14 heads; what the model chooses between, not strategies)
- **Side:** long or short.
- **Holding times and exits (7 each side):**
  - H15: exit at the open of bar entry + 15;
  - H60: exit at the open of bar entry + 60;
  - H60S: the same, with a stop at 1 H;
  - HC: exit at the open of the flat bar 958 (778 on early closes);
  - HCS: the same, with a stop at 1 H;
  - HN: exit at the next day's 09:30 open;
  - H3D: exit at the open of the flat bar three sessions later.
- **Price rules:**
  - Entry is the open of bar m + 1, and intraday exits are capped at the flat bar.
  - The stop (H = previous day's ATR(14) x sqrt(60 / 390), the menu's unit) is checked from the entry bar. It fills at the stop, or
    at a bar's open that is beyond it (the menu's simulator).
- **Costs:** $0.029 a share round trip.
- **Dividends:** for HN / H3D, a long receives and a short pays each dividend whose ex-date falls inside the hold (`W.div`). Short
  borrow is ignored (about 0.25 bp over 3 nights).
- **Label:** net > 0.

## Inputs (57; all layers, causal at row m)
- the menu / C2f's 41 fixed layer inputs: regime states L1, volatility, levels L2, volume L3a, calendar and VIX L4, Playbook B's
  RSI state;
- the 12 L3f options-flow inputs;
- the 4 intraday regime inputs (R_volratio, R_er_30, R_er_60, R_range_pos).

## Model and validation (P2's, unchanged)
- **Scaling, weights and model:**
  - robust scaling clipped to [-4, 4];
  - return-magnitude weights raked by minute and class;
  - logistic regression C = 0.005 + LightGBM (depth 2, min_child 150, 100 trees, learning rate 0.03, reg_lambda 25).
- **Validation:** purged calendar-year CPCV over 28 splits. The purge and embargo use each head's exit day.

## The policy (mechanical; how the strategy emerges)
- **Expected value per head, per split:**
  - EV = p x (mean net of winning training trades) - (1 - p) x (mean |net| of losing training trades), from training rows only;
  - each row's 7 out-of-sample EVs are averaged.
- **Choice:** at each decision point, take the head with the highest EV if EV > 0; otherwise stand aside.
- **Reported (descriptive, not a money test):**
  - which trades it takes (the model's strategy);
  - share of decision points traded;
  - mean net and win rate of taken trades, by year;
  - AUC of the chosen EV against the chosen trade's win;
  - a random-trade control (the same number of trades, random head and decision point; 200 draws).
- Overlapping positions are not managed here. That is a money-test question.

## Pass rule (owner's bar), per head
- out-of-sample AUC >= 0.60;
- **99.64%** day-block interval lower end > 0.50 (Bonferroni over 14 heads; 2,000 resamples);
- >= 7 / 8 years > 0.50;
- in-sample minus out-of-sample gap <= 0.05.
- A money test is considered only for a head that passes.

## Ledger and prior
- **Ledger:** +14 -> strict N 428,632 -> 428,646.
- **Prior:**
  - the volatility-sensitive stop heads and the to-the-close heads 0.53-0.56;
  - H15 about 0.52;
  - HN / H3D 0.51-0.54.
  - 0.60 is unlikely on any head. The policy shows what the model would choose to do.

## RESULT (23 Nov 2026, 18:00 AEST; train2, 932 s; `stage5_L5M_out_v1/`): FAIL. No head reaches 0.60.
| Head (long / short) | H15 | H60 | H60S | HC | HCS | HN | H3D |
|---|---|---|---|---|---|---|---|
| AUC | 0.519 / 0.537 | 0.522 / 0.531 | 0.519 / 0.528 | 0.549 / 0.552 | 0.537 / 0.546 | 0.503 / 0.507 | 0.480 / 0.482 |
- **Multi-day heads overfit:** in-sample 0.59-0.62 against out-of-sample 0.48-0.51.
- **The policy as written is INVALID.**
  - The class-balanced p is not calibrated, so EV favoured rare-win heads. It traded at 100% of decision points, picked "short 3 days"
    50% of the time, and lost 16 bp a trade.
- **Fix, applied after seeing the invalid result** (prior correction; see v2 Amendment 2):
  - fixed exits: picks "long 3 days" 79% of the time, +7.35 bp a trade, negative in 2018 and 2022 (always long 3 days: +16 bp);
  - change of mind (not pre-registered for v1; counted +1): +538 bp a year against random +385 (95th percentile 1,032) and SPY
    buy-and-hold about +1,444 bp a year.
- **Ledger:** +14 heads, +1 for v1's change-of-mind run.
