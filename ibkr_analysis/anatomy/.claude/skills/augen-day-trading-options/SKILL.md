---
name: augen-day-trading-options
description: Jeff Augen's "Day Trading Options" (2010) - minute-level market efficiency tests, intraday versus overnight volatility, the open-to-close strangle, call ratio backspreads, price-spike (standard deviation) charts, weekday effects, pre-weekend option markdown and scheduled-news trades. Load for questions about intraday option mispricing, session volatility formulas, spike charts, weekend or holiday decay, event-day option behaviour, or when planning a test of one of Augen's day trades on SPY / SPX.
---

# Augen: Day Trading Options (2010)

## What it is and how far to trust it
A book arguing that chart patterns are dead at the minute level and that a private trader should trade option-price
distortions instead. Data is almost all April 2008 to June 2009, the banking crisis.
The minute-level efficiency tests (Ch 1-2) are large and sound. The option trades (Ch 3-5) rest on two hand-picked stocks,
Black-Scholes prices rather than quotes, six charts read by eye and two single-day examples.
His core "options are cheap intraday" claim counts only the days that moved. Treat the trades as ideas, not results.

## Core mechanisms
These are the author's findings and claims, not results of ours. The sample behind each is in "Hard numbers"; what we have
measured is in "What our own tests say".
- **Minutes are efficient (p.26-33, 46-66).** After a big one-minute move the next minute does not continue. SPY repeats
  direction 44%-50% of the time (p.28-29); AAPL reverses 51%-53% after two same-way minutes (p.51-53); a 20-minute breakout
  continues 43% (p.56-57); a big down minute bounces 63%-67% but for $0.11-0.15 (p.58). He says none is tradable by the public.
- **Noise looks like skill (p.67-73).** Moving-average rules made +24% and +30% on random-number charts.
- **Session volatility (p.93-98).** Intraday vol = SD of 20 open-to-close log changes x 30.50; overnight = SD of 20
  close-to-open changes x 18.59; daily = x 15.87. Intraday is usually 3-5 times overnight, while options follow close-to-close.
  His conclusion: options are cheap by day, dear by night. My check: per day, Autozone's intraday move (2.11%) about equals
  what its 32% IV priced (2.02%), so the gap is mostly his annualising.
- **Spike score (p.100, 137-146).** Bar change / (SD of the previous 20 log changes x price). Sample SD; the bar scored is
  never in its own window. Against IV: 1 SD for an m-minute bar = IV / sqrt(252 x 24 x 60 / m) x price (p.139-141); this 24-hour
  clock inflates spikes 1.92 times (my check).
- **Spike shapes (Ch 4).** Shrinking spikes with the trend = tiring; widening funnel = instability; big opposite pair after
  calm = end or start of a move; reversal spike after shrinking counter-spikes. Timing only: no direction, no size (his words).
- **Calendar gaps (p.7-8, 158-163).** He says that before a weekend, and most before a long weekend near expiry, the market
  cuts option prices through the last trading day and restores them on Monday (one RIMM day shown; untested here).
  Friday-afternoon IV already holds most of the weekend decay (p.7).
- **Scheduled news (p.159-167).** He says IV rises into a report and falls after, and that the first reaction often reverses
  (one OIH day, entry picked with hindsight).
- **Large moves do not depend on the volatility level (p.127-128).** About 17-19 moves over 2 SD per stock per year at every
  level, 1,771 stocks.

## Strategy cards
| Card | Structure and timing | Allowed here? | Evidence | Page |
|---|---|---|---|---|
| Intraday long strangle (core) | Delta-neutral strangle, strikes one apart, about 15 days left; buy 9:30, sell 16:00; never over a weekend | Yes | 2 stocks, model prices, winning days only | p.106-112 |
| Two-day strangle | Same, 9:30 day 1 to 16:00 day 2; 2-day SD = 1-day x 1.414 | Yes | Same flaw | p.112-116 |
| Call ratio backspread | Short 1 near call, long 2 farther, small credit; 9:30 day 1 to 16:00 day 2; close at a profit and restart | Yes with a spread account; worst case at the long strike at expiry | One ISRG setup, model | p.117-125 |
| Calendar on an IV rift | Short near expiry, long next, same strike, when one expiry's IV is low | Yes (debit) | One SPY surface, no P&L | p.86-87 |
| Pre-long-weekend call ratio | Long 1 / short 2 calls, morning to afternoon of the last day before the break | No (naked call). Twin: call butterfly, iron butterfly / condor | RIMM, 1 day, +80% | p.7-8, 158-163 |
| Weekend news straddle | Buy ATM straddle at Friday's close before a weekend event | Yes | DIA, 1 trade, +12.7% at best | p.5-7 |
| Spike-chart timing A-E | Use the four shapes to enter, exit or leg | Long legs yes; his short puts no (twin: bull put spread) | 6 charts by eye | p.143-155 |
| Report fade | After the first post-report spike reverses, sell calls or buy puts; exit on the spike chart | Long put / bear call spread only | OIH, 1 day, hindsight entry | p.159-167 |
| 3:1 put ratio on crisis skew | Short 3 far puts, long 1 nearer | No (naked) | He shows it fails in crash months | p.15-23 |
| Minute breakout / bounce / minute-3 reversal | Underlying signals | No as written (stock trades); not option trades | He rejects them as too small | p.46-66 |
| Weekday filter | Friday calmest; Tuesday most "intraday" | n/a | 1 year, AAPL and SPY | p.99-105 |

Rules attached: strangles over straddles (p.108); down moves pay a long strangle more than up moves (p.116-117); selling half
to recover cost has no evidence behind it (p.126); check short interest before fading a report (p.166-167).

## Hard numbers
| Claim | Value | Page | Sample |
|---|---|---|---|
| SPY next minute repeats direction | 44%-50% | p.28-29 | 102,272 min, 2008-09 |
| AAPL third-minute reversal | 51%-53% | p.51-53 | 98,085 min |
| Next minute after a 20-min-high break | continues 42.8% | p.56-57 | 3,527 cases |
| Next minute up after a 0.5% / 0.6% break of the low | 64.7% / 67.0%; bounce $0.11-0.15 | p.58 | n 170 / 100 |
| Next tick repeats direction | 34.4% | p.64-66 | 60,000 ticks, 1 afternoon |
| Annualising factors | 15.87 daily / 30.50 intraday / 18.59 overnight | p.94-95 | Arithmetic |
| Intraday / overnight vol ratio | 1.2 to 7.5; most 3-5 | p.98 | 15 stocks, 1 date |
| SPY 24-hour move vs 6.5-hour move | 1.2 times | p.105-106 | 1 year |
| Strangle gain on a 2 SD day (model) | +33% PNRA, +20-24% ISRG | p.111 | Black-Scholes |
| His headline | 66 trades a year, +28% average | p.112 | Winning days only |
| Backspread (model) | +7.9% at 2 SD up, -0.7% worst over 2 days | p.123 | 1 setup |
| Moves over 2 SD per stock per year | about 17-19 at every vol level | p.127-128 | 1,771 stocks |
| 2-minute moves over 3 SD vs IV | 10.8% vs 0.3% | p.141-142 | 1 day; inflated 1.9x |
| Final weekend share of remaining time | 33% (39% on the trading clock) | p.158 | Arithmetic |
| RIMM IV before Easter 2009 | 65% open to 50% close | p.161 | 1 day |

## What our own tests say
- **"Cheap by day" on same-day options:** buying 0DTE straddles or butterflies loses at every hour (SPY quotes 2016-2023).
  The claim is answered for same-day options. His own trade (about 15 days left) and the next-day and 2-day forms (rules
  D-T2, D-T3) are untested.
- **"Dear by night", tested 25 Nov 2026:** short $2 iron butterfly on SPY next-day options, sold 15:55, bought back 09:35, 244
  nights Nov 2025-Oct 2026. +$0.51 a butterfly at mid (not different from zero); -$13.21 with the spread crossed and $5.60
  fees; 11% winners; negative in both halves and in 12 of 12 months. The at-the-money straddle was a median 10% cheaper next
  morning. Plan: `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-25_augen-overnight-fly_v1.md`. One year, SPY not SPX.
- **Minute signals and spike-type reversals:** Bollinger + RSI reversals, a MACD + KDJ rule, opening-range breaks, late-day
  momentum and minute-data direction models showed no usable edge on same-day options. This agrees with his own Ch 2.
- **Defined-risk versions:** narrow debit spreads on same-day signals did worse than the single option (two extra crossings).
- **Not yet measured:** the pre-weekend daytime markdown as a defined-risk short (D-T4), IV drift by weekday (D-T5), the
  spike "instability" trigger (D-T8), adjacent-expiry calendars (D-T13), FOMC-day fades (D-T11), backspreads (D-T12).
- For context: the only thing working on paper here is buying SPY calls on multi-day dips. It does not come from this book.

## How to use this skill
1. Answer from `references/notes.md`. Give the printed page for every rule and number.
2. For formulas, use the step list in the notes (heading: His standard-deviation ("price spike") method, exact enough to
   recode) and keep his choices (20
   changes, sample SD, close-to-close SD for all three kinds of move) unless the question asks otherwise. Say when a figure
   depends on his 24-hour clock.
3. Say how strong the evidence is each time: large minute sample, one crisis year, model price, one chart, one trade.
4. Never present a book claim as proven. Put our test result beside it where one exists; otherwise say "untested".
5. Turn any naked short into its defined-risk twin before discussing it as a trade for this account (no margin, about
   US$5,000, long options and defined-risk spreads only).
6. Anything new gets a written test plan first (trade fixed, fills at bid / ask, pass rule set before the result). The notes
   list sixteen coded rules (D-T1 to D-T16) with data needs and a suggested order. Spike signals pass a screen on SPY bars
   (AUC 0.60) before any option quotes are touched.
7. The notes flag items that do not reconcile (the "66 trades" count, backspread capital, "2.3 an hour", mixed weekend
   clocks). Do not quote those without the caveat.
8. Research only. Nothing here is trading advice.

## Reference
`references/notes.md`: key rules, chapter notes with every strategy and example, the spike and session-volatility method,
hard numbers, strategy cards, testable rules, cautions. The book was not re-read to build this skill; the notes are the
source. Scan file p096 (probably printed p.81) was missing.
