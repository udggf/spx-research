**1. Flaws and cheap fixes**

- **Item 2, Gate 1 passes almost mechanically.** Ten seeds against a one-seed v1 wins on averaging alone, and on about a million rows any tiny gain clears "upper 95% < 0".
  - *Fix:* judge v2 ensemble against a v1 10-seed ensemble, and require a minimum gain (say at least 0.0005 logloss in tau 300-871).
- **Item 2, new inputs add little in the traded zone.** `lock_*` and `same_close` are inactive at s 60-600, and `D_sd`/`lsd_left` restate P_fair.
- **Item 2, Gate 2 is not a real gate.** "At least v1 - 0.5c" on six days is non-inferiority inside noise.
  - *Fix:* require the paired per-market difference (v2 - v1) to be at least 0, and info b of v2 to be at least that of v1.
- **Item 2, Gate 1 measures the wrong thing.** Binance logloss is not your problem; b against price is. A pass means better probabilities, not information beyond the market.
- **Item 3, selection will fit September.** Picking from 120 cells on four days chases the +6.9c month. The CHECK (at least 50 fills, mean > 0) has a standard error near 6c, so it is a coin flip.
  - *Fix:* require the chosen cell to be positive in Sep and Oct separately, with at least 150 CHECK fills and a CHECK mean at least 2c above cell A's on the same days. Better, cut to about 12 coarse cells.
- **Item 5, the gate is too easy.** v1 already beats recalibrated P_fair everywhere, so this passes regardless.
  - *Fix:* add label-flip rate against official outcomes for DOGE/BNB (free, and BNB's Chainlink-Binance basis is unknown). Books are the bottleneck, so start recording both coins now without waiting for the gate.
- **Date mismatch.** Sharpe is specified on 12-17 Dec but the judge runs 12-18 Dec.

**2. Multiple secondaries**

It is not honest enough as written. "Highest daily Sharpe" over six or seven days is noise, as you said yourself about four days.

- Only the primary is confirmatory.
- A secondary replaces a passing primary only if the paired day-clustered difference has a lower 95% bound above 0. Otherwise the primary stays.
- If the primary fails and a secondary passes, apply Bonferroni (b lower bound at 98.3% for two secondaries) and treat it as a hypothesis. It needs a fresh week (19-25 Dec) before going live.
- Add a day-block lower bound above 0 on c/share to the bar; "+2c" alone is a point estimate.
- Live w15 P&L on the same days is not independent confirmation.

**3. One rule: edge origin**

The hypothesis is that September's wins were asks that lagged a Binance move, while November's losses are asks the market moved toward us with Binance flat (the market knows something Binance does not).

At decision second n, for our side, with W = 30 s:

- dq = logit(q_n) - logit(q_{n-30}), the model's move.
- dm = logit(mid_n) - logit(mid_{n-30}), the Polymarket mid's move.
- **Model-led:** dq >= +0.10 and dm >= -0.02. Trade.
- **Market-led:** dm <= -0.05 and dq < +0.05. Skip.
- **Other:** report only.

The diagnostic is a month-by-origin table of c/share and b on the 1,139 fills. I predict market-led fills carry the November loss and model-led fills stay positive but become scarcer.

Judge "cell A, model-led only" on 12-18 Dec as the named secondary, in place of the grid cell rather than in addition to it. If model-led is also negative in November, makers have closed the lag and the in-window taker line should stop.

Cell A overall is +1.82c with an interval of [-1.5, +4.2] and fading, so items 2, 3 and 5 are tuning an edge that is not yet established.