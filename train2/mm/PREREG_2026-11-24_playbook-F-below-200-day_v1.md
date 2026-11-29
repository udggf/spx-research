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
