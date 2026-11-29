---
name: augen-expiration-trading
description: Jeff Augen's "Trading Options at Expiration" (2009) - how option prices behave in the last two days before expiry (implied volatility collapse, pinning to strikes, overnight and weekend time decay, bid-ask behaviour near the close) and his straddle, short-straddle and call-ratio trades. Load for questions about expiration-day or evening-before-expiry option behaviour, pinning, overnight decay, same-day or next-day SPY / SPX ideas taken from Augen, or when planning a test of one of his trades.
---

# Augen: Trading Options at Expiration (2009)

## What it is and how far to trust it
A short book on the Thursday and Friday of monthly expiration week, on single stocks, 2007-2008.
Its stock-behaviour statistics are systematic (15 to 392 stocks, 12-14 expirations) and modest.
Its trade results are hand-picked single days, priced at last-trade prints, with no spread, commission or margin cost.
Treat every trade as an idea, not a result. Most of them are naked shorts, which this account cannot hold.

## Core mechanisms
These are the author's findings, claims and rules, not results of ours. The sample behind each is in "Hard numbers"; what we
have measured is in "What our own tests say".
- **IV collapse on the last day (p.15-24).** Old monthly options expired Saturday 23:59, so the market had to push implied
  volatility (IV) to near zero by Friday 16:00. Shape on one GS day: flat to 11:00, quick drop, flat 11:00-14:00, steep fall
  to the close (p.17-21). The same option shows 16% IV on the Saturday clock and 74% on a Friday-16:00 clock (p.23), so much of
  the "collapse" is the clock. Same-day SPY / SPX options end at the close: do not expect it there (my view).
- **Overnight decay (p.41-45).** Share of remaining time lost: 32.8% over the weekend before expiry week, 31.3% on the last
  Thursday night. He says the market offsets it by marking IV down into each close (Table 1.8, p.44, a model) and restoring
  it after the open.
  Afternoons: bids drop, spreads widen, asks hold (p.43, 105).
- **Pinning (p.26-41, 57).** Heavily traded stocks close near a strike more often on expiry Friday. It is confined to
  high-open-interest names; optionable stocks as a group do not show it (p.30, 35). Expiry day does not raise the number of
  strike crossings (p.36). Positions opened early in the week rarely survive (p.32-34). "False pins" break (p.64-65).
- **Timing (p.21, 81, 132).** His rule: long premium only in the midday window, after IV settles. Short premium late, after
  the stock settles on a strike (his shorts are naked: outside the owner's rules). Nothing long at the open or in the last hour.
- **Stock filter (p.61-63).** Minutes far (over $1) from a strike divided by minutes containing a strike cross. High = long
  straddle type (AAPL 19.4). Low = pinner, short type (GOOG 5.5).

## Strategy cards
| Card | Structure and timing | Allowed here? | Evidence | Page |
|---|---|---|---|---|
| S1 Overnight call ratio | Long 1 / short 3 calls one strike up, both OTM, Thursday close to Friday open | No (naked). Twin: OTM call butterfly | 1 model example, 4 AAPL dates | p.46-48, 89-96 |
| S2 Thursday short straddle / strangle | Sell at Thursday's open, buy back at the close | No. Twin: iron butterfly / condor | 4 AAPL Thursdays | p.107-115 |
| S3 Thursday call ratio | 1:3, long just above the stock, 09:30 to close | No. Twin: call butterfly | GOOG +226%, AAPL +42%, one day each | p.116-125 |
| S4 Ratio / short strangle overnight | S3 or a naked strangle carried to Friday open | No. Twin: iron condor | One GOOG night; he calls it risky | p.126-131 |
| S5 Midday long straddle at a strike | Buy when the stock crosses a strike and call = put, 10:30-14:00; target over 50% | Yes | About 8 winning days, 2 losers shown | p.50-51, 72-83, 132-136 |
| S6 Late resting straddle bid | Very low limit on the straddle at the strike the stock sits on, last 15 min | Yes | 1 trade | p.135 |
| S7 Late short straddle on a settled strike | Sell after 14:00 once the stock has crossed, fallen back and steadied | No. Twin: iron butterfly | 2 MA days | p.77-81, 137 |
| S8 Expiry Friday call ratio | 1:3 on the last day, also once a pin is clear | No. Twin: call butterfly | 6 single days | p.77-87, 139-140 |
| S9 Strike-behaviour filter | Far-minutes / cross-minutes ratio; daily range % | n/a | 5 stocks, 12 expiries | p.61-65, 72-73 |
| S10 Earnings before expiry | Long straddle or wide strangle | Yes | He finds it usually loses | p.96-101 |
| S11 Short ATM vs long-dated longs | Mentioned only | Calendar yes; ratio no | None | p.26, 141 |

Rules attached to the cards: close overnight winners at the open (p.95); stop a winning short quickly when it turns (p.113);
in the last minutes a $0.50 move can double the buy-back cost (p.78); ratio returns are quoted on the net debit and ignore
margin (p.11-12); hedged structures beat pure shorts (p.140-141).

## Hard numbers
| Claim | Value | Page | Sample |
|---|---|---|---|
| Time lost, weekend before expiry week / last Thursday night | 32.8% / 31.3% | p.41 | Arithmetic, Saturday clock |
| Close IV that offsets the night (50% IV model) | Fri 41.0, Mon 46.5, Tue 45.6, Wed 44.2, Thu 41.5 | p.44 | Model |
| ATM options at Friday's open | "nearly one-third" cheaper | p.43 | None given; his own model implies about 17% |
| GS IV, Friday open / close / Monday open | 39.2% / 34.4% / 42.4% | p.45 | 1 option |
| GOOG ATM IV, earnings expiry | 107% Thu close, 42% open, 16% at 14:30, 0.8% close | p.24 | 1 day |
| Close within $0.20 of a strike, expiry vs mid-month | 13.8% vs 7.6% (15 stocks); 18.6% vs 7.1% (5); 9.2% vs 7.7% (392) | p.57 | 14 expiries 2007-08 |
| Random baseline, $5 strikes | 8% | p.34-35 | Arithmetic |
| AAPL strike crosses by time, expiry days | 38% before 12:00, 76% before 14:00, 10.9% last hour | p.72-73 | 147 crosses |
| Far / cross ratio | AAPL 19.4, MA 10.1, GS 10.0, RIMM 8.75, GOOG 5.5 | p.61-62 | 12 expiries |
| Close-to-open move, expiry eve, no earnings | about 0.7%-1.2% | p.89 | 5 stocks |
| ATM volume before a drop | +500% about 10 min ahead | p.113-115 | 1 event |
| Returns claimed | 40% to 300% a trade | p.14 | Hand-picked |

## What our own tests say
- **Evening before expiry (S1 / S4 family), tested 25 Nov 2026.** Short $2 iron butterfly on SPY next-day options, sold 15:55,
  bought back 09:35, 244 nights Nov 2025-Oct 2026. At mid prices +$0.51 a butterfly (not different from zero). With the spread
  crossed and $5.60 fees: -$13.21, 11% winners, negative in both halves and in 12 of 12 months. The at-the-money straddle was a
  median 10% cheaper next morning, not "one third". Plan filed before the result:
  `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-25_augen-overnight-fly_v1.md`. One year, SPY not SPX, not a fresh sample.
- **S5 / S6 (buying same-day straddles or butterflies):** loses at every hour of the day on real SPY quotes, 2016-2023.
- **S2 / S7 as a defined-risk iron butterfly, same day:** negative to break-even after the spread; the late-day version failed
  on SPX quotes. Only the "settled on a new strike" filter is untested.
- **Pinning by dealer hedging:** our dealer-gamma regimes showed no usable effect on same-day options.
- **Not yet measured:** the daytime markdown of next-day options (sell in the morning, buy back at the close: rule E-T1); the
  strike-cross and "crosser day" conditions (E-T3, E-T4); the volume-spike warning (E-T10).
- For context: the only thing working on paper here is buying SPY calls on multi-day dips. It does not come from this book.

## How to use this skill
1. Answer from `references/notes.md`. Give the printed page for every rule and number.
2. Say how strong the evidence is each time: systematic count, one chart, one trade, or model price.
3. Never present a book claim as proven. If one of our tests covers it, give that result next to it. If none does, say "untested".
4. Any naked short or uncovered ratio must be turned into its defined-risk twin before it is discussed as a trade for this
   account (no margin, about US$5,000, long options and defined-risk spreads only).
5. Anything new gets a written test plan first (trade fixed, fills at bid / ask, pass rule set before the result), in the style
   of the PREREG file above. The reference notes list ten coded rules (E-T1 to E-T10) with the data each needs.
6. The notes flag items that do not reconcile (Table 1.8 value column, the "one third", a +226% vs +209% figure, a gap-down
   loss). Do not quote those numbers as the book's without the caveat.
7. Research only. Nothing here is trading advice.

## Reference
`references/notes.md`: key rules, topic and strategy notes with every example, formulas, hard numbers, strategy cards, testable
rules, cautions. The book itself was not re-read to build this skill; the notes are the source.
