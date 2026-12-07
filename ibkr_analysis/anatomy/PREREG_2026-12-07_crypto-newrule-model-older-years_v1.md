# PREREG 7 Dec 2026: the frozen new-rule model on 2021, 2022 and 2023 (owner: "also pull more data 2022 2021, would it have made money")

Written and committed before any of these years is scored. Research only (Binance public prices); nothing on the VPS changed.

## What is read
- The frozen candidate `frozen_newrule_v1/` exactly as read on 2024 (v1, trained 1 Jan 2025 - 6 Dec 2026, margin 0.05, decision-time fitted price; model sha
  5da1c122...). Nothing is refit or retuned. The 2023 panel was built for the dropped variant v3 (training-only history); the frozen v1 never saw it.
- Windows: BTC and ETH, every 15 minutes, each calendar year 2021, 2022, 2023 separately; inputs and the rebuilt new-rule outcome by
  `crypto_newrule_panel_v1.py` (range mode for 2021 / 2022; the existing 2023 panel). Binance 1 s bulk files and 1-minute candles (from 1 Jan 2021, so the
  first hours of 2021 lack the 4-hour return; the model takes missing values as it was trained to).
- Lines per year, as the 2024 read: the candidate at the decision-time price (PRIMARY); the same trades at the Amendment-1 price (open prints); "H60 >= 3 alone"
  at its decision-time bin price. By coin, by half, months positive.

## Reading (fixed now)
- "Would have made money" in a year = PRIMARY mean > 0 with t >= 2. Also shown against the bar (+8% a trade, >= 3 a day).
- Caveat that cannot be removed: there was no new-rule market before Dec 2026, so every year is priced with the 4 - 6 Dec 2026 fits; 2021 - 2022 were far more
  volatile, and the market's prices may have differed. These reads test the model's win rate, not the price.

## Expected, written first
- Win rate near 60 - 61% each year; mean +4 to +7% at the decision-time price; 2021 (very volatile) the most uncertain.
