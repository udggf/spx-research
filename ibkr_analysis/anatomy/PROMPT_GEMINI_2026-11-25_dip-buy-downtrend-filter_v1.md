# Brief for Gemini: why our downtrend filters failed on the SPY dip-buy, and what to try next (25 Nov 2026)

## 1. What we are doing
We research SPY trading rules for the owner. Everything here is research on past data; nothing is traded from this work.
The owner trades SPY options and is fine holding a trade for a few days.

The strategy is a **daily dip-buy**. Its versions, which are the only names to use in your report:
- **v1.0 (book rule):** buy at the close when the 2-day RSI (Wilder, alpha 1/2) of today plus yesterday is below 35 and the
  close is above the 200-day simple average. Sell at the first later close above the 5-day simple average. One position at a
  time, no buy on an exit day. $0.009 a share round trip. Signals on dividend-adjusted closes.
- **v1.1 (current best):** v1.0, but skip a signal day whose close broke two or more of the EMA 20 / 60 / 120 / 250 at once
  (previous close above the EMA, today's close below it).
- **v1.2 (candidate, not adopted):** v1.1, but also skip a signal if an EMA20 or EMA60 *rejection* happened on the signal day or
  any of the 5 trading days before. A rejection = previous close below the EMA, today's high reached it, today's body (open and
  close) stayed at or below it.

The owner's view, which is the goal of this brief: **"dip buying means buy dip, not when it's a continuation downtrend."**
We want a rule that tells a dip in an uptrend apart from a downtrend that is continuing, without cutting the strategy's profit.
**The owner does not want profit cut to buy a lower drawdown.**

## 2. v1.1 in numbers (SPY 1994 - 20 Nov 2026, buy and sell at the close)
- 266 trades: 201 winners (average +1.17%, total +234%) and 65 losers (average -1.23%, total -80%).
- CAGR +4.52% while in the market only part of the time, largest drop 14.4%, Sharpe 0.72.
- **Edge a year** = the sum over trades of (trade return - days held x SPY's trailing 252-day mean daily return), x 100 / years.
  It measures profit beyond what simply holding SPY would have made on those days.
- Edge a year by period:

  | Period | Edge a year | Trades | Losers |
  |---|---|---|---|
  | P1 1994-2007 | +3.96 | 115 | 24 |
  | P2 2008-2015 | +1.56 | 56 | 16 |
  | P3 2016-2023 | +1.94 | 67 | 19 |
  | P4 2024 - 20 Nov 2026 | +6.20 | 28 | 6 |
  | 2020-now | +4.47 | 62 | 16 |

**The arithmetic that kills most filters:** there are three winners for every loser, and a winner earns about as much as a
loser loses. To help, a filter has to skip roughly three losers for every winner it skips. Most filters skip winners and losers
in about the same ratio as they occur.

## 3. What failed and why (all tested 24-25 Nov; details in `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`)
The common reason: **a 2-day-RSI dip IS a short-term downtrend by construction.** On almost every signal day:
- EMA8 is falling, the MACD histogram is falling and the close is under the EMA20;
- -DI is above +DI, and the candle is red.

So any filter built from "bearish" readings on the signal day blocks most of the strategy, winners included.

| Attempt | What it did | Result |
|---|---|---|
| Long-term trend gates (Part J): 200-day rising, 50 > 200, 12-month return > 0, skip after a 5% fall in 5 days | All ten worst trades were bought in a full long-term uptrend | Never fired on the losers; lower profit |
| Crash gauges (Part K): VIX level / spikes, VIX term structure, realised vol | VIX / VIX3M closest | None useful |
| Drawdown stops (Parts H, I): ATR stops, time stops, trailing | Lower drawdown | Always cost profit |
| Exit on a close through an EMA (Parts M, S, X) | Sells at the low before the bounce | Costs money. Only "hold through a break, sell on a rejection at the broken EMA or when a second EMA is lost" is about profit-neutral |
| Momentum gates (Part X): EMA8 > EMA20, MACD > 0, MACD histogram rising | Histogram rising: 1 trade in 33 years | Lower profit in every period |
| Wait for a green candle or a KDJ hook (Part X) | Turns some losers into wins | Buys winners later and higher; lower profit. The KDJ wait gives the lowest drawdown, but about a third less profit |
| Elder's Impulse system (Part U) | Censors entries | Lower profit |
| **Three-layer regime module (Part Z)** | Warning score 0-4 + confirmed-downtrend flag + entry gate + early exits | See below |

**Part Z, the latest, in detail** (`regime_module_v1.py`, `optB_partZ_regime_ab_v1.py`). The module:
- **Warning score:** one point each for
  - EMA8 rolling over (falling and below or within 0.25% above EMA20);
  - MACD histogram falling two days in a row, or a bearish divergence;
  - a red candle closing below the EMA20 / 60 on volume over 1.2 x its 20-day average;
  - ATR14 above its 20-day average with the close under the EMA20.
- **Downtrend confirmed** when either:
  - the close is above fewer than 3 of the EMAs 8 / 20 / 60 / 120 / 250, with EMA8 < EMA20;
  - or (MACD DIF < 0 and histogram < 0) or (ADX > 20 and -DI > +DI).
- **Entry:** blocked if confirmed or warning >= 2; otherwise wait up to 5 days for a green candle plus a KDJ hook.
- **Exit:** a close under the EMA120, warning >= 3, or a 1.5 x ATR stop.

Result:

| Line | CAGR | Largest drop | Sharpe |
|---|---|---|---|
| v1.1 | +4.52% | 14.4% | 0.72 |
| v1.1 + module | +0.78% | 3.9% | 0.56 |

- The module blocked **78% of v1.1 signal days**; "downtrend confirmed" is true on 34% of all days since 1994.
- Winners dropped against losers avoided:

  | Period | Winners dropped | Profit given up | Losers avoided | Loss saved |
  |---|---|---|---|---|
  | 1994-2007 | 60 of 91 | +68.9% | 23 of 24 | 27.6% |
  | 2008-2015 | 19 of 40 | +23.0% | 13 of 16 | 23.3% |
  | 2016-2023 | 27 of 48 | +33.0% | 16 of 19 | 24.8% |
  | 2024-2026 | 14 of 22 | +18.1% | 4 of 6 | 2.1% |

- It did block the Jan 2022 loser; its warning was at 2 on 13 Jan and 3 on 14 Jan. But a threshold of 3 instead of 2 changed almost nothing.

**What has worked so far:**
- v1.1's two-EMA-break skip: it skipped Jul 2011 (-10.2%), Feb 2020 and May 2012 on the book rule.
- v1.2's rejection skip: better than v1.1 in 2008-2023 and since 2020 (CAGR +6.66% vs +6.47%), slightly worse in 1994-2007 and
  2024-26, and the worst trade is never worse. It skipped 58 trades: 20 losers (-28.2%) but also 38 winners (+36.6%).

Both work for the same reason. They do not ask "is it bearish?" but **"did the market already fail at a level?"** That is a
structural fact that ordinary dips do not have.

## 4. The cases we fail on
**v1.1's 15 worst trades since 1994** (signal day = buy day, sold at the first close above the 5-day average):

| Signal | Exit | Return | Note |
|---|---|---|---|
| 2011-07-28 | 2011-08-11 | -9.91% | Aug 2011 US downgrade crash; the book rule's 27 Jul signal was skipped by v1.1, the next one bought |
| 2007-02-26 | 2007-03-06 | -3.77% | 27 Feb 2007 China shock, the day after the buy |
| 2012-05-07 | 2012-05-21 | -3.75% | Slow grind lower in May 2012 |
| 2018-02-02 | 2018-02-12 | -3.67% | Volmageddon (5 Feb 2018) |
| 2022-01-18 | 2022-01-28 | -3.19% | First leg of the 2022 bear market |
| 2018-03-20 | 2018-03-29 | -2.88% | Retest after Feb 2018 |
| 2007-07-25 | 2007-08-02 | -2.65% | Start of the 2007 credit crisis |
| 2023-09-20 | 2023-10-02 | -2.59% | Aug-Oct 2023 grind lower |
| 2018-10-05 | 2018-10-16 | -2.58% | Start of the Q4 2018 fall |
| 1994-03-25 | 1994-04-05 | -2.47% | 1994 bond rout |
| 2006-05-12 | 2006-05-24 | -2.38% | May 2006 sell-off |
| 2023-02-17 | 2023-03-02 | -2.32% | |
| 1997-10-24 | 1997-10-31 | -2.07% | 27 Oct 1997 Asian-crisis drop |
| 1999-07-30 | 1999-08-12 | -1.97% | |
| 1998-07-22 | 1998-07-30 | -1.97% | Start of the 1998 LTCM fall |

**The ten losers since 2020, read on the chart** (EMAs 8/20/60/120/250; "held" = the wick touched the EMA and the body stayed above;
"broke" = closed through it; "rejected" = a rally into it from below closed back under it):

| Signal | Return | What the chart shows |
|---|---|---|
| 18 Jan 2022 | -3.19% | Bought on the EMA60 break; EMA120 held next day, broke 20 Jan; -5.5% at worst (-7.8% intraday); sold on the 28 Jan bounce still under the EMA20 / 60 |
| 20 Sep 2023 | -2.59% | Bought on an EMA60 break; lost the EMA120 on 22 Sep, won it back, lost it again 26 Sep; never rallied to the EMA20 / 60 |
| 17 Feb 2023 | -2.32% | Above 4 EMAs but the stack was tangled; broke EMA20, held EMA60 twice, broke it 24 Feb, rejected at it 28 Feb and 2 Mar |
| 19 Oct 2023 | -1.93% | Above only the EMA250; rejected at the EMA20 on the buy day; lost the EMA250 on 25 Oct |
| 25 Feb 2020 | -1.14% | Day after the covid crash day that v1.1 skipped; rejected at the EMA60 and broke the EMA120 that day |
| 15 Apr 2024 | -0.94% | Held the EMA60 on the buy day, broke it next day, rejected at it 18 Apr |
| 27 Oct 2020 | -0.65% | EMA60 broke 28 Oct, EMA120 held twice, back above the EMA60 by 3 Nov (owner's example: holding was right) |
| 18 Sep 2020 | -0.58% | Chop around the EMA60: held, broke, won back, broke again |
| 24 Feb 2025 | -0.51% | Bought closing on the EMA60, rejected at it 26 Feb, held at the EMA120 |
| 14 Nov 2025 | -0.48% | Rejected at the EMA20 on the buy day; EMA60 held, then broke 18 Nov, rejected 19 and 21 Nov |

**Four of the ten are invisible on the day:** 18 Jan 2022, 17 Feb 2023, 15 Apr 2024 and 24 Feb 2025. Each came 3-12 days after a
50-day high, with no EMA rejection and not under the EMAs for days. They looked exactly like the dips that bounced. Do not build a
rule that only explains these four in hindsight.

## 5. What to try (pick at most three, write the plan first, then test)
Ranked by what we think is most promising. Each is a hypothesis, not a promise.

1. **Measure before filtering.** For the 266 v1.1 trades, compare losers with winners at entry on candidate features. Find on
   1994-2019 only, then check whether the same split holds on 2020-now; report each feature's effect in each period. Use
   magnitudes, not directions, because the direction is bearish on almost every dip. Example features:
   - the speed of the fall in ATR units (3- and 5-day);
   - gap-down size;
   - where the close sits in the day's range;
   - distance below the EMA20 / 60 in ATR units;
   - days since the last 50-day high;
   - how many EMAs were lost in the last 5 days;
   - rejection recency;
   - VIX change over 1 and 5 days (read-only from `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv`, the file the crash-gauge
     test used; check its last date first and report the coverage. `D:\0dte\market_data\hf_gemini\cboe_vix3m_daily_pre20251103.csv`
     ends before Nov 2025, so VIX/VIX3M can only be tested to then);
   - volume relative to its average.

   A feature is only worth a rule if it separates losers from winners in the same direction in both halves.
2. **Re-entry after a skip (v1.2 with a way back in).** v1.2 lost 38 winners. Test: after a skipped signal, buy if within N days
   (fix N before testing, e.g. 3 or 5) the close gets back above the EMA that rejected it (body above), while still below the
   5-day average. The question: does that recover the skipped winners without bringing the losers back?
3. **The second EMA as the trigger, not the first.** Several losers were bought on an EMA60 break and lost money only once the
   EMA120 also broke. Also, the owner's candle-reading exit ("hold through a break, sell on a rejection at the broken EMA or when a
   second EMA is lost") was profit-neutral on the book rule. Test that exit on top of v1.2 instead of the normal rule alone.
4. **Size instead of skip.** Owner's ceiling: up to 50% of the account on one options trade. Test full size on clean dips and a
   smaller size (fix it before testing, e.g. half) on dips with a rejection or a two-EMA loss in the last 5 days. Report it as a
   share of the account, with drawdown and CAGR.
5. **Free cross-asset context, only if a data download is needed.** Ideas: credit (HYG / LQD ratio), bonds (TLT), breadth proxy
   (RSP / SPY). The owner does not pay for data. Do not download anything on this laptop: list the data and stop; it is fetched
   on the training server.

## 6. Rules you must follow
- **Pre-register.** Write `PREREG_2026-11-25_gemini-dip-filter_v1.md` in `D:\0dte\ibkr_analysis\anatomy\` before running anything:
  - each line exactly as code would compute it;
  - all numbers fixed;
  - the reading fixed (below).

  Then run, then append the results under a RESULT heading with the time (AEST). Never change a line after seeing results; a
  new idea is a new pre-registered line, disclosed as found after seeing results.
- **Fixed reading** (the same as every test so far):
  - a line is BETTER only if its edge a year is above v1.1's in all four periods P1-P4 AND its worst trade is no worse in any;
  - also report 2020-now CAGR and largest drop;
  - also report false positives: v1.1 winners dropped and profit given up, losers avoided and loss saved, per period;
  - also report what it did on the ten 2020-now losers and the 15 worst trades.
- **Causal only.** A value on day t may use data up to t's close. Trading is at the signal close (as every earlier test). If a
  rule needs the close to decide, also report it at the next day's open.
- **Data and engine.** Reuse the engine in `optB_partY_dip_vs_continuation_v1.py` (dividend adjustment, periods, edge a year) by
  COPYING it to a new script; do not edit existing scripts or result files.
  - Daily data: `optB_out_v1\stitched_daily_now.csv` (date, open, high, low, close, volume; raw prices to 20 Nov 2026).
  - Dividends: `optB_out_v1\stitched_div_now.csv`.
  - Run with `py -3.14 -I -X utf8 <script> "D:/0dte/ibkr_analysis/anatomy"`.

  Write new outputs only as `optB_out_v1\gemini_*`.
- **Keep it small.** At most 12 lines in total, all listed in the plan; no parameter grid searches. 49,679 variants of the basic
  numbers were already searched and the book values stayed.
- **Scope.**
  - Stay inside `D:\0dte\ibkr_analysis\anatomy`. The only exceptions are the two VIX files named in section 5, which are
    read-only.
  - Do not open other folders, the owner's personal documents or the confidential trading-strategy document.
  - Install nothing.
  - Trade nothing.
  - Touch no live system.
- **Names.** Call kept or proposed rules v1.3, v1.4, ...; describe rejected lines in plain words; no internal codes in the report.

## 7. What to hand back
A short report, `REPORT_GEMINI_2026-11-25_dip-filter_v1.md`, plus the plan, script(s) and logs:
1. One line: did anything beat v1.1 by the fixed reading (yes / no, which).
2. A table per line: edge a year in P1-P4, 2020-now CAGR and largest drop, worst trade, trades, winners dropped / losers avoided.
3. For task 1 (if done): the features that separate losers from winners in BOTH halves, with the numbers.
4. What each line did on the ten 2020-now losers.
5. What you would test next and why, in two or three sentences.
