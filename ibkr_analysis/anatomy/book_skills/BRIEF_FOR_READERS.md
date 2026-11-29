# Brief for book readers (25 Nov 2026)

You are turning one trading book (or part of one) into reference notes that an AI agent will later load as a "skill".
Research only: no trading, no installs, no internet, read and write nothing outside the files named in your task.

## Who uses the notes
An agent helping one private trader who trades SPY / SPX options with a small account (about US$5,000):
long options and defined-risk spreads only, NO margin (no naked short options, no uncovered ratios), no standing stock position.
SPY and SPX options now expire every weekday. The agent must be able to recall the book's rules exactly, say which page they
come from, and say how strong the evidence is.

## Already tested here on real bid / ask quotes (say so wherever the book's idea matches)
- Buying same-day (0DTE) volatility (straddles, long butterflies) loses at every hour of the day (SPY 2016-2023).
- Selling a same-day $2 iron butterfly: negative to break-even after the spread; the late-day version failed on SPX quotes.
- Selling a next-day iron butterfly at the close and buying it back next morning (Nov 2025 - Oct 2026): flat at mid prices,
  -$13 a butterfly after spread and fees, 0 of 12 months positive.
- Intraday reversal signals (Bollinger + RSI), a MACD + KDJ rule, opening-range breaks, dealer-gamma regimes, late-day momentum,
  minute-data direction models: no usable edge on same-day options.
- Narrow debit spreads on same-day signals: worse than the single option (two extra crossings).
- What works on paper so far: buying SPY calls on multi-day dips (2-day RSI low) held 1-5 days; best when VIX >= 30.
  Its main cost is time decay (half of the directional gain); spreads and credit spreads on the same days earn less.
- Stock-replacement (deep in-the-money) calls: steadier, lower return per dollar at risk.

## How to write
- Plain words, short sentences. Paraphrase everything; never copy passages or whole tables. At most a few words in quotes.
- Give the printed page number (or chapter) for every rule and number.
- Keep the book's exact numbers, formulas, thresholds and step-by-step rules: those are what the agent needs.
- Say plainly when a claim is an anecdote, a hand-picked example, dated (old margin rules, old expiry calendars, old commissions),
  or contradicted by the tests above. Label your own judgment as yours.
- If the text is garbled (machine-read scans garble tables), say what could not be read rather than guessing numbers.
- Write the notes file as you go (after each few chapters), so nothing is lost if you run out of room.

## Layout of every notes file
1. `## Key rules and facts` - at most 25 bullets, the most useful things to remember, each with its page.
2. `## Chapter notes` - per chapter: the argument, definitions, formulas, numbers, each strategy with entry / exit / adjustment rules, risks named.
3. `## Formulas and rules of thumb` - a table.
4. `## Strategy cards` - a table: name | structure | when the author uses it | risk (defined? needs margin?) | adjustments / exit | page.
5. `## Testable rules for SPY / SPX` - a table: rule precise enough to code | fits the no-margin rule (else the nearest defined-risk version) | matches something already tested? | data needed.
6. `## Cautions` - dated material, weak evidence, what does not carry over to daily-expiry index options.
