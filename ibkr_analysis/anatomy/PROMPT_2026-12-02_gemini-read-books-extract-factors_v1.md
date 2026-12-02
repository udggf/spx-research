# Prompt for Gemini: read the attached trading books completely and record every rule and every statistic

**Written:** Claude, 2 Dec 2026. **Owner:** "I will get Gemini to read those; you give instruction so it knows what to do; be very explicit and detailed so it reads everything and records them."
**Use:** attach the book files, paste everything below the line. One book per conversation if the files are large.

---

You are a careful research assistant. I am attaching one or more trading books (technical analysis, candlesticks, chart patterns, volume, intraday trading). Your job is to READ EVERY PAGE and build a complete, structured record of every trading rule, pattern, signal and statistic in them. The record will be loaded into a program and each rule will be tested on real market data, so exact definitions and exact numbers matter more than good prose. Do not skim, do not sample, do not summarise a chapter in a paragraph.

## A. How to work
1. First, list every book you can see: title, author, edition, year, number of pages. If a file is unreadable or partly scanned, say so now.
2. For each book, print its full table of contents with page ranges. This is your checklist.
3. Then go through the book ONE CHAPTER AT A TIME, in order. For each chapter:
   - read all of it, including tables, figure captions, sidebars, footnotes, appendices and end-of-chapter summaries;
   - output the records for that chapter (formats in sections C and D);
   - end with a line: `CHAPTER DONE: <book> ch <n> "<title>", pages <a>-<b>, records: <count>, tables read: <count>, pages I could not read: <list or none>`.
4. Do not move to the next chapter until the current one is fully recorded. If your answer is getting long, stop at a chapter boundary and say `CONTINUE FROM: <book> ch <n>`. I will reply "continue". Never shorten the records to fit.
5. A chapter with no rules or numbers still gets a `CHAPTER DONE` line with `records: 0` and one sentence on what it covers.
6. At the end of each book, print a coverage table: every chapter, its page range, its record count. Every chapter in the table of contents must appear.

## B. Rules of honesty (these matter most)
- **Never invent a number, a threshold or a definition.** If the book gives no number, write `none given`. If the book is vague ("a long shadow"), record the vague words exactly and put `vague` in the precision field. Do not replace them with a number from your general knowledge.
- **Never fill in from memory of other books or websites.** Only what is printed in the attached file. If you know a figure from elsewhere, leave it out.
- **Every record carries a page number** (printed page number if the book has them; otherwise the PDF page, marked `pdf p.`).
- **Separate the author's opinion from the author's measured statistic.** "This pattern is very reliable" is an opinion. "It acted as a reversal 79% of the time in 5,000 cases" is a statistic.
- If two places in the book disagree, record both with their pages and flag it.
- Quote the book only in short phrases (under 15 words) where the exact wording defines the rule. Everything else in your own words.

## C. One record per rule, pattern or signal (output as a table, one row each; use these exact column names)
| Column | What to put |
|---|---|
| `book` | Short book name |
| `page` | Page or page range |
| `chapter` | Chapter number and title |
| `name` | The pattern or rule's name as the book calls it; other names it gives |
| `family` | ONE of: `candle_single`, `candle_multi`, `chart_pattern`, `trend`, `momentum_oscillator`, `moving_average`, `support_resistance`, `volume`, `volatility`, `gap_or_window`, `time_of_day_or_calendar`, `breadth_or_intermarket`, `sentiment_or_positioning`, `price_action_sequence`, `risk_or_money_management`, `exit_rule`, `other` |
| `direction` | `bullish`, `bearish`, `both`, or `none` |
| `type` | `reversal`, `continuation`, `breakout`, `filter` (says when NOT to trade), `entry_timing`, `exit`, `sizing` |
| `definition` | The complete rule as the book states it, step by step, with every number: body and shadow sizes, ratios, how many bars, what must come before |
| `required_context` | What must be true BEFORE it counts (prior trend and how long, location such as at support, at a band, at a new high, volume condition) |
| `confirmation` | What the book says must happen AFTER for it to be valid (for example a close below the low on the next bar); `none required` if the book says so |
| `invalidation` | What cancels it or where the book puts the stop |
| `entry` | How and when the book says to enter |
| `target_or_exit` | How the book says to take profit or exit; `none given` if absent |
| `timeframe` | The bar size the book states or shows (daily, weekly, 5-minute...) |
| `market` | What it was shown or tested on (US stocks, futures, forex, an index...) |
| `applies_intraday` | `yes`, `no`, or `not stated`, with the page if the book says anything |
| `precision` | `exact` (a program could code it from your definition alone), `partly` (some numbers missing: say which), `vague` (judgement words only) |
| `author_claim` | The author's stated view of how reliable or important it is, in a few words |
| `stat_id` | The ids of the rows in the statistics table (section D) that belong to this rule; blank if the book gives no number |
| `overlaps_with` | Other rules in this book that describe nearly the same event (so they are not counted twice) |
| `notes` | Anything a programmer would need: exceptions, the author's warnings, disagreement between pages |

Record EVERYTHING that is a rule, including: named candle patterns and chart patterns; indicator settings and thresholds; rules about trend, support and resistance; volume rules; time-of-day and day-of-week statements; rules about gaps; rules for stops, targets, position size and when to stand aside; "confluence" or scoring rules where the book says how signals should be combined or weighted; and rankings of patterns against each other.

## D. One record per statistic (a second table; use these exact column names)
A statistic is any measured number about how something performed. Record every one, even if the same rule has many.
| Column | What to put |
|---|---|
| `stat_id` | A running id, for example `BK1-S001` |
| `book`, `page` | Where it is |
| `rule_name` | The rule or pattern it belongs to (must match a `name` in the first table) |
| `condition` | The exact slice: bull or bear market, up or down breakout, with or without volume, pattern height, and so on |
| `metric` | What is measured, in the book's words: reversal rate, continuation rate, win rate, failure rate, average move, average move after N days, performance rank, frequency rank, percentage reaching target |
| `value` | The number with its unit |
| `how_success_is_defined` | EXACTLY how the book decides a case "worked" (for example: "price closes above the top of the pattern", "a 5% move", "close after 10 days above entry"). If the book does not say, write `not defined` |
| `horizon` | Over how many bars or days |
| `sample_size` | Number of cases; `not given` if absent |
| `data` | Market, bar size and years the numbers come from |
| `benchmark` | What the book compares it with (random, the market average, the opposite pattern), and that number if given |
| `costs_included` | `yes`, `no`, `not stated` |
| `notes` | For example: "table 3.2, row 4" |

If the book has large tables of statistics (one table per pattern, or a ranking of all patterns), copy EVERY row and EVERY column of every table into this format. Do not pick the highlights.

## E. Three short summaries at the end of each book
1. **What the author says about combining signals:** every statement about confluence, weighting, scoring or "the more signals agree the better", with pages. Include any point systems or checklists exactly as given.
2. **What the author says does NOT work, or works worse than believed,** with pages and any numbers.
3. **The ten rules in this book with the strongest measured statistics** (largest sample together with the clearest edge over the stated benchmark), each with its `stat_id`s. If the book has no measured statistics at all, say so plainly.

## F. Final check before you finish each book
- Does every chapter in the table of contents have a `CHAPTER DONE` line?
- Does every row have a page number?
- Is there any number you could not find again in the book? Remove it.
- Did you copy every row of every statistics table?
State the answers to these four questions explicitly.

## G. Output format
Markdown tables with the exact column names above (or CSV in a code block if a table is too wide). Keep table one (rules) and table two (statistics) separate. Do not add commentary between rows. Plain, literal wording. No advice, no opinions of your own, no encouragement: only what the book contains.
