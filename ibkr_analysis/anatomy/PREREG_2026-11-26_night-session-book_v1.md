# Night-session specialist book: does the ES overnight session hold tradeable direction? (plan fixed before results)

Filed 2026-11-26 22:47 AEST (clock-read: 12:46 UTC), BEFORE any result. Owner, 26 Nov 2026: "SPX night trading permitted if we can find
edge" and "do research on overnight". Research, not advice; paper only.

## Data and assumptions
- ES futures 1-minute, full session (`es_futures_1m_pre20251103.parquet`, train2 `~/mm/in/es`), nights before trade dates 2016-07-01 ..
  2025-10-31. Night = 18:00 New York the evening before trade date D to 09:29 on D. Price at minute T = last ES close at or before T (stale
  more than 30 minutes = missing). **Roll nights dropped:** only dates kept by the overnight-features roll guard (ES overnight move within 0.4%
  of SPY's opening gap).
- Context: SPY daily from the lockbox build (previous RTH day's return, last-30-min move, 200-day EMA), VIX previous close.
- **Cost 1 bp a round trip** (ES). SPX options in the night session have much wider spreads: any survivor is an ES / futures result first.

## Grid (fixed)
- **Entry times (New York):** 18:00, 20:15 (SPX options night session opens), 22:00, 00:00, 02:00, 03:00 (Europe opens), 04:00, 06:00, 08:00, 08:30
  (US data), 09:00.
- **Holds:** 60 min, 120 min, 240 min, to 09:15 (night session close); only exits at or before 09:29.
- **Triggers:** N1 follow ES since 18:00 (at 18:00: since the RTH close at 16:00) | N2 fade it | N3 follow the last 60 min | N4 fade | N5 follow
  the previous RTH day (SPY close-to-close) | N6 fade | N7 follow SPY's last 30 RTH minutes | N8 fade | N9 above the previous RTH high -> long,
  below the low -> short (ES RTH levels) | N10 fade | N11 always long (overnight drift).
- **Conditions:** all | VIX < 15 | 15-20 | 20-25 | >= 25 | SPY above / below its 200-day EMA | previous RTH day down > 1% | up > 1% | Monday
  (Sunday night) | active night (ES range since 18:00 > its 20-night average at the same minute) | quiet night (< 0.5 x).

## Reading (fixed; as rounds 1-2)
Find 2016-07 .. 2019 (>= 40 trades, net mean > 0, t >= 2) -> confirm 2020-23 (>= 40, mean > 0, t >= 1) -> placebo (sides moved to random other
nights of the same period, 20 draws; confirmed count must beat its 95th draw) -> book of confirmed specialists (de-duplicated, corr <= 0.5,
max 15, equal weight) read once on 2024-25 (2024-01 .. 2025-10). Book PASS = 2024-25 net mean a night > 0 with the 90% lower bound > 0 and both
years > 0. Also reported: the plain overnight drift (N11, all nights) by entry time, as context for the literature (overnight drift around the
European open).

---

## RESULT (26 Nov 2026 22:48 AEST, clock-read 12:48 UTC; train2 `~/fwdTT/night`, `night_book_v1.py` -> `optB_out_v1\book\night_book_v1.json`): BOOK FAIL
2,283 roll-safe nights, 4,412 specialists, 1 bp cost.
- Found 54, **confirmed 5; placebo mean 2.0, 95th draw 4** (just above luck). After de-duplication the book is 3 specialists:
  18:00 -> 09:15 buy after a > 1% down RTH day (+21.3 / +12.7 bp a night; **2024-25 -8.7 bp**), 03:00 fade the last hour for 4 h below the 200-day
  (+10.3 / +4.9; too few in 2024-25), 02:00 follow SPY's last 30 RTH minutes for 2 h after a > 1% up day (+5.8 / +2.8; 2024-25 -3.5).
- **Book 2024-25: -0.25 bp a night** [90% low -1.30]; 2024 -0.13, 2025 -0.39. FAIL.
- **Context, the plain overnight drift (always long, gross):** 18:00 -> 09:15 **+4.4 / +2.5 / +3.9 bp a night**; 20:15 -> 09:15 +3.8 / +2.1 / +3.9;
  00:00 -> 09:15 +2.8 / +1.8 / +1.6. Around the European open (02:00-04:00 ET) the 1-2 hour drift is only 0-0.8 bp. The night carries a steady positive
  drift in all three periods (about twice the 09:31 -> 15:55 drift of +1.7 bp), i.e. the equity premium is earned mostly overnight; it is a long-exposure
  effect, not a direction signal, and with 1 bp cost about +1.5-3.4 bp a night net. With SPX options (overnight time decay of a short-dated call is far
  larger than 4 bp) it is not capturable; only futures or shares capture it.
**Reading.** The night session has no specialist book that survives 2024-25; what is real is the plain overnight drift.
