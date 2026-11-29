# Task for Antigravity: extract testable SPY / SPX setups from books and papers (26 Nov 2026)

## Goal
I am building a "specialist book": many narrow strategies on SPY / SPX, each with its own entry time, market condition, trigger and exit,
tested one by one on 2016-2025 data with a luck check. I need every setup from the sources below written as an EXACT, codeable rule set in
the schema below. Do not judge or test them; just extract them precisely.

## Sources (in this order; skip any you cannot open and say so)
1. **Mark B. Fisher, *The Logical Trader* (2002)** - the ACD method: opening range, A-up / A-down, C-up / C-down, pivot range, the
   "number line", Macro ACD, failed A, good / bad days, any S&P / index futures examples.
2. **Larry Williams, *Long-Term Secrets to Short-Term Trading* (1999 or 2011 ed.)** - volatility breakout (open +- % of yesterday's range),
   "Oops" (gap beyond yesterday's high / low then reversal), day-of-week and trading-day-of-month S&P rules, smash day, specialist trap.
3. **John F. Carter, *Mastering the Trade* (2nd ed. 2012)** - every intraday ES / SPY setup: gap plays (fill / no fill rules), the
   "3:52 trade" (late-day move), pivots, the squeeze, HOLP / LOHP, any tick / internals rules (say which need data we may not have).
4. **Linda Bradford Raschke, *Trading Sardines* (2019)** - only setups NOT already in Street Smarts (1995).
5. **Perry J. Kaufman, *Trading Systems and Methods* (6th ed.)** - chapters on intraday systems, time-of-day, opening gaps, day-of-week /
   calendar, overnight vs day session, and combining systems into a portfolio.
6. **Papers on the OVERNIGHT session** (SPX options now trade ~20:15-09:15 New York, so night edges matter):
   - Boyarchenko, Larsen & Whelan, "The Overnight Drift" (Federal Reserve Bank of New York Staff Report, 2020 / Review of Financial Studies 2023);
   - Cliff, Cooper & Gulen, "Return Differences between Trading and Non-trading Hours: Like Night and Day" (2008);
   - Lou, Polk & Skouras, "A Tug of War: Overnight versus Intraday Expected Returns" (JFE 2019);
   - Heston, Korajczyk & Sadka, "Intraday Patterns in the Cross-section of Stock Returns" (JF 2010);
   - any other peer-reviewed paper you find on S&P 500 / E-mini futures returns by hour of the 24-hour session.
   For papers: extract each finding as a rule (which hours, which condition, which direction, effect size, sample years, market).

## Output: ONE markdown file `SETUPS_EXTRACT_<date>.md`, one block per setup, EXACTLY this schema
```
### <ID>  (e.g. FISHER-ACD-01)
- source: <author, title, edition> | page(s) or section: <printed page numbers>
- name: <the author's name for it>
- market & period the author used: <e.g. S&P futures 1990-2001>
- timeframe: daily | intraday | overnight (24h session) | multi-day
- session window (New York time): <e.g. entry 09:30-10:30, exit by 16:00>
- inputs needed: <from the glossary below; name anything not in it>
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. ...
  2. ...
- trigger and direction: <exact: e.g. "long when price trades 1 tick above OR_high + A, A = 0.15 x 10-day avg daily range">
- entry price / time rule: ...
- stop rule: ...
- target / exit rule: ...
- time exit: ...
- variants the author gives: ...
- author's stated results (label as claims; numbers, sample size, years): ...
- inferred numbers: <list every number you had to infer, marked [inferred], and why>
- ambiguities: <anything a coder could read two ways>
```

## Glossary of inputs we have (use these names)
- RTH minute bars SPY 2016-2025 (09:30-16:00 NY): open, high, low, close, volume per minute.
- Daily bars SPY: O, H, L, C, prior-day O/H/L/C, N-day ranges, ATR.
- ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY): ES_O/H/L/C per minute.
- VIX daily close (also VIX9D, VIX3M, VVIX daily); SPY option order flow (5-minute, 2016-2025); SPY option open interest (one year only).
- NOT available: NYSE TICK, TRIN, advance/decline, market internals, Level 2. Mark setups needing these "needs data we lack".

## Rules for you
- Write every rule in your own words. Quote at most one short phrase (under 15 words) per source. Never paste paragraphs.
- Give printed page numbers so I can check each rule.
- Do not invent numbers, results or setups. If the source does not give a number, say "not given" (or [inferred] with your reason).
- Do not test, rank or recommend. No opinions on whether a setup works.
- If you cannot access a book, write "NOT ACCESSED" for it and move on. Do not reconstruct a book from memory or summaries.
- When done, list: sources accessed, number of setups per source, and the setups that need data we lack.
