# The opposite of dip buying: selling strength, every form (pre-registered)

Filed 2026-11-26 08:13 AEST (clock-read), BEFORE any result below. Owner, 26 Nov 2026: "How about opposite of dip buying" ...
"Yes test every possibility". Research on past prices; not advice. Owner's limits apply: no margin, so short shares are shown
for direction only; the trades are long puts and defined-risk spreads.

## Already known (disclosed, so it is not mistaken for new)
- PART BG / BH (`PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`): **P1 rally fade below the 200-day average** (2-day RSI sum > 165,
  adjusted close below SMA200, exit at the first close below SMA5): short shares +0.64% a trade on 73 unseen trades 1994-2015, 70%
  winners; a 1-week ATM put lost (-9.6% estimated); a 3-week 1% ITM put about broke even (estimate -1.7% without the 2 best; real
  2014-25 +8.4%). **P2 EMA20/60 rejection below the average**: failed its bound.
- Z8 (last night, unadjusted closes, next session only): overbought above the average +1 bp; up 2%+ day -3 / -17 bp; VIX 30+ and up
  2%+ -5 / -44 bp (21 days in 2016-23). No short-side day-type passed in both periods.
So: 1994-2025 share prices are seen for P1 and P2 at exit E2, and the next-session (E1) cells of S2, S3 and S9 are close to Z8 cells.

## Stage 1: direction, on SPY's dividend-adjusted daily prices (fixed list)
**Signals at the close of day t** (RS = 2-day RSI of the adjusted close, today plus yesterday; SMA200 on the adjusted close):
| | Signal |
|---|---|
| S1 | P1 rally fade: RS > 165 and close below SMA200 |
| S2 | overbought in an uptrend: RS > 165 and close above SMA200 |
| S3 | relief rally in fear: VIX close >= 30 and the day up 2% or more |
| S4 | mirror of the fear dip: RS > 165 and VIX close >= 30 |
| S5 | mirror of the deep dip, below the average: close below SMA200 and (close above the upper Bollinger band (20, 2) or the day up at least 1.5 x the prior 20-day standard deviation) |
| S6 | five-day rally: close-to-close return over 5 days of +5% or more |
| S7 | complacent overbought: RS > 165 and VIX close below 13 |
| S8 | rally to resistance: close below SMA200 and at its highest close in 20 days |
| S9 | blow-off day in an uptrend: day up 2% or more and close above SMA200 |
| S10 | P2 EMA20 / EMA60 rejection below the average (the engine's definition) |

**Exits:** E1 the next session open to close (every signal day); E2 to the first close below SMA5 (BG's exit; one position at a
time); E3 to the close 5 trading days later (one position at a time). Short return less $0.009 a share.

**A cell is a CANDIDATE only if ALL hold** (30 cells): mean short return > 0 in 1994-2015 AND in 2016-2023; pooled 1994-2023
one-sided bootstrap bound > 0 at 99.83% (= 1 - 0.05/30); at least 15 trades in 2016-2023. 2024 - 20 Nov 2026 shown, not used.

## Stage 2: the option forms, real quotes (only for Stage-1 candidates, plus S1 at E2, which goes in whatever Stage 1 says)
**Exits E2 / E3**, SPY end-of-day quotes 2014-2025 (`spy_oi_by_strike_kaggle.parquet`, quote after 15:59), every leg crossed, $0.007
a share per leg each way; exit on the exit day, or on the last day on or before expiry if expiry comes first:
- V1 ATM put, nearest expiry >= 7 days (BG's contract).
- V2 1% in-the-money put (strike nearest 1.01 x close), nearest expiry >= 21 days (BH's contract).
- V3 **put debit spread**: buy the put nearest the close, sell the put nearest 0.97 x close, nearest expiry >= 14 days.
- V4 **bear call credit spread**: sell the call nearest 1.01 x close, buy the call nearest 1.03 x close, nearest expiry >= 14 days.
Return on money at risk (premium; debit; width less credit). A leg whose strike is more than $2 from its target: trade skipped, counted.
Black-Scholes estimates 1994-2013 (volatility = VIX / 100, no skew) shown beside them, no verdict (no skew flatters the call spread
and understates the put spread).

**Exit E1** (next session only), SPY same-day quotes 2016-2023 (`opra_0dte`): V5 same-day ATM put bought at the 09:36 ask, sold at the
15:55 bid; V6 same-day $2 put debit spread (ATM long, $2 lower short), same times.

**A form is a FORWARD-PAPER CANDIDATE only if ALL hold:** at least 20 trades; mean return on money at risk > 0; one-sided day bootstrap
bound > 0 at 1 - 0.05 / (number of Stage-2 cells actually run); mean > 0 in both halves (2014-19 / 2020-25 for E2-E3; 2016-19 /
2020-23 for E1); mean > 0 without the 2 best trades. Nothing here can earn money; a pass earns forward paper only.

## Count of tries
Stage 1: 30 cells. Stage 2: up to 4 forms per E2 / E3 candidate and 2 per E1 candidate, plus S1-E2's 4. Every cell is reported.

---

## RESULTS (26 Nov 2026 08:14-08:16 AEST, clock-read; `sell_strength_stage1_v1.py`, `sell_strength_stage2_v1.py` -> `optB_out_v1\sell_strength\`)

### Stage 1: 2 candidates of 30 cells
Engine check: S1 / E2 on 2016-23 = 25 trades (BG / Playbook F: 25).

| Short return a trade (shares, direction only) | 1994-2015 | 2016-2023 | 2024-Nov 2026 (shown) | Verdict |
|---|---|---|---|---|
| **S1 rally fade below 200d, E2** | +0.64% (73), 70% won | +0.82% (25), 68% | -4.79% (2) | CANDIDATE (bound +0.04%) |
| **S6 five-day +5%, E2** | +0.73% (56), 71% | +0.92% (17), 71% | -0.07% (6) | CANDIDATE (bound +0.04%) |
| S5 deep rally below 200d, E2 | +0.40% (79) | +1.07% (24) | -1.80% (3) | no (bound -0.33%) |
| S10 EMA rejection below 200d, E2 | +0.40% (77) | +0.53% (17) | -7.46% (1) | no (bound -0.11%) |
| S8 20-day high below 200d, E2 | +0.74% (48) | +0.04% (18) | | no |
| S3 VIX 30+ and up 2%, E2 | +0.17% (57) | +1.91% (17) | | no (bound -0.73%) |
| S4 RS > 165 and VIX 30+, E2 | +0.68% (28) | +0.82% (3) | | no (3 trades in 2016-23) |
| **S2 overbought above 200d** (any exit) | -0.02% to -0.19% | -0.02% to -0.25% | -0.01% to -0.54% | no: **negative everywhere** |
| **S7 overbought with VIX < 13** (any exit) | -0.03% to -0.10% | -0.04% to -0.27% | | no: negative everywhere |
| S9 up 2% above 200d | -0.08% to -0.33% | +0.18% to +1.71% (14) | -0.25% to -1.47% | no |
| Every E1 cell (next session only) | -0.12% to +0.08% | -0.18% to +0.43% | | no; best S3 +0.43% (21 days) |
| Every E3 cell (5 days fixed) | -0.80% to +0.59% | -0.65% to +1.71% | | no |

- **The short side only works BELOW the 200-day average (or after an outsized rally), and only with the "first close below the 5-day
  average" exit.** Above the average, selling strength loses in every period, at every horizon. A fixed 5-day hold gives most of it back.
- **No E1 cell passed, so the same-day put forms (V5, V6) were not run, as fixed.** The best next-session cell (S3, +0.43% on 21 days)
  is about the size Z6 needed and failed in 1994-2015 (+0.04%).
- 2024-26: both candidates have almost no trades (2 and 6) and they lost (-4.8%, -0.1%). In a market above its 200-day average the signal hardly fires.

### Stage 2: no form passes (8 cells, bound at 99.375%)
| Real end-of-day quotes 2014-2025 | S1 rally fade below 200d | S6 five-day +5% |
|---|---|---|
| Short shares on the same trades (direction) | +0.63%, 66% won | +0.69%, 70% |
| V1 ATM put, 7+ days | +4.8% (29), 45% won, without 2 best -8.2%, 2014-19 -10.4% | -8.8% (22) |
| V2 1% ITM put, 21+ days | +8.4% (28), 61%, wo2 +2.7%, bound -11.5 | +0.2% (21) |
| V3 put debit spread 100/97, 14+ days | +9.7% (28), 61%, wo2 +4.3%, 2014-19 -0.7% | +3.2% (21), 2014-19 -10.6% |
| **V4 bear call credit spread 101/103, 14+ days** | **+12.4% of risk (28), 79% won, wo2 +9.0%, halves +9.1 / +14.9, bound99.375 -0.9 (95%: +3.8)** | +8.7% (20), 75%, bound -13.5 |
| Estimate 1994-2013 (Black-Scholes, VIX, no skew; no verdict) | V1 -10.6%, V2 +0.7%, V3 -9.9%, V4 -3.4% | V1 -12.5%, V2 +0.9%, V3 -11.7%, V4 -5.1% |

- **Closest to a pass: the bear call spread on S1** (sell the call about 1% above the close, buy the one 3% above, 14+ days, close at the
  first close below the 5-day average). Positive in both halves and without the 2 best; it fails only the bound corrected for 8 cells
  (-0.9; at a plain 95% it is +3.8). 12 of its 28 trades are from 2022, one bear market; worst trade -61% of risk; 6 losers.
  Why it does best: it profits when SPY merely stops rising, and the rally fade is right 66-70% of the time but small.
  **Status: OBSERVATION, not a candidate.** It also fires rarely (about 2 a year; 2 trades since 2024, both losers in shares).
- Puts (V1) and put spreads (V3) need SPY to FALL enough; the fall is about the size of the premium, as in BG.
- S6 adds nothing beyond S1 as an option trade (its put forms lose or break even; its call spread is weaker).
**Reading. Selling strength: no strategy.** The direction is real only below the 200-day average and is small. No option form passes.
The bear call spread after a downtrend rally is the one thing worth a forward record, and only if the owner wants one.
