# Are same-day SPY options priced for the bigger moves on negative-GEX days? (plan fixed before any result)

Filed 2026-11-26 21:45 AEST (clock-read: 11:40 UTC), BEFORE the test is run.
Owner, 26 Nov 2026, picked "Free option-price test" (no spend). Research, not advice.

## Why
`PREREG_2026-11-26_gex-10yr-daily_v1.md` found two things:
- Daily SPX GEX says nothing about direction.
- Negative-GEX days have 2-4x bigger 60-minute SPY moves, partly beyond what VIX says.

A bigger move is only worth money if option prices do not already allow for it. This test checks that directly with the quotes we
have. If same-day options are cheap for the move on negative-GEX days, it helps every long-option trade the owner takes on those days
(direction is still his call).

## Data (fixed)
- **Quotes:** train2 `~/mm/in/opra_0dte/*.parquet`, SPY same-day expiry, consolidated best bid / ask each minute (`ts_recv` = end
  of the minute), every strike across the day's range. 1,204 expiry days, 2016-01-08 .. 2023-12-29 (M / W / F expiries before Nov
  2022, then daily).
  - These quotes were used before for other 0DTE tests. They were never conditioned on GEX.
- **SPY price:** `~/mm/in/spy_1m_2016_2023_panel.parquet` (minute `m` = start of the bar; the price "at 10:00" is the close of bar
  m = 599).
- **GEX:** SqueezeMetrics daily `gex`, `~/mm/in/squeezemetrics_dix_gex.csv`. The value dated D is used on the next trading day
  (it is known only after D's close). **Negative day** = previous value < 0.
- **VIX:** previous close, `~/mm/in/VIX_History_to2023.csv`. VIX terciles are cut per period over that period's test days.
- Early-close days are dropped.

## Trade (one per day per entry time, ATM straddle, 1 lot)
- **Strike:** the strike nearest the SPY price at entry; ties go to the lower strike.
- **Buy:** call ask + put ask at entry (quote row with `ts_recv` = the entry minute).
- **Primary exit:** sell both at the bid at 15:55 ET.
  - Commission: $0.0065 a share a leg, each side.
  - A bid of 0 is valued at 0.
- **Return:** R = (exit value - cost - commission) / cost.
- **Primary entry:** 10:00 ET.
- **Also reported (not part of the verdict):**
  - entries 12:00 and 14:00;
  - hold to the close at intrinsic, |SPY 16:00 close - K|;
  - realised move / price paid: |SPY 15:55 - SPY entry| / cost.
- A day is skipped if either leg has no positive ask at entry, or no quote at the exit minute.

## Statistic and verdict (test rules v2)
- **D** = the mean over VIX terciles of [mean R on negative days - mean R on positive days], weighted by the number of negative
  days in each tercile. Only terciles with >= 10 negative days count.
  - Computed for 2016-19, for 2020-23 and pooled.
- **PASS needs ALL of:**
  - pooled D > 0, with a one-sided day bootstrap P(D <= 0) < 0.05 (4,000 draws, seed 11; days resampled within the negative and
    positive groups of each tercile);
  - D > 0 in 2016-19 and in 2020-23 separately (a period with no tercile of >= 10 negative days is reported n/a and fails);
  - pooled D > 0 without the 2 best negative days, and with the 3 best and 3 worst negative days dropped.
- **Also reported, without changing the verdict:**
  - mean R and win rate on negative and on positive days;
  - whether buying the straddle on negative days makes money at all.
  - PASS with negative-day R still below 0 means "long options lose less on those days", not a money source.
- **PASS:** negative GEX is a real "options are cheap today" flag. The next step (owner's decision) is the forward moomoo recorder
  read and a directional long-option test that uses it as a filter.
- **FAIL:** the movement effect is already in the option prices. GEX history work stops there; the forward recorder still runs.

---

## RESULT (26 Nov 2026 ~21:55 AEST, clock-read ~11:55 UTC; train2 `~/mm/gex/gex_0dte_straddle_v1.py` -> `gex_0dte_straddle_v1.json`, rows csv; copies beside this file)

1,198 days (156 negative-GEX: 39 in 2016-19, 117 in 2020-23). Same-day ATM straddle, bought at the ask, sold at the 15:55 bid.

| Entry | D 2016-19 | D 2020-23 | D pooled (P) | Negative-day R | Positive-day R | Move / price paid (neg / pos) |
|---|---|---|---|---|---|---|
| **10:00 (verdict)** | -0.086 | +0.010 | **-0.014 (0.59)** | -9.4% (won 36%) | -11.9% (won 34%) | 0.92 / 0.86 |
| 12:00 | +0.045 | +0.045 | +0.045 (0.24) | -6.8% | -15.5% | 0.92 / 0.79 |
| 14:00 | +0.204 | -0.009 | +0.044 (0.22) | -9.5% | -16.2% | 0.83 / 0.73 |

- 2016-19 had enough negative days only in the top VIX tercile.
- Held to the close at intrinsic, the 10:00 pooled D is +0.028.

**VERDICT (10:00): FAIL.** Pooled D is -0.014, P 0.59; without the 2 best days -0.048; trim -0.044.

**Reading:**
- The bigger moves on negative-GEX days are already in the option prices.
- The realised move is below the price paid on both kinds of day (0.8-0.9 of it), so buying the straddle loses about 7-16% a day
  either way.
- Later entries lean the right way (+4.5 points) but are nowhere near significant.
- GEX history work stops here as filed. The forward moomoo recorder still runs; no Databento spend.
