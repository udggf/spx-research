# Dip-buy calls v2.0: one strategy, three triggers (SPY), 25 Nov 2026
Owner: "They should be same strategy three diff trigger". Research summary of Parts AQ-AZ in
`PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`. Not advice. Supersedes the fear-only card `STRATEGY_2026-11-25_fear-dip-calls_v1.md` (kept for history).

## One account, one position at a time
At each US close (or about 3:55 pm New York), check the triggers in this order and act on the FIRST that fits.

| Trigger | Condition | Call to buy | Sell |
|---|---|---|---|
| **A. Fear** | 2-day RSI sum < 35 AND VIX close >= 30. No 200-day condition | about 5% OTM, nearest expiry >= 30 days | at the close 5 trading days later |
| **B. Deep** | a v1.2 dip-buy signal* AND (close below the lower Bollinger band (20, 2) OR the day's fall >= 1.5 x the 20-day daily sd), with VIX < 30 | about 2% OTM, nearest expiry >= 7 days | first close above the 5-day average |
| **C. Ordinary** | any other v1.2 dip-buy signal*, VIX < 30 | ATM, nearest expiry >= 7 days. Weak: optional, small size | first close above the 5-day average |

\* A v1.2 dip-buy signal requires all of these:
- the SPY dividend-adjusted close is above its 200-day average;
- the 2-day Wilder RSI, today + yesterday, is < 35;
- the close did not break 2 or more of EMA 20 / 60 / 120 / 250 that day;
- there was no EMA 20 / 60 rejection in the last 6 days.

**Size:** a fixed share of the account in premium per trade (backtests: 10% or 25%).

**Orders:** a limit at the mid, stepping toward the ask; never above the ask. Skip if the spread is more than about 10% of the mid.

## Results (SPY option quotes 2014-2025; contracts chosen on these years, so best case)

| Trigger | Trades a year | Win rate | Mean a trade (median) |
|---|---|---|---|
| A. Fear | 1.8 | 71% | +45% (+25%) |
| B. Deep | 2.8 | 61% | +39% (+32%) |
| C. Ordinary | 6.8 | 66% | +19% (+35%); lost in most of 2014-19 |

**$5,000 in one year (each year 2014-2025 starting at $5,000, whole contracts):**

| Triggers used | Size a trade | Middle year | Average year | Worst / best year | Years up |
|---|---|---|---|---|---|
| A + B | 10% | $5,603 | $5,797 | $4,249 / $10,009 | 9 of 12 |
| A + B | 25% | $6,668 | $7,790 | $3,032 / $21,974 | 8 of 12 |

**Whole period, A + B + C (one account, $10k, Part AS):**
- 5% a trade: +9.4% a year, largest drop 9%.
- 10% a trade: +18% a year, largest drop 19%.

## Limits
- The contracts were chosen on the years shown.
- Only about 20 fear trades, most in 2020 / 2022.
- No real option prices before 2014. Black-Scholes estimates for 1994-2013 are weaker: fear about +13-17% a trade at the money; deep and ordinary about +2% a trade.
- Not checked on SPX (the owner chose SPY for this strategy).
- No 10x trade in any version.

## Paper record
- train2 `~/fwdF` tracks trigger A only (since 20 Nov 2026).
- The existing books track v1.1 / v1.2 with an estimated 0.99 x 21-day call.
- Tracking v2.0 as one book (all three triggers) is the owner's decision.

## Position size (Part BA, owner limit 40% a trade)
- **Chosen:** fear (A) 15%, deep (B) 10%, ordinary (C) 5% of the account in premium per trade.
- Chosen by simulation over 1994-2025 (estimates before 2014, real quotes after) as the set with the best middle 10-year result while keeping the chance of a >50% drop <= 10% and of ending below the start <= 20%.
- **$5,000 at these sizes:**
  - one year: 10th pct $4,102, middle $5,660, 90th pct $9,482;
  - ten years: middle about $32,600; chance of a >50% drop 8%.
- 40% on every trigger gave a >50% drop in almost every simulated decade.
