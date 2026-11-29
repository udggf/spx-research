# Route 2: does SPY's order book call the next seconds to minutes? (pre-registered measurement)

Filed 2026-11-26 11:23 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Keep going" (direction research). Route 2 of the three
proposed. A measurement: even a pass would be a shares / futures speed edge, not an options trade. Research, not advice.

## Data
The owner's SPY consolidated best bid / offer at 1-second resolution (Databento `equs-mini` bbo-1s, `D:\0dte\databento\spy`),
127 days, 2026-04-30 .. 2026-10-29. Regular hours only, 09:35:00 - 15:55:00 (no first / last 5 minutes). Never used for direction before.

## Inputs at second t (6, fixed)
- size imbalance at the best quotes: (bid size - ask size) / (bid size + ask size);
- microprice minus mid, in spreads (microprice = (bid x ask size + ask x bid size) / (bid size + ask size));
- order-flow imbalance over the last 5 and 30 seconds (Cont, Kukanov and Stoikov: changes in best bid / ask price and size, signed);
- mid change over the last 5 and 30 seconds (momentum or reversal).

## Targets
Sign of the mid change over the next 1, 5, 30, 60 and 300 seconds (seconds where the mid does not change are left out of that horizon).
Also reported: the average size of the move in cents against the 1-cent quoted spread.

## Split and reading (fixed)
First 63 days (to 2026-07-31) to fit a linear score (least squares of the signed target on the standardised inputs) and the sign of each
input; the last 64 days (from 2026-08-03) to read. A horizon **PASSES** only if its AUC on the read days is >= 0.60 with a day-block 95%
interval above 0.50 (owner's bar). Reported beside it: each input alone, and the move size in cents where the score is most confident.

---

## RESULT (26 Nov 2026 11:28 AEST, clock-read; `orderbook_seconds_v1.py` -> `optB_out_v1\orderbook\`): NO HORIZON PASSES; THE BOOK CALLS THE NEXT SECOND, THEN FADES
127 days, 2,895,612 seconds (fit 64 days to 31 Jul, read 63 days from 3 Aug 2026). Median quoted spread in this feed: 3.0 cents.
| Next | AUC on the read days [95%] | Best single input | Most confident 5% of up-calls | Average absolute move |
|---|---|---|---|---|
| 1 s | **0.575** [0.571, 0.580] | size imbalance 0.573 | up 61.9%, +0.52 c | 2.0 c |
| 5 s | 0.537 | imbalance 0.533 | up 56.5%, +0.52 c | 3.8 c |
| 30 s | 0.520 | 30-s momentum 0.518 | up 53.5%, +0.45 c | 8.9 c |
| 60 s | 0.511 | | up 52.1%, +0.40 c | 12.5 c |
| 300 s | 0.505 | | up 51.8% | 27.9 c |
- The size imbalance at the best bid and offer does call the next second (0.575, a tight interval), as the market-microstructure research
  says. It halves by 5 seconds and is gone by a minute.
- Even where it is strongest, the expected move is about half a cent against a 1-3 cent spread: no one outside the queue can collect it,
  and nothing about it reaches the minutes an option trade needs.
**Reading.** Route 2 confirms the pattern of every direction test: SPY's direction is most predictable over the next second and fades to a
coin flip within minutes, always below the cost of trading it. Closed as a measurement.
