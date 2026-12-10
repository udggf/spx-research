# PREREG: S1-base trained on more data - 2021 - 2022 added, and a longer memory (10 Dec 2026, 20:22 AEST by the VPS clock, Claude) - written before any fit

**Owner, 10 Dec:** "go ahead train s1 on more data permitted" (after M2 was made recorded only; S1-base now places every live order).

## Already tried (checked first)
- 8 Dec `PREREG_2026-12-08_crypto-s1-plus-owner-rules_v1.md`: S1 recipe + NEW0 / candle structure inputs - not a better S1 (worse at the asks).
- 7 Dec v2 / v3 development runs: more inputs worse; adding 2023 as training-only history was the best log loss (0.6884). More history has helped once.
- Old-model ledger (crypto_failed_ideas_2026-12-09.md): extra input blocks B16 - B29 worse; more coins in the pool B35 worse. Nothing on more YEARS for S1.

## Data (RESERVE_DATA_LEDGER_crypto_v1.md, 15-minute live line)
- 2021 and 2022 BTC + ETH were read once as a test for frozen v1 (7 Dec); no untouched year is left for this line. Owner permits them as training here.
- SOL + XRP 1-second history starts 13 Nov 2026 (three weeks): too little to add; not used.
- The forward windows from 7 Dec belong to the 14 Dec read and are not used here.

## Variants (the live S1-base recipe exactly otherwise: 22 inputs, depth 4, min_child_weight 500, eta 0.05, 300 rounds, monthly walk-forward:
month m trained on all history plus development months before m)
- S: 2023 - 2024 + development, weight 0.5 ^ (age months / 12) - must reproduce the filed S1-base walk-forward (largest difference 0).
- S+Y: 2021 - 2024 + development, same weights (old years count little: 2021 weighs about 3%).
- S+Y24: 2021 - 2024 + development, weight 0.5 ^ (age months / 24) (a longer memory: the old years count about 4 times more).

## Reading and bars (as the 8 Dec S1 test, unchanged)
1. Unseen months Mar - Oct 2026 (BTC + ETH): AUC, log loss; AUC difference from S with a day-block bootstrap 95% interval (2,000 draws).
2. Alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement (the 7 Dec test set): trades, win rate, mean a trade, t; SOL + XRP alone.
- A variant is A BETTER S1 only if its AUC interval against S is above 0 AND at the asks it wins at least as often as S and earns at least as much a
  trade, on all four coins together AND on SOL + XRP alone.
- A better S1 then needs: a forward snapshot (trained to 6 Dec as the live one), an independent review, a dry-run parity check, the forward read, and
  the owner's restart. Not better: S1-base stays as it is, recorded here.

## Expected, written first
- S+Y: almost no change (2021 - 2022 carry little weight). S+Y24: a small change either way; crypto in 2021 - 2022 behaved differently (bigger moves,
  thinner books). Chance either is a better S1 by the bar: about 10%.
