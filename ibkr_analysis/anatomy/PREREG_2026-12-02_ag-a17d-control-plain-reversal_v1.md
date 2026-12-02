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
