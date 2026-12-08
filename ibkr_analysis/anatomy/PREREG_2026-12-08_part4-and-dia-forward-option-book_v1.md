# Forward option book for part 4 and the DIA record's hours: SPY calls, after the fact (written 8 Dec 2026, 14:46 AEST, before any forward trade exists)

Owner, 8 Dec 2026, asked "US$0.10 of quote data so forward part 4 and DIA hours can be priced as SPY calls": **"Yes 10 dollar approved"**.
The approval is US$10. This book's own hard cap is set lower, at **US$1.00 for its life** (about US$0.0002 a trade, about 120 trades a year); raising it needs a new line here.
Paper only: quotes are read after the fact from the second friend's Databento account; no order is ever placed.

## What is priced

Every stored forward trade hour of
- the SPY busy-hour buy record (`hb_fwd/hb_trades.csv`: 1 point, with the 2-point flag = Model V1 part 4), and
- the DIA 1-point record (`dia_fwd/dia_trades.csv`, with its 2-point flag),
as ONE SPY same-day call per (day, minute), priced exactly as the hourly card's option book: strike 2 below the at-the-money strike, bought at the first valid ask in
t+1..t+3, sold at the first bid in t+61..t+64, US$1.30 a contract round trip. The pricing, the cost check before every request, the ledger written before sending and the
file lock are the reviewed `hc_fwd_options_train2_v1.py`, imported and not edited. The new code (`ob_fwd_options_train2_v1.py`) only lists the hours, sets the caps
and points the reviewed code at its own folder `ob_fwd/` (own ledger; the hourly card's US$0.10 ledger is not touched).
SPY's price for the strike window is the SPY bar close at t+1 from the forward bar store, for DIA hours too.

## Readings (fixed now; nothing is read early)

Figures are printed only by mode `look`, and only for a group that has reached its count:
- **Part 4 (SPY 2 points):** first look at 15 priced calls, verdict at 45: HOLDS if the mean is above zero and the day-unit score is 1.0 or more.
- **SPY 1 point**, **DIA hours shared with a SPY 1-point hour**, **DIA-only hours**: description at 30 each; no verdict (the past read of DIA-only hours failed its bar
  at +4.9% a trade, score 0.85; this is the forward check of that number).
Until then the summary holds counts and the ledger total only.

## Owed

An independent read of the new wrapper (the author does not audit their own code); the reviewed script's own `check` mode is run through the wrapper first (three
filed 2023 trades must reprice exactly).

## LIVE (8 Dec 2026, 14:47 AEST)

`ob_fwd_options_train2_v1.py`; ledger `ob_fwd/spend.json` created at $0. The reviewed script's own check run through the wrapper: three filed 2023 trades repriced
exactly (PARITY true), US$0.00029 spent. The hourly card's ledger is unchanged (US$0.00054). A NEW cron line on train2, `40 12,14 * * *` UTC (no existing line
touched). No forward trade is stored yet, so nothing is priced. Still owed: the independent read of the wrapper.
