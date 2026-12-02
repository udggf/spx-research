# PREREG A17d: a no-model benchmark beside the four forward books (the plain 15-minute reversal rule)

**Status:** plan, written before its first run. Claude, A-line, 2 Dec 2026.
**Owner:** "Make sure our model works best, don't care Kronos as long as ours is better" (2 Dec 2026, after the Kronos result).

## 1. Why
- "Our model is better" needs something to be better than. On the months Kronos was tested (stored A16 numbers, nothing re-scored): the frozen tree made +5.26 cents a trade (Nov 2024 - Oct 2025) and +2.98 (Nov 2025 - Apr 2026); the SPY-only network -0.66 and +31.46; Kronos +12.24 (Jul 2024 - Apr 2026); **a plain reversal rule with no model +13.10**. None is statistically separate from the others or from zero. So today nothing shows our models ahead of a rule a child could write.
- From now on the four books (T, S, TS, TQ) are read against two bars on the same new days: the cost, and this benchmark.

## 2. The benchmark (exactly the control of the K1 plan, unchanged)
- Every 15 minutes from 09:45 to 15:30 New York: the last 15 minutes' SPY move (open of the bar 14 minutes back to this close).
- If its size is at or above the 90th percentile of that size over the previous 60 trading days (none before 20 days), trade AGAINST it. Enter at the close of the next minute, exit 15 minutes later. One position at a time. Cents of SPY move at a $680 price.
- No model, no fitting, nothing to tune. Bars: the same store the books use.

## 3. Status of the benchmark
- **It is a control, not a candidate.** It can never "pass" and earns no next stage, whatever it does. It made +13.10 cents (t 1.73) on Jul 2024 - Apr 2026 as a control, and fades of this family failed in earlier tests (inventory rows 12 and 22). The roadmap counts 15-60 minute direction as one family that has used its variants; this adds no variant, because it is only a yardstick.
- Warm-up from 2 Nov 2026, counted from 2 Dec 2026, append-only ledger `a17_fwd/a17ctl_forward_*`, same daily cron script.

## 4. How it is used at each read
- Each book is shown with: its own mean against the cost; and its paired day-by-day difference against the benchmark (every counted day, no trade = 0).
- "Our model works best" will be claimed only for a book that is above the cost AND above the benchmark by the paired difference with t at least 2. Until then the honest statement is that it is not shown.

## 5. Amendment after Antigravity's audit, written before the first counted session opens (2 Dec 2026, about 16:50 AEST)
These tighten the reading for all books. They are written before any counted day exists, so they change no result.
- **Secondary books need more.** Arm T is the frozen design and keeps the forward pass at day-by-day t of 2.0. Books S, TS and TQ were added afterwards, so each needs **t of at least 2.5** for a forward pass (the other conditions of A17 section 8 unchanged). Reason: four books give four chances of a lucky pass.
- **The comparison with the benchmark is after cost.** The benchmark has no cap on trades a day and trades about twice as often as a book (which is capped at 2 a day). So each side's daily result is taken net of the cost reference (9 cents a trade) before the paired difference is computed, and both trade counts are shown.
- **Each read shows two lines per book:** all counted days, and only the days where the rolling threshold had its full 60 days of history (the first 39 counted days do not).
- **Known weakness, not changed tonight:** the Yahoo volume cleaning (the 16:00 bar is not cleaned and feeds the next morning's 5-bar and 20-bar volume windows; block prints between 20 and 40 times normal pass; the 09:31 factor rests on four days). Books S and TQ read bar sequences and are the most exposed. Changing the cleaning alters the inputs of books that passed their feed check with the present rule, so it needs its own parity run and its own amendment at the first read, not a change between a book's start and its first counted day.
