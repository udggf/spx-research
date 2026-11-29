# Pre-registration: cost-aware policy networks on the 18-coin 1H perps (21 Nov 2026, before any result)

Owner 21 Nov 2026: "we should test with fees being part of what the model should know ... assume it's reading live, it
should know this and it needs to know this". Run 1 (`run1/`, audit `audit/AUDIT_2026-11-21_run1.md`) charged fees but
trained the models on fee-free targets: every ML sleeve lost; the market-neutral sleeve made +23%/yr before fees
(Sharpe 1.48) at 11x turnover a day and -83%/yr after.

SPX is not rerun: its action labels already subtract the $23.20 round trip (export_all_1m_0to30dte.py) and its RL engine
already paid costs inside its objective; most SPX losses (-$150 to -$200 a trade) were far larger than costs.

## What changes (the model knows the costs)
- The network outputs each coin's position every hour (not a return forecast). Inputs: the 69 causal features of run 1,
  the fee in bps, and its own previous position (so it knows changing costs money and holding does not).
- Objective: Sharpe of the hourly portfolio return NET of taker fees on every change in weight and of the real funding.
  Training fee drawn per sequence uniformly in 2-15 bps per side; evaluation at the real 5 bps.
- Sizing outside the network (fixed): directional w = p / annual vol / sqrt(active coins) x 0.25; market-neutral w =
  cross-sectionally demeaned p / annual vol, gross capped at 0.8 (the network can choose smaller, or flat).
- Same data, same 16 rolling quarters (test 2023Q1-2026Q4, validation = the 3 months before, 4-day embargo), 2 seeds,
  early stopping on validation net Sharpe at 5 bps. Nothing is tuned on test.

## Sleeves (only two)
- **C4 market-neutral cost-aware policy: PRIMARY** (where run 1's before-fee signal was).
- C3 directional cost-aware policy: reported beside.
- Baseline inside the notebook: the real 4-coin 3-Pillar (package signal code, 4H, 5 bps, funding).

## Gates (PASS needs all, for C4; C3 judged the same way and reported)
1. Net Sharpe at 5 bps > 0 with day-bootstrap P(SR > 0) >= 0.99.
2. At least 3 of the 4 years (2023, 2024, 2025, 2026 to Oct) positive.
3. Positive without the 2 best days.
4. Still positive when charged 10 bps with the policy told 5 bps, and with a +1H execution delay.
5. Against the real 3-Pillar on the same days: paired P(better) >= 0.95, OR daily correlation < 0.3 AND a 50/50 blend
   (each leg scaled to 25% vol on trailing 60-day vol) beats the 3-Pillar alone with paired P >= 0.95.

## Honesty notes
- 2023-26 was already used once by run 1, so this is the second set of trials on it: a PASS only earns forward paper
  trading on new data; a FAIL closes hourly ML on these perps.
- The coin list is survivors (today's 18), which flatters long/short selection; any PASS is an upper bound.
