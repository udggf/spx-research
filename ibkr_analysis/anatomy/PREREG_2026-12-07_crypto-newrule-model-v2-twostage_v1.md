# PREREG 7 Dec 2026: new-rule model v2 - retrain on more history, new inputs, and a second stage (owner: "retrain the model ... two stage models ...
# candle patterns ... Try now")

Written and committed before any new input is built or any model trained. Research only (public Binance spot / futures and Coinbase data); nothing on the
VPS changed. The frozen v1 and its dry-run book (ct-newrule) stay as they are.

## Data roles
- TRAINING HISTORY: 1 Jan 2023 - 31 Dec 2024 (training only, never scored; 2024 was read once by v1 and is now history).
- DEVELOPMENT (choose and tune): 1 Jan 2025 - 6 Dec 2026, monthly walk-forward as v1: month m (Apr 2025 - Dec 2026) is predicted by a model trained on
  2023 - 2024 plus every development month before m. Recency weight: each training window weighs 0.5 ^ (age in months at m / 12) (half-life 12 months).
- RESERVED BACKTEST: 2021 and 2022 (BTC, ETH). Never used to fit or choose. The single frozen v2 candidate is read on them once. (Frozen v1 read them
  today: 2021 58.8% / +2.0% t 1.1; 2022 59.5% / +3.3% t 1.85 - the numbers to beat.)
- Forward: from 7 Dec 2026, the dry-run book's real asks.

## Stage 1 variants (at most three; inputs known at t0-5 s as v1)
- S1-base: v1 inputs and house settings, with the new history and weights.
- S1-candle: base + candle shape on the last closed 1, 5 and 15 minutes (body / range, upper wick / range, lower wick / range, range in bp), 5-minute
  engulfing (+1 / -1 / 0: the last 5-min body reverses and covers the one before), doji (|body| < 10% of range) on 1 and 5 minutes.
- S1-flow: base + Binance USDT perpetual premium index (last closed minute, mean of last 15, change over 15) + last funding rate + Coinbase minus Binance
  (log close gap at the last closed minute, and its change over 5 minutes; Coinbase 5-min return minus Binance's).
- Chosen by development walk-forward: the highest mean per $1 at margin 0.05 (>= 3 a day) at the decision-time price (Amendment 3 of the v1 prereg: fit of
  the highest BUY print in [t0-30, t0-3), 4 - 6 Dec, refit for each variant); ties (within 0.5 point) go to the lower logloss. Logloss, the Amendment-1
  price and margins 0 / 0.03 are shown.

## Stage 2 (on the chosen stage 1)
- Meta-label: for each development month m from Oct 2025, a small model (XGBoost depth 2, min_child_weight 200, eta 0.05, 200 rounds) trained on the
  stage-1 candidate trades (p_side >= fitted price + fee, margin 0) of the out-of-sample stage-1 months before m, label = the trade won. Inputs: p_side,
  fitted price, H60 x side, r15m x side, rsi14 - 50 x side, rv60, range60, vratio, hour, is_eth.
- Trade if stage-2 P(win) >= fitted price + fee + margin2 (0, 0.02, 0.04, chosen on development). Compared with stage 1 alone at margin 0.05 on the same
  months (Oct 2025 - Dec 2026). Stage 2 is kept only if it beats stage 1 alone there by >= 1 point a trade at >= 3 a day.
- Stage 2b (a price model from real asks) waits for >= 7 days of the dry-run book; not part of this prereg.

## Freeze and read
- The chosen stage 1 (+ stage 2 if kept) and its margin are trained on 2023 - 6 Dec 2026 (same weights at 7 Dec 2026), committed, then read on 2021 and on
  2022, once.
- Bar (each of 2021 and 2022): mean per $1 > 0 with t >= 2 at the decision-time price, >= 3 a day, AND better than frozen v1 in that year. The old pilot's
  +8% is shown beside it.

## Expected, written first
- More history and weighting: small gain (logloss -0.0005 to -0.001). Candle shapes: about nothing. Flow inputs: the best chance of a real gain.
  Stage 2: at most 1 - 2 points. On 2021 - 22: better than v1 by 1 - 2 points, t >= 2 in one of the two years at most.

## Development log
- 7 Dec, data: Binance perp premium index 1 min and funding 2021 - 6 Dec 2026 (bulk files + API for 6 Dec); Coinbase 1 min downloading. Candle inputs built
  for every panel (5-min engulfing on ~17% of windows, dojis ~9%; body_15 vs r15m correlation 0.73 - they carry little the returns do not).
- S1-base (v1 inputs, 2023 - 24 history + development months before m, half-life 12 months): logloss 0.68781 (v1 0.68880). Decision-time price refit
  0.464 + 0.087 x table + 0.354 x (p_side - 0.5). Margin 0.05: 4.8 a day, 62.4%, +8.2% a trade (t 5.3, 20/21 months, BTC +7.8%, ETH +8.7%, 2025 +8.0%,
  2026 +8.4%). Margin 0.03: 20.5 a day, 60.0%, +5.8%.
- S1-candle: logloss 0.68796 (worse than base). Margin 0.05: 4.1 a day, +7.2% (t 4.3, 17/21). Worse than base: out.
- Stage 2 (meta-label) on S1-base, Oct 2025 - Dec 2026 (432 days): stage 1 alone margin 0.05: 5.0 a day, 62.7%, +8.75% (14/15 months). Stage 1 + 2:
  margin2 0: 69 a day +3.8%; 0.02: 45 a day +4.9%; 0.04: 18 a day 59.6% +6.2%. Stage 2 does not beat stage 1 alone (needs +1 point): NOT kept. Its most
  confident group (> 0.06 over the hurdle) wins 62.3%, the same as stage 1's own confident trades - with the same inputs it relearns stage 1.
- Dry-run book, first 6 decisions (7 Dec 02:15 - 02:45 UTC): real best ask minus fitted price +0.004 on average (from -0.06 to +0.07); no trade yet.

## Amendment 1 (7 Dec 2026, after the Carbon review `fable_tools/carbon_newrule_review_answer_v1.md`, before any of these is built or run)
Owner: "Go". Three more stage-1 designs join the choice (the chosen-by rule above is unchanged: highest development mean at margin 0.05, >= 3 a day, at the
decision-time price refit per design; ties within 0.5 point to lower logloss). Same training (2023 - 24 + development months before m, half-life 12 months),
same inputs as S1-base (plus the flow block if S1-flow beats S1-base).
- Mechanics: d0 = (55/60) x H60 (the part of the start TWAP already known at t0-5 s leads by this), s_rem = rv60 x sqrt(14 + 1/3) (bp; 14 minutes to the last
  minute plus its 60 s average), z0 = d0 / s_rem. p_mech = 1 - F(-z0), F = the empirical distribution of z_fut = (end 60 s mean - mid at t0-6) / s_rem in the
  training fold.
- M1 "mechanics + lean": (a) XGBoost classifier, house settings, inputs + z0, base_margin = logit(p_mech); (b) XGBoost pseudo-Huber regression (same
  settings) of z_fut on the inputs. Trade if p_side >= price + fee + margin AND the predicted z_fut leans the trade's way.
- M2 "learned scorecard blend": a depth-1 XGBoost (eta 0.05, 300 rounds, min_child_weight 500) with base_margin = logit(p_mech) gives p_sc; p = the 50 / 50
  blend of logit(M1a) and logit(p_sc). Trade if p_side clears price + fee + margin AND the scorecard's own points (logit p_sc - logit p_mech) lean the trade's
  way (the learned "lean gate").
- M3 "calibrated": the better of M1 / M2, Platt-scaled each month on the three previous out-of-sample months (logit p_cal = a + b logit p).
- Diagnostic (development only, does not choose): the decision-time price refit with |H60| / rv60 added; and every design's result by volatility tercile
  (the review's warning that quiet years may be under-priced).
- The panels get two outcome-side columns for this (mid at t0-6 and the end 60 s mean); inputs do not change. 2021 - 22 rows are rebuilt the same way but
  never scored before the single read.
- 7 Dec, Amendment 1 designs (`crypto_newrule_mech_v1.py base`, Apr 2025 - Dec 2026, decision-time price refit per design):
  - Check of the mechanics: Up = (end move + 55/60 x H60 > 0) on 99.94% of development windows.
  - p_mech alone: logloss 0.69072; margin 0.05 4.2 a day, 59.6%, -1.0% (t -0.7). The market prices the mechanics; all edge is in the lean.
  - M1a (classifier on base_margin logit p_mech): logloss 0.68782 (= S1-base). Margin 0.05: 3.0 a day, 63.3%, +3.8% (t 2.1); 0.03: 12.4 a day, +5.2%.
    Price refit charges more for its lean (0.434 x (p_side - 0.5) vs 0.354 for S1-base).
  - M1 with the end-move gate: margin 0.05 2.1 a day, +4.2% (t 1.9); 0.03 10.6 a day, +5.1%. No better.
  - M2 learned scorecard blend + lean-points gate: logloss 0.68766 (best of all designs), but margin 0.05 0.5 a day, -1.6%; 0.03 2.8 a day, +4.2%. The price
    refit tracks its lean even more (0.536).
  - Diagnostic, |H| / vol added to the price fit (M1): coefficient +0.014 per unit; margin 0.05 1.5 a day, +2.6%.
  - By volatility tercile at margin 0.05: M1 low -0.0% / mid +7.6% / high +7.6%; M2 low -8.7% / high +13%; p_mech low -3.0% / high +2.6%.
    S1-base (same split): low +10.6% / mid +9.5% / high +4.7% (0.03: +7.1 / +8.0 / +3.0). The designs disagree on quiet periods: S1-base's quiet-period
    profit may be the price fit under-charging there (the review's warning). Only real asks can settle it; the dry-run book records rv60 with every window.
  - None of M1 / M2 beats S1-base under the choosing rule, so M3 (calibration of the better of M1 / M2) is not run. S1-base leads; S1-flow pending.

## Amendment 2 (7 Dec 2026, ~13:29 AEST, written before the rescoring is run): price the development trades at RECORDED asks, not at the print stand-in
Why: `PREREG_2026-12-07_crypto-price-proxy-check_v1.md` RESULT - on the windows S1-base picks, the real t0-5 s ask is 2.8 - 3.6 cents above the fitted
stand-in price. That prereg's rule: rescore before any freeze. This amendment is that rescoring. Nothing here reads 2021 - 22.
- S1-flow (perp premium, funding, Coinbase gap) is logged below first; the variant choice was made at the old price as the rule above says.
- Real-ask fit (script `crypto_newrule_askfit_v1.py`): on the 3,416 old-rule windows with a recorded t0-5 s book (16 Nov - 4 Dec 2026, both sides),
  ask = a + b * table price + c * (the model's chance for that side - 0.5), least squares, the same three terms as the stand-in fit. The model's chance is
  the walk-forward one (those windows were never trained on when predicted).
- Rescore S1-base on all of Apr 2025 - Dec 2026 with that fit as the price: buy the likelier side if p_side >= price + fee + margin, margins 0.03 and 0.05.
- Direct check, no fit at all: on the 3,416 windows themselves, buy at the RECORDED ask if p_side >= ask + fee + margin (0, 0.03, 0.05); win and
  return per $1 at that ask, outcome by the new rule (rebuilt). Small sample; reported with its t.
- Diagnostic only (not a rule): the fit with two more terms (side-aligned H60 / rv60, side-aligned last-5 s move) to see how much of the ask they explain.
- Known bias: these asks are from old-rule markets, where the head-start side cost about 1 cent more than new-rule prints suggest, so this price is if
  anything a little dear. The fit is made on 19 days inside development (in-sample for the price, not for the model).
- Freeze bar at this price (replaces "highest mean at the decision-time price" for the freeze decision): S1-base is frozen and reads 2021 - 22 once only if
  margin 0.05 gives mean >= +4% a trade with t >= 2 and >= 2 trades a day. Below that: no freeze, 2021 - 22 stay unread, and the next model work is named
  in the log (volatility forecast for the remaining 15 minutes; second-by-second order flow; stage 2 on the dry-run book's real asks).
- Expected, written first: about +2 to +3% at margin 0.05 with fewer trades (roughly 2 - 3 a day); direct check positive but not significant. Below the bar.

## Development log, continued (7 Dec 2026, ~13:31 AEST)
- S1-flow (22 inputs + perp premium now / 15-min mean / 15-min change, funding, Coinbase minus Binance gap; `crypto_newrule_wf2_v1.py s1flow`):
  logloss 0.68783 (S1-base 0.68781); margin 0.05 at the decision-time price: 4.1 a day, 62.2%, +6.8% a trade (t 4.1), 15 of 21 months
  (S1-base 4.8 a day, 62.4%, +8.2%, t 5.3, 20 of 21). NOT KEPT: no gain in logloss, lower mean. Stage 1 stays S1-base.
- Amendment 2 RESULT (`crypto_newrule_askfit_v1.py s1base`): BELOW THE FREEZE BAR. No freeze; 2021 - 22 stay unread.
  - Real-ask fit on 6,832 side-asks: ask = 0.179 + 0.635 * table + 0.641 * (p_side - 0.5), resid sd 0.028. The real ask moves 0.64 for each point of the
    model's lean (the print stand-in said 0.33): on average the market already prices about two thirds of what the model sees.
  - S1-base at that price: margin 0.05 - no trades at all; margin 0.03 - 115 trades in 20 months, 58.3%, -4.9% a trade (t -0.6).
    Expected (+2 to +3%, 2 - 3 a day) was wrong: against the AVERAGE real ask there is no edge left to trade.
  - Direct check at the RECORDED ask (3,416 windows, 17.8 days, new-rule outcome): margin 0: 1,083 trades, 54.3%, +0.5% (t 0.2);
    margin 0.03: 236 (13 a day), 59.3% at ask 0.511, +12.1% (t 1.98); margin 0.05: 58 (3.3 a day), 63.8% at 0.493, +24.2% (t 1.94).
    By model-minus-ask bucket the return rises in order: <= -3c -9.0%, -3..0 -5.9%, 0..2c -1.4%, 2..4c +2.1%, > 4c +7.1%.
    Margin 0.03 by week: +12.5% / +15.2% / +7.2%; with H +11.5% (164), against H +13.5% (72); BTC +8.5%, ETH +19.7%.
    Frozen v1 on the same windows: margin 0.03 +6.1% (t 1.0), margin 0.05 +11.0% (t 1.0, 80 trades); last week -8.3%.
  - Reading: the edge is not "model against the usual price" (that is priced) but "model against the ask at that moment": about 7% of windows have an
    ask 3+ cents under the model's chance, and those won 59% at about 0.51. One-sided t about 2 on 18 days, mixed rule (old-rule asks, new-rule
    outcome), so NOT proven. History before 16 Nov has no asks, so no back-test can settle it; the dry-run book can (192 real books a day; its
    column take_ask_m05 is this rule at margin 0.05, and every book is kept so margin 0.03 can be scored too).
- Next, named: (1) dry-run read of "buy when p_side >= real ask + fee + margin" on new-rule windows - prereg before the first read;
  (2) stage 2 on real asks (inputs: p_side minus ask, spread, Up/Down depth, ask change t0-20 -> t0-5), first fit on the 3,416 old-rule books;
  (3) volatility forecast for the remaining 15 minutes as a stage-1 input; (4) Antigravity's second-by-second order-flow inputs.

## Amendment 3 (7 Dec 2026, ~13:42 AEST, before it is run): stage 2 on real asks, first fit on the old pilot's 3,482 recorded books
Owner, 7 Dec: "Do those now". Carbon review #2: a second stage must know something stage 1 does not - the real book.
- Rows: every window with a recorded t0-5 s book (16 Nov - 4 Dec 2026), S1-base walk-forward side. Label: that side won at the ACTUAL settlement.
- Inputs known at t0-5 s: logit of the model's chance; logit of the best ask; ask minus bid on that side; ask_up + ask_dn - 1; log of dollars at the
  best ask; head start aligned to the side. Model: logistic regression on standardised inputs (few parameters; 3,482 rows cannot carry more).
- Test: leave one week out (16 - 22 Nov, 23 - 29 Nov, 30 Nov - 4 Dec); every row scored by the fit that did not see its week.
- Rules compared on those rows, return at the recorded ask and actual settlement: S1 = p_side >= ask + fee + 0.03 (the forward rule);
  S2 = stage-2 chance >= ask + fee + 0.03; GATE = S1 and stage-2 chance >= ask + fee.
- Kept only if S2 or GATE beats S1's mean by >= 2 points a trade with >= 150 trades and all three weeks positive. Script `crypto_newrule_stage2ask_v1.py`.
- Expected, written first: not kept (too few rows; the ask is already in S1's rule). The coefficients are reported either way: do spread, depth or
  the two asks' sum carry anything.
