# r3_papers: overnight / intraday-timing papers (PAPER-ON-01 .. PAPER-ON-30)

Plan: `PREREG_2026-11-26_specialist-book-r3_v1.md`. Code: `r3_papers.py` (`build(F)`, uses only `r3_framework`). Source: `SETUPS_EXTRACT_2026-11-26.md`
lines 2971-3653. Coded 26 Nov 2026 by looking at trade counts and spot-checked prices only. No P&L, mean, hit rate or Sharpe was computed or seen.

**Totals:** 15 of the 30 ids coded, as 32 rules. 15 ids skipped.

## Conventions (apply to every rule)
- ES bars are stamped with their **start** minute. The 16:59 bar is the last one before the 17:00 halt, and the 09:30 bar carries the open volume. "ES price at T" = close of the bar ending at T = `F.es_close_at(i, T-1)`, which is NaN if more than 30 min stale. "18:00 reopen" = open of the first bar in [18:00, 18:10) **that same evening**.
- SPY price at T = `C[i, j]` for the bar ending at T: 10:00 = j 29, 13:30 = 239, 14:00 = 269, 14:30 = 299, 15:00 = 329, 15:30 = 359, 16:00 = 389. The paper exits at 16:00, so the exit is j 389, not the usual 385.
- Instruments: ES for every window that is not inside regular hours, SPY for windows inside 09:30-16:00.
- Booking day:
  - a night window is booked on the morning it ends in;
  - day and evening windows are booked on the day they start;
  - ON-24a (16:00 to 16:00 next day) is booked on its entry day.
- Guards:
  - `F.es_night_ok[i]` for every window inside 18:00 (previous evening) .. 09:30.
  - For evening windows of day i (16:15 or 17:00 to 18:00), the guard of day i+1 is used, and i+1 must directly follow i.
  - `prev_ok[i]`: day i-1 is the real previous session (no early-close day removed in between, calendar gap of 4 days or less). It is required wherever day i-1's close or session is used.
- **Extra roll guard (my addition, data cleaning only):** `F.es_night_ok` misses the 2016-2021 quarterly ES rolls. These happen Thursday night to Friday, a week before expiry, with a basis jump of 9-33 bp, which is below the guard's 40 bp test (e.g. 2016-09-09, 2021-03-12).
  - The rule drops a night when two things hold: it falls in the 10 days before a Mar/Jun/Sep/Dec third Friday (that Friday excluded, because it is SPY's ex-dividend day), and the ES/SPY basis moves more than 8 bp from 15:59 to 09:31.
  - It drops 20 extra nights. It was decided from the basis only, never from any rule's P&L.
  - The framework guard also drops some third-Friday nights that are really SPY ex-dividend days (ES is clean on those). I left that as it is.
- FOMC: scheduled statement days 2016-2025 are hard-coded in `r3_papers.py`.
  - The list was checked against federalreserve.gov (`fomchistorical2016-2020.htm`, `fomccalendars.htm`) and the project's own lists in `zdte_z4_fed_day_v1.py` and `playbook_I_close_fed_gap_gold_v1.py`. All match.
  - March 2020 is excluded (meeting cancelled), and so are the unscheduled actions of 3 and 15 March 2020.
  - The 14:00 ET statement time for 2016-2025 comes from general knowledge. The Fed pages read did not print it.
- Trades per period below: 2016-19 / 2020-23 / 2024-25. ES data starts 2016-05-29.

## Table

| id | status | rule name(s) in build | window / condition | [inferred] choices | trades 16-19 / 20-23 / 24-25 |
|---|---|---|---|---|---|
| ON-01 | coded (2; the paper defines OD and OD+) | `PAPER-ON-01a OD long ES 02:00-03:00`; `PAPER-ON-01b OD+ long ES 01:30-03:30` | long ES 02:00-03:00 / 01:30-03:30, every night | fixed NY clock (no DST shift) | 858/962/445 each |
| ON-02 | skipped | | | core needs RSV_close (signed order flow) | |
| ON-03 | skipped | | | core needs RSV_close | |
| ON-04 | skipped | | | DST-shifted windows are conditional on RSV_close | |
| ON-05 | coded (5) | `05a OR short ES 09:00-10:00 all days`; `05b ... Thu+Fri`; `05d Fri long SPY 15:00-16:00`; `05e Monday 18-19 short (Fri close -> Sun 19:00)`; `05f Friday-session short ES Thu 19:00-21:00` | (a) short 09:00-10:00 every day; (b) same, Thu and Fri only; (d) Fridays long 15:00-16:00 on SPY (regular hours); (e) Mondays short from the last ES price before the Sunday 18:00 reopen (Friday 16:59 close) to Sunday 19:00; (f) Friday sessions short Thursday 19:00-21:00 | (e) entry at Friday's close, because the paper's Monday 18-19 hour "includes the weekend return" (fn. 15). The 08:30-10:00 `-OR` from the Table IX caption is not coded: it has no column and no result. | a 895/999/456; b 362/400/183; d 200/197/92; e 161/169/78; f 155/181/91 |
| ON-06 | coded (3) | `06a CTO long ES 16:15 -> 09:30`; `06b OTC long ES 09:30 -> 16:15`; `06c maintenance short ES 17:00 -> 18:00 reopen` | (a) long ES 16:15 (i-1) to 09:30 (i); (b) long ES 09:30 to 16:15 (i); (c) short ES from 17:00 (16:59 close) to the same evening's 18:00 reopen open | (a) 09:30 exit from the text (the Table IX caption says 08:30); (c) only evenings with a reopen the same evening (no Fridays or holiday eves) | a 858/962/445; b 895/1000/456; c 678/772/357 |
| ON-07 | coded in part (1) | `07c FOMC-day long ES 04:00-05:00` | long ES 04:00-05:00 on scheduled FOMC days | none | 29/31/15 |
| ON-07 macro / BoE / BoJ legs | skipped | | | needs a macro, BoE and BoJ calendar we do not hold from a certain source (the local `us_events` file covers only 2018-2024 and its origin is unverified) | |
| ON-08 | skipped | | | needs intraday VX futures | |
| ON-09 | coded (1) | `PAPER-ON-09 EU-open long ES 23:30-03:30` | long ES 23:30 (previous evening) to 03:30, every night | fixed NY clock. Variant (a) 01:30-03:30 = ON-01b and is not repeated. The Monday-excluded variant is not coded. | 858/962/445 |
| ON-10 | coded (2; the paper defines two versions) | `10a EU-open long, forecast top 50% (US ret, VIX shock, Asia volume)`; `10b ... top 30% (Asia vol, Asia volume, US ret)` | long 23:30-03:30 when today's forecast is in the top 50% (text) / top 30% (Table 6) | expanding OLS of the 23:30-03:30 return (bp) on the predictors, fitted on all earlier days, at least 250 days; "top x%" = today's forecast ranks above (1-x) of the in-sample fitted forecasts under today's coefficients. US return = ES 09:30-16:15 of day i-1. VIX shock = VIX(i-1) / mean VIX(i-5..i-1) - 1. Asia volume = raw ES contracts 18:00-23:30. Asia vol = sqrt of the sum of squared 1-min log returns 18:00-23:30. ES volume exists in our ES file, so Volume Asia is usable. | a 431/553/183; b 328/370/76 |
| ON-11 | coded (2) | `11a pre-close surge long ES 14:00-16:15`; `11b post-close reversal short ES 16:15 -> 18:00 reopen` | (a) long ES 14:00-16:15; (b) short ES 16:15 to the same evening's 18:00 reopen | (b) same-evening reopen only (no weekend hold) | a 895/1000/457; b 678/772/357 |
| ON-12 | skipped | | | needs intraday VX futures | |
| ON-13 | coded (1) | `PAPER-ON-13 overnight long ES 16:00 -> 09:30-10:00 VWAP` | long ES 16:00 (i-1) to ES VWAP 09:30-10:00 (i) | VWAP from the typical price (H+L+C)/3; ES rather than SPY (non-regular-hours window; also no SPY dividend issue) | 858/962/445 |
| ON-14 | coded (1) | `PAPER-ON-14 TSMOM 12m sign, overnight only (ES VWAP close -> VWAP open)` | each night, long if the 12-month return at the last month-end is above 0, short if below; ES VWAP 15:45-16:15 (i-1) to ES VWAP 09:15-09:45 (i) | single index only (no 22-index portfolio); 12 months = 252 SPY closes, price return (no T-bill excess); unit size (no volatility scaling); the busiest minutes are taken as 16:00 and 09:30 | 696/962/445 |
| ON-15 | skipped | | | cross-sectional stock panel | |
| ON-16 | skipped | | | cross-sectional stock panel | |
| ON-17 | skipped | | | factor-portfolio panels | |
| ON-18 | skipped | | | cross-sectional stock panel | |
| ON-19 | skipped | | | cross-sectional stock panel | |
| ON-20 | coded (2; the extract names two windows) | `20a pre-FOMC long ES 13:45 T-1 -> 13:45 T`; `20b pre-FOMC long ES 16:00 T-1 -> 13:45 T` | long ES into a scheduled FOMC statement | exit 13:45 = the paper's "15 min before the release" with 14:00 statements; for (a) the entry also moves to 13:45 T-1 to keep the 24-hour window | 29/31/15 each |
| ON-21 | coded (2; univariate VIX and MA8, as the paper) | `21a pre-FOMC 24h if VIX(T-2) > 252d mean`; `21b pre-FOMC 24h if MA8 of past pre-FOMC > 0` | the 20a window, only if (a) VIX close at T-2 is above its trailing 252-day mean; (b) the mean of the last 8 meetings' 20a gross returns is above 0 | both thresholds (the paper uses standardized regressors); the Slope factor needs Treasury data and is not coded | a 7/15/7; b 21/24/14 |
| ON-22 | coded (2; the paper defines eta(r_ROD) and eta(r_ONFH, r_ROD)) | `22a LH momentum sign(r_ROD) SPY 15:30-16:00`; `22b ... sign(r_ONFH)=sign(r_ROD)` | SPY 15:30-16:00 in the sign of the prior close to 15:30 return; (b) only when the prior close to 10:00 return has the same sign | none | a 985/994/453; b 745/742/318 |
| ON-23 | coded (2; the paper's post-jump and LH windows) | `23a jump continuation, post-jump -> 16:00 SPY`; `23b jump continuation, 15:30-16:00 SPY` | at each half-hour end 10:00..15:30, prior close to now return below the 10th or above the 90th percentile of daily close-to-close returns: trade in its direction from that half-hour end (a) or from 15:30 (b) to 16:00 | percentiles from all earlier days (expanding, at least 250); first crossing of the day only | 220/402/98 each |
| ON-24 | coded (2; the paper's multi-day fade and next-day LH fade) | `24a LH fade, ES 16:00 t -> 16:00 t+1`; `24b LH fade next day SPY 15:30-16:00` | against the sign of day t's 15:30-16:00 SPY return: (a) ES 16:00 t to 16:00 t+1; (b) SPY 15:30-16:00 on t+1 | (a) 1-day horizon chosen of the paper's 1/2/3 days (first listed, no overlapping trades); the paper says 2 days is strongest | a 849/957/442; b 976/989/451 |
| ON-25 | skipped | | | needs a net gamma exposure (NGE) panel | |
| ON-26 | skipped | | | cross-sectional stock panel | |
| ON-27 | skipped | | | Treasury futures | |
| ON-28 | coded (4) | `28a OV long ES 16:00 -> 09:35`; `28b long SPY 14:30-15:00`; `28c FOMC-day OV long ES 16:00 -> 09:35`; `28d FOMC-day long SPY 13:30-14:00` | the paper's three clock rules; the FOMC rule is split into its two legs | ES for the overnight leg; FOMC legs as separate rules | a 858/962/445; b 997/1000/457; c 29/31/15; d 32/31/15 |
| ON-29 | skipped | | | cross-sectional stock panel | |
| ON-30 | skipped | | | cross-sectional stock panel | |

## Notes for the run
- Several rules are the same night with different ends, so they will be highly correlated: ON-01a/b, ON-09, ON-06a, ON-13, ON-28a. ON-28c is a subset of ON-28a, and ON-21a/b are subsets of ON-20a.
- Year counts for ON-10a/b and ON-23 change a lot from year to year. That comes from the rules themselves (expanding fits and percentiles; raw Asia volume drifts over the years). Nothing was tuned.
