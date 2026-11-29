# PREREG 2026-11-29: two-part copy bot TP2 = the laptop yardstick, with the 5 fixes from Antigravity's review (v1)

Filed 2026-11-29 16:20 AEST (Python zoneinfo clock), before any TP2 code was run. Owner: "Go ahead with Step 1 ... bake in these 5 fixes
first". TP1 (`PREREG_2026-11-29_two-part-bot_v1.md`, FAIL) used the flawed "wait" labels and an anchored test, so it is a dry run only.
Laptop only. Frozen bots and s045-s079 untouched. Bot Check answers are never trained on and are descriptive only.

## Fix 3 first: the trade loader
`owner_real_trades_decompose_v2.py` splits moomoo deals into round trips: 557 moomoo US-hours positions, against 288 in v1, which merged repeat
trips in the same contract. TP2 uses v2 (US hours, entry minute >= 571): entry minute m, exit minute exm, direction.

## Labels
- **Side** (buy vs sell): direction of his real entries + his blind desk Buy / Sell answers (replay desk m000-m119, SPX desk s000-s044,
  teach-back t000-t029).
- **Timing** (now vs wait):
  - now = his real entries + desk Buy / Sell;
  - wait = minutes 5, 10, ... 30 before each real entry, only when flat (not inside any of that day's positions [m, exm), not within 4 min of
    another entry, and >= 09:35), + his blind desk Holds.
  - No other session minutes are used.

## Split (chronological, by day)
- The days with real entries are sorted. The first 70% are TRAIN, the last 30% are TEST. The cutoff date C is the first TEST day.
- Desk labels dated on or after C are dropped from training. TEST holds real entries only.
- The A100 chart reader uses the same cutoff: no pre-training day on or after C.

## Inputs (TP1's 38 + 22 = 60)
- **Bollinger (20):** band position on 5m and 15m, 15m band width / ATR.
- **RSI (6):** on 1m, 5m and 15m.
- **MACD (12, 26, 9) histogram / ATR:** on 5m, 15m and 1h.
- **NEW0:**
  - mid line = SMA(RSV21, 5, 1) on 1m, 5m and 15m;
  - short (RSV8 smoothed 3, 3) and long (RSV55, 5) on 15m;
  - 15m "pit" (all three < 15) and "peak" (all three > 85) flags.
- **Levels:**
  - distance to the nearest 1h level above / below, in 1h ATRs: yesterday's high / low + 20-day finished 1h swing points with a >= 40% tail
    or tested twice (as Antigravity's `build_htf_levels`);
  - the same from 10-day 4h swing points, in 4h ATRs;
  - distance to yesterday's high / low, in daily ATRs.

## Models
Class-balanced logistic regression, L2 = 1.0, 800 steps, for side and for timing (timing has an extra `is_desk` input). The trade threshold is
set on TRAIN real-trade days: the bot's trade rate on the TEST-day grid (below) is matched to his entry rate per grid minute on TRAIN days.

## Judged on the TEST days only (no anchored Bot Check in pass / fail)
1. **Cloning:**
   - side AUC and accuracy on TEST real entries, next to frozen v3's buy-vs-sell probability on the same entries;
   - timing PR-AUC (average precision) of now vs wait, next to the share of "now" (the chance level).
2. **Economic:**
   - on every TEST day, every 5 minutes 10:00-15:30, the bot trades when P(now) is above the threshold and it is flat, in the side bot's
     direction;
   - each trade is held to the E2 exit (5m middle line lost for 2 closes, or a 1h rejection; cap 60, `audit_ag_task3_v1.e2_exit` logic),
     and SPY's signed move is also reported at 15 and 60 min;
   - random-timing benchmark: 2,000 draws with the same number of trades on each TEST day at random grid minutes, using the side bot's
     direction there;
   - random-side benchmark: the bot's minutes with a random direction.
- **Pass (both needed for "TP2 is good"):**
  - **Clone:** side AUC >= 0.60, AND timing PR-AUC >= 1.25 x the chance level.
  - **Edge:** mean E2 move > 0, AND above the random-timing draws in >= 95% of them, AND above random side in >= 95%.
- Bot Check 40: kappa reported, descriptive only. TP2 is frozen whatever it shows (`FROZEN_2026-11-29_bot-tp2.json`).

## RESULT (2026-11-29 ~16:45 AEST; bot_tp2_two_part_v1.py -> .out; FROZEN_2026-11-29_bot-tp2.json)
- Split: cutoff C = 2025-10-13; train 533 real entries + 365 waits + 175 desk; TEST 108 entries + 208 waits on the later days.
- **Cloning on TEST days: FAIL.**
  - Side AUC 0.480, accuracy 47.2% against a 59.3% buy share; frozen v3's AUC is 0.540 on the same entries.
  - Timing PR-AUC 0.339 against chance 0.342 (x0.99); timing AUC 0.482.
- **Money on TEST days: FAIL.** 58 trades on 22 days, E2 mean +0.014%, 47% right; 15m -0.011%, 60m +0.013%. Above random timing in 54.5%
  of draws, above random side in 67.7%.
- Bot Check 40 (descriptive): kappa +0.198.
- Reading:
  - On later days neither his side nor his timing is predictable from these 60 chart inputs.
  - TP1's 63.7% side accuracy came from random day folds, so neighbouring days of the same market spell sat in both train and test. A
    chronological split removes it.
  - The copy target itself looks unstable over time, which lowers the odds for the chart reader's stage 2 as well.
