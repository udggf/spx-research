# Setup first, judged with a trade plan, open included (5 Dec 2026; owner: "yes please do, especially wick momentum, learned wick, round number touch, option money tree, EMA"; written before any code or result)

## Why the method changes
Earlier tests scored every minute from 09:50 or 10:00 with fixed holds and my own labels. The owner trades a few setups, from the open, with a plan (entry, stop, target, a quick re-entry after a failed call). This test judges only moments where several of his readings line up, from 09:35, with a plan fixed in advance, on real option prices.

## The five readings (each from earlier work; signed for a call or a put)
1. **Higher-timeframe trend:** the 1-hour and weekly-window trend (option-money tree inputs `tr_h1`, `tr_w`) both on the trade's side.
2. **Higher-timeframe rejection wick:** rejection wicks at the window's extreme on the trade's side (`rj_w` or `rj_h4` above its 70th percentile in that direction) - the inputs the option-money tree leaned on most.
3. **Level touch and reject:** in the last 15 minutes price touched a $5 round number or a look-back level (prior day / 2-day / week high or low, opening range) and the touching 5-minute candle closed back away from it, leaving a wick of at least 40% of its range.
4. **Momentum turn:** the 5-minute candle after the touch closes in the trade's direction with a body at least half its range (wick x momentum: the wick, then the push).
5. **EMA:** price closes back on the trade's side of the 5-minute 20 EMA, or the touch candle's wick pierced the 20 EMA and closed back (`ema_rej`).

**A setup** = readings 3 and 4 both true (the trigger), plus at least 2 of readings 1, 2 and 5. Decisions at 5-minute candle closes from 09:35 to 14:30 New York. At most 2 setups a day, one position at a time.

## The plan (fixed now)
- **Option:** same-day SPY call / put about 1% in the money (strike nearest 0.99 x / 1.01 x SPY); after 14:00, the next-day expiry. Bought at the trade price of the minute after the signal candle closes.
- **Stop:** SPY closes a minute beyond the touch candle's wick extreme. **Target:** SPY moves 1.5 times that risk in the trade's direction. **Time stop:** 60 minutes, or 15:50.
- **One re-entry:** if stopped and a new setup forms on the same side within 15 minutes, take it once.
- **Result:** (option sale - option buy - 3 cents) / option buy; also at 5 cents.

## Comparisons (same days, same plan)
- **Placebo:** the same plan entered at random 5-minute closes, matched by time of day and side, 5 draws.
- **Plan vs fixed hold:** the same setups held a fixed 60 minutes.
- **Trigger only:** readings 3 + 4 without the confluence condition (shows what the higher-timeframe readings add).
- **Owner's record (local only, D:\0dte\ibkr_analysis, never uploaded):** the share of the owner's profitable entry days that had a setup within 15 minutes of his entry; shown, not scored.

## Pass (all of; data 10 Jan 2022 - 19 Nov 2025; reserved dates never read)
- mean at least **+5% of premium** a trade after 3 cents, and above 0 at 5 cents;
- day-clustered 5% lower bound above 0 (5-session blocks, 20,000 draws);
- at least 150 trades, positive in at least 3 of the 4 years;
- beats the placebo by at least 5 points of premium.
- These years were used in earlier studies of the same readings, so a pass here is a design result: the judgement is the toolkit's one reserved-year test.

## Before the run
Count-only dry run (setups per year, by reading), look-ahead test (prices spoiled after a random minute), shuffled-day and planted rehearsals, outside audit (Qwen and Kimi), then one run.
