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
