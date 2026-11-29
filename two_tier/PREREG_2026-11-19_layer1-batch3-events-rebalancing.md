# Pre-registration: layer 1 batch 3, event and rebalancing direction signals (19 Nov 2026, before any number)

Owner, 19 Nov 2026: "Go" (single-option buying widened to 0-5 days to expiry, holds up to 1-7 days; layer 2 approved).
Ideas from the two Gemini reports (`research/RESEARCH_2026-11-19_gemini-direction-signals*_digest.md`); rules for E1-E3
taken from the papers' own text (read 19 Nov from the PDFs), E4 from Gemini only (paper not found).

**Layer 1 = SPY alone.** Prices: "price at HH:MM" = close of the 1-minute bar that starts one minute earlier (ET);
close = last bar of the session. Every input is known at entry. Data: SPY and TLT 1-minute bars 2016-2023
(2024 locked), official FOMC calendar (`market_data/hf_gemini/us_events_2018_2024.csv`, rows to 2023 only).

| # | Signal | Direction | Window | Days | Source |
|---|---|---|---|---|---|
| E1 | Fed press-conference reversal | against SPY's move 13:59 -> 14:29 (statement window) | 14:29 -> 15:20 (press conference, which runs 40-50 min) | scheduled FOMC days with a press conference, **Apr 2020 - Dec 2023** (about 30) | Narain & Sangani (IJCB 22(1), 2026), Table 3 / Fig 4: Powell post-COVID reversal |
| E2 | 60/40 Calendar rebalancing, last week of the month | against the Calendar signal (stocks over-weight -> down) | 15:55 day t -> close day t+1 | t = last 5 trading days of each month | Harvey, Mazzoleni & Melone (NBER w33554), eq. (3), B.2, week4 |
| E3 | 60/40 Threshold rebalancing | against the Threshold signal | 15:55 day t -> close day t+1 | every day | same, eq. (1)-(2), B.1 |
| E4 | Monthly expiry Friday reversal | down | 09:35 -> close | 3rd Friday of each month (Thursday if Friday is a holiday) | Baltussen, Terstegge & Whelan (2023) per Gemini; NOT read by us |

**Signal construction (E2, E3; paper Appendix B).** Simulated 60/40 SPY / TLT portfolio (TLT stands in for the paper's
10-year note; the paper's Table D.4 shows a broad bond index gives similar results; TLT has longer duration, a known
deviation). Each day: w' = w(1+rS) / (w(1+rS) + (1-w)(1+rB)); signal = w' - 60%. Calendar: w resets to 60% after the
last trading day of the month. Threshold(delta): w resets to 60% when |w' - 60%| >= delta; the Threshold signal is the
average over delta = 0.0%, 0.1%, ..., 2.5%. For the trade on day t, today's returns run from the previous close to
15:55 (known at entry); the portfolio state then updates with the full-day close. x = -signal / SD(signal) (so b > 0
is the paper's sign), SD over the test days.

**Measure.** E1, E4: ret_bp = a + b * dir (dir = +1 / -1 on signal days, 0 on all other full sessions for E4; E1 uses the
signal days only with ret_bp = b * dir, no intercept, as the paper regresses within FOMC days). E2, E3:
ret_bp = a + b * x over the days listed. Standard errors clustered by week (E1, E4: HC1 within days).

**PASS (all five; t bar 2.5 for 4 tests):**
1. b > 0 with t >= 2.5;
2. b > 0 in both halves (E2-E4: 2016-2019 / 2020-2023; E1: 2020-2021 / 2022-2023);
3. b > 0 in at least 5 of 8 years (E1: 3 of 4 years);
4. b > 0 in 2022-2023;
5. **economic size: b >= 4 bp** (per signal day for E1 / E4, per 1 SD for E2 / E3), the option-buyer hurdle measured in
   `ml/decay_1to5.log`.

FAIL otherwise; no variants. Reported beside, not second chances: E1 to the close instead of 15:20, E1 on 2018-2019
pressers (paper: positive correlation then), E2 on all days, E4 conditional on an up overnight move.

**Caveat set before the result:** E1-E3's papers cover our years (E1 to Mar 2024, E2-E3 to Mar 2023), so a pass
reproduces their finding in our data, it does not confirm it out of sample. Confirmation needs data after the papers'
samples: the locked 2024 year (owner's word only) or a forward record. Layer 2 for a pass (approved): E1 buys a 0DTE
or 1-day option at 14:30; E2 / E3 a 1-5 day option at 15:55, compared with "always buy calls" on the same days.

## Results (run 19 Nov 2026, `ml/l1_batch3.py`, `ml/l1_batch3.log`)

**VERDICT: 0 of 4 pass** (all four fail on t < 2.5; all four point the papers' way and clear the 4 bp size bar).
- E1 Fed press-conference reversal (30 conferences, Apr 2020-2023): +22.6 bp (t +1.40); 2020-21 -3.5, 2022-23 +45.5;
  3 of 4 years; right way 57%. Beside: pre-COVID Powell pressers -14.6 bp (the paper's sign change, reproduced).
- E2 Calendar rebalancing, last 5 days: +14.2 bp per SD (t +1.70); both halves +; 6 of 8 years; 2022-23 +24.1 (t +2.43).
- E3 Threshold rebalancing, every day: +10.0 bp per SD (t +2.17); both halves +; 7 of 8 years; 2022-23 +10.7 (t +2.02).
- E4 expiry Friday down: +16.5 bp (t +1.73); 2020 carries it (+71.5); 2016-2019 only +1.7.
No variants. E2 / E3 are the nearest misses of the whole project so far; they can only be judged on data after the
paper's sample (the locked 2024 year, on the owner's word, or a forward record).
