# PREREG (DRAFT for review): multi-timeframe wick map (WM), 1m / 5m / 15m / 1h / daily

Owner, 3 Dec 2026 night: "do and check wick map for 1m 5m 15m 1h and daily all important"; "go". Design by Claude Fable 5.2 (`fable_out/FABLE_2026-12-03_wick-design_01.md` and `_02_multitimeframe.md`), written up by Claude (A-line). Descriptive screen on used data: a null closes the line, a pass buys only a forward test of that one item. Nothing is fitted.

## 0. Data and dates
- moomoo 1-minute bars (OHLCV), regular hours 09:31-16:00 (end-minute labels), Nov 2018 - 19 Nov 2025. A day is used only if `holdout_2021.keep(day)` (no 20201223 - 20220107, nothing from 20251120) and it has at least 380 bars; early-close days are dropped.
- Two eras: E1 = Nov 2018 - 22 Dec 2020, E2 = 10 Jan 2022 - 19 Nov 2025. Every rolling statistic is computed inside its era only (no lookback crosses the reserved gap); a moment counts only once all its lookbacks are filled inside its era.
- Symbols: SPY primary. Replication group R = AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA (+ GLD, TLT on 5m and 15m only). Shown only: QQQ, IWM, DIA, SMH, XLF, XLE, XLK. Excluded: HYG, VXX, UVXY.
- Daily map only: SPY free daily file 1993 - 2020 and 2022 - 19 Nov 2025 (`~/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv` + `~/fwdD/data/SPY_daily_current.csv`). Check first: for 2018-2025 compare its high / low with dailies built from the 1-minute bars; if the big-against-wick flag (below) disagrees on more than 5% of days, pre-2018 daily wicks are dropped.

## 1. Bars and definitions (identical on every timeframe)
- Bars built from 1-minute bars on a grid anchored at 09:30: 1m, 5m (closes 09:35 ... 16:00), 15m (09:45 ... 16:00), 1h (10:30, 11:30, 12:30, 13:30, 14:30, 15:30, and the 15:30-16:00 half bar which is never a 1h signal bar), daily (built from the 1-minute bars for zones; the free file for the daily map). A bar is used only when closed at or before the decision minute.
- ATR = mean (high - low) of the last 20 bars of that timeframe. z = (close - SMA20) / SD20 of that timeframe's closes. Bands and ATR may span sessions (inside the era).
- Push at bar t: |z_t| >= 1.5, push sign s = sign(z_t), and run: up push close_t - min(low over bars t-6..t-1) >= 2.0 ATR; down push max(high over t-6..t-1) - close_t >= 2.0 ATR.
- Against-wick of a bar for push s: up push = high - max(open, close); down push = min(open, close) - low. Body with the push = s x (close - open).
- Big against-wick: against-wick >= 0.4 ATR AND >= 40% of the bar's range (1m: also >= $0.03).
- K = number of big against-wicks in bars t-3..t. Shrink: |body_t| < 0.5 x mean |body| of t-3..t-1.
- Class A (clean): K = 0, body_t with the push and >= 60% of range_t. Class B (single exhaustion): K = 1 with the big wick on bar t, Shrink, and bars t-3..t-1 all with the push. Class C (repeated absorption): K >= 2. Class D: the rest. On 1m, 5m, 15m bars t-3..t must lie in one session; on 1h and daily they cross the night.
- Distance from the push extreme (control stratifier): up push (max high t-5..t - close_t) / ATR, mirrored for down; terciles fixed from the dry run (no outcomes).

## 2. Moments, horizons, outcomes
| timeframe | signal-bar closes | spacing (per symbol) | horizon H |
|---|---|---|---|
| 1m | 09:50 - 15:45 | 10 min | 10 min |
| 5m | 09:50 - 15:25 | 30 min | 30 min |
| 15m | 10:30 - 14:30 | 90 min | 90 min |
| 1h | 10:30 - 13:30 | none | 2 h |
| daily | every close | none | next session open to close |
- Reference price p0 = open of the next 1-minute bar after the signal bar (daily: next session's open).
- Unit u (intraday) = SD of the H-minute close-to-close move at the same minute of day over the previous 20 sessions of the era. Daily u = SD of the previous 20 sessions' open-to-close moves.
- Path class over H using 1-minute highs / lows after p0: continue if +1.0u (in the push direction) is touched before -1.0u; reverse if -1.0u first; stall if neither or both in the same minute. Daily: continue / reverse by the sign of the open-to-close move, stall if |move| < 0.4u.
- Primary number: mean signed move = s x (close at p0 + H - p0) / u, clipped at +-4u. SPY also in cents minus 9.
- Shown, not tested: secondary horizons (5m: 15, 60 min), real-option P&L where quotes exist, RSI(14) extreme (>= 80 / <= 20) or not, run 2-3 vs > 3 ATR, volatile vs calm day, FOMC days 14:00 - 16:00, range shock (5m range > 4x the same-time median of the previous 20 sessions), up vs down push, moments with SPY u < 27 cents.

## 3. Named tests (eight; everything else is report-only)
Stratified gap: D = sum over strata of w x (mean of group 1 - mean of group 2), strata = distance terciles (x 5m class for the I-tests), w proportional to group-1 count, strata with at least 20 in each group.
- **H1 (5m, SPY):** class C mean signed move < class A. **H2 (5m, SPY):** class B stall rate > class A. **H3 (5m, SPY, only if H1 passes):** the A - C gap is larger when the push is against the daily side (daily side = sign of the previous session's close minus its 20-day SMA).
- **T1 (1m, SPY):** class C < class A over 10 minutes. **T15 (15m, pooled SPY + R):** class C < class A over 90 minutes.
- At the 5m moments, outcome = the 30-minute signed move, flag vs no flag (each predicted to LOWER the mean): **I1** the last 4 one-minute bars are class C (1m measures, same push sign); **I15** the last 4 closed 15m bars are class C; **I60** the signal close is inside, or within 0.5 ATR5 of entering, the wick zone of any of the last 6 closed 1h bars that has a big against-wick (zone = body edge to the wick's extreme); **ID** the same with the last 3 closed daily bars.

## 4. Pass rule (all required, per test)
- One-sided p below its threshold by day-block bootstrap, at least 20,000 resamples, all symbols' moments of a day resampled together; 5-session blocks for I60 and ID. Thresholds: H1 and H2 p < 0.01; T1, T15, I1, I15, I60, ID p < 0.005 (family-wise 5%; H3 gated and free).
- Same sign in E1 and E2; same sign in the replication group (SPY tests: R pooled; T15: SPY alone).
- Size: |gap| >= 0.10u (T1: 0.15u); H1 also >= 15 cents on SPY, H2 also >= 8 points of stall rate.
- Grid check for tests built on 15m or 1h bars (T15, I15, I60): same sign with the 15m grid shifted by 5 and 10 minutes and the 1h grid by 30 minutes.
- N6 check for the tests at 5m moments (H1, H2, H3, I1, I15, I60, ID): same sign on the 907 N6 gate entries (N6's after-cost result; classes and flags computed at N6's decision minute).
- Minimum counts per tested group: >= 300 moments from >= 100 days (SPY) or >= 1,500 from >= 300 days (pooled). A test below them in the dry run becomes report-only before any outcome is computed; its error budget is not reallocated.
- Decision: the wick line closes if all eight fail. A pass buys a frozen forward test of that one item and nothing else. 1h and daily own maps: cell means with 95% intervals (daily by era 1993-2007, 2008-2020, 2022-2025), never a pass or fail.

## 5. Order
1. Count-only dry run (no outcome is computed anywhere in the code path): moments per timeframe, symbol, class, tercile, era, flag. Thresholds may change once, for all timeframes together, at this stage only, and each change is written here before step 3.
2. Independent code audit (Fable / Antigravity) of the outcome code before it runs.
3. One run; results appended here; one log entry.

## 6. Expectation (written first)
Most likely all eight fail or only 1m-scale effects too small to trade survive; the earlier bar-shape and reversal tests all failed on these years. A pass on H1 / H2 or I60 / ID would be the most useful, as a skip filter on N6 or the dip-call, tested forward only.
