# Gemini report digest: Mag 7 short-dated option signals (pasted by the owner, 19 Nov 2026)

Status: Gemini's labels kept; **nothing checked by us**. Several key numbers are vendor blogs (OptionMetrics, EarningsWatcher,
SentiSense) or 2026 working papers.

**Leakage warning:** vendor earnings statistics that pick tickers (NVDA / AAPL under-move, META over-moves) use 2022-2026
prints, i.e. they include our LOCKED period (2024 onward). Using them to choose tickers would leak the test period into the
rule. Ticker choices must come from 2022 - Jun 2023 data only, or be fixed without them.

| # | Signal | Type | Gemini's evidence | Our view |
|---|---|---|---|---|
| 1 | Sell short-dated single-stock variance premium (defined risk), non-earnings weeks | Size (sell) | OptionMetrics blog: 0DTE variance premium 3-11x SPX on TSLA / NVDA / AMZN / AAPL (2018-2026); Gao, Xing & Zhang (JFQA 2018): non-earnings straddles lose 2.1% a week (1996-2013); retail naked sales +20% (Bogousslavsky & Muravyev 2025) | Measurable now on our 2022-23 data (descriptive first). Owner allows defined-risk selling only. |
| 2 | Sell earnings volatility (iron fly / condor) on high-expected-move names | Size (sell) | de Silva, So & Smith (Rev. Finance 2026): high-expected-volatility straddles underperform by 11% at the print | Testable with free earnings dates; about 8 prints per stock in 2022-23 (small). Ticker choice: see leakage warning. |
| 3 | Intraday straddle momentum / reversal (Da et al. 2026 "Intraday Option Returns") | Size | +37 to +73 bp a day gross at mid-quotes, 2010-2024 | Spreads (1-5% round trip) exceed it; our last-trade bars bounce. Skip as a trade. |
| 4 | Pre-earnings straddle run-up, exit before the print (Gao, Xing & Zhang 2018) | Size (BUY) | +3.3% gross t-3 -> t-0; only +1.8% for large, well-covered firms; 10-60 day options | The one long-only candidate with a published effect. About 56 events in 2022-23; power low; 0-7 day options decay faster. |
| 5 | Long earnings straddles on META only | Size (buy) | Vendor: META beat its implied move 63-76% of prints 2022-2026 | Ticker chosen with locked-period data; tiny sample. Do not test as chosen. |
| 6 | Dealer gamma per stock | Size | Needs signed open interest | Not computable from our data. |
| 7 | Streak / end-of-day reversal | Direction | 3.5-13 bp gross | Below the option hurdle. |
| 8 | Overnight vs intraday | Direction | Options lose overnight (Muravyev & Ni 2020) | Skip; note: avoid buying options at the close. |
| 9 | Intraday momentum / noise-area breakout | Direction | ETFs only; single stocks reverse at the close | Skip for options. |
| 10 | Post-earnings drift | Direction | Decayed in mega-caps | Skip. |
| 11 | Product events, analyst targets, Nasdaq-100 special rebalance | Direction | Anecdotal / tiny N | Skip. |
| 12 | IV spread / skew (Cremers-Weinbaum, Xing-Zhang-Zhao) | Direction | Mostly stock price-pressure; needs synchronous quotes | Skip. |
| 13 | Put-call ratio, retail call surges, SPY/QQQ lead-lag | Direction | Signed P/C died after 2009; retail short-dated calls uninformed | Skip. |

Other points: retail option buyers lose on average (Bogousslavsky & Muravyev 2025: purchases -3.95%; Bryzgalova, Pavlova &
Sikorskaya: 12.6% average quoted spread on weeklies). Gemini's per-day hurdles (48-110 bp for 1-day ATM) are flat-close
arithmetic, not expected-value; our SPY measurement was much smaller. A 5-day ATM straddle on META / TSLA costs
$1,400-1,950, most of a $2,000 account.

## What we take from it
- Same picture as SPY and Nikkei: buying short-dated options loses on average; the documented premium sits with
  defined-risk sellers (non-earnings weeks, and earnings for high-expected-move names).
- First step (descriptive, on 2022 - Jun 2023): measure how much 0-7 day Mag 7 options lose while held, buyer and seller,
  split by earnings weeks vs others. Then pre-register at most two tests: (a) pre-earnings run-up straddle (long only),
  (b) defined-risk sale in non-earnings weeks.
