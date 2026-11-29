# Prompt for Gemini: SPY direction signals for buying single calls / puts, 0-5 days to expiry (19 Nov 2026)

Scope widened by the owner, 19 Nov 2026: holds from intraday up to 1-7 days; options from 0DTE to 5 days to expiry
(all option tests before this were 0DTE only). Paste the block below into Gemini Deep Research.

```text
I am researching DIRECTION signals for SPY, to buy single call or put options with 0 to 5 trading days to expiry, held from a few hours up to 5 trading days. Please do a deep literature and practitioner search and return candidates I have NOT already tested.

WHAT FAILED (do not re-propose these or close variants):
- Intraday momentum: first half-hour return predicting the last half-hour or the rest of the day (Gao, Han, Li, Zhou 2018)
- Last half-hour momentum on negative dealer-gamma days (Baltussen, Da, Lammers, Martens 2021)
- Opening move followed or faded depending on the sign of dealer gamma
- Gap fade (gaps of 0.3% or more), intraday
- VIX opening jump of 10% or more -> SPY reverses up, intraday
- Pre-FOMC drift on the day (Lucca & Moench 2015)
- Turn of the month, intraday
- Opening-range breakout, buying after down days (intraday), Bollinger/RSI band reversal
On SPY 2018-2023 these were right 47-54% of the time. None reached significance, and none held up in 2022-2023. Multi-day versions of these ideas are allowed only if the source shows a multi-day effect specifically.

MY DATA (free only, no paid feeds):
- SPY 1-minute OHLCV bars, 2016-2023; ES futures, DIA, GLD and other ETFs 1-minute
- SPY option 1-minute TRADE bars (last trade, volume) per strike for every expiry 0 to 5 trading days out, 2018-2023
- Daily per-strike open interest (so dealer gamma can be computed), 2018-2023
- Daily VIX, VIX1D, VIX9D, VIX3M, VVIX, CBOE SKEW; CPI, Fed funds; FOMC dates
Anything else must be free and available historically back to 2018.

WHAT I NEED: signals that predict the SIGN of SPY's return over a window from entry (any time 09:35-15:55 ET) to an exit between the same day and 5 trading days later. Every input must be known at entry time.

For each candidate, give:
1. The exact rule (input, threshold, direction, entry time, holding period)
2. The source: paper (authors, year, journal), working paper or practitioner write-up, with a link
3. The reported effect: hit rate, average return in basis points over the holding period, sample period, and whether it is gross or net of costs
4. Out-of-sample evidence after publication, especially 2020-2025. Say plainly if later work found it decayed or failed to replicate.
5. Whether I can compute it from MY DATA above. Priority goes to signals built from option data (call vs put volume, trade imbalance, volume at out-of-the-money strikes, skew and term-structure changes such as VIX9D/VIX or VIX1D/VIX, dealer gamma), since fewer public studies use those.
6. Whether an option BUYER could plausibly profit: the expected move over the holding period must beat the option's time decay plus about $0.01 slippage and $0.65 per contract. For reference, an at-the-money SPY 0DTE straddle held to the close loses about 5% of its price when bought at 10:00 and 17% when bought at 15:00. Say which expiry (0-5 days) best fits each signal's holding period.

ALSO:
- List event-driven direction effects over 1-5 days (CPI, NFP, FOMC statement and press conference, monthly options expiry, index rebalances, quarter-end, mega-cap earnings), with evidence for 2020 onward.
- List short-horizon (1-5 day) return effects in index ETFs: reversal after large moves, volatility-regime trend, overnight vs intraday return patterns, term-structure (contango/backwardation) signals, with evidence for 2020 onward.
- List any credible evidence that short-horizon SPY direction is NOT predictable after costs, so I can weigh the odds.
- Rank all candidates by strength of out-of-sample evidence, not by headline returns.

Return a table first, then short notes per candidate. Mark each claim as VERIFIED (you read the source), REPORTED (seen second-hand), or UNSURE. Do not invent citations: if you cannot find a source, say so.
```
