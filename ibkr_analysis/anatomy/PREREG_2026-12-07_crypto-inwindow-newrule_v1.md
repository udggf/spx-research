# PREREG 7 Dec 2026: an in-window entry for Polymarket's new 15-minute crypto rule (owner: "Try those now")

Written and committed before any new-rule outcome or price inside a window is read. Research only: public data, no orders, nothing on the VPS changed.

## Why
- Since 4 Dec 16:45 UTC the 15-minute Up/Down markets settle on the 60-second TWAP at the END of the window against the 60-second TWAP at the start
  (`PREREG_2026-12-07_crypto-pilot-new-rule-check_v1.md`: the pre-open head start now wins 53.1%, below break-even). Under an end-against-start rule, a coin that
  is already ahead part-way through the window is likely to finish ahead. The question: does the market price that in fully, or does buying the side that is
  ahead pay after the fee?

## Trade (fixed)
- Coins: BTC and ETH (the pilot's coins). SOL and XRP shown as context only.
- Start reference s0 = mean of the Binance 1-second closes (log) over t0-60 .. t0-1 (the in-window recorder's stand-in for the start TWAP).
- At decision minute m, lead L = (log Binance 1-second close of second t0 + 60m - 1  minus  s0) x 1e4 bp. Favoured side = Up if L > 0, else Down.
- PRIMARY: m = 10, |L| >= 5 bp.
- Entry price: the HIGHEST price of the BUY prints on the favoured side's token in [t0 + 60m, t0 + 60m + 30 s) (Polymarket data API v2 trades; no order book
  was recorded for these windows). No print = no trade (counted). Price >= 0.97 = no trade (counted).
- Fee: the pilot's model 0.07 x p x (1 - p) a share. Result per $1: win -> 1 / (p + fee) - 1; loss -> -1. Outcome = the market's settled result (Gamma).

## Samples
- NEW rule: windows with t0 from 4 Dec 2026 16:45 UTC to the last window settled when the script runs.
- Context (old rule, same trade and pricing): 1 Dec 00:00 - 4 Dec 16:30 UTC. Price-proxy check on the old period: at minute 5 the in-window recorder kept the
  real best ask; how often the highest BUY print in the 30 s after is at or above that ask is reported (a print below the ask flatters the result).

## Reading (fixed now)
- PRIMARY (new rule, m = 10, |L| >= 5 bp, BTC + ETH): PASS if the mean result per $1 > 0 with t >= 2.0 AND it is positive for BTC and for ETH on their own.
  FAIL if the mean <= 0. Otherwise UNCLEAR.
- Description only (9 cells, so one may look good by chance): m = 5 / 10 / 13 with |L| >= 5 / 10 / 20 bp, and the win rate against the average price paid.
- A PASS leads to a paper book with the real order book first (prereg), not to live money. Live only on a paper pass and the owner's word.

## Expected, written first
- The market prices most of it: a mean near zero after the fee, maybe slightly negative. UNCLEAR or FAIL more likely than PASS.

## RESULT (7 Dec 2026): FAIL - the market prices the leader fully, and a little more
Script `crypto_inwindow_newrule_v1.py` (VPS; outputs `~/inwindow_newrule_v1/`). The first run fetched no trade prints (the v2 trades API pages by cursor; every
request was refused), so it made zero trades and no result was read; fixed, committed and rerun. All 2,284 windows found and settled; wording check: 864 of 864
new-period markets carry the new text, 1,420 of 1,420 old-period markets the old text.
- PRIMARY (new rule, minute 10, lead >= 5 bp, BTC + ETH): 232 trades, 79.7% won at an average price of 0.852: -7.3% per $1, t -2.22. FAIL.
  BTC -8.3% (131), ETH -6.0% (101): both negative.
- All nine cells (minute 5 / 10 / 13, lead 5 / 10 / 20 bp) are negative on BTC + ETH under the new rule (-2% to -11% per $1); the same holds under the old rule
  (-1% to -18%). The bigger the lead, the higher the price and the smaller the loss, never a gain.
- Price-proxy check (old period, minute 5, real recorded ask): the highest BUY print in the next 30 s was at or above the ask in 225 of 308 cases, median 1 cent
  above. So this pricing is about 1 cent dear; at 1 cent cheaper the primary is still about -6.4% per $1.
- Against what was written first ("near zero, maybe slightly negative; UNCLEAR or FAIL"): FAIL, more negative than expected.
- Seen after the result, NOT tested: if the side that is ahead is priced above its win rate (about 85 cents for an 80% chance), the side that is behind may be
  priced below its chance. Next test: buy the TRAILING side at minute 10, priced at its own BUY prints, written down first and scored only on windows after
  7 Dec 2026 (fresh data), paper only.
