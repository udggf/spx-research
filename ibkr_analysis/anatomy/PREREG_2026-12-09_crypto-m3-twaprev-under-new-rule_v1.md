# PREREG: does M3 TWAP-Rev work under the new rule? (9 Dec 2026, 10:15 AEST, Claude) - before any number

**Owner, 9 Dec:** "M3 twap do they work under new rule" ... "Gi" (go). Not the candle-shape M3-5m model; this is the other session's 15-minute paper
book `m3_rev` (twap_rev_paper.py, PREREG_2026-11-23_m3-twap-rev-forward.md in crypto_touch/docs). It stopped trading on 4 Dec: its rules check refuses
the new market wording. Forward under the OLD rule (start = 60-s TWAP before the open, end = one price): 66 trades, 58% won, +$53 on $2,700 (+2%).

## The signal (unchanged, from compute_signals in twap_rev_paper.py; Binance mids from 1-second files instead of 1-minute kline opens / closes)
- Last 15-minute bar before the open: r14m = log(open of its last minute / close of the bar before); r1m = log(close / open of its last minute);
  z14 = r14m / standard deviation of the last 96 fifteen-minute returns. Signal when |z14| >= 1.8 AND r1m x z14 < 0; side = UP if z14 < 0, else DOWN.
- Timing (a) ORIGINAL: last minute = t0-60 .. t0-1 s, entry just after the open (as the paper book did, book +0.83 s).
- Timing (b) PRE-OPEN: everything shifted 5 s earlier (last minute = t0-65 .. t0-6 s), entry 5 s before the open - the only timing with recorded
  new-rule books.

## Labels (Binance stand-in, mids)
- OLD rule: price at t0+899 s >= mean of t0-60 .. t0-1. NEW rule: mean of t0+840 .. t0+899 >= mean of t0-60 .. t0-1 (agreed with 933 / 936 official
  15-minute results).

## Data and reads
1. History, no prices: BTC + ETH, 1 Jan 2025 - 6 Dec 2026, every 15-minute open; reported by half-year (2025 H1, 2025 H2, 2026 H1, 2026 Jul - 6 Dec)
   and pooled: signals, hit rate under OLD and NEW labels for timing (a), NEW for timing (b). SOL + XRP 14 Nov - 6 Dec 2026 shown separately.
   Nothing is fitted (the 1.8 cut and 96-bar volatility are the book's own, chosen on Aug - Nov 2026 old-rule data).
2. Real asks, new rule (descriptive only): pre-open books at 3.5 s before the open (data/newrule_after, 7 Dec on, four coins), timing (b) signals,
   buy the side's best ask when 0.45 < ask <= 0.60 (the book's band), fee = rate x ask x (1 - ask) (0.05 BTC, 0.01 others), held to the new-rule
   stand-in result. Expect only ~20 - 40 signals: no verdict from it.

## Verdict (history, timing (b), new rule, BTC + ETH)
- **WORKS FOR DIRECTION under the new rule** only if: pooled hit rate >= 57% AND >= 55% in each of the four half-years.
- Profit needs real asks: under the old rule a ~60% hit rate earned about nothing at the real price, because the market already priced it. So even a
  WORKS here only earns a forward test at the ask (a recorded-only paper book under the new rule), never a live pilot from this file.

## Expected, written first
- Timing (a) old rule ~60% (its own history). New rule: the 60-s average at the end smooths the finish, so ~57 - 60%. Timing (b) loses the last 5 s
  of the reversal: ~55 - 58%. Chance of WORKS ~40%.
