# Improvement queue, hourly card (owner 8 Dec 2026: "If anything fails understand why then queue later improvements")

Run only after the first pass through the night's queue; each is a NEW pre-written test (own prereg), never a re-run with a bar moved.

1. **Entry: bid, then buy anyway.** From `PREREG_2026-12-08_hourly-entry_v1.md` (FAIL). What failed and why: a resting bid 0.03% under bought 9-12
   cents better when filled but skipped 50-64% of trades, and the skipped ones paid +5 to +17c each. Change: bid 0.03% under for bars t+1..t+5;
   if not filled, buy at the close of t+6 (no trade is skipped). Why it should fix it: keeps the price improvement on dips and keeps the runaway
   trades at a slightly worse price. Risk said now: the runaway trades are bought 5 minutes later, after part of the move. Data: on file
   (`hen_trades_*_v1.csv` has the fill minutes). Years: the three periods of the entry test (shares) and its quote days (call). Variants of the
   entry idea tried so far: 3 (A, B, C); this is the 4th.

## 2. Wide screen (8 Dec ~01:08 AEST): NOTHING NEW, scores spread like chance
- 2a. Rare events pooled by family (about 20 families, 40 tries, bar 3.5), same screening years (2019-20, 10 Jan 2022 - 29 Dec 2023). Second look;
  the first look was 1,776 single-input tries.
- 2b. Description only: the frozen card's trades split by "a 15-minute doji just printed" (largest single score, 3.48, under the bar).

## 3. Research ideas 3, 5, 1, 2, A, C, B (8 Dec ~01:11 AEST): NO NEW VOTE (largest 1.48); size of the next hour IS predictable
- 3a. Size against option price: last hour's movement top third -> is a single at-the-money call / put on the card's direction cheap against the
  next hour's move? SPY option days to 29 Dec 2023. Mispricing question (owner, 6 Dec).
- 3b. Continuation (outside usual range + VWAP) at 13:35 and 14:35 only, as a vote; second look after the slot breakdown; bar 3.3.

## Status 8 Dec ~01:14 AEST
- Item 1 (bid then buy anyway): RUN, FAIL (-2.8 / -6.9 / -0.2c against buying at once). Entry closed.
- Item 3b (continuation at 13:35 / 14:35 only): NOT run. Its numbers on the screening years are already in the slot breakdown (about +17 to +33c
  on about 535 rows, a score near 2); the only honest test is the held-out years, which need the owner's word.
- Item 3a (size against option price): RUN, OPTIONS PRICE IT (pair loses in every bucket; busy least bad). Follow-up: the frozen card's own
  trades by quiet / mid / busy hour (description).

## 4. LEAD (8 Dec ~01:17 AEST): the card's trades by hour type
Busy hours (top third of last-hour movement): +108c (25 trades, 2019-20) and +45c (46 trades, 2022-23); mid about zero in both; quiet -7.5c /
+24c. Second look "busy hours only" on 2017-18 and 2024 - 19 Nov 2025: NEEDS THE OWNER'S WORD (held-out years). Not run.
- Still queued, not run: 2a rare events pooled by family; 2b card trades after a 15-minute doji.

## Status 8 Dec ~07:31 AEST
- Item 4 (busy hours only, kept-back years, owner's word "I gave u approval"): RUN, LEAN. +40.7c (16) in 2017-18, +51.3c (15) in 2024 - 19 Nov
  2025; pooled score 1.89 (pass 2.0). Positive in all four periods, 102 trades in ~9.8 years. Next: busy trades at real option quotes.
