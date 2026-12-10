# VIX post-peak calls: after a fear spike turns, does SPY drift up enough to pay a 3-4 week call? (5 Dec 2026; Carbon design 1, stripped by Fable's review; written before any code or result)

Owner's idea: VIX spikes do not last; when they fade, SPY rises. Plan: `research/GEMINI_2026-12-05_carbon-vix-prediction-plan_FULL.md` (Carbon), review `fable_out/FABLE_2026-12-05_vix-plan-review.md` (Fable). This is new ground beside dip-buy v2.0 (which buys DURING the dip); this buys AFTER the spike has turned.

## Signal (daily close, only data known at that close)
- **Stress:** on some close in the previous 10 sessions, VIX / VIX3M >= 1.00 and VIX >= 20.
- **Turn:** today's VIX close at least 7% below its highest close of the previous 10 sessions, and SPY's close above its 5-day average.
- **Not dip-buy:** 2-day RSI sum >= 35 and no dip-buy v2.0 call open (one position at a time across both).
- One signal per episode: after a signal, a new one needs a fresh stress day.

## Legs
- **Daily leg (main evidence):** SPY from the next open to the close 5 sessions later. Sample Sep 2009 - Dec 2020 (VIX3M starts Sep 2009). Replication 1993 - Aug 2009 with "VIX >= 1.2 x its 63-day median" in place of VIX / VIX3M >= 1.00.
- **Option leg (consistency check):** 18 Jan 2022 - 19 Nov 2025 (last signal about 6 sessions before the 2 Nov 2025 VIX end). Call 21-30 days out, delta nearest 0.60 (implied vol from the bar), bought at the first minute 09:45-10:00 of the next session with a trade; skipped if it costs more than half of $5,000. Sold at the close-of-day trade 5 sessions later, or the morning after VIX closes above the spike's highest close (stop). Cost $0.10 a share each way ($0.20 when VIX >= 30). No fill = logged, not dropped.

## Controls (same hold, same contract rules)
Matched non-signal days (VIX within 2 points, same year); circularly shifted signal dates; shuffled dates (rehearsal); planted +1.5% drift (rehearsal).

## Pass (fixed now)
- **Daily leg:** signal mean at least +1.0% over 5 sessions, and at least +0.6% above matched days, p < 0.05 by episode bootstrap; the 1993-2009 replication not negative.
- **Option leg:** mean net result above 0 at the stress cost, above the matched controls, and still above 0 without the best trade. Expected only 15-25 trades: it can confirm, not prove.
- Reported per year and per regime (price vs 200-session average and volatility tercile, labelled only when their warm-up is inside the era; else "unclassified"); no per-regime gates.

## Rules
2021 never read; 2022 features start 18 Jan 2022 (10-day look-backs only). Look-ahead test (signal recomputed on data cut at each day), count-only dry run (stop if fewer than 25 daily or 12 option-era triggers), rehearsals, code audit (Qwen / Kimi), one run of both legs. If both pass: paper beside v2.0, one contract, until the final reserved-year test. If either fails: stop; any change is a new plan.

## RESULT daily leg (5 Dec 2026): FAIL - option leg not run
- Main sample Sep 2009 - 2020: 96 signals; SPY next open to 5 sessions later **+0.28%** (57% up) against **+0.82% on matched days with the same VIX level**: -0.52 points (p of no advantage 0.89).
- Replication 1993 - Aug 2009 (VIX >= 1.2 x its 63-day median): 207 signals, -0.20% against +0.26% matched: -0.46 points.
- Option-era triggers 2022-2025: 23 (enough to have run, had the daily leg passed).
- **Reading:** after a fear spike turns, SPY does drift up a little, but no more than on any other day with the same VIX level; the high VIX level carries the drift, not the turn. This is consistent with dip-buy's fear trigger working (it buys the high-VIX state itself).
