# A question on paper: can the tree's "what kind of day is it" reading filter the dip-signal next-day call?

Written 3 Dec 2026 (Claude, A-line), on the owner's instruction to think this through while the tree design is with Antigravity. **Nothing here has been run, and nothing here starts or changes any forward book.** For the owner, Antigravity and the 0DTE session (which owns the dip-signal call and its forward record).

## 1. Where the idea comes from
- Opening the five-minute tree (N2) showed what it reads: how far 14 other markets are from their open. Its strongest "sell" moments in 2025 were broad sell-off days with SPY at about the 10th percentile of its daily band and volatility high.
- That is the zone of the dip-signal next-day call, the one lead that has survived every check so far: 180 trades since 2013, +29.1% a trade (t 2.92), median -6.5%, the ten best trades carrying 69% of the gain; signal days and prices re-derived independently (182 of 182 days, 118 of 118 older trades).
- The tree was selling where that call buys, and it lost. So the reading may hold information about these days even though the tree used it the wrong way round.

## 2. The question, stated so that it can be tested
On the days when the dip signal fires, does a single pre-fixed measure of **how broad the selling was by the close** separate the next-day call's better trades from its worse ones?

One measure, fixed here before any look: **breadth at 15:55 New York on the signal day = how many of the 13 other markets (QQQ, IWM, DIA, VXX inverted, TLT, HYG, GLD, SMH, XLF, XLE, NVDA, AAPL, MSFT) are below their own open by more than one unit of their 10-day scale.** These are the columns the tree already uses; no fitting is needed to compute them.

I do not know which way it would point. "Everything was sold" can mean capitulation (a better bounce) or a real break (a worse one). The test would have to be two-sided.

## 3. The hard limit: very few days
- The one-minute history of the 14 markets starts in November 2018. From 2019 the dip signal fired on 113 days (counted from the trade files, dates only).
- Calendar 2021 is reserved, and 2 Dec 2025 to 25 Nov 2026 is now set aside for the single confirmation of the next tree design. Taking those out (19 days in 2021 with its margins, 15 from 20 Nov 2025) leaves **79 signal days**.
- The call's returns are wild (standard deviation about 134% a trade). Split 79 days in two and the difference between the halves has a standard error of about 30 points. **Only a difference of 60 points or more would stand out, and this pipeline's confidence scores have been shown to be generous.** A real but ordinary effect would be invisible.
- The dip-call history has also been examined many times (period splits, trigger letters, first against later signals, stake weighting). Every further split on the same days adds to the chance of a lucky finding.

## 4. If it were run, the design would be
1. The measure of section 2, computed from one-minute bars up to 15:55 only (no close, no next day).
2. One split, fixed in advance: breadth of 7 or more of 13 against 6 or fewer. No other threshold tried.
3. Outcome: the next-day call's return exactly as in the 0DTE session's files (16:01 entry, next-session 15:55 exit, fee included). Its code and files are read, not changed.
4. Reading: difference of the two groups with a bootstrap by signal episode; two-sided; called a finding only beyond 2.8 standard errors (the corrected bar), and in the same direction in 2019-2022 and 2023-2025.
5. Whatever it shows, the forward book of the call is not filtered or altered.

## 5. What I recommend
- **Not to run section 4 now.** With 79 days it can only detect a very large effect, and a "nothing found" would not mean the idea is wrong. It would spend another look at the call's history for little.
- **The better use of the idea is forward:** the breadth number can be written down next to each new signal of the forward record as it happens (an input known at 15:55, no outcome needed, no rule attached). It costs nothing and in a year gives days that nobody has looked at. This is a note beside an existing record, not a new book; it is the 0DTE session's record, so it is that session's and the owner's call.
- **The larger point for the goal:** the surviving lead is daily (a next-day call after a dip), and the reading that held up on average in 2025 is also a day-level one (what kind of day is it). The five-minute chart inputs are where every clean test has failed. If the next tree design also comes back as "well behaved but rarely trades", the next concrete test I would propose is a day-level model for the next-day option: a handful of day-level inputs at the close (dip signal, breadth, volatility level and change, position in the daily band), judged on the next-day call and put at real quotes, with the reserved periods kept for one confirmation.

## 6. What I need from the owner
Nothing now. If you want section 4 run anyway, say so and I will write it as a plan first. If you want the breadth number added beside the forward record, I will pass the definition to the 0DTE session.
