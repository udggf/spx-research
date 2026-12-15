# Dynamic exit paper v1, 15 Dec 2026

Diagnostic only, no trading or deployment. Minute 7 and 9 results and the existing W15
entry simulations are already known. Freeze this protocol before fitting or evaluating.
No reserved Dec 12–18 or later 15m books, no forward judge, no paid pulls.

Fit on all available four-coin (BTC ETH SOL XRP) spot windows Jan 2025 through July 2026.
Check direction separately on Aug–Nov 2026 all windows, including untraded. Use the
Binance final minute vs pre-open minute mean log midpoint as a training proxy. Fit one
symmetric ridge logistic model, no intercept, penalty 500 on summed loss, no tuning.
All minutes 7 to 14, only completed seconds strictly before decision minus 2 seconds.
Features include signed lead in remaining-volatility units, time, trailing volatility,
momentum, 2-minute lead decay, BTC/ETH confirmation, Bollinger location, exhaustion
and failed breaks of 20 prior five-minute bars. Down probability complements Up.
Compare squared probability error with a simple normal lead/volatility estimate.
Never use future inputs to choose a sell. Coin spot and official market settlement can differ.

Economic replay only on the same 705 W15 dip filled simulations, actual source settlement.
At each whole minute 7 through 14 after entry+2s, require a fresh two-sided quote (<=5s).
PMData only 7–10, synthetic Down side from Up as in existing simulator, underlying update
age unavailable. Zenodo and December 11 use available quotes through 14. Missing quote = hold.
Primary: sell when the held side weakened in 120s or has exhaustion/failed breakout,
AND the limit bid net of fee exceeds model hold probability by >=3c. Limit = displayed
bid less 1c (floor 1c). Unfilled attempts may retry next minute. Stop after first sale.
Base arrival 1s, stress 2s with extra 1c haircut within limit, 250ms diagnostic excluding
Zenodo. Coefficients .05 BTC and .01 others times p(1-p). Separate profit protection
and loss cuts by decision bid net vs all-in cost. Secondary comparisons: profit only,
loss only, value only, minute 7 warning, and simple normal probability with same gate.
Show indicative 1-share results, risk, day-cluster bootstrap, winners forgone and losses
recovered. Report a separate five-share depth check only where actual size exists. No size
imputation. Show results by source, BTC+ETH and later minutes. A paper candidate needs at
least 50 primary exits, positive across >=2 sources, pooled gains under stress and a positive
95% lower bound on resampled UTC-day total gain. No comparison substitutes for primary.
If it fails, keep HOLD, leave passive scorer for future paper observations only.
