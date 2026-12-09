# PREREG: research batch 4, four free reads (5M-GEX loop, jump fade, drift-burst reversal, high-volume reversal) (v1)

Written 9 Dec 2026 ~21:35 AEST, before any of these numbers is computed. Owner, 9 Dec: "All approved ... Test one by one". Sources:
the report's 5M-GEX-5M-LOOP (Barbon-Buraschi), and the deep-research F21 / F47 (jumps without unscheduled news reverse), F23 / F46
(drift bursts reverse, most after high-volume falls), F22 (high detrended volume -> reversal in an index). US$0. [fill] = my choice.

## Shared protocol
Exactly `PREREG_2026-12-09_research-batch3-eight-free-reads_v1.md` (data, holdout guard, train 2016/18/20/23 shown only, judged
2017/19/22 one run, ties wrong, coverage over legal bars, day-clustered bound, PASS = 55.0%+, +2.0 over always-up, LCB above 52.0%,
53.0%+ each judged year, coverage 10.0%+). "med20" = median over the 20 latest earlier days of the same quantity at the same slot.

## The reads
1. **5M-GEX-LOOP**: 5-minute decisions 09:40-15:50 (legal 09:35-15:50, 76 a day). On LOW-gamma days, when the move since yesterday's
   close m passes k (as `rb2`) and the 5-minute bar's return b has the same sign as m with |b| >= 1.5 x med20(|b|) [fill], call sign(m).
   H1 5 minutes, H2 20 minutes.
2. **JUMP FADE** (no news filter available, so all intraday jumps outside FOMC days): 5-minute decisions 09:40-15:50; z = b / med20(|b|);
   when |z| >= 4 [fill], call -sign(b). H1 30 minutes, H2 60 minutes. Shown beside: FOMC decision days only (list from 2018-12 on,
   `a16_inputs/fomc_decision_days.txt`), decision 14:05, call -sign(14:00-14:05 return), legal bars = FOMC days (shown, small n).
3. **DRIFT-BURST REVERSAL**: decisions every 5 minutes 10:00-15:50 (legal the same); r30 = ln(close_t / close_t-30);
   sigma30 = sqrt(sum over those 30 minutes of med20(squared 1-minute log return at that minute)); z = r30 / sigma30. Burst when
   |z| >= 2.576 AND the 30-minute volume >= 1.5 x med20 [fill]; call -sign(r30). H1 30 minutes, H2 60 minutes.
4. **HIGH-VOLUME REVERSAL (CGW)**: 30-minute decisions 10:00-15:30; dv = ln(bar volume) minus the mean of ln(bar volume) at that slot
   over 20 earlier days, in units of their standard deviation; when dv >= 1.5 AND |bar return| >= med20(|bar return|), call
   -sign(bar return). H1 30 minutes, H2 60 minutes.

## Expectation, written first
2, 3 and 4 are reversal reads in the direction SPY has shown all day (short pushes step back), so they may beat always-up a little,
but 55% with a 52% bound and 53% in calm 2017 is a high bar: most likely FAIL with leans. 1 most likely FAIL (`rb3` read 8, a close
cousin, did not work; the 5-minute bar is in SPY's reversal range).

## What follows
Any PASS: money test with `opra_0dte`, rules first. FAIL: batch 5 (combine the gamma state with the best reversal read: low gamma
-> follow, high gamma -> fade; and cheaper option forms).

## Files
`rb4_train2_v1.py` (one run; refuses if `rb4_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~21:50 AEST, one run, `rb4_result_v1.json`): all four FAIL
Judged (right % vs always-up on the same bars; years 2017 / 2019 / 2022):
1. 5M-GEX-LOOP: next 5 min 48.9% vs 49.6% (2,420 calls, 4.3%); next 20 min 50.9% vs 50.2% (+0.7). Train next 20 min +4.6: the
   gamma continuation seen at 1 hour is not there in 5-minute bars on the judged years.
2. Jump fade (|5-min z| >= 4, non-FOMC days): 50.7% vs 53.0% next 30 min, 50.4% vs 52.6% next 60 min; up-calls (fading drops) 53.8%,
   down-calls (fading jumps up) 47.3%. FOMC 14:00 fade (shown): 16 days, 56% / 38%: too few to say anything.
3. Drift-burst reversal: 51.1% vs 53.2% (30 min), 49.7% vs 54.2% (60 min); fading falls 54.1% / 53.7%, fading rises 47.5% / 44.8%.
4. High-volume reversal (CGW): 47.3% vs 51.7% (30 min), 46.5% vs 52.3% (60 min); fading high-volume falls 49.2%, rises 44.8%.
**Mechanism.** Big, fast or high-volume moves in SPY are not followed by a reversal beyond what the market's own rise gives: fading a
drop "works" about as often as always-up does (the market rises anyway), and fading a jump up loses. The published reversal results
(ETF panels 2002-2016, multi-asset drift bursts, daily index volume) do not carry to SPY 30-60 minute direction in 2016-2023.
**Next.** Batch 5: the remaining free practitioner reads (morning VWAP pullback hold, previous-day high/low sweep and reclaim, round
numbers, the value-area "80%" rule), each judged the same way.
