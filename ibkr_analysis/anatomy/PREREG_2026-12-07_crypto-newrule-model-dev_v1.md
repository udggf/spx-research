# PREREG 7 Dec 2026: build a model for the NEW 15-minute crypto rule, with a reserved backtest year (owner: "Keep improving the model ... must back to
# previous model high. Remember to leave a period for backtest always")

Written and committed before any model is trained. Research only: Binance public prices; nothing on the VPS changed; no orders.

## Reserved for backtest (never used to fit, choose inputs, or tune)
- ALL of 2024 (1 Jan - 31 Dec 2024, BTC and ETH). Never touched by any earlier test or by the old model (trained from 1 Jan 2025).
- Forward: every window from 7 Dec 2026 00:00 UTC on (real new-rule markets, real prints), scored later.
- A frozen candidate (model file, inputs, trade rule, all committed) is read on 2024 once. At most 3 candidates are read on 2024 today; every read is
  reported, failed ones included.

## Development data (fit and tune here only)
- BTC and ETH windows 1 Jan 2025 - 6 Dec 2026. Binance 1-second high/low (mid) and volume, 1-minute candles (close, volume, taker volume).
- Target: the rebuilt NEW rule (60 s mean of log mid over [t0+840, t0+900) >= over [t0-60, t0)), which matched 431 of 432 real settlements.
- Walk-forward by month: train on all development months before month m, predict m; the first predicted month is Apr 2025 (Jan - Mar 2025 train only).

## Inputs v1 (all known at t0-5 s: 1-second bars up to t0-6, 1-minute candles closed by t0-60)
- 1 s: H30, H60, H90 (newest bar minus the mean of the last k s), late share (last 10 s of H60), last-5 s move, 60 s range.
- 1 min: returns over 1, 3, 5, 15, 60, 240 min; RSI14; 60-min realized vol; volume last 15 min / prior 60; taker share last 5 and 15 min.
- Cross: the other coin's H60 and 5-min return. Time: hour, weekday. Coin.
- Model: XGBoost P(Up) (the house's member settings: eta 0.05, depth 4, min_child_weight 500, subsample / colsample 0.7, 300 rounds).

## Trade rule and price
- Side = the more likely side. Price = the average highest BUY print near the open [t0-10, t0+10) on the real new-rule markets (4 - 6 Dec 2026), in bins of
  the side's alignment with H60 (H60 x side sign: <= -8, -8 to -3, -3 to 3, 3 to 5, 5 to 8, 8 to 12, 12 to 20, >= 20 bp); a bin with fewer than 15
  priced windows is not traded. Fee 0.07 p (1 - p). Buy only if P(side) >= break-even + margin; the margin (0, 0.01, 0.02, 0.03, 0.05) and up to three
  input / setting variants are chosen on development walk-forward only, each run logged below.

## The bar ("previous model high")
- The old pilot's setup under the OLD rule on real settlements (24 Nov - 4 Dec 2026): 61.4% of 497 at about 0.55 = about +8% a trade.
- A candidate reaches the bar if, on 2024: mean result >= +8% a trade at the table prices, at least 3 trades a day on average, t >= 2, positive for BTC and
  ETH, and in both halves of 2024. It also must beat "H60 >= 3 bp alone" on the same 2024 windows.
- Reaching the bar on 2024 leads to the forward check (from 7 Dec, real prints) and then paper; money only on the owner's word.

## Expected, written first
- The new rule removed ~4 points from the head start; a model with more inputs may win back 1-3. Reaching +8% on 2024 is possible but unlikely today.

## Development log
(each walk-forward run: date, variant, margin, trades a day, win rate, mean per $1; filled in as it runs)
- 7 Dec, data: Binance 1 s (bulk daily files + the VPS copy + API for 6 Dec), 1 min candles to 6 Dec 23:59 UTC (cut there: 7 Dec on is forward-reserved).
  Panel `crypto_newrule_panel_v1.py dev`: 135,360 BTC + ETH windows, none dropped; outcome and H60 equal the earlier rebuild on all 50,874 shared windows.
  Price table `price_table_newrule_v1.json` (real prints 4 Dec 16:45 - 6 Dec): against-H side 0.47 - 0.49, flat (-3..3) 0.519, with-H 0.546 - 0.627; every bin >= 20.
- 7 Dec, run v1 (`crypto_newrule_wf_v1.py v1`, all inputs v1, house settings), Apr 2025 - 6 Dec 2026, 118,080 windows, 615 days, logloss 0.6888 (flip 0.6931).
  At TABLE prices: margin 0: 91 a day, 55.6%, +2.9% a trade; 0.01: 70, +4.1%; 0.02: 51, +5.0%; 0.03: 36, 57.6%, +6.6%; 0.05: 16.5, 58.5%, +8.4% (t 9.3,
  20/21 months, BTC +8.5%, ETH +8.4%). H60 >= 3 alone: 56.1%, -1.6%. Most picks are flat windows (|H60| < 3) at 0.519.
- 7 Dec, price check (`crypto_newrule_pricecheck_v1.py`, real 4 - 6 Dec windows, development): the real open price of the model's pick is 3 - 4 cents
  ABOVE the table (margin 0.05: table 0.531, real 0.573, n 44). The table, binned by H60 only, misses what the market sees beside H60.

## Amendment 1 (7 Dec 2026, before any 2024 read): price = fitted real price, not the H60 table
- Fitted on the 792 real side-prices of 4 - 6 Dec (`crypto_newrule_pricefit_v1.py`): real = 0.271 + 0.479 x table + 0.414 x (p_side - 0.5)
  (se 0.03 / 0.06 / 0.03; residual sd 0.042). The market already prices about 41% of the model's lean.
- From now on every development score and the 2024 read use the fitted price for the candidate's own p (refit on the same 4 - 6 Dec windows for each
  variant), buy only if p_side >= fitted price + fee + margin. The bar is unchanged (+8% a trade at that price, >= 3 a day, t >= 2, BTC, ETH, both halves).
- v1 at the fitted price: margin 0: 41 a day, -0.3%; 0.01: 22, +0.4%; 0.02: 10, +0.6%; 0.03: 4.3 a day, 61.7%, +4.0% (t 2.5, 17/21 months, BTC +5.9%,
  ETH +2.2%, 2025 +1.5%, 2026 +5.3%); 0.05: 0.4 a day. Below the bar.
- Next on development: variant v2 (more 1 s inputs the market may not watch: H300, H900, 60 s 1 s-return vol, position in the last 15 min range; larger model:
  depth 6, min_child_weight 200, eta 0.03, 600 rounds).
- 7 Dec, run v2 (v1 + H300, H900, 60 s 1 s-return vol, place in 15-min range; depth 6, min_child_weight 200, eta 0.03, 600 rounds): logloss 0.6899 (worse
  than v1). Fitted price (refit: real = 0.199 + 0.619 x table + 0.307 x (p_side - 0.5)): best margin 0.05, 7.3 a day, +1.0% (t 0.8). Worse than v1: dropped.

## Amendment 2 (7 Dec 2026, before any 2024 read): variant v3 = v1 with 2023 added as TRAINING-ONLY history
- v1 scored +1.5% a trade in 2025 months (3 - 11 months of training) and +5.3% in 2026 months (12 - 23 months), so more history may help.
- v3: v1 inputs and house settings; each predicted month m (Apr 2025 - Dec 2026, unchanged) is trained on 1 Jan - 31 Dec 2023 plus every development
  month before m. 2023 windows are never predicted or scored. The 2023 panel loads no 2024 file (no padding past 31 Dec 2023 23:59:59).
- 2024 stays sealed. This is the third and last variant; after it, one candidate (the better of v1 / v3 and its margin, chosen on development at the fitted
  price) is frozen and read on 2024 once, or none if neither reaches +4% a trade at >= 3 a day on development.
- 7 Dec, run v3 (v1 + 2023 training-only history): logloss 0.6884 (best). Table price: margin 0.03 +7.2% (21/21 months), 0.05 +9.1%. Amendment-1 price (refit
  0.276 + 0.470 x table + 0.428 x (p_side - 0.5)): margin 0.03 4.4 a day +2.3% (t 1.5); 0.05 0.4 a day. v1 at margin 0.03 was +3.95%: by Amendment 2 neither
  reached +4%, so under Amendment 1 pricing nothing is read on 2024.
- 7 Dec, pricing check: the Amendment-1 price uses prints up to t0+10, i.e. after the decision (t0-5); if the model is right about the next seconds, those prints
  already carry its edge. Real prints just before the open: a BUY print in [t0-60, t0-3) for 91% of side-windows, in [t0-30, t0-3) for 68%.
  Refit on the highest BUY print in [t0-30, t0-3) (589 side-prices, 4 - 6 Dec): v1 real = 0.434 + 0.145 x table + 0.332 x (p_side - 0.5) (resid sd 0.037).
  v1 at this price: margin 0.03 21.9 a day 58.9% +4.3% (t 5.8, 15/21); 0.05 5.5 a day 61.3% +7.1% (t 4.8, 18/21, BTC +7.6%, ETH +6.7%, 2025 +5.1%,
  2026 +8.2%). v3: margin 0.03 21.9 a day +4.9% (t 6.6, 19/21); 0.05 5.7 a day +6.1%.

## Amendment 3 (7 Dec 2026, written after the pricing check above and before any 2024 read)
- Chosen AFTER seeing that it helps, so it is weaker evidence: the price is the decision-time fit (highest BUY print in [t0-30, t0-3), 4 - 6 Dec), frozen
  with the v1 coefficients above. 2024 can test the model's win rate only; it cannot test the price (no new-rule market existed). The price is tested only
  forward, on real asks from 7 Dec on.
- ONE candidate (highest development mean with >= 3 a day): v1, margin 0.05, decision-time price. Final model = v1 inputs and settings trained on all
  development windows (1 Jan 2025 - 6 Dec 2026); model file, price fit and script committed before the 2024 panel is built.
- 2024 read (once): the bar as written (>= +8% a trade at the decision-time price, >= 3 a day, t >= 2, BTC > 0, ETH > 0, both halves > 0) and it must beat
  "H60 >= 3 alone" priced by the mean decision-time print of its H60 bin. Shown beside it, not deciding: the same trades at the Amendment-1 price.
- Expected, written first: below the bar; about +4 to +7% a trade (development +7.1%, and a year 2 years older than training may be weaker).

## RESULT (7 Dec 2026, the single 2024 read): BELOW THE BAR - +6.5% a trade on 2024, all checks but the +8% one pass; the price is still unproven
Frozen candidate `frozen_newrule_v1/` (commit bc44c45: v1 trained on 1 Jan 2025 - 6 Dec 2026, margin 0.05, decision-time price). 2024 panel: 70,272 windows,
none dropped. Output `frozen_newrule_v1/read2024_v1.json`. (The freeze commit held the settings and the model sha256 but not the model file, which .gitignore skipped; the file, matching that sha256, is added with this RESULT.) The first read crashed while writing its file (a numpy true/false in the checks) before anything was
printed or looked at; only the writing was fixed and the same frozen computation was run again.
- Candidate: 2,319 trades, 6.3 a day, 61.2% won at an average 0.557, +6.5% a trade (t 3.7). BTC +6.1%, ETH +6.9%; Jan - Jun +7.5%, Jul - Dec +5.6%;
  11 of 12 months positive. Logloss 0.6883 (development 0.6888): the model reads 2024, two years older than its training, as well as its own walk-forward.
- Checks: +8% a trade NO; >= 3 a day yes; t >= 2 yes; BTC, ETH, both halves yes; beats "H60 >= 3 alone" yes (+2.5% at the same decision-time bin prices,
  55.1% of 15,814).
- Same trades at the Amendment-1 price (prints to t0+10): 0.585, +1.7% (t 1.0). The whole gap between +1.7% and +6.5% is the price assumption, which 2024
  cannot test; the pre-open prints are partly stale (the with-H side cost 0.51 - 0.55 before the open against 0.55 - 0.63 at it).
- Against what was written first ("+4 to +7%, below the bar"): +6.5%, below the bar, as expected.
- What this means: the model's skill is real and stable (61% on a year it never saw); whether it pays depends on the price we actually get. The old pilot's
  live fills averaged 0.544, under both price lines here.
- Next test: the price, forward, with no new process. From 7 Dec 00:00 UTC, score the frozen candidate after the fact on public prints (data-api v2) for
  three entries: taker at the decision-time print, taker at the open print, and a resting bid at the decision-time price filled only if a later SELL print
  reaches it (no taker fee). Prereg before scoring; read at 150 candidate trades (about 3.5 weeks at 6 a day) or earlier with margin 0.03 as a shown line.
