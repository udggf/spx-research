# Pre-registration: SPY pre-release overnight drift before NFP, ISM and GDP (20 Nov 2026, before any result)

Owner 20 Nov 2026: "get the points that can be tested started" (driver 1 of the SPY direction scoreboard,
research/RESEARCH_2026-11-20_spy-driver1-macro-fed_digest.md). Source effect: Hu, Pan, Wang and Zhu (JFE 2022), E-mini
S&P 500, Sep 1997 - May 2018: about +9-10 bp in the hours before NFP, GDP and ISM releases (heightened-uncertainty premium).
Their sample ends May 2018, so June 2018 onward is out of sample for the paper. We have never tested this rule.

## Data (all already on disk, nothing downloaded)
- SPY 1-minute bars, regular hours only, `two_tier/ml/spy_stock_to2023.parquet` (2016-01 .. 2023-12-29). Not dividend
  adjusted: the dividend (`market_data/hf_gemini/batch3/spy_dividends.csv`, 2018-2023) is added back on ex-dates.
- Release dates: `market_data/hf_gemini/us_events_2018_2024.csv` (NFP, GDP_ADVANCE, scheduled only). ISM Manufacturing =
  first NYSE trading day of each month, 10:00 ET (stated approximation; ISM's own calendar was not checked).
- Limits stated up front: no pre-market data, so for the 08:30 releases (NFP, GDP) the window ends at the 09:30 open and
  CONTAINS the release (more noise; the paper's window ends before it). GDP is the advance estimate only (4 a year, not 12).

## Rule
- NFP and GDP day D: return from the 16:00 close of the previous trading day to the 09:30 open of D.
- ISM day D (not also an NFP / GDP day): return from the previous 16:00 close to the 09:55 price of D (before the 10:00 release).
- An event day that is also an NFP or GDP day counts once, as NFP/GDP.
- Control, per window type: the same window on every trading day with no scheduled release in the calendar (NFP, GDP, ISM,
  CPI, PCE, FOMC rate decision) on that day.
- Excess return of an event = its window return minus the mean control return of the same window type in the same calendar year.

## Test (one shot, no variants after the result)
- Period: 2018-06-01 .. 2023-12-29 (about 150 events). Unit = event (one per day).
- PRIMARY statistic: mean excess return, one-sided t (excess sd / sqrt(n)).
- PASS only if all: (a) t >= 2.0; (b) mean excess > 0 in 2018-06..2020-12 and in 2021-01..2023-12.
- Beside, not judged: by event type; Welch t against the control; raw means; 2018-01..05.
- **Expected t at the paper's effect (+9.6 bp, sd ~65-80 bp, n ~150): about 1.5-1.8.** So even if the effect is fully
  alive, a PASS is less likely than not. A FAIL therefore does not prove the effect is gone; a PASS would be strong.
- Costs: one round trip a trade (~1-2 bp on SPY) reported beside; the verdict is on gross excess.

Script: `two_tier/ml/spy_driver_tests.py` (test A). Run on train2 (`~/opt_lab/two_tier/ml`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/spy_driver_tests_2026-11-20.log)
**FAIL, narrowly.** Mean excess +12.35 bp (n 149, sd 76.8), t +1.96 against the 2.0 bar. Both halves positive
(2018-06..2020-12 +2.2 bp, t 0.20; 2021-2023 +21.1 bp, t 3.22). By type: NFP/GDP +9.4 bp (t 1.10), ISM +16.5 bp (t 1.77).
Control windows ~+1 bp. The effect is the size the paper reported (+9.6 bp) and right-signed, but the bar was not met and
almost all of it sits in 2021-2023. No variants on 2018-2023. Next step (owner's choice): forward record only.

## Amendment 1, 20 Nov 2026 (owner "try for one time 2025"; written before looking at any 2025 result)
One-shot check of the SAME frozen rule (script unchanged except the period) on 2025-01-01 .. 2025-10-31, the last date of
our SPY 1-minute file (`market_data/hf_spy_stock_1m_pre20251103.parquet`). Releases from
`market_data/hf_gemini/ext_20260114/us_events_2025_20260114.csv` (NFP 9, GDP advance 3; the Oct NFP and GDP were delayed by
the shutdown and fall outside the window); ISM = first trading day of the month. SPY 2025 dividends from Yahoo (fetched on
train2). Control = same windows on 2025 non-release days. This rule was never evaluated on 2025 (the 2024-25 lock was opened
once on 19 Nov for the direction-model rebuild, a different rule).
- About 21 events. **Expected t at +12 bp, sd ~77 bp: about 0.7.** So this cannot confirm the effect; it is a sign check.
- Reported: mean excess, t, by type. Read as CONSISTENT if the mean excess is > 0, INCONSISTENT if <= 0. No change to the
  verdict (FAIL) either way; it only informs whether the forward record is worth keeping.

### Amendment 1 RESULT (run once, 20 Nov 2026; log two_tier/ml/spy_driver_tests_A2025_2026-11-20.log)
**INCONSISTENT.** 2025-01..10, 21 releases: mean excess -25.3 bp (sd 91.7), t -1.27 (raw -18.9 bp; non-release control
windows +6 to +7 bp). NFP/GDP -24.8 bp (n 12), ISM -26.1 bp (n 9). Jan-May -32.8 bp, Jun-Oct -15.3 bp (the log's half labels
still read "2018-06..2020-12 / 2021-01..2023-12"; the split used was 2025-05-31). The window includes the April 2025 tariff
shock (NFP on 2025-04-04). With n 21 this cannot disprove the effect, but 2025 points the wrong way. Owner's call whether to
keep it as a forward record; it is not recommended.
