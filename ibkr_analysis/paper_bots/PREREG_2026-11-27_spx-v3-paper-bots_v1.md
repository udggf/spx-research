# SPX v3 paper bots: 5 books side by side (filed 2026-11-27 00:53 AEST, clock-read, BEFORE any forward result)
Owner 27 Nov: "Formulate the strategy based on what I did ... SPX intraday always SPX" -> STRATEGY_V3_SPX_2026-11-27.md; offered a paper
bot; owner: "Not one, multiple if needed". Confidential (owner's strategy), local only. Paper only: a moomoo QUOTE connection, no trade
connection, no orders, nothing sent anywhere. Laptop + moomoo OpenD must be on during US hours.

Signal chart: S&P 500 index candles from moomoo ("US..SPX") if served, else SPY (the tests used SPY; same index), regular hours only.
Indicators as on moomoo: Bollinger (20, 2, population sd); RSI(6) = SMA(max(dC,0),6,1) / SMA(|dC|,6,1) x 100; NEW0 中线 =
SMA(RSV21, 5, 1), RSV21 = (C - LLV(L,21)) / (HHV(H,21) - LLV(L,21)) x 100, 看顶 > 80, 看底 < 20. Signals on CLOSED bars only.
Books (one position at a time each):
- A (v3 as written): 15-min close beyond the band AND RSI(6) > 80 / < 25 AND NEW0 看顶 / 看底, AND the last closed 1-hour RSI(6) > 80 / < 25.
  Exit: +8% take / -11% cut / out at 15 minutes.
- B (looser V1): 15-min band + RSI(6) only. Exit as A.
- C (let winners run): entry A. Exit: -11% cut, no take, out at 15 minutes.
- D (owner's 1-minute style): the band + RSI(6) + NEW0 condition on the closed 1-minute bar AND the last closed 15-minute RSI(6) on the same side
  (> 80 / < 25). Exit as A.
- R (control): one or two entries a day at random minutes 09:45-15:30, random call / put. Exit as A.
Shared: put above the band / RSI high, call below / RSI low; contract = SPX same-day (0DTE) option of that type whose snapshot delta is
closest to 0.50; 1 contract (x100); at most 2 positions a day; no new entry after a losing trade that day; weekly loss limit = half of the
book's previous 4 weeks' paper profit, or $1,000 when that is not positive; entries 09:45-15:30 New York (12:30 on half days), flat by
15:55 (12:55). Fills: entry at the ASK of the first option snapshot stamped at or after the decision time; exits checked on every later
snapshot at the BID (mid also recorded). The quote's own update time is used, so a delayed feed delays the fill but never back-dates it.
Review: at >= 40 closed trades in book A, or 28 Feb 2027, whichever is later. A book "works" only if its mean result at ask / bid is > 0
AND at least 5 points of premium above book R's, AND positive in at least 2 of its calendar months. No setting changes before the review.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
