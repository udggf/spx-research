# PREREG: research batch 3, eight free direction reads from the queue, each judged on its own (v1)

Written 9 Dec 2026 ~21:10 AEST, before any of these numbers is computed. Owner, 9 Dec: "All approved keep on trying those remaining
list items on queue ... Test one by one". Sources: `RESEARCH_2026-12-09_trend-continuation-tests-1m-5m-15m-1h_v1.md` (its queue) and
`RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md` (tier 1). US$0, data on train2 only. [fill] marks my choices where the
source left a detail open. The sources' literature claims are not checked here.

## Shared protocol (as `rb1` / `rb2`)
SPY 1-minute bars 2016-2020, 2022, 2023 via `holdout_2021.keep` / `refuse` (also the GEX file); 2021 never loaded; 2024-25 not read.
Train 2016 / 2018 / 2020 / 2023 (shown only); judged 2017 / 2019 / 2022 (one run). Half days are not decision days. A call +1 is right
if the outcome R > 0, -1 if R < 0; R = 0 wrong for the call and for always-up. Coverage = calls / the read's legal decision bars on
every normal day. Day-clustered ratio lower bound. **PASS** per read and horizon: right 55.0%+; +2.0 points over always-up on the same
bars; lower bound above 52.0%; 53.0%+ in each judged year; coverage 10.0%+. Otherwise FAIL. Shared daily state (as `rb2`):
sigma_hyb, the move threshold k = 0.75 x sqrt(f) x sigma_hyb, LOW gamma = yesterday's GEX / ADV20$ at or below its 126-day median.
H1 / H2 = the two horizons named per read (cap 15:55).

## The eight reads
1. **1H-LETF-ROD** (report): decisions 13:30, 14:30, 15:30. Call sign(move since yesterday's close) when |move| >= k AND the move has
   the same sign as yesterday's close -> 10:00. H1 60 min, H2 to 15:55.
2. **LAST-HALF-HOUR | LOW GAMMA** (deep research F2, Baltussen et al.): decision 15:30 on LOW-gamma days; call sign(15:30 close /
   yesterday's close - 1). H1 = H2 = to 15:55 (the last half hour to our 15:55 cap) [fill]. Shown beside: the same on HIGH-gamma days.
3. **1M-OPEN-RUN** (report, rules as written): 1-minute decisions 09:32-15:25; allowed 09:32-10:00, or 10:01-15:25 when the last-15-minute
   realised variance (sum of squared 1-minute log returns, same day only) is above its 20-day same-minute median; never 15:26 on. Bodies
   b_t = C - O of this and the previous minute, same non-zero sign s; this minute's true range <= 2 x its 20-day same-minute median and
   volume <= 2.5 x its 20-day same-minute median; IBS >= 0.65 for s = +1, <= 0.35 for s = -1. H1 1 minute, H2 4 minutes. Legal bars
   09:31-15:54 (384 a day).
4. **IB C-PERIOD CONFIRM** (deep research F11 / F36 / F60 / F67): decision 11:00; IB = 09:30-10:30 high / low. Call up if the 10:30-11:00
   30-minute bar closes above the IB high, down if below the IB low. H1 60 min, H2 to 15:55. Shown: the narrow-IB subset (IB width <
   0.5 x ATR14 daily).
5. **SMALL GAP FADE** (deep research F25): decision 09:35; gap = open / yesterday's close - 1; call -sign(gap) when 0.10% <= |gap| <=
   0.50%. H1 60 min, H2 225 min (to 13:20, Grant et al.'s window).
6. **DAILY IBS EXTREMES** (deep research F26 / F50): decision 15:55; IBS = (close - day low) / (day high - day low) using 09:30-15:55;
   call up if IBS < 0.20, down if IBS > 0.80. H1 = H2 = next trading day's 15:55 close (only when the next day is within 4 calendar days
   and in the data).
7. **MONDAY MORNING** (deep research F33): decision 09:31 (first minute's close) on Mondays; call down. H1 30 min, H2 60 min. Legal bars:
   09:31 on every day (so coverage is the Monday share).
8. **15M-GEX-VOL-EXP** (report): LOW-gamma days; 15-minute decisions 10:15-15:45; opening range = 09:30-10:00 high / low. Call up if the
   close is above the opening-range high and above VWAP and the 15-minute bar's volume >= 1.5 x its 20-day same-slot median [fill: 1.5];
   down if below the low and below VWAP with the same volume test. H1 15 min, H2 60 min. Legal bars 10:15-15:45 on every day.
Not run here: 5M-GEX-5M-LOOP (the report gives no momentum-bar rule; my own would be a new read; next batch). Calendar reads that only
ever call "up" (turn of month) cannot beat always-up by construction and are left out.

## Expectation, written first
Mostly FAIL. Best chances: 2 (published, gamma-conditioned) and 4 (large described sample). 3, 6 and 8 likely fail on the 55% bar or 2017.

## What follows
Any PASS: the money test with same-day option quotes (`opra_0dte`), rules first; then 2024-25 once. FAILs: reasons per read, then
batch 4 (5M-GEX loop, scheduled-news jumps if a release calendar is on disk, closing-clock reads).

## Files
`rb3_train2_v1.py` (one run; refuses if `rb3_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~21:25 AEST, one run, `rb3_result_v1.json`): all eight FAIL (both horizons)
Judged half (right % vs always-up on the same bars; years 2017 / 2019 / 2022):
1. LETF-ROD: next hour 53.7% vs 51.0% (+2.6, 721 calls, 32% coverage), LCB 50.1%, years 47.0 / 51.4 / 61.2%; to 15:55 51.9% vs 53.1%.
   Train +3.0. Same family as `rb2` (afternoon move past expected volatility continues), weaker without the gamma gate, 2017 against.
2. Last half hour, LOW gamma: 51.6% vs 47.5% (+4.1, 318), LCB 46.1%, years 39.0 / 52.9 / 57.7%; train 46.7% (-1.5). HIGH gamma: 47.3%
   vs 50.8% (judged), train 54.3%. The two halves disagree: no stable last-half-hour effect in SPY 2016-2023 at our 15:55 cap.
3. 1M-OPEN-RUN: next minute 46.1% vs 48.5% (30,143 calls, 10.6%), next 4 minutes 47.4% vs 50.1%; train the same way. Two same-way
   1-minute bodies are followed by a step back (minute-level reversal, bid-ask bounce).
4. IB C-period confirm: next hour 49.4% vs 53.8% (-4.4); to 15:55 47.4%. Narrow-IB subset worse (46.6%, -6.9). The described ES
   statistics (extension after a C-period close outside the IB) do not give a direction edge in SPY over the next hour or to the close.
5. Small gap fade (0.10-0.50%): 50.9% vs 53.3% next hour, 48.8% vs 54.4% to 13:20. No fade edge after 09:35.
6. Daily IBS extremes, next day: 46.8% vs 52.9% (-6.2); train -8.9. Low-IBS days did not bounce next day more than always-up, and
   high-IBS days did not fall: in 2016-2023 SPY the edge described for 2000-2020 is absent.
7. Monday morning (call down): 48.9% vs 51.1% at 30 min; train 38.3% (Mondays mostly rose in the train years). No Monday weakness.
8. 15M-GEX-VOL-EXP: 49.4% vs 50.9% (coverage 7.0%, under 10%); 60 min 51.7% vs 52.4%.
**Mechanism.** Of eight published or practitioner reads, only the one built on the same mechanism as `rb2` (a big afternoon move keeps
going) shows a lean, and it is weaker without the dealer-gamma state and fails in calm 2017. The rest are at or below always-up: at
1-60 minute horizons SPY reverses short pushes (reads 3, 4, 8), and the daily / calendar effects described for earlier decades are not
present in 2016-2023 (reads 5, 6, 7).
**Next.** Batch 4: 5M-GEX loop with a written momentum-bar rule, jumps split by scheduled release times (if a release calendar is on
disk), and the gamma state as the main axis (low-gamma continuation / high-gamma bounce) with a form that costs less than a same-day
ATM option.
