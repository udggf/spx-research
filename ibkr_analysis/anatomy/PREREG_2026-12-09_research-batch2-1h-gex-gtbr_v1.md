# PREREG: research batch 2, 1H-GEX-GTBR (low dealer gamma + a move past the gamma break-even band), next 1h / 4h (v1)

Written 9 Dec 2026 ~19:00 AEST, before any of these numbers is computed. Source: the outside research report the owner pasted on
9 Dec, its batch 2, rules copied; my fills marked [fill]. US$0: the daily GEX is already on train2
(`~/mm/in/squeezemetrics_dix_gex.csv`, 2016-2023 complete apart from 2021) and the previous-day VIX is in the build (`L4_vix_prev`).
No download. The report's literature claims (Baltussen et al., Barbon-Buraschi) are not checked here; the test is on our data.

## Shared rules
As `PREREG_2026-12-09_research-batch1-15m-noise-band-and-5m-steady_v1.md` (holdout guard on every load including the GEX file;
train 2016/2018/2020/2023 checks only; judged 2017/2019/2022 one run; 2024-25 not read; ties wrong for both; cap 15:55, half days
12:55; coverage over every legal bar; day-clustered ratio LCB; PASS = 55.0%+, +2.0 points over always-up on the same bars, LCB above
52.0%, 53.0%+ each judged year, 10.0%+ coverage).

## Bars and inputs
1-hour bars from the 1m bars; decision closes 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 (6 a normal day; half days to 12:30).
Daily, all from day d-1 or earlier: GEX_norm(d-1) = GEX(d-1) / ADV20$(d-1), where ADV20$ = mean over the 20 latest earlier days of
the SPY dollar volume (sum of minute volume x minute close) [fill]; the GEX row used is the latest csv date strictly before d.
RV20(d-1) = annualised standard deviation of the 20 latest daily log returns ln(close / previous close) up to d-1 [fill: each day's
return from its own `B_prev_close`, so the 2021 gap never makes a fake return]. VIX(d-1) = `L4_vix_prev`.
sigma_hyb = min(VIX/100, 1.15 x RV20) / sqrt(252).

## Call
A: GEX_norm(d-1) <= median of GEX_norm over the 126 latest earlier days.
B: m = minutes since 09:30 at the decision; f = 0.50 + 0.50 x m / 390; |close_t / previous close - 1| >= 0.75 x sqrt(f) x sigma_hyb.
A and B: call up if close_t > previous close, down if below. Else no call.
Horizons: next 1 bar (60 minutes) and next 4 bars (240 minutes), both capped at 15:55 (12:55).

## Notes written first
2021 is removed from the GEX file too, so the 126-day median and the 20-day windows early in 2022 reach back to 2020 (stale, not lookahead).

## Expectation, written first
FAIL. The report itself warns of three ways to lose: 1h has only 6 bars a day, so the day-clustered bound is wide (it needs
57-60% to clear 52%); 2017 was a calm, positive-gamma year; a "move away from yesterday's close" read is a day-trend read, and
day-trend reads to the close lost to always-up today (`btk`).

## What follows (the report's queue)
FAIL: 1M-OPEN-RUN (batch 3, local data), then 1H-LETF-ROD. PASS: one read on 2024-25, rules unchanged.

## Files
`rb2_train2_v1.py` (one run; refuses if `rb2_result_v1.json` exists; result read-only). Scoring reuses `rb1_train2_v1.score`.

## RESULT (9 Dec 2026 ~19:10 AEST, one run, `rb2_result_v1.json`): FAIL by the written rule, on the 2017 year floor only. Strongest read so far.
1,749 days; low-gamma (A) days 20% / 33% / 61% / 35% / 46% / 61% / 32% in 2016 / 17 / 18 / 19 / 20 / 22 / 23.
- **Next 1 hour (judged):** right 55.9% on 838 calls (18.7% of bars, 205 days), always-up 51.8% on the same bars, **+4.1 points**,
  day-clustered LCB 52.5% (se 1.7). Up calls 56.8% right, DOWN calls 54.7% right (both sides). Years 2017 51.0% (n 202; always-up
  51.5%), 2019 56.8%, 2022 57.8%. Fails only "53%+ each judged year" (2017). **Train half the same: 55.8%, +4.1 points.**
- **Next 4 hours (judged):** 56.9%, always-up 53.5%, +3.5 points, LCB 51.8% (just under 52%), years 48.0 / 56.4 / 62.0%. FAIL
  (LCB and 2017). Train half 58.4%, +7.3 points.
**Mechanism.** When dealers carry little or negative gamma (yesterday's GEX at or below its 6-month median) and SPY has moved away from
yesterday's close by more than its expected volatility so far, the move tends to keep going for the next hour, up and down alike:
dealers hedge in the direction of the move instead of against it. In 2017 (VIX near 11, dealers mostly long gamma, a third of days
qualify) the effect is absent, which fits the mechanism rather than contradicting it. The edge is the same size on both halves of the
years and does not lean on the market's rise (down calls work too). This is the first read today that beats always-up on both halves.
**Next.** No 2024-25 read (that needs a PASS). Two tests, rules first: (1) a money test on open years: a same-day call or put bought
at the signal and sold an hour later at real option quotes, to see whether +4 points of direction survives the spread and decay;
(2) the report's 15M-GEX-VOL-EXP and 5M-GEX-5M-LOOP, the same gamma gate on shorter bars (more days, tighter bounds).
