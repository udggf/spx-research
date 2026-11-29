# Pre-registration: SPX 0 DTE rules, traded forward on IBKR paper (21 Nov 2026, before the first trade)

Owner 21 Nov 2026: "both" (forward paper test + price SPX data). Why: the replay on SPY 1-minute quotes failed its
validity check (spx_replay/PREREG...md), so the owner's rules can only be tested on new trades.

## Rules (from the owner's own record; written before any forward trade)
1. Instrument: SPX (SPXW) 0 DTE options only, bought (long calls or puts). Fixed size: 1 contract a trade.
2. Entries only in US regular hours, 09:30-15:45 New York time
   (Brisbane: 23:30-05:45 while the US is on daylight time, mid-Mar to early Nov; 00:30-06:45 otherwise).
3. Exit within 15 minutes of entry, whatever the price (a stop or target earlier is allowed).
4. At most 2 round trips a US trading day; no new trade after the first losing one that day.
5. No averaging down; one position at a time.

## Scoring (automatic, `score_paper.py`)
- Every round trip is checked against rules 1-5; breaks are listed and the trade is scored separately ("off-rule").
- On rule-following trades: total and per-trade P&L after IBKR's commissions, win rate, average win / loss, day-level
  bootstrap P(mean > 0), and the same numbers for the owner's old record restricted to the same rules where it can be.
- **Decision after 60 rule-following trades** (~30 US trading days): mean P&L per trade > 0 and bootstrap
  P(mean > 0) >= 0.90 -> candidate for a small live test (the owner's decision); otherwise the rules are dropped.
  No rule is changed mid-test; a change restarts the count.

## Data path
IBKR does not offer Flex reports for paper accounts. Weekly (or daily): in TWS (paper login) open the Trade Log and use
Export Trade Reports (CSV), save the file into `D:\0dte\ibkr_analysis\paper_test\exports\`, then run
`Score v2 paper test.bat`. Nothing is uploaded anywhere.

## Amendment 1 (21 Nov 2026, before any paper trade): Strategy v2 markets (owner agreed; STRATEGY_V2.html)
The test now covers the v2 markets and rules; the decision bar is unchanged (60 rule-following trades, mean P&L per trade
> 0 in USD with bootstrap P(mean > 0) >= 0.90), also reported per market.
- Markets: Nikkei mini options (N225M, Osaka), KOSPI 200 options (K200 / K200M, Korea), SPX 0 DTE. Anything else breaks the rules.
- Entries: N225M 08:45-15:15 Tokyo; K200 09:00-15:15 Seoul; SPX 09:30-15:45 New York (SPX must be 0 DTE).
- Exit: within 60 minutes, same exchange day, and no later than 15:15 Tokyo / 15:15 Seoul / 15:30 New York.
- Long calls / puts only, 1 contract, no adding, at most 2 positions per trading day (07:00-07:00 Brisbane), none after a loss.
- P&L converted to USD with the fixed rates at the top of score_paper.py (owner may update them).
