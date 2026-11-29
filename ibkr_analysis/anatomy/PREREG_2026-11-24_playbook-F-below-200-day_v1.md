# PREREG: Playbook F candidates for markets BELOW the 200-day average (written 24 Nov 2026, 12:31 AEST, before any of them was tested)

Owner, 24 Nov 2026: "We will keep finding new playbooks to cater for different situations", then "Built there and you focus for
first one" (playbooks live with the B / E session; this session takes the first new one).

## 1. The situation and why it is first

Coverage map of the same day (`diag_playbook_coverage_v1.py`, 2016-01-04 .. 2026-07-09): SPY closed below its 200-day average
before 18% of days (487; 84% of 2022). Those days have the largest moves (typical range 1.3-1.9% against 0.6-1.2%; 27-47% of
them are big days) and no playbook trades them: Playbook B buys dips only above the average.

"Below the average" is decided at the previous close on forward total-return-adjusted closes, exactly as Playbook B computes its
200-day average.

## 2. Three candidate rules (each fixed here; nothing is tuned afterwards)

| | Rule | Reason |
|---|---|---|
| **F1 rally fade** (B's mirror) | At the close: adjusted close below SMA(200) AND cumulative RSI(2) (today + yesterday) above 165. Sell short at the close. Cover at the close of the first day the close is below SMA(5). No stop. | B buys a 2-day dip in an uptrend (cumulative RSI below 35) and sells when price is back above its 5-day average. In a downtrend the mirror is a 2-day rally (200 - 35 = 165) sold until price is back below the 5-day average. |
| **F2 dip-buy below the average** | At the close: adjusted close below SMA(200) AND cumulative RSI(2) below 35. Buy at the close. Sell at the close of the first day the close is above SMA(5). No stop. | B's own trigger in the situation B refuses. It answers directly whether B's filter is what keeps it safe, or whether the bounce exists in downtrends too. |
| **F3 trend day** | Only on days whose previous close is below SMA(200). At 11:00 (after the 10:59 bar): if SPY has moved from the 09:30 open by at least 0.25 x (14-day ATR / close, both from the previous day), trade WITH the move at the next minute's open (long if up, short if down) and exit at the close of the 15:54 bar. One trade a day at most. | The owner's own practice: on a day with a clear direction, stay with it to the end. Big moves cluster in this situation (47% big days when volatility is high). The threshold is a quarter of a normal day's range, so it means "the morning has already gone somewhere". |

Indicators are B's: RSI(2) with Wilder smoothing, cumulative = today + yesterday, SMA(5), SMA(200), ATR(14), all on forward
total-return-adjusted prices. One position at a time per rule; no entry on a day the same rule exited.

## 3. Costs and fills (B's and E's conventions)

- F1, F2: filled at the official close on entry and exit; $0.009 a share round trip; real dividends (a short pays them); F1 also
  pays borrow of 0.30% a year per calendar night.
- F3: market orders inside the day: $0.009 a share commission plus $0.01 a share slippage on each of the two legs ($0.029 a share).

Returns are per trade, as a share of the entry price, on SPY shares, no leverage. Options are not part of this test.

## 4. Data and periods

- Test: 2016-01-04 .. 2023-12-29. Check: 2024-01-02 .. 2026-07-09 (both former holdouts; already opened today for other rules,
  never used for these). Daily file `ext/spy_daily.csv`, VIX file, SSGA dividends; minutes for F3 from the combined panel
  `minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet`.
- Before anything else the engine must reproduce Playbook B's own trades exactly (67 in 2016-23, 16 and 8 in the two later
  periods: same dates, same returns). If it does not, nothing is run.

## 5. Pass rule (per candidate, fixed now)

On the TEST period a candidate passes only with ALL of:
1. at least 30 trades;
2. mean return per trade after costs above zero, with a one-sided 95% bootstrap bound above zero (10,000 resamples of trades);
3. mean still above zero without its 2 best trades;
4. a positive total in at least two-thirds of the years that have 5 or more trades.

Then the CHECK period is read once, without re-tuning: trades, mean, total, "without the 2 best". With few days below the average
since 2024 (about 55), the check will be thin; it is reported as it falls and cannot rescue a test-period fail.

Three candidates are tried, so about a 1-in-7 chance exists that one passes point 2 by luck alone. A pass is therefore a candidate
for forward paper tracking, not a result. No untouched price history is left to confirm it.

## 6. What is reported

Per candidate and period: trades, winners, mean and median per trade, the bound, total, by year, without the 2 best, worst trade,
days held, and for F3 the long and short sides separately. Trade lists are saved. Ledger: +3 rules.

## RESULT (24 Nov 2026, 12:33 AEST; `playbook_F_below200_v1.py`, output `playbook_F_out_v1\`): no candidate passes

Engine check first: Playbook B's own trades reproduced exactly in all three periods (67, 16, 8 trades; largest return difference 3e-16).
Days below the 200-day average: 395 of 2,012 in the test period, 54 of 631 in the check period.

| Candidate | Period | Trades | Winners | Mean a trade | One-sided 95% bound | Total | Without the 2 best | Worst | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| F1 rally fade (short) | Test 2016-23 | 25 | 68% | +0.81% | +0.13% | +20.3% | +0.47% | -4.8% | **FAIL** (25 trades, 30 needed) |
| | Check 2024-26 | 2 | 0% | -4.80% | n/a | -9.6% | n/a | -7.4% | both lost |
| F2 dip-buy below the average (long) | Test 2016-23 | 33 | 79% | +0.53% | -0.37% | +17.5% | +0.29% | -10.8% | **FAIL** (bound below zero) |
| | Check 2024-26 | 5 | 100% | +3.05% | n/a (5 trades) | +15.2% | +1.37% | +1.2% | all won |
| F3 trend day | Test 2016-23 | 163 | 56% | -0.01% | -0.17% | -1.6% | -0.05% | -5.3% | **FAIL** (no edge) |
| | Check 2024-26 | 22 | 50% | +0.18% | -0.15% | +4.1% | -0.10% | -0.9% | nothing |

- **F1:** every test year positive (2022 carries it: +10.8% on 12 trades), but too few trades, and its only two later trades were squeezed (-2.2% in April-May 2025, -7.4% over 12 days in April 2026).
- **F2:** B's trigger works below the average too (79% winners; 82% over all 38 trades, +0.86% a trade), but one trade lost 10.8% (bought 9 March 2020, held 11 days through the crash; B's worst in 2016-23 was -4.1%). That one trade puts the bound below zero. The check (5 of 5) cannot rescue a test fail, by the rule written above.
- **F3:** a strong morning move in a downtrend, held to 15:55 in SPY shares, averages zero: long +0.05%, short -0.07% a trade; 2022 was +15.4% and the other years lost.
- By year (test): F1 2016 +2.4 (3), 2018 +1.7 (2), 2019 +1.0 (4), 2020 +4.4 (4), 2022 +10.8 (12); F2 2016 -0.3 (3), 2018 +0.4 (6), 2019 +2.2 (1), 2020 -2.2 (3), 2022 +12.7 (17), 2023 +4.7 (3); F3 2016 -2.0 (22), 2018 -6.3 (15), 2019 +2.0 (13), 2020 -11.6 (13), 2022 +15.4 (93), 2023 +0.8 (7).
- **Reading:** nothing here qualifies as a playbook. F2 is the one worth watching on forward paper as an observation (it is B's rule in the situation B refuses, and it says B's filter mainly protects against the crash trade), but it has not earned a place. Ledger: +3 rules.
