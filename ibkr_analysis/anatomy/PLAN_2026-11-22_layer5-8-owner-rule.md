# Layer 5 + 8 plan - turning the owner's reversal rule into a costed trade (22 Nov 2026; PROPOSAL, nothing runs until "go")

## Starting point
Owner's reversal rule (15m, local / confidential):
- Bollinger 20 / 2 + RSI(6) + NEW0 + hourly RSI(6), entered at the signal candle's close.
- Measured edge: +3.0 points (2016-19) and +1.5 points (2020-23) of direction above SPY's drift over the next 90 minutes;
  t > 2 in both. Not confirmed on the +3 bar.

The question now: does that small lean survive real costs, and which exit keeps the most of it?

## Layer 5 - trade plan and instrument (book sources: BOOKS_L5, L7, Sinclair, Gemini instrument report)
- **Instruments:**
  - **(a) SPY shares:** $0.0035 / share commission + $0.001 slippage per side (about 0.2-0.3 bp round trip).
  - **(b) MES micro futures:** about 0.7 bp round trip.
  - **(c) 0-DTE SPY options at the money:**
    - 2022-2025 with the estimated option P&L columns in the existing 1-minute file;
    - Nov 2025 - Jul 2026 real bid / ask (pre-seal days only, never on or after 10 Jul 2026).
- **Entry:** at the signal close, and at the next candle's open (realistic fill).
- **Size:** fixed one unit (1x notional / 1 MES / 1 contract). Sizing rules belong to Layer 6.

## Layer 8 - exits (only rules with book numbers; anything without goes to the review list)
- Time exits: 30, 60, 90 minutes, and the 16:00 close.
- Structural stop beyond the signal candle's extreme (Coulling, Shannon), with a time exit.
- Shannon trailing stop under each new higher low (frozen Layer 1 swings on 15m).
- Crabel "getaway clock": exit if the trade is not in profit after 10 minutes.
- Sinclair's rule: no stop unless returns show positive autocorrelation. Tested as "time exit only" vs "with stop".

## How it is measured (written as a pre-registration before running)
- Net result per trade after costs, in bp (shares / MES) and $ per contract (options).
- Win rate, average win vs loss, profit factor, maximum drawdown, trades per month.
- Results by year, and at 2x costs.
- **Placebo:** the same number of random entries at the same times of day, so a time-of-day effect cannot pass as an edge.
- **Shares / MES:** choose the exit on 2016-2019, confirm once on 2020-2023.
- **Options:** the data only covers 2022-2025 + the bid / ask months, so choose on 2022, confirm on 2023, then a one-time look at
  the real bid / ask months.
- 2024-2025 stays locked for the final A100 run.
- **Pass:** net result > 0 after costs in both periods, t >= 2 on the confirm period, beats the placebo, still > 0 at 2x costs.

## Limits stated up front
- Paper / research only. Live trading stays the owner's switch.
- The rule fires about 85 times a year on 15m, so each year has a modest number of trades. Results will be noisy.
