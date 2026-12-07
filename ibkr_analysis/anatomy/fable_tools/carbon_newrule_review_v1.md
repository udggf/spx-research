You are asked to REVIEW a design and say what you would do differently. The owner's words are quoted as written. Be concrete and honest: for each point say how likely it is to help and how to test it. Creativity is welcome; pessimism for its own sake is not.

**The owner, 7 Dec 2026:** "Ask it whether it would do this design as well, or would it potentially add scorecard design? Ask it to review the current, then anything it would have done to enhance it." Earlier the same day: "I think at this stage, like the old pilot ... we'll have to have two stage models ... model lean is important" and "Only look at cut cost if no more input or things improve model" (improve the model and inputs first; loss-cutting such as early exit or stops only after that is exhausted).

**Goal:** a consistent strategy that turns about US$5,000 into US$50,000 a year. Paper first; money only on the owner's word.

## The market
Polymarket 15-minute "Bitcoin / Ethereum Up or Down" markets, one every 15 minutes per coin. Since 4 Dec 2026 16:45 UTC the rule is: Up if the 60-second Chainlink TWAP at the END of the window is >= the 60-second TWAP at the START (the 60 s before the open). Before that, the end was compared with the price at the start. A share pays $1 if right. Taker fee 0.07 x p x (1 - p) per share. We rebuild the outcome from Binance 1-second mids (matched 431 of 432 real settlements).

## What happened so far
- Old live pilot (old rule): buy the side of the "head start" H = log mid at t0-6 s minus the mean of the last 55 s, |H| >= 3 bp, only when a separate early model (4 XGBoost members on 1-minute TA, trained 2025 - Nov 2026) leans the same way. Live, 24 Nov - 4 Dec: 44 fills at 0.544, 68% won, +21% a trade (small sample); its paper book 61.4% of 497 (about +8% a trade). It stopped when the rule changed.
- Under the new rule that same two-stage setup wins 57.8% of 2,273 on history, about break-even; the market now prices the head start.

## Current design (v1, frozen) and v2 (in development)
- One XGBoost P(Up) at t0-5 s (eta 0.05, depth 4, min_child_weight 500, subsample / colsample 0.7, 300 rounds). 22 inputs: H30 / H60 / H90 (newest 1 s mid minus mean of last k s), share of H made in the last 10 s, last-5 s move, 60 s range; 1-minute returns over 1 / 3 / 5 / 15 / 60 / 240 min, RSI14, 60-min realized vol, volume last 15 min vs prior hour, taker-buy share last 5 / 15 min; the other coin's H60 and 5-min return; hour, weekday, coin.
- Side = the more likely side. Price: we only have real new-rule prints for 4 - 6 Dec 2026, so the price is a fitted line from 589 real side-prices (highest BUY print in [t0-30, t0-3)): price = 0.434 + 0.145 x (H-bin table price) + 0.332 x (p_side - 0.5). The market already prices about a third of the model's lean. Buy if p_side >= price + fee + 0.05 (about 5 - 6 trades a day).
- Walk-forward by month on Jan 2025 - Dec 2026 (development); reserved years read once per frozen candidate.
- v1 results at that price (each year never trained on): 2021 58.8% / +2.0% a trade (t 1.1); 2022 59.5% / +3.3% (t 1.85); 2023 61.5% / +7.2% (t 3.6); 2024 61.2% / +6.5% (t 3.7). Priced at the open-print fit instead (highest BUY print in [t0-10, t0+10)), 2024 is +1.7% and 2021 - 22 lose. The decision-time price was chosen after seeing that it helps (written down as such).
- v2 development so far: same inputs, trained on 2023 - 2024 plus earlier development months, half-life 12 months: logloss 0.6878 (v1 0.6888), +8.2% a trade at margin 0.05 on Apr 2025 - Dec 2026, 20 of 21 months positive. Adding candle-shape inputs (body / wick / range on 1, 5, 15 min, 5-min engulfing, doji): worse. A stage-2 meta-label (small model trained on stage-1 candidate trades, label = won, inputs p_side, price, aligned H / r15 / RSI, vol, hour, coin): no better than stage 1 alone (its most confident group wins 62.3%, the same as stage 1's). Running now: Binance perp premium index, funding, Coinbase minus Binance price gap. Handed to another agent next: second-by-second taker order flow (aggTrades, last 10 / 30 / 60 s).
- A dry-run book on the server now records the real order book at t0-5 s for every window (first 6 windows: real ask minus fitted price +0.004 on average). A forward read of the frozen v1 is fixed for 21 Dec.
- Reserved: 2021 - 22 for v2's single read; forward windows from 7 Dec.

## Questions
1. Would you build it this way? What would you keep, and what would you change first?
2. Would you add a SCORECARD design (points for conditions such as head-start size, late share, momentum agreement, cross-coin agreement, flow agreement, volatility regime; trade when the score passes a threshold), either instead of the tree, as a second stage, or as a check on the tree? Say concretely how you would build it so it is learned, not hand-set (the owner dislikes hard-coded rules, which never worked well here), and whether it is likely to beat or add to the tree on this problem.
3. Review the current work critically: anything that could make +6 to +8% a trade on paper become about zero live (price, selection, leakage, regime, the outcome rebuild, the fitted price, multiple looks).
4. What would you have done to enhance it: inputs, model form, labels or targets (for example predicting the end-minus-start TWAP size, not just its sign), two-stage designs where the second stage knows something new, how to use the coming real asks. Rank your top five by expected gain, each with a test that can run on development data without touching the reserved years.

Keep it under about 1,800 words. Plain language, short paragraphs.
