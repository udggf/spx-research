# Cheap-call price rule: not written (8 Dec 2026, 14:44 AEST). Description on trades already seen, no verdict.

Owner: "Approvrd" (the plan: write a cheap-call rule from the seen trades, read it forward only). Before writing it, the pattern was checked for whether it survives
once SPY's price level is taken out. It does not, so no rule is written.

Rows: the 265 priced busy-hour calls already seen (200 on SPY's own 1-point signal, `hbq_trades_v1.csv`; 65 on DIA-only hours, `dxc_trades_v1.csv`), 2017-2023.
Spot = SPY close at t+1; strike taken as round(spot) - 2; time value = ask - (spot - strike).

- **Ask in dollars (what was seen three times):** <= US$2.50: +6.5% (SPY rows) and +12.2% (DIA rows); above: -0.5% and -4.8%.
- **Ask as % of SPY's price:** SPY rows cheap +2.7% against dear +2.9%: no difference. By period: 2017-18 dear better (+7.7 against +2.0), 2019-20 the same, 2022-23 cheap better.
- **Time value as % of SPY's price:** quartiles +6.8 / +3.3 / +1.8 / +1.2%, in order but small, and not steady: 2017-18 and 2019-20 show no gap, DIA rows reversed.
- **Time value against the last hour's movement:** no order (quartiles +2.3 / +4.6 / +4.4 / +2.0%); sign flips between 2019-20 and 2022-23.
- **Last hour's movement itself:** the most violent quarter of busy hours loses (-2.1%, 45% win); the rest make +2 to +9%.

**Why.** A dollar price of an in-the-money call is mostly a stand-in for the year: SPY was near US$270-330 in 2018-20 and US$380-470 in 2022-23, so "dear in dollars"
was largely "2022", the year the calls did worst. With the level removed there is no price effect that holds in all three periods. A dollar threshold would also mean
nothing at today's SPY price. What is left is a weak lean (less time value is better) and "the most violent hours lose", both seen, neither steady enough to freeze.

Next: the busy-hour buy as SPX calls on 2 Jan 2024 - 19 Nov 2025 (SPX quotes on file; card points for those years are fitted on 2017-2020; those option trades
have never been priced), 2 points main and 1 point beside, rule first.
