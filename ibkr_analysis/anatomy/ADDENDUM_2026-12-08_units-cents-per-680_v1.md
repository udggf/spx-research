# ADDENDUM: what "cents" means in the hourly-card files, and the DIA record restated (8 Dec 2026, 22:12 AEST)

No new test and no new selection: the stored trades of `xf_trades_v1.csv` (busy hour, 1 point), re-measured from each fund's own minute bars
(`unit_restate_v1.json`). Nothing frozen is edited; the recorders and their rules are unchanged.

## The unit
Every move in the hourly-card scripts is (exit price / entry price - 1) x 68,000: the move a US$680 share would have made. **68c = 0.1% of price.**
Checked on 1,084 stored trades of four funds: the stored move equals that formula exactly (largest difference 0.0).
- So "cents" was never a fund's own cents, and not SPY's own cents either in earlier years (SPY averaged US$367 on these trades).
- The 9c cost is 0.0132% of price: about 5c on SPY at its average price then, 9c at US$680 today.
- This is the whole of the "unit fault" found on SMH: its ratio of 3.13 is 680 / SMH's price, and the 0.96 correlation is the fund's price
  changing over the years. There is no second error. Signs, win rates, scores, p-values and year counts never depended on the unit.

## Busy-hour buy at 1 point, restated (2019-20 and 2022-25, after the same proportional cost)
- **DIA: +0.121% a trade (278 trades) = +33c in DIA's own cents** at its average price of US$294 (filed as "+82c").
- SPY: +0.101% a trade (289) = +35c in SPY's own cents (filed as "+69c").
- QQQ: +0.083% a trade (241) = +25c own (filed as "+57c").
- IWM: +0.059% a trade (276) = +9c own (filed as "+40c").
DIA's real spread is not measured here; if it is wider than 0.013% of price the DIA figure is lower by the difference.

## How to quote from now on
Percent of price first; "cents per $680 share" second and named as such. Part 4's typical-grid figure of "+39c" is +0.057% a trade after cost.
