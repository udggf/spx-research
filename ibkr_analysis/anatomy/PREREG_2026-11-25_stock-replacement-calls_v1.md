# Dip-buy "stock-replacement" calls: deep in the money, longer expiry (SPY now, SPX when the full chain is in)
Written 2026-11-25 10:24 AEST (clock-read), BEFORE the run. Owner: "Go".

## Reason (written now)
- What a dip-buy call has to overcome is its TIME VALUE plus the spread, not the whole premium.
- At the money, about 1 week: the call is nearly all time value, about 0.9% of spot, against the dip-buy's average bounce of about 0.7% (`PREREG_2026-11-25_what-changed-2020-calls_v1.md`).
- A call well in the money with weeks left carries little time value, so it should keep most of the share bounce, with leverage.

## Disclosure
Part AH's grid already showed SPY 0.97 x calls. v1.1 at >= 21 d: +0.42% / +6.73% a trade (2014-19 / 2020-25); at >= 45 d: +0.46% / +3.94%. v1.2 at 0.97 x: negative in 2014-19. The 0.95 x and 0.93 x strikes and the >= 90 d expiry have not been looked at.

## Test
- **Signals:** v1.1 and v1.2, as in Part AH (2014-01-02 .. 2025-12-23, one at a time, exit at the first close above the 5-day average).
- **Contracts:**
  - strike multiple {0.93, 0.95, 0.97} x the signal close (nearest listed strike, within max($2, 0.6% of spot));
  - expiry = the nearest at or beyond {21, 45, 90} days.
- **Execution:** buy at the ask at the signal close, sell at the bid at the exit close; $0.007 a share each side (SPY). For SPX: 0.02 points a side, and only SPXW (PM-settled) expiries.
- **Reported per cell and half (2014-19 / 2020-25):**
  - n, the mean net return on premium, winners;
  - time value at entry (ask minus intrinsic) as % of spot;
  - capture = mean call P&L per share / mean SPY move per share on the same trades;
  - the account at 10 / 25 / 50% of equity in premium a trade, with its largest drop;
  - the growth-maximising share.
- **Shares on the same trades** are shown for comparison.

## Reading (fixed now)
- **Primary cell, chosen now:** v1.2, 0.95 x, >= 45 d.
  - It PASSES on a data set if its mean net return on premium is > 0 in BOTH halves (at least 30 trades each), AND it stays > 0 without each year's 2 best trades.
  - A CANDIDATE for paper needs a PASS on SPY AND on SPX (owner: a strategy counts only if it holds on both).
- **The other 17 cells:** reported; any that passes both halves on both data sets is named, as a lead only.
- **SPX:** run on `~/spxopt/chain` (the full close chain) when it is complete, with the same code and settings.

## RESULT ON SPY (25 Nov 2026 ~10:45 AEST; `stock_replacement_calls_v1.py` -> `optB_out_v1\stock_replacement_spy_run.log`, `_result_v1.json`, `_trades_v1.csv`): PRIMARY FAILS; one cell is a lead pending SPX
- **Primary v1.2, 0.95 x, >= 45 d:** -1.03% a trade in 2014-19 (40), +6.97% in 2020-25 (42); -0.92% without each year's 2 best. FAIL.
- **v1.2, 0.95 x, >= 21 d** is the only cell to pass on SPY: +0.42% (37) / +9.84% (42), 83% winners in 2020-25, +0.33% without each year's 2 best. It is a LEAD only (one of 18 cells, a thin margin in 2014-19); it needs SPX.
- **Time value is not as small as reasoned:**
  - 0.95 x at >= 45 d still carries 0.93% of spot in 2014-19 (1.63% in 2020-25);
  - only the >= 21 d calls get down to 0.3-0.4% (2014-19).
- **The real limit:** the SAME trades as SPY shares earned only +0.09% to +0.31% a trade in 2014-19 (+0.7% to +1.0% in 2020-25). Any call pays a time value about the size of the whole 2014-19 share edge, so capture is about 0 or negative there and 0.3-0.67 in 2020-25.
- **Size, where it matters:** for the lead cell the 10% account path gives 2014-19 $10,077 (drop 10.7%) and 2020-25 $14,985 (drop 9.5%). At 25%: $9,888 (25.8%) / $26,593 (22.9%).
