# Overnight search for a same-day (0DTE) strategy: what was tried and what was found

Written 26 Nov 2026 00:41 AEST, last updated 01:04 AEST. Full record with every plan and number:
`PREREG_2026-11-26_zdte-search_v1.md`. Research on past prices. Not advice.

## The short version

- **Eleven ideas were tested on real quotes, plus a screen of 24 kinds of day. One passed its pre-set rule: a same-day call bought
  the morning after a fear dip.** Everything else failed.
- The lead is a rare trade (about five mornings a year, bunched in crises). It rests on 17 real trades. It does not survive a strict
  correction for the number of ideas tried, and a check on three other stock markets did not confirm it. It is a lead for paper
  trading, not a strategy.
- The failures agree with the 73 earlier tests and with the published research: in same-day and next-day options the price
  already holds the predictable part of the move, and what is left is smaller than the bid-ask spread.
- The screen gives a plain answer to "is there another day-type like it?": no. Across 24 kinds of day, the fear dip is the only
  one where the next session's expected rise is big enough to pay for a same-day option.

## The one lead: the morning after a fear dip

**Rule.** Signal at the close: SPY's 2-day RSI (today plus yesterday) under 35 AND VIX at 30 or more. This is trigger A of
Dip-buy calls v2.0, unchanged. The next morning at 09:35, buy the same-day call nearest SPY's price; sell at 15:55.

**Why it might be real.** After a fear dip, SPY's next session (open to close) rose +43 bp on 1994-2015 (113 days), +117 bp on
2016-2023 (29 days) and +175 bp on 2024-2026 (6 days). An ordinary day is +0 to +2 bp.

**Real quotes, 2016-2023: 15 trades.**

| | Result |
|---|---|
| Average on the premium paid | +63.9% (+74% before the spread) |
| Winners | 8 of 15 |
| Typical cost of one call | $264 (0.76% of SPY) |
| Average profit a contract | +$136 |
| Without the 2 best trades | +23.4% |
| Same call on ordinary days | -6.2% |
| Sold at 12:00 instead | +41.5%, 11 of 15 winners |

Seven of the 15 lost 50% to 100% of the premium. Five made +200% to +330%. That is the whole profile: about half the trades lose
nearly everything, and a few large ones pay.

**Two more real-quote days from the 2026 chain:** -100% (30 Mar 2026) and +381% (31 Mar 2026).

**Estimate for 1994-2015 (no option quotes exist that far back):** +26% of premium, 40% winners, not clear of zero; +47% in
1994-2004, +7% in 2005-2015. The formula was checked on the 15 real trades first (it gives +60% against the real +64%).

**Checks run after it passed (all three cut against it or leave it where it was).**
- **Other stock markets (Nikkei, Hang Seng, DAX; shares only).** After their own fear dips the next session rose +3, +18 and +9 bp:
  the right sign, a tenth to a quarter of SPY's size, not clear of zero, and negative in two of the three since 2016. So this looks
  like a US feature or SPY luck, not a general property of panics. (FTSE and ASX had unusable opening prices and were left out.)
- **Is it just "any hard fall"?** No. Take the 15 fear-dip mornings out and calls bought after a 2% down day lose 20%, after a 5%
  five-day fall lose 32%, after a down day with VIX 30+ make +2%. The effect needs both parts of the signal.
- **Count of tries.** Nine pre-set ideas, one pass: luck alone gives one pass about 37% of the time. Its strict bound is below zero.

**What weakens it.**
- 17 real trades.
- The direction on those 2016-23 days was known before the options were priced (it is the fear dip we already trade).
- The long-run estimate (+26%) is less than half of the 2016-23 result.
- It trades the same days as trigger A, so it adds to that risk; it does not spread it.

**On your account.** One call cost $264 on average ($400 on the worst mornings). That is 5-8% of $5,000 for a trade that loses
most of it half the time.

## The ideas that failed

| Idea | Result after costs | Why |
|---|---|---|
| Overnight drift with a next-day in-the-money call (uptrend nights) | -$30 a contract, 2 of 12 months positive | In-the-money calls are $0.54 wide at the close; the drift is 2 bp |
| The same on nights after a weak close, at-the-money call, 2016-23 | -$12.65 a contract, 1 of 8 years positive | A next-day call loses about 10% of its price overnight; SPY's +8 bp does not cover it |
| Next-day call on the eve of CPI, payrolls, GDP, Fed | +5.6% of premium, not clear of zero | The published tilt is there (+13.8% at mid, against +2% on other days) but the spread takes most of it |
| Day calendar: short the same-day option, long the next-day one | -$2 a calendar (+$12 at mid) | Costs $14 to cross four times. Best premium-selling structure measured here, still not enough |
| Straddle before the Fed statement (13:55 -> 14:30) | -12% of premium, 0 of 8 years | Options are overpriced before the statement |
| Fading the day in the last half-hour with a same-day option | -2% (+5% at mid) | The lean against the day is real; an option bought at 15:30 loses 5% to the clock by 15:59 |
| Same-day call on Fed mornings, sold before the statement | -13% of premium, 2 of 8 years | The rise before the Fed happens overnight (+15 bp by 09:35), not in the morning (+3 bp) |
| Six day-types from the screen, as same-day calls (after a 2% fall, after a 5% five-day fall, VIX 30+ down day, weak close, 1% higher open, the same with VIX 25+) | none passes; -32% to +23% | Without the fear-dip mornings the hard-fall days lose. One near miss, see below |
| Selling puts at the open after a big fall (McMillan) | not traded: its gate failed | The opening straddle is marked down only 3 points more than usual, and puts GAINED: SPY kept falling in the first half-hour |
| Straddle or short butterfly on CPI and jobs-report mornings | -13.5% (straddle), -24% (butterfly) | SPY moves no more than on any other day after 09:35 |

**Three observations that are not leads** (each is a secondary reading; none earned paper):
- **A 1% higher open in a stressed market (prior VIX 25+):** the same-day call made +23% on 36 trades, 6 of 7 years, but is not
  clear of zero, and in shares the effect reversed in 2024-26 (-52 bp on 10 sessions). 23 Nov 2026 was such a morning.
- **The straddle after the Fed statement (14:35 to 15:55):** +15.6% on 56 Fed days of 2016-23, then -5.6% on 7 Fed days of the last year. Unconfirmed.
- **CPI mornings:** the same-day straddle lost 31% in all 6 years; the matching short butterfly keeps +21% at mid and -2% after the spread.

**Things now measured that were not known before.**
- A same-day at-the-money option pays only where the session's expected move is at least about a tenth of its usual size. The fear
  dip is at 0.15-0.59; nothing else on the list reaches it on real quotes.
- An at-the-money next-day call loses about 10% of its price overnight, on every kind of night.
- During the day session the same-day straddle loses 31% of its price (median), the next-day one 12%, the 2-day one 7%.
- Following the day into the close with options loses 12-20% a trade; fading it is break-even.
- The fear-dip gain is in the next SESSION (+117 bp), not the night (+20 bp). The pre-Fed gain is the other way round: all overnight.

## The paper record for the lead: built, checked, not started

- Rules: `PREREG_2026-11-26_forward-paper-z6_v1.md` (review after 10 forward trades: average above zero and at least 4 winners).
- The all-triggers tracker on train2 now writes every fear-signal day to `~/fwdV/out/v20_fear_signal_days.csv`.
- A recorder that pulls the real quotes for each trade morning is installed at `~/fwdQ/fwd_z6_recorder_v1.py`. A second reviewer
  found four faults in how it kept its record (none in the spending limits); all are fixed and 24 offline checks pass. It shares the
  same US$1.00 lifetime limit as the closing-quote recorder and would cost under a tenth of a cent a trade day.
- *(Superseded: started on your approval 26 Nov 07:29 AEST; see the morning update.)* It was not scheduled at first, because the first run is a new paid pull. To start it
  once by hand on train2: `cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_z6_recorder_v1.py --dry-run` (free), then the same without `--dry-run`.
- Its first day would be 23 Nov 2026, the morning after the 20 Nov signal. That morning SPY opened at 724.33 after closing at
  689.81 (+5%), so the trade began after most of the bounce; it is recorded as "direction known" and does not count.

## Morning update (26 Nov 2026, 08:00 AEST): your three approvals ("123 all approved")

**1. The Z6 paper record is running.** Dry run, then a real run (US$0.00008), then scheduled daily at 21:50 AEST (11:50 UTC) on
train2, ten minutes after the closing-quote recorder; crontab backed up to `~/fwdQ/crontab_before_z6.txt`. First row, 23 Nov 2026
(not forward: the direction was known): call bought at $4.35 (one cent wide), +29% at noon, **-30.7% at 15:55**.

**2. The small pull is done: US$0.00197 for 19 days** (own ledger `~/mm/zdte_v1/z12/spend.json`, cap US$0.10).
- *Fear mornings (Z6 rule):* 6 Aug 2024 **+24%**; 7 Apr 2025 **dropped** (every quote crossed, bid above ask, 09:36-09:38: no valid
  entry); 8 Apr 2025 **-100%**; 9 Apr 2025 **+485%** (the tariff-pause day). The rule would have downgraded Z6 if these averaged below
  zero; they average +136%, so the lead stands. All 21 real-quote trades so far: +77% a trade, 11 winners; +40% without the two largest.
  Same profile as before: half lose most of the premium, one or two huge days carry it.
- *Fed afternoon straddle:* the 15 Fed days of 2024-25 averaged **-2.6%** (5 winners). With the chain year: -3.6% on 22 days, 8 winners.
  The rule needed a positive mean and more than half winning. **Closed.** (Correction: there were 15 such Fed days, not 14.)

**3. Mid-price fills.** I can't place orders, so I did the free part: on 2022-23 quotes against the option trade prints, a limit at the
middle price **saves nothing leg by leg**. At-the-money same-day options are only 2 cents wide, so a fill at mid saves about a cent, and
the orders that don't fill are the ones where the price runs away (chasing them costs about 30 cents). The one question left is whether
a two-leg PACKAGE order fills inside the legs' quotes. That needs real orders. The plan for you, if you want it:
`PLAN_2026-11-26_mid-fill-live-test.md` (ten one-calendar tries, $100-250 at risk each, reading fixed in advance). My expectation is no.

## What I did not do, and what needs your word

- **No money, no orders, no new paid data.** All tests ran on data already on hand.
- ~~A small pull of unread days~~: done after your approval (see the morning update).
- **The sealed SPX sample (625 days, last hour only) was not opened.** No last-hour idea earned it.
- **Fills near the middle price** are the one thing no backtest here can show. Three structures are positive at mid and negative
  after the spread (the day calendar, the CPI-morning butterfly, the news-eve call). Only real one-contract orders could tell, and
  that is your decision, not mine.

## What I recommend

1. ~~Start the paper record~~: running since 26 Nov 07:29 AEST (daily at 21:50 AEST).
2. Do not trade it with money until it has forward trades of its own. The other-markets check lowered my confidence in it.
3. Treat the search for an everyday 0DTE edge as answered for market-order trading: about 85 tests on our data, and the published
   research, say the price is fair and the spread is the house's.
