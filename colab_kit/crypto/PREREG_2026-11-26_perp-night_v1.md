# Pre-registration: crypto perp night of 26 Nov 2026 (written ~01:10 AEST, before any 2017-20 4-hour data was downloaded)

**Owner (going to sleep):** "Free for you to test some CryptoPerp for tonight. If you have any recommendations apply it ... you make the decision for me ... optimizing the model, the win rate, the profit."

**Scope.** Research and paper only, on train2. No real money, keys, exchange accounts, live switches or VPS changes.

## Data and periods (fixed)

**D (development, seen):** Binance USDT-M perps, 1 Jan 2021 - Oct 2026, 4H bars from `crypto_18coins_1h_2021_2026.parquet`, with real funding. This is the 21 Nov audit's data.

**C (confirmation, never used for the CTA):** Binance SPOT 4H klines from each pair's listing to 31 Dec 2020, downloaded on train2 after this file.
- Core set: BTC, ETH, XRP. SOL is not listed before Aug 2020, so it is left out.
- Broad set: the 14 coins of `PREREG_2026-11-26_crypto-dipbuy_v1.md`.
- Funding on C is assumed: longs pay and shorts receive 0.03% a day (about 11% a year, typical for 2019-21). Results with zero funding are also shown.
- Fees: 5 bps a side (as the audit), and 10 bps.

## N1. Does the 3-Pillar CTA, settings unchanged, work on unseen 2017-20?

- Engine: the 21 Nov audit's backtest (`audit/audit_run1.py`) with the package's own signal functions and CTAConfig.
- **PASS:** on the core set at 10 bps, Sharpe >= 0.5 AND bootstrap P(Sharpe > 0) >= 0.95.
- Reported: broad set, by year, max drawdown, the share of losing trades, and leverage k = 1 / 2 / 3.

## N2. Are the settings a lucky point? (no selection)

Each setting is changed one at a time:
- all lookback windows scaled x{0.75, 0.875, 1.0, 1.125, 1.25};
- diversification divisor {1.8, 2.2, 2.6};
- deadband {0.05, 0.10, 0.15}.

Sharpe on D and C for each. **ROBUST** if:
- on D, the median Sharpe across the window scalings is >= 0.8 x the base Sharpe; and
- on C, every window scaling is positive.

Nothing is adopted from N2. A neighbour that beats the base on BOTH D and C is only flagged.

## N3. Does adding the crypto dip-buy (v1.1) as a second sleeve improve the whole?

- Sleeves: CTA (k = 1) and dip-buy v1.1 (f 15%, K 5, perps long, fees and funding), each on half of one account, rebalanced monthly.
- **PASS:** the combined Sharpe exceeds the CTA alone on BOTH D and C, and the correlation of daily returns is < 0.3 on both.

## N4. Win rate: skip low-conviction signals (one family, three values)

- Gate: a coin's combined signal is set to 0 when |signal| < g, for g in {0 (base), 0.2, 0.4}.
- **Chosen on D:** the g with the highest Sharpe. If it is not 0, scored once on C against the base by the day-level paired difference of daily returns.
- **PASS:** P < 0.05, mean > 0.
- Reported: win rate per position episode for each g.

## What I apply tonight on the owner's behalf (decided now, before any result)

1. **Dip-buy v1.1 paper book on train2, started tonight whatever N1-N4 say.** It was already the recommended next step: forward data is the only clean test left. Settings: $2,000 paper, f 15%, K 5, 18 perp coins, public Binance data, daily at 00:05 UTC.
2. **N4 pass:** a paper variant of the CTA with that gate, BESIDE the base paper (separate state). The base CTA is never changed tonight.
3. **N3 pass:** the morning report recommends running the two sleeves together. No money moves.
4. **Leverage above k = 1:** report only; never applied.

Every look is logged in this file's RESULT section.

## RESULT N1-N4 (26 Nov 2026 ~01:35 AEST; train2 `~/cdip/night.py`, log `night.log`; C read once)

**N1: PASS, strongly.** The 3-Pillar CTA with its settings unchanged, on unseen Binance spot 4H, Aug 2017 - Dec 2020:

| Coins | Fee | Sharpe | P(Sharpe > 0) | A year | Max drawdown | By year |
|---|---|---|---|---|---|---|
| BTC/ETH/XRP | 10 bps, funding 0.03%/day | +2.31 | 1.000 | +87.7% | -15.0% | 2018 +70%, 2019 +76%, 2020 +121% |
| 14 coins | 10 bps | +1.66 | | +51% | -16.9% | |

- Zero funding: the same (+2.31).
- Position episodes won 28% (246).
- For comparison, D (2021-26): core 4 Sharpe +1.12, +29.7% a year, -23.1%; core 3 without SOL +0.92.
- **Reading:** the 21 Nov caveat "settings chosen with 2021-26 in view" is largely answered. The rule works, settings untouched, on 3.4 years it never saw. Crypto trends were stronger in 2018-20 than since, so expect the D level (Sharpe about 1) forward, not the C level.
- Leverage on C (report only): k=2 +226% a year, max drawdown -27.8%, worst 4H bar -21%; k=3 +376%, -41.5%, worst bar -42%.

**N2: ROBUST.**
- Window scalings x0.75 - x1.25: D Sharpe 0.90-1.12 (median 1.08 vs base 1.12); C 2.22-2.43, all positive.
- Divisor 1.8 beats the base on both periods (D 1.17 / C 2.34). It means larger positions, i.e. a sizing choice: flagged, not adopted.
- Deadband 0.05 / 0.15 are both worse on C.

**N3: FAIL by the bar,** but a risk reducer. CTA + dip-buy 50/50:
- D: Sharpe 1.30 vs CTA 1.11; max drawdown -12.2% vs -23.1%; correlation -0.20.
- C: Sharpe 2.33 vs CTA 2.39 (not higher); max drawdown -9.7% vs -15.0%; correlation -0.16.
- The bar (Sharpe higher on BOTH) is missed on C. The combination halves the return on C (+50% vs +100%) while cutting the drawdown by a third.

**N4: base wins.** The gate 0.2 / 0.4 lowers the D Sharpe (1.05 / 1.01 vs 1.12) and the win rate too (24% / 22% vs 25%), so nothing is scored on C. Skipping weak signals does not raise the win rate: the losing trades ARE the price of catching the trends.

**Applied tonight:**
- The dip-buy v1.1 paper book started on train2 (`~/cdip_paper`, $2,000, f 15%, K 5, cron 00:05 UTC, forward from 26 Nov).
- Nothing else is changed. The base CTA paper is untouched.

## N5 / N6 (added ~01:40 AEST, before running them)

**N5. Size for "maximise profit" (report only; real money and leverage stay the owner's).**
- Leverage k in {1, 1.5, 2, 2.5, 3} on the CTA weights (core 4 on D at 5 bps; core 3 on C at 10 bps).
- For each: a stationary block bootstrap (30-day blocks, 5,000 one-year paths) of that k's daily returns. Reported: median growth, P(drawdown > 30% / 50% within the year), P(below the start after a year), and the worst historical 4H bar.
- **Recommended k:** the highest median growth with P(drawdown > 50%) <= 5% AND P(below start) <= 20% on D, the harsher period. D decides; C is shown beside it.

**N6. Sanity: one-bar (4H) delay on C.** Every trade done 4 hours late. If the C Sharpe collapses, the C result leans on timing and is suspect.

## RESULT N5 / N6 (26 Nov 2026 ~02:10 AEST; train2 `~/cdip/night2.py`, log `night2.log`)

**N6: passes the sanity check.** C with every trade 4 hours late: Sharpe +2.02 (vs +2.31), +73.5% a year, max drawdown -17.2%. The C result does not lean on exact timing.

**N5: size.** Leverage k, with 5,000 one-year block-bootstrap paths:

| k | D a year (history) | D max drawdown | D median year | D P(drop > 30%) | D P(drop > 50%) | D P(below start) | Worst 4H bar (D) | C a year | C max drawdown |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | +28% | -23% | x1.28 | 3% | 0% | 17% | 14% | +88% | -15% |
| 1.5 | +40% | -31% | x1.39 | 25% | 0.5% | 20% | 24% | +147% | -21% |
| 2.0 | +52% | -39% | x1.58 | 51% | 4.4% | 19% | 28% | +221% | -28% |
| 2.5 | +64% | -46% | x1.67 | 73% | 14% | 21% | 34% | +292% | -35% |
| 3.0 | +93% | -51% | x1.89 | 90% | 28% | 20% | 55% | +369% | -42% |

- **Rule's pick: k = 2.0.** The highest median with P(drop > 50%) <= 5% and P(below start) <= 20% on D.
- **Caution for real money:** at k = 2 half of the D years see a drop of more than 30% at some point. The forward edge is unlikely to beat either period.
- My recommendation: start at k = 1 to 1.5, and move to 2 only after months of forward results match. Report only; leverage is the owner's decision.
