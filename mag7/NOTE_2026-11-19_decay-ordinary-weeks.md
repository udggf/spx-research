# Mag 7 option decay in ordinary weeks (descriptive, 19 Nov 2026; `ml/decay_mag7.py`, `ml/decay_mag7.log`)

Train period only (2022-01 .. 2023-06). ATM straddles (call + put) bought 10:00 ET, 1-5 business days to expiry, holds that
contain an earnings release or other 8-K 2.02 event EXCLUDED and never computed (earnings dates from SEC EDGAR,
`data/earnings_8k.csv`). Strikes matched to real prices (split factors incl. NVDA 10:1 2024); prices not dividend-adjusted.

| Period | Exit | n | Straddle gross | Buyer net (mean) | Buyer net (median) | Seller net |
|---|---|---|---|---|---|---|
| 2022 | next day 10:00 | 1,567 | +3.2% | +2.2% | -6.9% | -4.2% |
| 2022 | expiry close | 1,494 | +13.1% | +12.3% | -4.2% | -13.6% |
| 2023 H1 | next day 10:00 | 851 | +0.4% | -1.1% | -8.3% | -1.8% |
| 2023 H1 | expiry close | 804 | +4.1% | +2.9% | -10.4% | -4.8% |

Reading: in ordinary weeks of this window, short-dated Mag 7 options were NOT overpriced on average: buyers' mean was
positive (mostly small losses, occasional large wins: median negative), sellers lost. This is the opposite of the
long-run literature (Gao-Xing-Zhang 1996-2013; vendor 2018-2026) and is most likely the 2022 high-volatility regime.
Consequences: (1) a "defined-risk sale in ordinary weeks" test on 2022-23 is no longer clean (its core result has been
seen) and would lose here; (2) the positive buyer mean is a regime observation, not a signal; (3) earnings-window holds
were never computed, so earnings tests remain clean.
Costs: last-trade prices +- $0.01 or $0.03 a contract + $0.65 fees; true Mag 7 spreads may be wider (TSLA especially).
