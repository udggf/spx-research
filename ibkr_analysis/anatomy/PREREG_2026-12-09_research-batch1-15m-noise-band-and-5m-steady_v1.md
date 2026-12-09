# PREREG: research batch 1, two continuation reads from the outside research (15M-NB-PATH, 5M-META-STEADY) (v1)

Written 9 Dec 2026 ~18:40 AEST, before any of these numbers is computed. Source: the research report the owner pasted on 9 Dec in
answer to `PROMPT_2026-12-09_trend-prediction-1m-5m-15m-1h_v1.md`; its "run now" queue, batch 1 (both use only local SPY
minute bars, US$0). Rules below are the report's, copied; where the report left a detail open, my choice is marked [fill].
Its literature claims (Zarattini-Aziz-Barbon noise band, Llorente et al. volume climax, Toth et al. order splitting) are not
checked here; the test is on our data.

## Shared rules (the report's protocol)
- Data: `~/mm/in/lockbox_build/base` 1-minute SPY (build minutes 570-959 = bars 09:30-15:59, start-labelled; half days end at 779).
  Every load through `holdout_2021.keep` / `refuse`; 2021 never loaded; 2024-25 not read.
- **Train** 2016, 2018, 2020, 2023: only checks (coverage, no missing values); no tuning, no grid. **Judged** 2017, 2019, 2022: one run.
- Decision at the close of a bar; inputs at or before it. Outcome R = close at t* minus close at t, t* = min(t + H bars, cap);
  cap 15:55 (half days 12:55). H = 1 and H = 4, scored separately.
- Call +1 right if R > 0; call -1 right if R < 0; R = 0 counts WRONG for the call and for always-up.
- Coverage denominator = every legal decision bar of the timeframe (15m: 09:45-15:45, 25 a normal day; 5m: 09:35-15:50, 76 a normal
  day; half days to 12:45 / 12:50), including bars the rule never trades.
- Day-clustered 95% lower bound: ratio estimator, se^2 = D/(D-1) * sum_d (X_d - p n_d)^2 / N^2 over days with a call; LCB = p - 1.96 se.
- **PASS** (per read, per horizon): right 55.0%+; at least +2.0 points over always-up on the same bars; LCB above 52.0%; 53.0%+ in
  each of 2017, 2019, 2022; calls on 10.0%+ of legal bars. Otherwise FAIL.
- Also shown: up-call and down-call shares and each side's right %, active days, se, train-half numbers.

## 15M-NB-PATH (noise-band break + steady path)
15m bars from the 1m bars. For each 15m slot HH:MM: sigma = mean over the last 14 earlier days that have that slot of
|close at the slot / 09:30 open - 1|. Bands: UB = max(today's 09:30 open, previous regular close) x (1 + sigma);
LB = min(same) x (1 - sigma) [fill: previous close = `B_prev_close`]. Trade only at 10:00-15:45 closes (09:45 counted, never traded).
c0 = the 15m bar's open, c1..c15 its minute closes, r_k = c_k - c_(k-1).
A: close > UB gives s = +1; close < LB gives s = -1; else no call. B: s x (close - c0) > 0.
C: g_k = max(0, s x r_k); max g_k / sum g_k <= 0.40. D: |close - c0| / sum |r_k| >= 0.30. All four: call s.

## 5M-META-STEADY (steady splitting, no climax, close near the extreme)
5m bars. MedVol = median 5m volume of the same slot over the last 20 earlier days that have it.
c0 = the 5m bar's open, c1..c5 its minute closes, r_k = c_k - c_(k-1), d5 = close - c0.
A: d5 != 0, s = sign(d5); at least 3 of 5 r_k with s x r_k > 0; max_k(s x r_k) / |d5| <= 0.45.
B: 0.95 < volume / MedVol < 2.50. C: IBS = (close - low) / max(high - low, 0.01); >= 0.70 for s = +1, <= 0.30 for s = -1. All: call s.

## Notes written first
- 2021 is absent, so the 14 / 20-day lookbacks at the start of 2022 reach back into December 2020 (stale, not lookahead).
- The first days of 2016 have no lookback and make no calls (still in the denominator).

## Expectation, written first
FAIL on both. Every trend read so far sits at 49-54%; the report itself says 15-minute mean reversion is strongest and its source
strategy's hit rate was 54% (43% with a tight stop). Most likely miss: the +2.0 points over always-up and 53% in 2017.

## What follows (the report's queue)
FAIL: batch 2 (1H-GEX-GTBR) needs a daily GEX and VIX series; check what is already on disk before any download (a download needs the
owner's yes). Batch 3: 1M-OPEN-RUN (local data). PASS: one read on 2024-25, rules unchanged.

## Files
`rb1_train2_v1.py` (one run; refuses if `rb1_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~18:50 AEST, one run, `rb1_result_v1.json`): FAIL on all four cells; clean pushes REVERSE at the next bar
1,749 days (13 half days). Judged half (2017, 2019, 2022):
- 15M-NB-PATH, next 15m: right 49.1% on 1,390 calls (7.5% of bars, under the 10% floor), always-up 51.5%, -2.4 points, LCB 46.6%;
  years 43.4 / 50.2 / 52.8%. Down calls 47.1% right.
- 15M-NB-PATH, next 60m: 51.7%, always-up 54.0%, -2.3 points; years 45.8 / 48.8 / 58.4% (2022 only, the falling year).
- 5M-META-STEADY, next 5m: 47.1% on 2,588 calls (4.6%), always-up 50.6%, -3.6 points, LCB 45.2%; years 44.6 / 43.9 / 51.4%.
- 5M-META-STEADY, next 20m: 49.7%, always-up 51.9%, -2.2 points.
Train half the same way round (15m next bar 49.5%, 5m next bar 48.2%): not a judged-half accident.
**Mechanism.** A clean, steady 5- or 15-minute push in SPY is more often followed by a step back than by more of the same: at these
lengths SPY mean-reverts (the report itself says reversion is strongest near 15 minutes). The filters (steady path, no single-minute
jump, no volume climax, close at the extreme) pick exactly the bars that look most like continuation and they reverse slightly more
than chance (about 2-3 points beyond a coin once ties are counted wrong). They only "work" in 2022 at 60m, i.e. in a falling year.
**Next.** (1) The report's batch 2, 1H-GEX-GTBR, needs a daily GEX and VIX series: check what is already on disk; a download needs the
owner's yes. (2) The reversal seen here is NOT a finding yet (seen on these years); if wanted, a fade of these same bars goes in with
rules first and is judged only on years not looked at for it.
