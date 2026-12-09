# PREREG: Polymarket "S&P 500 Up or Down" daily market - does a simple S&P chance beat the price people paid? (written 9 Dec 2026, 18:09 AEST, BEFORE any number)

Owner, 9 Dec 2026: "Yeah try" (SPY / SPX work beside the trend-factor session), then "If anything useful comeout this session will benefit".
The crypto pilot's method (buy a side when a model's chance beats the ask by a margin) applied to the S&P 500 daily Up / Down market.

## Why this is new
- The series `spx-daily-up-or-down` (Polymarket series 10383) runs from 15 Oct 2025; 288 daily markets to 9 Dec 2026.
  Up = official SPX close above the prior trading day's official close. Fee: taker only, rate 0.05 (per share 0.05 x p x (1 - p)).
- The crypto research note of 17 Nov 2026 (RESEARCH_2026-11-17_third-strategy-families.md) called this market weak from its rules only;
  no data test was found in the crypto failed-ideas ledger or in this folder.
- It is not a trend read: the chance comes only from where the S&P stands against yesterday's close and how much of the day is left.

## Kept-back days (holdout_2021.py)
Only days the guard's `keep` allows: SPY minutes before 20 Nov 2025, no 2021. Scored window: the markets of 15 Oct - 19 Nov 2025
(about 26 sessions). Nothing from 20 Nov 2025 onward is read (Polymarket trades of later markets may be downloaded but are not opened).
The 2024 - 19 Nov 2025 SPY minutes are already-read kept-back days of the card work; this test uses only the 15 Oct - 19 Nov 2025 part,
for a different question, and is entered in HOLDOUT_READS_LEDGER_v1.md.

## Model (fixed now)
- Data: `~/mm/efeat/hf_spy_stock_1m_clean.parquet` (SPY 1-minute, UTC). SPY stands in for SPX (same day return to within a few
  hundredths of a percent; no SPY ex-dividend date falls in the scored window).
- State at a minute: x = ln(S / C_prev) / (sd20 x sqrt(tau)); S = close of the last COMPLETED minute bar, C_prev = prior session's
  last bar close, sd20 = standard deviation of the prior 20 sessions' close-to-close log returns, tau = minutes left to 16:00 / 390.
- Chance of Up: logistic(a + b x). a, b fitted on 2016 - 2020 and 2022 - 2023, one row every 5 minutes 09:35 - 15:55 ET, label
  SPY close > prior close. Frozen before any Polymarket row is read; the fit's calibration in ten bins is printed.

## Trades (fixed now)
- Polymarket taker trades from data-api v2 (`/v2/trades?condition=`), regular session 09:30 - 15:59 ET only.
- A taker BUY of side X at price p shows that an ask at p was there at that moment. We buy X at p when
  model chance of X >= p + 0.05 x p x (1 - p) + 0.03, 0 < p <= 0.60 (the live crypto rule), and the trade's own size covers $3 (p x size >= 3).
- MAIN: the first such trade of each day (one bet a day). Return = won / (p + fee) - 1, held to the official result.
- Description only: every such trade; and the same with no 0.60 cap (p <= 0.97).

## Information test (fixed now)
Every taker trade in the window: outcome of the side bought ~ model log-odds of that side, with the trade price's log-odds as a fixed
offset; day-clustered SE. "Knows more than the price" = coefficient > 0 at one-sided p <= 0.025.

## Verdict (fixed now)
- LEAD (start a free forward recorder of this market's book): MAIN has 10+ bets, mean >= +4% a bet, AND the information test is positive
  (coefficient > 0; p need not reach 0.025 with ~26 days).
- NO LEAD otherwise. Low power is said here first: 26 days cannot prove an edge; this screen only decides whether to record the book.

## Not counted
Polymarket shows past trades, not past asks; a trade price is the best real price evidence it keeps. Fills of our own size are not proven.
