# Does the overnight ES futures session tell SPY's direction during the day? (plan fixed before results)

Filed 2026-11-26 17:18 AEST (clock-read: 07:17 UTC), BEFORE any result. Owner, 26 Nov 2026: "Yep go" (new information not yet used).
Research, not advice. **New data:** `D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet` (ES 1-minute, 24-hour session,
2016-05-29 .. 2025-11-02). The cross-asset test of 23 Nov (L3g) explicitly left ES / NQ out; no direction test has used the overnight session.

## Inputs (known before 09:30 New York; one set a day)
- **ON**: ES 09:29 vs ES 15:59 the previous day (overnight return, bp);
- **ASIA**: ES 18:00 -> 03:00 return; **EUROPE**: ES 03:00 -> 08:29 return; **PRE**: ES 08:29 -> 09:29 return (includes 08:30 data releases);
- **ONRANGE**: overnight high-low / its 20-day average; **ONVOL**: overnight ES volume / its 20-day average;
- **ONPOS**: where ES 09:29 sits in the overnight range (0 = low, 1 = high).
Roll guard: days where the ES overnight return and SPY's own opening gap differ by more than 0.4% are dropped (contract rolls).

## Targets
(a) one per day: SPY 09:31 -> 15:55 (open to close); (b) the usual decision grid (every 5th minute 10:00-15:00) for 15 min, 60 min and to
15:55, with the overnight inputs carried through the day.

## Reading (fixed)
- Each input alone: AUC per period (2016-19 [from June 2016] / 2020-23 / 2024-25) with the sign set in 2016-19. **Steady** = same side,
  >= 0.52 / <= 0.48, in all three periods.
- Model: the 7 inputs with M1 (logistic + LightGBM depth 2, as the lean runner), fit 2016-19 -> read 2020-23, and fit 2016-23 -> read
  2024-25 (one more look; 5th at 2024-25 for a model). Also the 18 lean inputs + the 7 overnight inputs, same fits.
- **PASS** (owner's bar) for a target: 2024-25 AUC >= 0.60, day-block 95% interval above 0.50, both years above 0.50.

---

## RESULT (26 Nov 2026 17:22 AEST, clock-read 07:21 UTC; train2 `~/mm/route4`, `overnight_es_features_v1.py` + `overnight_es_runner_v1.py`
-> `optB_out_v1\overnight_es_v1.json`): NO PASS; THE PRE-OPEN HOUR IS THE ONE STEADY PIECE
2,349 days built, 45 dropped by the roll guard; ES overnight return vs SPY gap correlation 0.993 (the data line up). From July 2016.
- **Single inputs (2016-19 / 2020-23 / 2024-25):** **PRE** (ES 08:29 -> 09:29, the hour with the 08:30 data releases) points the same way
  as the day: to 15:55 0.514 / 0.523 / 0.525, open -> close 0.523 / 0.508 / 0.545 (846 / 969 / 445 days). Just short of the "steady"
  bar (0.52 in all three) on both. Every other overnight input flips sign between periods (ON, EUROPE, ONPOS, ONVOL) or sits at 0.50.
- **Overnight 7 alone (M1):** 2020-23 check 0.503 / 0.505 / 0.502; 2024-25 0.512 / **0.532** [0.510, 0.554] / 0.504 (15 / 60 min / close).
  The 60-min figure did not show in the 2020-23 check, so it is not reliable.
- **Lean 18 + overnight 7 (M1):** 2024-25 0.514 / 0.522 / 0.518 vs the lean 18 alone 0.509 / 0.515 / 0.510: +0.005 to +0.008.
  (5th model look at 2024-25.)
**Reading.** The overnight session adds a hair, mostly through the pre-open hour continuing into the day; nothing near 0.60.
