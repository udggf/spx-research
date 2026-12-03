**Judgement.** All five timeframes can be mapped, but only 1m, 5m and 15m can give a yes or no on their own. The 1h and daily maps have too few independent moments, and daily does not fit the trade form, so on their own they are descriptive only. I give 1h and daily a real test in the one role where there is enough data: as context at the 5-minute decision moment. The 5m spec is unchanged from v1.

## Revised spec

**Definitions, identical on every timeframe (no per-timeframe tuning).**
- **Bars:** built from 1-minute bars on a grid anchored at 09:30. The 15:30–16:00 half bar is never a 1h signal bar.
- **ATR:** mean high-minus-low of the last 20 bars of that timeframe.
- **Push:** 20-bar Bollinger z of at least 1.5 in absolute value, and a run of at least 2.0 ATR over the prior 6 bars.
- **Big against-wick:** at least 0.4 ATR and at least 40% of the bar's range. On 1m it must also be at least 3 cents.
- **Classes:** K, Shrink and classes A–D as in v1, on the last 4 bars of that timeframe. On 1m, 5m and 15m the 4 bars must be in the same session; on 1h and daily they necessarily cross the night.
- **Closed bars only:** an unfinished higher-timeframe candle's wick "so far" is just the distance from that window's extreme, which is already the v1 stratifier.
- **Reference price:** the next 1-minute open after the signal bar closes (daily: the next session's open).
- **Outcome:** continue/stall/reverse on ±1.0u barriers within the horizon; the primary number is the mean signed move in u. For daily, the outcome is the next session's open-to-close in u, with stall meaning a move under 0.4u.
- **Dates:** all lookbacks must fill inside allowed dates. I assume pre-2018 SPY daily history is allowed; it has been used before, so it has the same kill-only status.

**Per timeframe.** Counts and detectable gaps are my rough guesses, assuming a normal-volatility day; the count-only dry run replaces them.

| | 1m | 5m | 15m | 1h | Daily |
|---|---|---|---|---|---|
| Role | own test + input to 5m | primary (v1) | own test + input to 5m | descriptive map + zone test | descriptive map + zone test |
| Moments | 09:50–15:45, 10 min apart | 09:50–15:25, 30 min apart | 10:30–14:30, 90 min apart | closes 10:30–13:30 | every close, SPY 1993–2020 and 2022–Nov 2025 |
| Horizon | 10 min | 30 min | 90 min | 2 hours | next session open-to-close |
| Unit u (SD of same-horizon moves, same time of day, prior 20 sessions) | 50–90c | $1–1.5 | $1.7–2.6 | $2–3 | $4–5 (20-day SD) |
| SPY moments / class C | 15–20k / 2–3k | 4–6k / 0.5–1k | 1.2–1.5k / 150–250 | about 500 / 50–100 | about 1,000 / 100–180 |
| Smallest gap it can see | 5–7c | about 25c | 40–55c alone, less pooled | $0.70–1 | $1–1.30 |
| Symbols | SPY, single stocks; no GLD/TLT (ranges of a few ticks) | as v1 | as v1, pooled is primary | SPY, others shown | SPY only before Nov 2018 |

**Where a timeframe is handled differently, and why.**
- **1m:** it is testable but weak as a trade.
  - Wicks sit near print noise, and the order of high and low inside the bar is unknown.
  - Nine cents is 10–18% of u before the option spread on a 10-minute hold.
  - It can pass statistically and still be untradeable. Its realistic use is as an input to the 5m decision.
- **15m:** it is testable but mostly restates 5m, because a 15m wick is three 5m bars. Only the increment test tells you anything new.
- **1h own map:** it cannot be tested honestly. With 50–100 moments in the key class, only gaps near a dollar over two hours would show. A null would mean nothing, and a "hit" would probably be luck.
- **Daily own map:** it cannot be tested as this trade.
  - The candle completes at the close and the trade form does not hold overnight.
  - Same-day quotes do not exist for most of 1993–2021.
  - Only next-day gaps over $1 would show, which is not a plausible size.
  - Daily turn signs have already failed.
- **1h and daily maps are still produced:** cell means with 95% intervals, daily by era (1993–2007, 2008–2020, 2022–2025). They cannot pass or fail.

**Named tests (eight carry weight).**
- **5m, unchanged:**
  - H1: class C has a lower mean move than class A.
  - H2: class B stalls more than class A.
  - H3: tested only if H1 passes.
- **Own scale:**
  - T1: on 1m, class C is worse than class A over 10 minutes.
  - T15: on 15m, class C is worse than class A over 90 minutes, pooled across symbols.
- **At the 5m moments:** the outcome is the 30-minute move, stratified by 5m class and by distance from the push extreme. Each flag is predicted to lower the mean.
  - I1: the last 4 one-minute bars are class C.
  - I15: the last 4 closed 15m bars are class C.
  - I60: the push is trading into a 1h wick zone.
  - ID: the push is trading into a daily wick zone.
- **Wick zone:** the span from the body edge to the extreme of a closed bar with a big against-wick. I60 uses the last 6 closed 1h bars; ID uses the last 3 closed daily bars. The flag is on when the signal close is inside the zone or within 0.5 ATR5 of entering it.
- **Report only:** a confluence table (outcome by number of timeframes flagged: 0, 1, 2, 3+), secondary horizons, and real-option P&L.

**Pass rule for each test (all conditions required).**
- **Significance:** p under its threshold by day-block bootstrap with at least 20,000 resamples. Use 5-session blocks for I60 and ID, because zones persist for days.
- **Stability:** same sign in both halves, and same sign in the replication group.
- **Size:** a gap of at least 0.10u (1m: 0.15u, so it exceeds cost).
- **Grid check:** for anything built on 15m or 1h bars, same sign on shifted grids (15m shifted by 5 and 10 minutes; 1h by 30 minutes).
- **N6 check:** for tests at the 5m moments, same sign on the 907 N6 entries.
- **Minimum counts:** the v1 minimums apply. A test that misses them in the dry run becomes report-only before any outcome is seen, and its share of the error budget is not reallocated.

**Multiple-testing control.**
- **Budget:** family-wise 5%, split in advance. H1 and H2 keep p < 0.01 each, and the six new tests get p < 0.005 each (0.01 + 0.01 + 6 × 0.005 = 0.05).
- **H3:** it is gated behind H1 and costs nothing.
- **Validity:** this holds whatever the correlation between timeframes.
- **No promotion:** nothing report-only can be promoted afterwards.
- **Cost of the request:** each added test faces a bar twice as strict as the 5m tests.

**Decision.** The wick line closes only if all eight fail. A pass buys a forward test of that one item, frozen, and nothing more.

**How the timeframes nest.**
- **Higher-timeframe wicks are 5m pullbacks:** a 15m or 1h against-wick is, by arithmetic, a pullback already visible in the 5m bars inside it. It counts as new evidence only if it adds something within a 5m class.
- **What higher timeframes can add:** memory, meaning older rejection zones (I60, ID).
- **What 1m can add:** finer sequence inside the last few minutes (I1).
- **Overlap:** a 10:30 close can be a moment on four timeframes, with outcomes that contain each other. The tests are correlated; five maps are not five confirmations.

## Traps specific to the multi-timeframe version

- **Unfinished bars.** On a chart the 1h or daily candle looks complete; at the decision it is not. Build every feature from 1-minute bars stamped at or before the decision. As a check, recompute with the data cut at that time; the values must be identical.
- **Bar labels.** A bar stamped 10:30 may cover 10:30–11:30. A daily bar dated D is known only at 16:00 on D, so joining on date leaks the whole day.
- **One pullback counted five times.** Agreement across timeframes looks like confirmation, but it is one price path seen through five windows. Only the increment tests count.
- **Grid artefacts.** Where bar edges fall is arbitrary. An effect that lives on one grid only is an artefact.
- **Row counts.** 1m has huge row counts but the same roughly 1,500 days. Tiny effects will look significant there, so the size floor matters more than p.
- **Cost by horizon.** Nine cents is not the cost of a 10-minute option round trip, nor of a full day of time decay. Check with real quotes.
- **Overnight gaps.** In 1h and daily sequences, bodies and runs include gap moves no intraday trade could take. Show 1h results with and without sequences that cross the night.
- **Daily data.** Compare the free daily file's highs and lows with dailies built from the 1-minute bars for 2018 onward. If wick sizes disagree on more than a few percent of days, drop pre-2018 wick sizes. A result carried by 1993–2007 says little about today.
- **Per-timeframe tuning.** The dry run may change thresholds once, for all timeframes together.
- **Near-misses.** Eight tests, two descriptive maps and a confluence table will always contain something that looks good. Only pre-named passes count.
- **Second looks.** 15-minute jump fades, timeframe divergence and daily turn signs have already failed on these years.