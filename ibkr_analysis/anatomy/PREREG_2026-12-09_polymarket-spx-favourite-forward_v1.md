# PREREG: Polymarket S&P 500 daily Up / Down - buy the favourite late in the day, forward record (written 9 Dec 2026, ~18:12 AEST, BEFORE any recorded row; time corrected from a guessed ~18:40)

Owner, 9 Dec 2026: "1" (forward only; the reserved year stays closed).
Origin: PREREG_2026-12-09_polymarket-spx-daily-updown-screen_v1.md, description line only (not a rule there): every taker BUY of
15 Oct - 19 Nov 2025 won 69.3% at a mean price 0.663 (+9.4% a bet, day-t 0.94, 26 days). Seen once; this file tests it on new days.

## Data
- pm_spx_book_recorder_v1.py on the VPS, cron each minute on weekdays, top 5 bids / asks of both sides at 0 s and 30 s, 09:25 - 16:05 New York.
  Files: ~/crypto_lab/data/spx_updown/books_<YYYYMMDD>.jsonl and market_<YYYYMMDD>.json. First day: NY 10 Dec 2026.
- Result: Polymarket's resolution of each market (gamma outcomePrices), read at the read date.
- No S&P or SPY price is used, so no kept-back row is opened.

## Rule (fixed now)
- Slots 13:00, 14:00, 15:00 and 15:30 New York; MAIN slot 15:00. At a slot use the first book row at or after it (within 2 minutes; none -> no bet).
- Favourite = the side with the higher mid ((best bid + best ask) / 2). Buy it at its best ask when 0.55 <= ask <= 0.95 and the best-ask size
  covers $3 (ask x size >= 3). Fee 0.05 x ask x (1 - ask). Return = won / (ask + fee) - 1, held to the official result.
- MAIN: one bet a day at 15:00. Description: each other slot alone; all four slots.

## Read (fixed now)
- Read on 4 Jan 2027 AEST with every session from NY 10 Dec to 31 Dec 2026 (about 15 sessions).
- PASS (go to a 4-week forward stake of $3 a day, owner's decision): MAIN 12+ bets, mean >= +4% a bet, day-t >= 1.5.
- NO PASS otherwise. Low power is said first: 15 bets cannot prove an edge; a PASS only earns more forward days with a small stake.

## STOPPED (9 Dec 2026, 18:13 AEST, owner: "Stop. No opening of spy on polymarket")
Recorder cron removed before its first session; no row recorded; no read on 4 Jan. The Polymarket S&P line is closed on the owner's word.
