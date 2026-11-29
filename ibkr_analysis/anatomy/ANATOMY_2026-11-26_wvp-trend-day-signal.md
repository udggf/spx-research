# Anatomy of the sweep's standout signal: `L3c_WVp_1m_cA` on a trending day

26 Nov 2026 10:38 AEST. Owner: "thoroughly assess what this signal is, understand when it applies". Descriptive follow-up to
`PREREG_2026-11-26_all-ta-when-working_v1.md`; every slice below was chosen AFTER the sweep picked this signal, so nothing here is a
test result. Script `wvp_signal_anatomy_v1.py`, output `optB_out_v1\wvp_signal_anatomy_v1.json`. Research, not advice.

## What the signal is (from the code: `sequences_v2.py`, `minute_matrix_w2_v1.py` part L3c)
- **WV+ (Coulling, wave-volume divergence):** on the 1-minute chart SPY makes a new swing LOW, and the down-leg into it traded on LIGHTER
  average relative volume than the previous down-leg. Sellers are tiring.
- **Confirmed:** a close above the high of that event's window within 3 bars, same day.
- **cA = "confirmed against":** 1 if, when the event happened, the 15-minute trend was CONFIRMED DOWN; 0 otherwise. The value belongs to the
  most recent confirmed WV+ and stays until the next confirmation (it can carry over from an earlier day).
- So `cA = 1` reads: "the last confirmed selling-exhaustion bottom on the 1-minute chart came while the 15-minute trend was down". It is a
  **state that persists**, not a fresh trigger: when the signal is on, the confirmation is a median 155 minutes old (quartiles 65-304).

## When it applies (2020-23 unless said; up to the close = SPY up from the moment to 15:55)
| Situation | Up to the close, 2016-19 | 2020-23 | Avg move 2020-23 | One vote per day 2020-23 |
|---|---|---|---|---|
| Every moment | 54.1% | 52.8% | +0.7 bp | 53.3% |
| Trending day (path efficiency since 09:31 in its top third) | 55.7% | 55.2% | +1.1 bp | 54.5% |
| **Signal on a trending day** | **59.7%** | **61.8%** | **+9.0 bp** | **58.3%** |
| **Signal, trending day, SPY UP since the open** | **62.4%** | **70.6%** | **+13.4 bp** | **56.8%** |
| No signal, trending day, UP since the open | 53.6% | 57.1% | +1.5 bp | 43.7% |
| Signal, trending day, DOWN since the open | 56.9% | 50.0% | +3.2 bp | 60.7% |
| No signal, trending day, DOWN since the open | 56.6% | 48.7% | -4.0 bp | 63.4% |
| Signal on a NON-trending day | 54.7% | 45.7% | -4.3 bp | 52.0% |

- **The edge lives on days that are trending AND up since the open.** There the signal adds 9-14 points of hit rate at the row level and
  13 points by day vote (56.8% vs 43.7%). On days that are down so far it adds nothing to the hit rate.
- **Old beats fresh:** confirmation 0-15 min ago 50.8% (2020-23), 15-60 min 55.3%, 60-120 min 61.4%, over 120 min **64.0% (+12.6 bp)**.
  It is not a timing trigger.
- **Time of day:** 58.7% (10:00-11:30), 61.5% (11:30-13:30), 69.3% (13:30-15:00) in 2020-23; the late bucket was 51.7% in 2016-19.
- **VIX:** stronger with low or middle VIX rank (67.9% / 64.4%, +14 / +13 bp) than high (54.8%, +2 bp).
- **Years:** signal beat no-signal trending days in 2016, 2018, 2019, 2020, 2021, 2022; not in 2017 (55.0 vs 60.1) or 2023 (54.4 vs 57.5).

## What it most likely is
A **morning flush that exhausted, then an up-trending day.** Selling into a 15-minute downtrend dried up (lower low on lighter volume),
the bounce was confirmed, the 15-minute trend turned, and by now the day is trending up from the open. Days with that shape kept rising
into the close more often than up-trending days without an earlier exhausted low. This is the Wyckoff / Coulling "selling exhaustion,
then mark-up" day, and it agrees with two things already measured: trades with the day's trend beat trades against it, and the 15-60
minute trend lean.

## How much to believe
- It was picked from 7,776 cells and then sliced again here: the 70.6% cell is the best of several slices of the same data.
- The size is not steady: +2.1 bp a moment in 2016-19 against +13.4 bp in 2020-23; 2 of 8 years went the other way.
- About 240 days per period carry it; one vote per day is 57% against 44%, a clear but smaller difference than the row figures.

## What would confirm or kill it (proposed; nothing run)
1. **A plain rule instead of a buried flag:** "day trending (efficiency top third), SPY above the open, and the day's low was made while the
   15-minute trend was down and on lighter volume than the leg before". If the plain rule carries the same effect, the mechanism is clear.
2. **Unseen for this question:** compute it on the 2024 - Jul 2026 SPY minutes (used for other questions, never for this signal).
3. **Money:** only if 1 and 2 hold, an option test to the close, pre-registered (owner's rule).

---

## Recheck (26 Nov 2026 13:07 AEST; owner: "reconfirm, check if we did something wrong or if there's a hidden reason"; `recheck_hidden_reasons_v1.py` -> `optB_out_v1\recheck\recheck_hidden_reasons.log`)
**Pipeline errors: none found.**
- Bars are keyed by the minute they END (`minute_matrix_v1.bars` key = day x 1000 + end minute) and `asof` takes the last bar COMPLETED at the
  decision minute; the 15-minute trend read at a 1-minute event is the last completed 15-minute bar (searchsorted on end keys); swing pivots
  count only from their "known" bar; the confirmation flag is set on the confirming bar. No look-ahead.
- The outcome starts at the close of the decision minute, the same minute the inputs end. Early closes and filled minutes are dropped.
- The 2024-25 build reproduces the 2016-23 figures exactly (59.7% / 61.8%), so the data path did not change between periods.

**Year by year (signal minus trending days without it, up to the close):** 2016 +12, 2017 **-5**, 2018 +2, 2019 +10, 2020 +18, 2021 +14,
2022 +8, 2023 **-3**, 2024 **-12**, 2025 +1 points. Two of the eight "good" years were already negative; the effect was concentrated in
2019-2022 and has been absent or negative since 2023.

**Market regime by year:** no single break in 2024. Up-trending days kept rising into the close in 2024-25 (56.4%, 59.5%, within the 2016-23
range of 52.9-68.7%); 30-minute returns are slightly mean-reverting in every year (-0.05 to -0.11); the 14:00 "move so far vs the rest of
the day" correlation swings from -0.50 to +0.18 year to year. Intraday behaviour changes a lot from year to year, without a clean 2024 break.

**The lean model's confident to-close calls:** 31% of 2020-23 days followed a VIX close of 25 or more, against 5% in 2024-25 and 3% in 2016-19.
Its confident calls rested on high-VIX / oversold inputs, so they had plenty of material in 2020-23 and very little in 2024-25.

**Reading.** Nothing was done wrong. Two ordinary reasons explain the failures: (1) **selection**: the best of 7,776 cells carries a large
dose of luck, and its yearly record (-12 to +18 points, two negative years before 2024) is what a small or zero effect plus noise looks like;
(2) **mix**: the to-close calls lived on high-VIX days, which were common in 2020-23 and rare in 2024-25. No hidden structural edge is being
missed.
