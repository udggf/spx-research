# PREREG: three more playbook candidates, each for a different situation (written 24 Nov 2026, 12:37 AEST, before any was tested)

Owner, 24 Nov 2026, after Playbook F's three candidates failed: "Keep trying".

Each rule below comes from a published, long-known effect, not from looking at our own results, and each is for a situation
Playbook B does not cover. Each is fixed here; nothing is tuned afterwards. Engine, costs, periods and pass rule are Playbook F's
(`PREREG_2026-11-24_playbook-F-below-200-day_v1.md`), and the engine again has to reproduce B's own trades first.

## 1. The candidates

| | Situation | Rule | Reason |
|---|---|---|---|
| **G1 turn of the month** | The calendar: month end | Buy at the close of the last trading day of each month. Sell at the close of the 3rd trading day of the new month. Long only, every month, no filter. | The turn-of-the-month effect (Ariel 1987; Lakonishok and Smidt 1988): month-end flows have lifted prices over these days for decades. Today's exploration also saw it (first three trading days: +10 bp intraday), which is disclosed, not used to set the rule. |
| **G2 volatility-spike bounce** | A fear spike inside an uptrend | At the close: the VIX closes at least 20% above the average of its previous 10 closes AND SPY's adjusted close is above SMA(200). Buy at the close. Sell at the close of the first day the close is above SMA(5). No stop. | Volatility spikes mean-revert and prices recover (Connors' "VIX stretch" rules). It uses fear, not price, as the trigger, so it can fire on days B's price trigger misses. Overlap with B is reported. |
| **G3 overnight in an uptrend** | The quiet uptrend, the most common situation (63% of days above the average and not volatile) | Whenever SPY's adjusted close is above SMA(200): buy at the close and sell at the next day's 09:30 open. Every such night. | The overnight effect (Cooper, Cliff and Gulen 2008; Lou, Polk and Skouras 2019): most of the equity return has been earned between the close and the open. It needs no intraday move, which suits calm markets where intraday ranges are too small to trade. |

Fills at the official close and, for G3, at the 1-minute 09:30 open (the daily file's open on days without minute data).
Costs $0.009 a share round trip; real dividends. SPY shares, no leverage, one position at a time per rule.

## 2. Periods and pass rule (unchanged from Playbook F)

Test 2016-01-04 .. 2023-12-29; check 2024-01-02 .. 2026-07-09 read once without re-tuning. A candidate passes the test only with
all of: at least 30 trades; mean return per trade above zero with the one-sided 95% bootstrap bound above zero; mean above zero
without its 2 best trades; a positive total in at least two-thirds of the years that have 5 or more trades.

Also reported for each: the share of days in the market, the total against simply holding SPY on the same days, and for G2 how many
of its entries fall on days Playbook B is already entering or holding.

## 3. Honesty notes

- With Playbook F's three, this makes six rules tried today. The chance that at least one passes the bound by luck alone is about
  1 in 4. A pass is a candidate for forward paper tracking, not a result; no untouched price history is left.
- G1 and G3 are "always on in their situation" rules: they earn a small amount many times. They are tested as written, in shares.
- Ledger: +3 rules.

## RESULT (24 Nov 2026, 12:39 AEST; `playbook_G_three_situations_v1.py`, output `playbook_G_out_v1\`)

Engine check first: Playbook B's trades reproduced in all three periods.

| Candidate | Period | Trades | Winners | Mean a trade | One-sided 95% bound | Total (compounded) | Without the 2 best | Worst | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| G1 turn of the month | Test 2016-23 | 95 | 59% | +0.358% | +0.032% | +38.0% | +0.246% | -6.4% | **PASS** |
| | Check 2024-26 | 30 | 60% | +0.033% | -0.528% | +0.5% | -0.102% | -6.1% | does not hold up (flat) |
| G2 volatility-spike bounce | Test 2016-23 | 40 | 65% | +0.314% | -0.220% | +12.4% | +0.147% | -6.8% | **FAIL** (bound below zero) |
| | Check 2024-26 | 21 | 71% | +0.471% | +0.008% | +10.2% | +0.322% | -3.6% | positive, but cannot rescue the test |
| G3 overnight in an uptrend | Test 2016-23 | 1,616 | 56.6% | +0.038% | +0.017% | +82.0% | +0.034% | -3.4% | **PASS** |
| | Check 2024-26 | 576 | 60.9% | +0.061% | +0.026% | +40.7% | +0.054% | -4.0% | **holds up** (bound above zero) |

Holding SPY the whole time: +172.5% in the test period, +63.8% in the check period.

- **G3** passes the test and holds up on the check: about +0.04% to +0.06% a night on roughly 200 nights a year (test +7.8% a year compounded, check about +14% a year), exposed only between the close and the next open. By year: 2016 -0.7 (204 nights), 2017 +11.2, 2018 +9.2, 2019 +13.1, 2020 +20.2, 2021 +15.8, 2022 -9.4 (47), 2023 +2.5; 2024 +22.5, 2025 +12.0, 2026 +0.3 (116). It earns less than simply holding SPY, with only the overnight risk. It depends on getting the closing and opening auction prices: every extra 0.01% of cost per round trip takes a quarter of the test-period edge.
- **G1** passed the test and was flat afterwards (2024 -0.1%, 2025 -0.3%, 2026 +1.4%). Not confirmed.
- **G2** fails by the rule on the test period; it was positive in both periods. 21 of its 40 test entries fall while B is entering or holding; the 19 that B does not have averaged +0.23%.
- Six rules were tried today (F1-F3, G1-G3). G3's bound is far enough from zero in both periods (about 3 standard errors each) to survive that count. It is a candidate for forward paper tracking beside B, not a result.
