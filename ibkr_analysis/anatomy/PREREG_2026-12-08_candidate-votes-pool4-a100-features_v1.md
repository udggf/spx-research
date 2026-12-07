# PREREG: candidate votes, pool 4: the A100 feature set at the hourly decision minutes (written 8 Dec 2026 ~09:09 AEST, before any number)

Owner, 8 Dec 2026: "i thought i asked to screen all input from a100 previously" / "Go all approved". The wide screen left the A100 event
features out by my choice. This screens them, under `PLAN_2026-12-08_candidate-votes-two-step_v1.md`.

## Pool 3 first (no run)
The near misses were checked against the record before writing this. Push and quiet-day breakout are already votes on the card. Option skew
and the index-fund measures scored nothing. The one lean left, "biggest 7 stocks newly leading SPY" (score 2.78 on 2022-25 + 2019-20), cannot
have a step 2: the stock minute files start in November 2018, so 2017-18 does not exist for it. It stays a lean with no clean check; no run.

## Build
- `a100_features_v2.build_features` and `context_lib.Panel`, both unchanged, on a panel built per period from the same 1-minute SPY bars as
  the hourly card (`hen_train2_v1.bars_of`), so 2021 and 20 Nov 2025 on are never loaded. Look-back starts where each period's bars start
  (3 Jan 2022 for 2022-23: daily and 4-hour features are empty for the first weeks; accepted).
- One event per day and decision minute 10:35 .. 14:35 (the 5-minute bar that ends there), direction set to +1 for every event.
- Features used: every per-timeframe feature (5m, 15m, 1h, 4h, daily), the forming 1h / 4h / daily bar, the session and level features, the
  VIX features, the 5-minute bar's own shape, and the confluence counts. Left out, said now: `a_ffd` and `a_entropy` (their fit uses 2016-19
  bars, which these panels do not hold; a refit would look inside the period), and the constants (`s_minute`, `g_dir`, `g_tf`, `cf_n`).
- Outcome as on the card: close t+1 to close t+61, cents per $680, minus the period's mean for that slot.

## Step 1, screening years (2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023)
- Each feature: HIGH = above the pooled upper-third cut, LOW = below the lower-third cut (a feature with five or fewer values: HIGH = its
  largest value, LOW = its smallest). Each state is one try; direction = the sign of its pooled mean.
- Goes on: at least 100 rows in each period, same sign in both periods, |score| >= 2.5 (day-unit score, `svs8.score`). At most the ten
  largest |score| go on.
- Said now: about 380 tries, so about four would qualify by chance alone. Step 1 survivors are not evidence.

## Step 2, 2017-18, survivors only, cuts and direction unchanged
- PASS = right direction, score >= 2.0, at least 30 rows. LEAN = score >= 1.5. FAIL otherwise.
- Said now: with ten going on, the chance of one false PASS is about one in five. A single PASS is a candidate, not a finding.
- 2 Jan 2024 - 19 Nov 2025 is not read.

## What follows
A PASS goes on the card v2 candidate list (the frozen card is not changed) and is next looked at inside busy hours and as a single option.
All FAIL: the A100 feature set carries no hourly vote; next is pool 5 (the too-rare tries pooled by family).

## RESULT (8 Dec 2026 ~09:10 AEST; one run per mode; `cv4_result_screen_v1.json`, `cv4_result_early_v1.json`)

**NO VOTE. The A100 feature set says nothing about SPY's next hour.**
- Step 1: 4,975 decision rows on 995 days, 183 features, 360 tries (6 too few). ONE qualified, where chance alone predicted about four:
  `cf_ind_macd` HIGH (the MACD histogram is positive on most timeframes at once -> up): +18.6c (2019-20) / +11.7c (2022-23), score 2.61.
- Step 2 on 2017-18: +2.3c on 423 rows, score 0.44 (2017 +3.5c, 2018 +1.3c): FAIL.
- Where the screen leaned (all under the bar, none read on 2017-18): quiet short bars lean up (small 15-minute body 1.86, low 5m / 15m / 1h
  relative volume 1.7-1.8, narrow-range 15-minute bars 1.7) and stretched ones lean down (r10 agreement high -1.87, RSI agreement high
  -1.74). Sizes 7-13c against an hour that moves 90-120c.
- Mechanism: these features describe where price sits on each timeframe (trend, stretch, levels). Over one hour that position is worth
  under 15c in any state, and the largest figure of 360 shrank from 15c to 2c on unseen years: it was the best of many, not an effect.
  It agrees with the short-frame trend test (single-frame trend ~0) and with pool 1 (the wide screen's ten best all failed).
- 2024 - 19 Nov 2025 not read. Frozen card untouched.
