# PREREG: fourth batch of playbook candidates (written 24 Nov 2026, 16:26 AEST, before any was tested)

Owner, 24 Nov 2026, after G3 (overnight in an uptrend) met the definition of FOUND: "Need more than 1 strategy keep trying".

The definition of FOUND is unchanged (`PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md`, section 0): test pass, test bound above
zero at one-sided 5% / N with N = every rule tried so far (13 after this batch), and the check-period one-sided 95% bound above zero.
Engine, periods and the test pass rule are Playbook F's. Each rule below comes from published research, is for a situation no
playbook covers yet, and is fixed here; nothing is tuned afterwards.

## 1. Candidates

| | Situation | Rule | Reason |
|---|---|---|---|
| **I1 the close, every day** | The last half-hour, any market | On every full session, at 15:30 ET: if SPY (plus any dividend that day) is above the previous official close, buy; if below, sell short. Enter at the open of the 15:30 one-minute bar, exit at the day's last bar. | "Market intraday momentum" (Gao, Han, Li and Zhou 2018) and "Hedging demand and market intraday momentum" (Baltussen, Da, Lammers and Martens 2021): the day's move up to 15:30 tends to continue in the last half-hour because option hedgers and leveraged funds must trade in the direction of the move before the close. |
| **I2 the close, big-move days** | The last half-hour of a day that has already moved 1% or more | I1's rule, only on days where the move from the previous close to 15:30 is at least 1.0% in either direction. | The same papers: the hedging and rebalancing flows grow with the size of the day's move, so the effect should be strongest here. 1.0% is a round number fixed now. |
| **I3 before the Fed** | The 24 hours before a scheduled Fed decision | Buy at the official close of the day before each scheduled FOMC statement day; sell at 13:55 ET on the statement day (open of the 13:55 bar), five minutes before the 14:00 statement. | "The pre-FOMC announcement drift" (Lucca and Moench 2015). Later work (Kurov, Wolfe and Gilbert 2021) reports that it faded after 2015, so the prior is low; it is tested because it is a clean, named situation eight times a year. |
| **I4 weak open in an uptrend** | SPY opens well below yesterday's close while above its 200-day average | If the 09:30 open (plus any dividend that day) is 0.5% or more below the previous official close AND the previous close was above SMA(200): buy at the open of the 09:31 bar; sell at the day's close. | The overnight-intraday reversal (Branch and Ma 2012; Lou, Polk and Skouras 2019): a weak overnight session tends to be followed by a stronger day session. It is Playbook B's idea (a dip in an uptrend) at the open, held to the close as the owner prefers. 0.5% is a round number fixed now. |
| **I5 gold overnight in its uptrend** | A different market: gold (GLD) above its own 200-day average | G3's rule on GLD: whenever GLD's close is above its own SMA(200), buy at the close and sell at the next 09:30 open. Every such night. | Gold's long-run return has been earned outside New York hours (the "gold overnight effect", widely documented by practitioners). It would be a second overnight strategy on a market that does not move with shares. GLD was NOT among the funds looked at in batch three (QQQ, IWM, DIA). It is outside SPY; the owner can ignore it. |

**Details.**
- Full sessions only (last one-minute bar 15:59, at least 300 bars) for I1 to I4. SPY shares, no leverage, long and short allowed in I1 / I2.
- Costs: I1, I2 and I4 $0.029 a share for the round trip ($0.009 commission plus $0.01 slippage on each leg, as H1); I3 $0.019 (entry in
  the closing auction, market exit); I5 $0.009 (auctions, as G3). Dividends added where a position is held across an ex-dividend open.
- FOMC statement days (the Federal Reserve's own calendar pages, fetched today; scheduled meetings only, the cancelled 17-18 March
  2020 meeting and all unscheduled calls and notation votes excluded): 2016 01-27 03-16 04-27 06-15 07-27 09-21 11-02 12-14 | 2017
  02-01 03-15 05-03 06-14 07-26 09-20 11-01 12-13 | 2018 01-31 03-21 05-02 06-13 08-01 09-26 11-08 12-19 | 2019 01-30 03-20 05-01
  06-19 07-31 09-18 10-30 12-11 | 2020 01-29 04-29 06-10 07-29 09-16 11-05 12-16 | 2021 01-27 03-17 04-28 06-16 07-28 09-22 11-03
  12-15 | 2022 01-26 03-16 05-04 06-15 07-27 09-21 11-02 12-14 | 2023 02-01 03-22 05-03 06-14 07-26 09-20 11-01 12-13 | 2024 01-31
  03-20 05-01 06-12 07-31 09-18 11-07 12-18 | 2025 01-29 03-19 05-07 06-18 07-30 09-17 10-29 12-10 | 2026 01-28 03-18 04-29 06-17.
- I5 data: `gld_stock_1m_pre20251103.parquet` and its extension to 2026-01-14 (09:30 open, last regular bar as the close; GLD pays
  no dividend). The file starts 2016-01-04, so the 200-day average, and the rule, start in October 2016. Test to 2023-12-29, check
  2024-01-02 .. 2026-01-14.
- Unit for the pass rule: the trade (one a day at most in every rule). Bootstrap over trades, 10,000 draws, as before.

## 2. Reported beside each rule, not part of it

- The base rate: what the same window earned on the days the rule did NOT trade (for I5: GLD held all the time, and GLD nights
  below the average). A long-only rule in a rising market passes "above zero" partly by drift; the base rate shows how much is the rule.
- I1: long side and short side; above and below the 200-day average; by VIX third (the optimisation study's "when" finding);
  the result with the cheaper cost assumption of $0.009 a share.
- Known limit, stated now: only about 54 days since January 2024 were below the 200-day average, so no rule for that situation can
  clear the check-period bound yet, whatever its merit. That is why this batch has no below-the-average rule.

## 3. Disclosures

- The close-drift candidate (CD) scored on the 2024-25 lockbox earlier today was a model for a related window (14:15 to 15:55) and
  FAILED (same direction, half the size). I1 / I2 are the simple published rule for 15:30 to 16:00, not that model, but the two are
  related and the prior is modest.
- F3 and H1 (trend-day rules) failed. I1 / I2 differ in using only the last half-hour.
- Ledger: +5 rules (13 today). With 13 tries, one would pass the plain 95% bound by luck about half the time; the stricter level
  (5% / 13) and the check period are what count.

## RESULT (24 Nov 2026, 16:27 AEST; `playbook_I_close_fed_gap_gold_v1.py`, output `playbook_I_out_v1\`, log `playbook_I_out_v1.log`)

Engine check first: Playbook B's trades reproduced in all three periods. All 83 FOMC statement days were full sessions in the data.
One change to the I5 code before the run, not to the rule: 13:00 half-days are kept as sessions so that every night is its own.

**None of the five is FOUND.**

| Candidate | Period | Trades | Winners | Mean | One-sided 95% bound | At 5% / 13 | Total | Years positive | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| I1 the close, every day | Test 2016-23 | 2,003 days | 48.8% | +0.003% | -0.009% | -0.016% | +6.6% | 3 of 8 | **FAIL** |
| | Check 2024-26 | 625 days | 45.1% | -0.028% | -0.043% | | -17.6% | 0 of 3 | negative |
| I2 the close, big-move days | Test 2016-23 | 467 days | 47.8% | -0.000% | -0.042% | -0.073% | -0.1% | 5 of 8 | **FAIL** |
| | Check 2024-26 | 132 days | 47.0% | -0.020% | -0.061% | | -2.6% | 1 of 3 | negative |
| I3 before the Fed | Test 2016-23 | 63 | 54.0% | +0.183% | +0.051% | -0.023% | +11.5% | 5 of 8 | **FAIL** (6 years needed; not above zero at the stricter level) |
| | Check 2024-26 | 20 | 50.0% | +0.117% | -0.067% | | +2.3% | 2 of 2 | positive, not clear of zero |
| I4 weak open in an uptrend | Test 2016-23 | 159 | 55.3% | -0.010% | -0.148% | -0.236% | -1.5% | 3 of 8 | **FAIL** |
| | Check 2024-26 | 55 | 50.9% | -0.030% | -0.198% | | -1.6% | 2 of 3 | nothing |
| I5 gold overnight in its uptrend | Test 2016-10 .. 2023 | 1,142 nights | 53.7% | +0.013% | -0.019% | -0.038% | +14.5% | 4 of 8 | **FAIL** |
| | Check 2024-01 .. 2026-01 | 504 nights | 60.7% | +0.141% | +0.077% | | +70.8% | 3 of 3 | holds, but the test failed |

- **I1 / I2 (the close):** no continuation into the close in 2016-23 (only 2020 and 2022 were positive: +14.3% and +7.3%), and since 2024 the last half-hour has gone AGAINST the day's move (-0.028% a day, about 3 standard errors). Below the 200-day average it was +0.041% a day in the test period (395 days) and -0.074% in the check (54 days). By VIX third in the test: low -0.006%, middle -0.008%, high +0.027%. A fade-the-close rule was not registered and would have been about zero to negative in 2016-23; it is an observation only.
- **I3 (before the Fed):** positive in both periods (+0.18% and +0.12% a meeting against +0.04% and +0.08% for the same window on other days), eight trades a year, too few to prove: three of the four test conditions met, 5 of 8 years positive, and the check mean without its 2 best trades is below zero. An observation line for forward tracking at most, like G2.
- **I4 (weak open in an uptrend):** nothing; the day after a gap down is no better than any other uptrend day (-0.002%). 34 of the 159 test entries fall while Playbook B is already holding.
- **I5 (gold overnight):** gold's return was indeed earned overnight (all nights +0.027% a night in the test period against -0.004% open to close), but NOT more so above its 200-day average: nights below the average averaged +0.052%. The rule as registered fails the test. 2024-26 was one long gold uptrend (every night above the average, +99% compounded against +121% for holding GLD). An all-nights gold rule was not registered and would not have cleared the test bound either (about 1.5 standard errors).

**Ledger: 13 rules tried on 24 Nov, one FOUND (G3).** Positive in both periods but unproven for lack of trades: G2 (volatility-spike bounce), I3 (before the Fed). Pattern across the 13: what works is held overnight or for several days (B, G3); every intraday rule (F3, H1, I1, I2, I4) is at or below zero after costs; calendar rules are weak.
