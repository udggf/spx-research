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

## Amendment 1 - final design after four outside reviews (5 Dec 2026, before any code or result)
Reviews: Fable `fable_out/FABLE_2026-12-05_setup-first-approach.md`, Gemini Carbon `research/GEMINI_2026-12-05_carbon-setup-first-screen.md` and `research/GEMINI_2026-12-05_carbon-regime-adaptation.md`, Qwen `fable_out/QWEN_2026-12-05_setup-first-support.md`, Kimi `fable_out/KIMI_2026-12-05_setup-first-support.md`. No replays (owner). This section replaces the original where they differ.
1. **Two modules.** Open: 1-minute candles 09:31-09:40 (earliest entry 09:32). Day: 5-minute candles 09:40-14:30. Trigger = candle t-1 touches a level and closes back with a wick of at least 40% of its range; candle t closes the trade's way with a body of at least half its range.
2. **Levels:** $5 numbers, prior day / 2-day / week high and low, opening range (from 09:45). Thresholds trailing (252 sessions), never full-sample; early 2022 warm-up from 2018-2020 only (2021 closed).
3. **Confluence:** a small scorecard counted only at trigger moments on 2018-2020 SPY bars, scored in units of the plan's risk, chooses k = 1, 2 or 3 of {higher-timeframe trend + EMA side, higher-timeframe rejection wick, EMA wick-reject}; rule: the smallest k whose mean is at least +0.10 R with at least 100 events, else k = 1. No P&L from 2022-2025 is used.
4. **Primary option:** same-day, strike nearest SPY (0-0.3% in the money), premium at least $0.60; sessions without a listed same-day expiry are skipped (expiry calendar taken from the option file itself). Secondary (declared): 1% in the money.
5. **Plan:** stop when SPY trades 3 cents past the wick tip (risk clamped $0.25-$1.50 of SPY); target 1.5 x risk; **time stop 20 minutes primary**, 60 minutes secondary; flat by 15:50; one re-entry if, within 10 minutes of a stop, a 1-minute candle closes back inside the level with a body of at least half its range; at most 2 positions a day including the re-entry.
6. **Fills (we hold option TRADE bars, not quotes):** entry and exit in the minute after the SPY signal; **primary = pessimistic** (buy at that minute's high, sell at its low), optimistic (its open) shown; plus 1.5 cents round-trip fees. No print: the setup is counted and reported, not silently dropped; a missing exit print carries to the next print.
7. **Controls:** 1,000 placebo draws matched by day, time, side and stop distance; trigger-only; fake levels shifted 0.4 x the 20-day average range; the same setups held a fixed 20 and 60 minutes; the owner's IBKR entries (all, winners and losers, metadata only) scored with the same plan and costs, shown only.
8. **Regimes (owner's rule, descriptive, no gates):** price vs 200-session average; 20-day realised volatility tercile; VIX level and VIX / VIX3M (free Cboe download); calls and puts separately; each year. Guard: if over 70% of the net result sits in one cell with fewer than 40 trades, the result is labelled "regime-specific, unconfirmed".
9. **Pass (primary cell only, one frozen run on 2022 - 19 Nov 2025):** mean at least +3% of premium at pessimistic fills; day-clustered 5% lower bound above 0 (5-session blocks, 20,000 draws); above the 95th percentile of the placebo means; at least 2 points above the fake-level result; at least 150 trades; positive in both 2022-2023 and 2024-2025. Fewer than 150 trades or a power statement under 50% = **inconclusive**, not fail. Everything else is descriptive.
10. **Afterwards:** a pass is a design pass; the final judgement is the toolkit's one run on the reserved year (the owner's SPY option chain covers Nov 2025 - Oct 2026).

## Build checks and the confluence choice (5 Dec 2026; no 2022-2025 result read)
- **Setups found** (real levels; fake levels beside): day module about 430-470 a year 2019-2025, open module 24-37 a year; 2,878 real in all (2018 only from late November). By level: $5 numbers 612, opening range 1,178, prior day 914, 2-day 123, week 51. Longs 1,618, shorts 1,260. Re-entries after a stop: 508.
- **Look-ahead test:** every price after one minute spoiled (11 Jun 2020 11:09 and 5 Aug 2024 10:09): all 1,226 and 3,831 earlier events identical in every input.
- **Small scorecard on 2018-2020 (SPY plan result in units of risk, 20-minute plan, re-entry included; 943 trigger events):** all triggers -0.04 R (t -0.7); at least 1 reading -0.06 R; at least 2 -0.02 R; all 3 -0.25 R (14 events). Each reading alone: trend + EMA side +0.01 R; **higher-timeframe rejection wick -0.13 R (t -3.0)**; EMA wick-reject -0.06 R. No k reaches +0.10 R, so by the written rule **k = 1**.
- **Reading:** on 2018-2020 the trigger and plan earn about nothing in SPY terms before option costs, and the higher-timeframe rejection wick leans the WRONG way. The 2022-2025 option run goes ahead as written (k = 1), but a pass now needs the setups to behave differently in 2022-2025 than in 2018-2020.
