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

## RESULT (7 Dec 2026): positive every year at the decision-time price, but "made money" (t >= 2) only in 2023; older years weaker
Script `crypto_newrule_readyears_v1.py` (train2); outputs `frozen_newrule_v1/readyear_{2021,2022,2023}_v1.json`. 2021: 69,932 windows (148 dropped for
missing 1 s bars); 2022: 70,080; 2023: 70,066.
- 2021: 2,217 trades (6.1 a day), 58.8% won, price 0.560, +2.0% a trade (t 1.1); BTC +3.7%, ETH +0.6%; Jan - Jun -3.4%, Jul - Dec +7.0%; 7/12 months.
  At the open price -3.4%. Head start alone 53.2%, -1.8%. NOT made money by the rule (t < 2).
- 2022: 2,222 (6.1 a day), 59.5%, 0.558, +3.3% (t 1.85); BTC +1.1%, ETH +5.0%; Jan - Jun -0.5%, Jul - Dec +8.3%; 10/12 months. At the open price -1.8%.
  NOT made money by the rule (t just under 2).
- 2023: 1,798 (4.9 a day), 61.5%, 0.556, +7.2% (t 3.6); BTC +11.3%, ETH +3.8%; both halves positive; 10/12 months. At the open price +2.4%. MADE MONEY.
- With 2024 (61.2%, +6.5%, t 3.7): the model is stronger the closer the year is to its training (2025 - 26); 2021 - 22 (bigger, wilder moves) about
  2 - 3 points of win rate weaker. No year reaches the +8% bar. At the open price only 2023 - 24 stay positive.
- Against what was written first ("60 - 61% each year, +4 to +7%"): 2023 as expected; 2021 - 22 below it.
- Also seen today: the dry-run book's first window (7 Dec 02:15 UTC) read real asks 2.5 - 4 cents ABOVE the fitted price (BTC Down ask 0.54 vs 0.515, ETH Down
  0.57 vs 0.527); one window only, no trade taken. Price stays the deciding question.
- Next: the dry-run book's real asks over the coming days (report `newrule_paper_report.py`); if they sit 2+ cents above the fitted price, retrain with recency
  weighting is not the fix - the price is. The model-side next test: refit the same v1 on 2023 - 2026 (more history, recent-weighted) and check it on 2021 - 22
  as the untouched years, prereg first.
