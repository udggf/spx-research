# PREREG: stake by coin, set only from earlier days (8 Dec 2026, ~12:10 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** "Go" (option 3: stake by coin).

## Known before the test (this is why the rules use earlier days only)
- On the 574 live-rule trades at the published fee (`PREREG_2026-12-08_crypto-cap-real-fee_v1.md`): ETH +25.2% a trade (88), SOL +22.3% (148),
  XRP +12.7% (158), BTC +9.0% (180); all together +16.0%, total +91.6, Sharpe 13.7. Picking coins from these totals would be fitting after the fact.

## Rules (each trade's stake uses ONLY trades of earlier UTC days; the first three days flat 1; stakes then rescaled so the average stake is 1)
- K1: stake = the coin's mean return a trade on earlier days divided by all coins' mean on earlier days, kept between 0.5 and 2.
- K2: stake 0.5 for the coin with the lowest mean return on earlier days, 1 for the others.
- K3: stake = the coin's earlier-days mean divided by its earlier-days standard deviation (a per-coin Sharpe), relative to all coins', kept 0.5 - 2.

## Reading
- Scored at the published fee on the 574 trades: total at equal average stake, Sharpe, worst day, worst drop, weeks.
- WORTH THE FORWARD READ only if all hold: Sharpe at least 1.0 above flat's; total at least 90% of flat's; better than flat in at least two of three
  weeks. The best by Sharpe is read on the forward rows at the 14 Dec read; nothing in the pilot changes without the owner.

## Expected, written first
- Coin differences over 18 days are mostly noise; weights from a few days will chase it. Chance one qualifies ~15%.

## RESULT (8 Dec 2026, ~12:15 AEST): NONE QUALIFIES - flat stakes stay
`crypto_stake_by_coin_v1.py` (train2). Flat: +91.6, Sharpe 13.7, worst day -12.9, drop 17.7, weeks [25.1, 48.2, 18.2].
- K1 (by earlier mean): +87.6 (96%), Sharpe 11.6, worst day -14.8; average stakes BTC 0.72, ETH 1.69, SOL 1.15, XRP 0.80; 1/3 weeks.
- K2 (halve the weakest coin so far): +94.3 (103%), Sharpe 13.7 (same as flat), 2/3 weeks; BTC 0.77 on average.
- K3 (by earlier per-coin Sharpe): +86.9 (95%), Sharpe 11.4; 1/3 weeks.
- Against what was written first: as expected. Reading: weights learned from earlier days chase the coin that did well and lower the Sharpe; halving
  the weakest coin (mostly BTC) changes nothing. The coin gaps in this sample are not stable enough to stake on. Nine ideas scored today since
  "keep trying" (loss cuts, card, 5m / 1h, fee limit, resting bid, coin stakes); the queue for the forward reads stands: 14 Dec (P1, V2, K+, A4,
  card C3 on new-rule rows), 15 Dec (5-minute model on every window).
