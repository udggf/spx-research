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
