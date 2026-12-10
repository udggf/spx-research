# PREREG: the 907 gate trades of N6 priced as real SPY options (written 15:05 AEST 3 Dec 2026, before any option price is read)

**Owner:** "Yep" (3 Dec 2026) to "Shall I go ahead with the real-option re-pricing?". **Author:** Claude (A-line). Descriptive: it re-prices trades that are already seen. **Nothing in the frozen model, the forward record or the gate verdict changes, whatever it shows.** No reserved period is read: the last trade is 19 Nov 2025 and only the trade days themselves are loaded.

## 1. Why
The gate counted results as cents of SPY move with a flat 9-cent cost. The owner trades options. The open question is whether +9.0 cents after that assumed cost survives as a same-day option bought and sold at real prices: the option loses time value while held, its sensitivity changes as price moves, and the real spread may be wider or narrower than 9 cents of SPY.

## 2. Data (on train2, read-only)
- Trades: `n6_out/n6_gate_trades_v1.csv` (907 trades; decision minute, action, SPY result). Entry minute and exit minute from `ag_n1_dataset.npz` (`dec_entm`, `Y_exm`). SPY price from the one-minute bars.
- Option prices: `~/mm/in/hf_spy_options/hf_spy_options_2022..2025.parquet`: one-minute bars of option TRADES by contract (open, high, low, close, volume). No bid or ask.
- Bid and ask: `~/mm/in/opra_0dte/<date>.parquet`: one row a minute and contract with the best bid and ask, for same-day-expiry days to 29 Dec 2023, about 26 near-the-money contracts a day.

## 3. Rules (fixed now)
1. **Contract:** the expiry on the trade day if one is listed, otherwise the nearest later expiry. A call for a call-target trade, a put for a put-target trade. Strike: the listed strike nearest to SPY at the entry minute, among strikes that traded within the three minutes up to the entry minute.
2. **Timing convention, checked not assumed:** the option bars carry the START of their minute and the SPY bars the END. The script first measures, on the first 40 trade days, at which shift the minute changes of the option and of SPY line up; it stops unless the best shift is one minute.
3. **Entry price:** the close of the option's trade bar for the entry minute; if it did not trade in that minute, its last trade in the three minutes before; otherwise the trade is "not priced" and counted. **Exit price:** the same at the exit minute. Never a later price.
4. **Fees:** 1.40 cents a share for the round trip (the figure used in the dip-call work).
5. **Three results, all reported:**
   - **A. At trade prices:** buy and sell at the bar prices of rule 3, fees charged. No spread is added (a trade price sits somewhere between bid and ask).
   - **B. At bid and ask, where quotes exist** (2022-2023 same-day days and contracts in the quote file): buy at the ask of the entry minute, sell at the bid of the exit minute (last quote within three minutes before), fees charged. Reported beside A on the same trades, which measures the real spread cost.
   - **C. Estimated at bid and ask for all priced trades:** A minus the median round-trip spread cost measured in B (one number, in option cents). An estimate, labelled as one: spreads differ by year and by volatility.
6. **Reported for each:** trades priced, mean return on the premium paid (%), mean dollars a contract, day-clustered error and t, winners, by year; the median premium; and what one cent of SPY result was worth in option cents (the realised sensitivity). The SPY-cent result of the same trades beside it.
7. **No selection:** all 907 trades go in; "not priced" trades are counted and their SPY result shown, so that a gap in the option data cannot hide a loss.

## 4. What it can and cannot say
It can say whether the 9-cent cost assumption was fair and whether the trades made money as options at realistic prices in 2022-2025. It cannot make the gate a pass: the gate's rule and verdict stand. It uses seen years, and trade-price bars for most of the period; only 2022-2023 has quotes.

## RESULT (17:12 AEST 3 Dec 2026 by the server clock)
Script `n6_option_reprice_train2_v1.py` (commit `6bdcbb7`), run once. Timing check: the option and SPY minute changes line up at a shift of one minute (correlation 0.84, against 0.08 and 0.06 at the neighbouring shifts), as assumed.
- **Priced:** 896 of 907 trades. The 11 not priced made +9.7 cents of SPY before cost (all trades +18.0), so nothing was hidden by the gaps. Same-day expiry for 815 trades, next-day for 92. Median premium $1.15 a share (0.24% of SPY), median hold 23 minutes. One cent of SPY in the trade's favour was worth 0.47 option cents.

| | trades | return on the premium, a trade | dollars a contract |
|---|---|---|---|
| **A. at trade prices, fees charged** | 896 | **+0.70% +- 1.62** (t 0.43) | +3.14 +- 2.14 |
| A, 2022 / 2023 / 2024 / 2025 | 240 / 264 / 210 / 182 | +1.9% / -1.9% / +1.7% / +1.8% | +7.5 / -0.9 / +0.7 / +6.1 |
| A, calm / normal / volatile days | 493 / 234 / 169 | -2.0% +- 2.3 / +2.4% +- 3.1 / +6.2% +- 3.2 | -0.5 / +2.6 / +14.5 |
| **B. at bid and ask, quoted trades (2022-2023)** | 405 | **-2.87% +- 2.45** (t -1.17) | -1.34 +- 2.68 |
| the same 405 trades at trade prices | 405 | -1.23% +- 2.48 | +0.28 +- 2.68 |
| **C. estimate at bid and ask, all priced trades** | 896 | **-0.33% +- 1.63** (t -0.2) | +2.14 +- 2.14 |

- **The spread:** median one cent a share, mean 1.5 cents (1.4% of the premium); the round trip costs about one cent against trade prices. With fees that equals about 5 cents of SPY move at the prices of those years (about 8 at a $680 SPY). **The gate's 9-cent cost was fair, slightly on the careful side.**
- **As options the trades are about break-even:** between -0.3% and +0.7% of the premium a trade, with an error of 1.6. In dollars a contract the figure is positive (+2 to +3 on a premium of about 115) because the larger premiums of volatile days did better; it is one to one and a half standard errors from zero.
- **Where it is positive:** volatile days, +6.2% +- 3.2 at trade prices (169 trades), before the spread. Calm days lose. This split was looked at after the fact.
- **Reading:** the option prices confirm the gate rather than change it. The design finds real direction (the SPY result, the ranking and the permutation test say so), but the size of the edge is close to the cost of trading it as a same-day at-the-money option. It is not a tradable edge by itself at this size. Nothing is changed in the frozen model or the forward record.
