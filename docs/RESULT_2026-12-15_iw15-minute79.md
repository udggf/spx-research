# When a 15-minute lead reverses

[Open the interactive trade review](iw15_minute79.html) · [291 settled fills](iw15_minute79_live.csv) · [Outcome counts](iw15_minute79_paths.csv) · [Historical bid replay](iw15_minute79_sales.csv) · [705 simulation rows](iw15_minute79_historical.csv) · [Fixed protocol](PREREG_2026-12-15_iw15-minute79.md)

## What happened in the live ledger

Across 7 December 20:30 to 15 December 12:45 Brisbane, the newrule service recorded 72 wins in 134 filled orders (+$26.17). W15 began later, on December 12, and recorded 104 wins in 157 (+$2.09). These are service histories across versions. The newrule ledger alone cannot establish which underlying model generated each order. Partials use actual shares and fees. There were 203 distinct start times, with multiple coins sometimes moving together.

Minute 7 and minute 9 are measured from market open. Only orders sent at least two seconds earlier qualify. At minute 9, 278 positions qualified. Of 192 ahead, 48 lost, including 27 W15 and 21 newrule. These 48 losses cost $149.47 combined, while all 192 together made $159.58. The losses alone do not measure what selling could recover. Of 86 behind at minute 9, 26 still won. Of 95 ahead by at least 10 basis points at minute 9, 85 won.

All 48 late losers ended behind on the final minute spot average. At the minute 10, 11, 12, 13 and 14 snapshots, 12, 20, 33, 35 and 43 respectively were already at or below zero. These are snapshots, so a position can recover between them.

### For positions ahead at minute 7

| Lead by minute 9 | W15 wins | W15 net | Newrule wins | Newrule net |
|---|---:|---:|---:|---:|
| Grew or held steady | 42/45 | +$60.78 | 27/33 | +$59.69 |
| Shrank but stayed positive | 29/44 | −$6.26 | 22/33 | +$34.87 |
| Disappeared | 4/9 | −$8.06 | 4/13 | −$16.76 |

This is where pricing matters. In the middle row W15 paid 68.53¢ per share including fees for an eventual 65.70¢ payout per share. Its 29 winners earned $42.89 and its 15 losses cost $49.16. Newrule paid 51.15¢ and received 69.07¢ per share. These are share-weighted figures across different trades. Higher cost leaves less room for reversals. The comparison does not isolate the causal effect of a different entry rule. Both W15 fading groups together lost $14.32. Moving out earlier would still require a buyer willing to pay enough.

### Three examples from December 15, Brisbane

| Start and side | Entry | Minute 7 | Minute 9 | End average | Ledger |
|---|---:|---:|---:|---:|---:|
| 00:30 BTC Up, W15 | 68¢ | +26.2 bp | +22.1 bp | −13.8 bp | −$3.45 |
| 12:45 DOGE Up, newrule | 52¢ | +15.9 bp | +5.0 bp | −10.4 bp | −$2.61 |
| 12:45 BTC Up, W15 | 71¢ | −3.2 bp | −28.9 bp | −36.7 bp | −$3.60 |

At 00:30 BTC accelerated again to +41.1 bp by minute 10, was only +0.7 bp at 13 and slipped to −1.5 bp at 14. DOGE was below the reference by minute 12. Neither fired the combined warning. The last BTC position was already behind by minute 7.

All 291 have directional paths. Positive lead is measured in the held direction from the prior minute mean log Binance high-low midpoint. Decisions use only seconds strictly before the checkpoint minus two seconds. Chart lines show ten-second snapshots without this delay. The final 60-second mean is descriptive and never enters the score. This spot proxy disagrees with four actual settlements. Cash and win labels always use the ledger. For 14 trades the candle inputs for a complete score were unavailable (8 BNB, 5 DOGE, 1 XRP). They retain directional outcomes and never trigger a warning. All W15 fills have score inputs.

## Would an earlier exit have paid?

The replay uses the previously studied W15 dip simulations on 621 PMData fills, 35 Zenodo fills and 49 December 11 UTC fills, across 11 UTC dates and 397 unique starts. No reserved December 12–18 contract books, live pilot settings, or forward evaluation rows were used. Live trade diagnoses above are separate. Historical results describe W15 simulations across BTC, ETH, SOL and XRP. There is no matching executable-bid test for the newrule cohort here.

| Exit condition | Decisions | Sales at 1 s | Later won / lost | Change per sold share at 1 s | Stress at 2 s |
|---|---:|---:|---:|---:|---:|
| All open at 7 | 511 | 426 | 314 / 112 | −5.59¢ | −7.32¢ |
| All open at 9 | 633 | 539 | 382 / 157 | −2.13¢ | −3.93¢ |
| Lead shrank but stayed positive | 156 | 127 | 100 / 27 | −3.96¢ | −4.76¢ |
| Lead disappeared | 46 | 38 | 13 / 25 | +0.79¢ | −1.74¢ |
| Leading and flagged at 7 | 41 | 39 | 26 / 13 | +12.76¢ | +5.62¢ |
| Leading and flagged at 9 | 62 | 53 | 47 / 6 | −7.32¢ | −4.85¢ |
| **Primary, fading lead by 9 plus either warning** | **35** | **28** | **18 / 10** | **+2.84¢** | **+5.34¢** |

A warning means a failed break of the previous 20 five-minute highs or lows, or an extended move near the outer Bollinger band failing to clear resistance or support with slowing momentum, rejection wick or low volume. Down positions are mirrored. The partial candle ends at the delayed information cutoff.

At a valid held-token bid, the sale limit is one cent below that bid. Credit only a bid still at or above the limit after the delay. Otherwise keep holding. Stress subtracts another cent from the two-second bid within the limit. Sell fees use the project coefficient of 0.05 BTC or 0.01 others times price times one minus price. As-of observations expire after five seconds. PMData has compact snapshots with unknown original update ages. The 250 ms sensitivity omits coarse Zenodo snapshots. These are indicative, one-share calculations. Depth, minimum size, available balance and actual fills at those quotes are unverified. Different delays change which exits sell, so a higher stress result does not imply a benefit from waiting.

**Primary failed the prewritten test.** At one share for each of 705 trades the total increased from 23.46 to 24.25 units, a 0.795-unit gain. The 16 sales showing a profit at decision gave up 0.76 units versus holding. The 12 showing a loss saved 1.56. Only 28 sold versus 50 required. PMData gained 0.82, December 11 lost 0.025 and Zenodo had no signal. Resampling the 11 UTC dates 20,000 times gives a 95% interval of −0.93 to +2.49 units for the total change. BTC + ETH combined gained 2.26¢ per sold share (19 sales), with ETH alone at −9.66¢ on six. At 250 ms the primary gained 1.55¢ on 33 sales across the two granular sources. In the actual W15 path sample only seven positions triggered the primary, five of which won.

**Next paper measurement.** The secondary minute 7 warning warrants observation only. Ten of 12 actual W15 alerts won and the 39 historical sales are a small subgroup selected from several comparisons. For a fresh independent period record held-side sellable depth for the actual quantity, net proceeds at decision and arrival, and the remaining conditional payout estimate. Compare take-profit and loss-cut decisions separately against holding. Track how much of the lead is left relative to recent volatility, including cases like 00:30 where the first warning misses the turn. Keep results separate from any reserved judge. No live or paper service changed.

## Reproduction

Protocol commit b76cdbd1. The [research script](iw15_minute79.py) runs in archive mode from Train3 crypto1s and report mode against the local sanitized cache. The archived inputs and outputs are retrospective. The [chart builder](iw15_minute79_chart.py) consumes only the local live CSV. The historical CSV includes the decision, delayed bids, costs, eligibility flags and sale outcomes needed to recalculate the comparison. The [prior exit study](../PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md) and [late-bid study](PREREG_2026-12-12_iw15-late-takeprofit_v1.md) tested different rules.
