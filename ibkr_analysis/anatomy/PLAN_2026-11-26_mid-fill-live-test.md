# Plan: do package orders at the middle price fill? (owner places the orders; Claude only records)

Written 26 Nov 2026 08:00 AEST after the owner approved item 3 ("123 all approved"). Research, not advice.
**Claude does not place orders or connect to a brokerage.** Every order below is the owner's to place, or not.

## What is already known (free data, `PREREG_2026-11-26_zdte-search_v1.md`, section Z13)
- Leg by leg, a limit at the middle price saves nothing. At-the-money same-day SPY options are only 2 cents wide; the orders that
  don't fill are the ones where the price runs away, and crossing late costs more than the fills save (2022-23, 20,615 cases).
- What the data cannot show: a two-leg order sent as ONE package (a "combo" or "spread" order), which market makers sometimes
  fill inside the legs' own quotes. That is the only open question, so it is the only thing this plan tests.
- **My expectation: probably no.** Run it only if ten small fills are worth knowing the answer.

## The test: the day calendar as one package (the structure with the largest gap: +$12 at mid, -$2 crossed)
- **When:** any normal trading day, not a Fed, CPI or jobs-report day. At most one a day. **Ten tries, then stop and read.**
- **10:00 New York (01:00 AEST the next day from early November to mid-March; midnight AEST the rest of the year):** find SPY's price; strike K = the $1 strike nearest it.
- **Entry order:** one combo, BUY 1 SPY call expiring the NEXT trading day at K, SELL 1 SPY call expiring TODAY at K.
  Limit = the combo's displayed middle price. Good for 3 minutes. **If it does not fill by 10:03, cancel and do nothing**
  (that try is recorded as "no fill"; do not chase).
- **Exit, only if filled:** at 15:55, one combo to close (SELL the next-day call, BUY back the same-day call) at the combo's middle
  price, good for 2 minutes. **If not filled by 15:57, close at the market: the same-day leg must not be left open into the close.**
- **Money at risk:** the debit, typically $100-250 a calendar, plus about $2.60 of commission a round trip (4 legs). The worst case is
  losing most of the debit on a big trend day. One calendar only, never more.

## What to write down for each try (a line in a text file or a message to me is enough)
Date; strike; at 10:00 the combo's bid / ask as shown; filled yes / no and the fill price; at 15:55 the combo's bid / ask; exit fill
price and whether it filled at mid or was closed at the market; commission charged.

## How it will be read (fixed now)
- **Fill rate at mid** on entry (out of 10) and on exit (out of the filled ones).
- **Saving against crossing**, per filled package: (combo ask at entry - fill) + (exit fill - combo bid at exit).
- **Worth pursuing** only if at least 6 of 10 entries fill AND the average saving is at least $6 a calendar (half of the $14 the
  full crossing costs on this structure). Otherwise the answer is no, and the mid-price question is closed for good.
- Profit or loss on the ten calendars is NOT the test (ten trades say nothing about that); only the fills are.

## Not in this plan, on purpose
- The CPI-morning butterfly (only about one CPI day a month; it would take most of a year).
- The news-eve call (a single leg, which Z13 already answers: no saving).
