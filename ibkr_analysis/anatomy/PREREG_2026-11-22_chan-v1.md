# Chan (Algorithmic Trading 2013): four setups with the book's own numbers, on SPY (written 22 Nov 2026 BEFORE running; owner "go")
Source: Antigravity's staging file research\books2\_INBOX_books2_chan.md (methods CH.4B.4, CH.4B.7, CH.4B.8). Chan's other setups need
stock-by-stock data, VX futures, earnings dates or tick order flow and are not run.

## Data and execution
- SPY 1-minute 2016-2023 (Layer 0 panel; half-days are not in the panel).
- Daily statistics (prior-day high / low / close, 90-day volatility of daily close-to-close returns, SMA20) from ext\spy_daily.csv for
  the true previous trading day. Its high / low is first checked against the panel on common days.
- VIX close of the previous day (VIX_History.csv).
- Entry price: the close of the 09:30 bar (09:31), which can actually be traded; the 09:30 open print is shown as info.
- Costs: SPY 2 x ($0.0035 + $0.001) per share.
- Split: DESIGN 2016-19, CONFIRM 2020-23, 2024-25 locked.

## Hypotheses (book numbers only)
- **C1 buy-on-gap / short-on-gap (CH.4B.4, Ex 4.1).**
  - Long: Open < Low(t-1) x (1 - 1.0 x sigma90) AND Open > SMA20(close, t-1).
  - Short: Open > High(t-1) x (1 + 1.0 x sigma90) AND Open < SMA20.
  - Hold to 16:00. Claim: fade earns more than drift.
- **C2 opening-gap momentum (CH.4B.8 A, Ex 7.1 + p.184).**
  - Long: Open > High(t-1) x (1 + 0.1 x sigma90). Short: Open < Low(t-1) x (1 - 0.1 x sigma90).
  - Only when VIX(t-1) <= 35. Hold to 16:00. Claim: follows the gap.
- **C3 15:45 move (CH.4B.8 C).** Return from the prior close to 15:45 above +2% -> long, below -2% -> short; exit 16:00.
  - Chan's evidence is a leveraged ETF; on SPY the claim is that leveraged-ETF rebalancing pushes the index the same way.
- **C4 momentum + pullback, daily (CH.4B.7, p.140).**
  - Long at the close when Close > Close(t-40) and Close < Close(t-30).
  - Short when Close < Close(t-40) and Close > Close(t-30).
  - Otherwise flat. Held close to close.

## Measure and gate (as Layer 4 G)
- Excess per trade (intraday C1-C3) or per day in the market (C4) = side x (return - that year's average return for the same window)
  minus cost.
- PASS needs:
  - excess > 0 with t >= 2 on DESIGN;
  - the same on CONFIRM;
  - excess > 0 in >= 3 of the 4 CONFIRM years.
- With 4 hypotheses, a lone t near 2 is weak evidence: also reported against the Bonferroni level 2.24 (one-sided 0.05 / 4).
- Fewer than 20 trades in a half: "too rare to judge" (goes to the A100 range sheet with its k / threshold).
