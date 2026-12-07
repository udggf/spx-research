# PREREG 7 Dec 2026: Carbon's ideas 1 and 3, share stage only (SPY). Written and committed before any number.

Source: `research/CARBON_2026-12-07_second-edge-ideas.md` (owner asked Carbon for a second edge; these two are the ideas not already on our record).
Thresholds are Carbon's, frozen as written; nothing is tuned. Options are priced only for a part that passes here. Data: non-reserved days only (`holdout_2021`).

## Part A: "vol-target echo" (idea 1), SPY daily closes 1994 - 19 Nov 2025
- r_t = adjusted close t / close t-1 - 1 (moomoo daily, forward-adjusted). No return or window across the reserved gap.
- For N in (10, 20): vol_N(t) = sqrt(mean of r squared over the N returns ending t). ROLL_N(t) is true when the return that leaves the window as today's enters,
  r_{t-N}, has |r| >= 2.0%, AND vol_N(t) <= 0.85 x vol_N(t-1) (Carbon: "steps down by at least 15%"). (Carbon labels the leaving day t-9 / t-19; under this
  indexing the day that leaves is t-N. The step-down condition pins the mechanism either way.)
- CALM(t): |r_t| <= 0.65%.
- SIGNAL(t) = CALM and (ROLL_10 or ROLL_20) and no FOMC decision / CPI / jobs report on t+1 where the calendar is held (FOMC 2016 on, CPI and jobs 2022 on; stated).
- Outcome: close t -> close t+1, bp. (Carbon's entry is 15:58 with conditions at 15:50; the daily stage judges CALM and the step-down at the close, a 10-minute
  look-ahead in the condition, stated. Secondary, 2016 on, minute-true: conditions with the 15:50 price as today's close, buy the 15:58 close, sell the next
  session's 15:55 close, dividends added back.)
- Controls: (P) placebo lags, as Carbon names them: CALM days with |r_{t-16}| >= 2% or |r_{t-23}| >= 2%, no 2% day at t-10 or t-20, not a signal day.
  (C) all other CALM days.
- PASS (Carbon's bars, all): at least 18 signals a year on average; mean >= +30 bp with t >= 2.6; mean > 0 over 2020-2025; signal minus placebo (P) >= +20 bp
  with Welch p < 0.05. Information: by decade, above / below the 200-day average, previous VIX close under 20 / 20-28 / over 28, ROLL_10 against ROLL_20,
  overlap with Model V1 days is impossible by construction (not computed).
- Expected, written first: 10 to 20 signals a year; mean +3 to +12 bp (calm days after a shock, in recovering markets); under 10 bp above the placebo.
  PASS about 1 in 10.

## Part B: 13:00 Treasury auction shock (idea 3), SPY and TLT 1-minute bars, 4 Jan 2016 - 19 Nov 2025
- Auction days: US Treasury fiscaldata `auctions_query` (free, public): security type Note or Bond, original term 10-Year, 20-Year or 30-Year (reopenings
  included), not inflation-indexed, not floating-rate, competitive close 01:00 PM. The file is saved with its hash.
- Bars are end-labelled closes: 12:59, 13:02, 13:03, 15:55 (`hss_train2_v1.load_min`; only closes are used, so the wick cleaner's one-minute look-ahead cannot
  enter). dTLT = TLT 13:02 / TLT 12:59 - 1; dSPY the same for SPY. sd = standard deviation of dTLT over the previous 20 sessions (all sessions, same clock).
- rho60 = correlation of SPY and TLT daily returns (adjusted daily closes) over the 60 sessions ending t-1.
- SIGNAL: auction day, |rho60| > 0.15, |dTLT| >= 1.5 sd, |dSPY| <= 0.35%. Side = sign(dTLT) x sign(rho60).
- Outcome: side x (SPY 15:55 / SPY 13:03 - 1), bp. Entry one minute after the reading, the project's standard delay (Carbon enters at 13:02; shown as information).
  The "skip if V1 holds a position" clause is not applied at the share stage (stated).
- Controls: (A) the same rule at the same clock on all non-auction sessions (Carbon's own kill test: "non-auction TLT jumps perform identically").
  (B) auction days that fail the shock gate, side by the same formula.
- PASS (Carbon's bars, all): at least 18 signals a year; mean >= +22 bp with t >= 2.3; mean > 0 on 2022-2025; and signal minus control (A) with Welch t >= 2.
  Information: by side, by sign of rho60, by term (10 / 20 / 30), by year, without the best 3.
- Expected, written first: 6 to 14 signals a year (so the count bar probably fails on its own); mean between -5 and +10 bp. PASS about 1 in 10.

## Reading
- A part that passes: its option stage is written as an amendment before any option price is read (SPX quotes May 2022 on; real bid / ask).
- A part that fails only the count bar but shows mean and t above the bars is reported as "real but too rare", not a pass.
- A part that fails: closed; Carbon's idea 5 (10:00 releases) is the next test.

## Amendment 1 (implementation choices, before any read)

Written 30 Nov 2026 06:47 AEST (29 Nov 20:47 UTC), before the scorer is frozen, before any perp zip of the confirmation
period is downloaded, and before any 1m price inside a CTA trade window is read (spot or perp, any period). Until the
freeze only the D backtest (seen), synthetic data and one format probe outside every period (BTCUSDT perp 1m, Dec 2020,
before D's first live bar; header, units and row count only) are used. It changes no rule, number, period or PASS item;
where the file's text is exact it is followed as written.

1. **Trade list.** Every (t, j) with `upd` true. The copy is night.py's function text with one line added after
   `turn[t] = ...` that records (t, upd, TGT[t], cur); Delta w = TGT[t, j] - cur_j, cur_j the drifted weight before the
   update (non-zero, asserted; sum |Delta w| on each bar = the loop's turn[t] exactly, asserted). The 1e-12 assertion is
   made against night.py's unchanged function (daily series, every column, pos / R / F) and against audit_run1.py's own
   function text. No minimum order size (the backtest has none). t0 = bar open + 4 h in integer seconds. P4 (the drift
   row) = load_D()'s close of the signal bar.
2. **Shown apart in the design rows** (counted, their S printed alone, not in the design S): each coin's trades on its
   first live bar (its 481st own 4H bar, `np.arange(len(h)) >= 480`), and the SOL and XRP trades with t0 = 26 Feb, 1 Mar,
   1 Apr or 3 Apr 2022 04:00 UTC. BTC and ETH trades at those four t0 (the divisor changes when SOL and XRP drop out)
   stay in the design S as the file says; they are counted and printed. None of either kind is in the confirmation
   period (asserted).
3. **Candles.** Candle k = the 1m candle opening at t0 + 60k s, k = 0-124 (the cut [t0, t0 + 125 min)). Primary: P_ref =
   close of k = 1; fill window k = 2-31; chase = close of k = 31. Item 8: window k = 3-31. T = 10: window k = 2-11, chase
   k = 11. T = 60: window k = 2-61, chase k = 61. One minute later: P_ref k = 2, window k = 3-32, chase k = 32. (a): the
   close of k = m - 1.
4. **Fill test** as written, inclusive (<= / >=), in float64. A fill in the chase candle is a fill. "No fill in that
   minute" also covers a candle whose volume is 0 (no trade printed: its prices are carried, not traded); counted.
5. **Prices and costs.** Chase fill: buy (C + h)(1 + 0.0001), sell (C - h)(1 - 0.0001), C = the chase candle's close.
   Every cost is side x (fill / P_ref - 1) + fee (side +1 buy, -1 sell), which is the file's buy / sell formulas. The
   h = 0 row sets h = 0 everywhere (baseline, L, chase); tick_s and b stay. The BNB row and the fee re-read row change
   all three fees (baseline taker, maker, chase taker).
6. **Missing data in the other rows.** A row that needs a candle the primary does not (the T = 10 / 60 chase, the
   one-minute-later P_ref and chase, the (a) close) drops a trade from that row only when that candle is missing
   (counted per row); every row is computed on the primary's kept trades less its own drops. Item 6 and the cross-check
   use the primary's kept trades less those whose spot P_ref or chase candle is missing (counted, listed).
7. **Statistics.** S = sum |Delta w| x saving / sum |Delta w|. $ a year = sum |Delta w| x $2,000 x saving / (period days
   / 365): confirmation 1,035 days; design from the UTC day of the first live bar to 31 Dec 2023. Day bootstrap: the
   distinct UTC days (t0 // 86,400) of the kept trades, `np.random.default_rng(7).integers(0, n, (10000, n))`, S* = sum of
   the drawn days' sum |Delta w| x saving / sum of their sum |Delta w|; P = share of S* <= 0. 7-day block bootstrap:
   every calendar day of the period (zero where no trade), 10,000 resamples of ceil(n / 7) circular blocks whose starts
   come from `default_rng(7)`, trimmed to n days. Weighted median: the smallest saving whose cumulative |Delta w| reaches
   half the total. Without the 2 best / worst days: drop the two UTC days with the largest / smallest sum |Delta w| x
   saving and recompute S.
8. **Per group** (all; each half; each coin; each calendar year of t0; t0 at 00 UTC against 04-20 UTC): trades, sum
   |Delta w|, S, $ a year, filled share (count), unfilled share by |Delta w| (item 5 reads the "all" group), mean wait =
   minutes from the order (t0 + 2 min) to the end of the fill candle over filled orders (count mean; 1-30), chase cost =
   |Delta w|-weighted mean of (maker-first cost - baseline cost) over unfilled orders. The same table is printed for
   items 7 and 8.
9. **Impact:** |Delta w| x 2 x $10,000 / the quote volume of the fill candle (filled orders) or of the chase candle
   (unfilled); perp: the kline's quote_volume; spot: volume x close; median, 90th and 99th percentiles, max, share above
   1% and 10%, by coin; a zero-volume minute is reported as infinite (counted).
10. **Drift and (a).** Drift = side x ((P_ref + side x h) / P4 - 1), |Delta w|-weighted, by coin and overall (positive =
    the t0 + 2 min taker is dearer than the backtest's fill), with the h / P_ref part shown. (a): saving = side x (P_ref
    - C_m) / P_ref (h and the fee cancel), |Delta w|-weighted, all / 00 UTC / 04-20 UTC.
11. **Secondary.** The backtest's net is decomposed as (pos x R) - (pos x F) - sum |Delta w| x 0.0005 (asserted equal to
    the function's net to 1e-15). The re-runs replace 0.0005 by each kept trade's measured cost (baseline arm: its
    baseline cost; maker-first arm: its maker-first cost); every other trade keeps 0.0005 in both arms (positions do
    not depend on costs in this backtest). Days are the backtest's own (bar open + 8 h, as `daily()`, checked to 1e-12);
    the period's days only; Sharpe = mean / sd x sqrt(365); paired difference = maker-first - baseline; day bootstrap
    over the period's days (10,000, seed 7).
12. **(b).** Binance: sum pos x F by coin and calendar year of the backtest's day, % of equity. Hyperliquid: the panel
    (`hl_bn_panel_v1.pkl`) is daily (F_hl = a UTC day's hourly funding summed), holds BTC and XRP only (no ETH or SOL
    column), and has F_hl on 21 BTC days and 564 XRP days; (b) on Hyperliquid is reported for those coin-days only, as
    F_hl[d] x (the sum of the six 4H positions held over day d) / 6, beside the Binance drag of the same bars. ETH and
    SOL are not measurable from the panel. No funding is downloaded.
13. **Perp files.** The `.CHECKSUM` must read "<sha256>  <name>"; the zip must hold the one member `<name>.csv`, read in
    memory with zipfile (never extracted to disk). A first line that does not start with a digit is a header and must
    equal Binance's 12 names (`open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,
    taker_buy_quote_volume,ignore`); every row must have 12 fields; open_time must be strictly increasing, the first
    must be the month start in ms (if it is the month start in microseconds every time is divided by 1,000 first and the
    file is listed), every one a multiple of 60,000 and inside the month. A failed download is retried 3 times and a
    CHECKSUM mismatch once; any other fault stops the fetch (no month is dropped silently; a fix is then a coding-error
    fix under the Periods rule). Kept: open_time (s), open, high, low, close, volume, quote_volume of the candles
    opening in [t0, t0 + 125 min) of that coin's confirmation t0s, as text exactly as published (gzip, mtime 0), with its
    sha256.
14. **Spot.** `~/ctouch/data/klines_<SYM>_1m.parquet` (ts = open, s; volume = base volume). ts must be strictly
    increasing and % 60 == 0 (the structural check reads ts only); the four files' sha256 are recorded at the fetch and
    checked by the design and read runs.
15. **Ticks and fees re-read.** The fetch reads `fapi/v1/exchangeInfo` and `api/v3/exchangeInfo` PRICE_FILTER tickSize
    for the four symbols and prints them beside the written ticks (a failed read is reported, not a refusal). The fee
    re-read is made on train2 just before the read: the Polymarket Perps fee table
    (`docs.polymarket.com/perps/learn-about-trading/fees.md`) and the Binance USD-M VIP0 fee page; the base-tier maker and
    taker found (or null with a note) go to `fee_reread.json`; the read prints one reported row per venue with both fees.
16. **Order and refusals** (train2 `~/ctouch/improve_20261129/cta-maker-first-execution/`; scorer
    `cta_maker_first_execution_v1.py`, modes canary / selftest / fetch / design / read). canary: synthetic data only.
    selftest: writes `trades.csv` and `SELFTEST_OK` (scorer sha256, trade-list sha256, 1h parquet sha256); no fill is
    simulated. fetch: refuses without SELFTEST_OK of this scorer or with a non-empty `raw/`; writes `FETCH_OK`. design:
    refuses without both, refuses if its output exists or two design outputs exist (the first run and the one re-run
    after a fix), writes `out/DESIGN_<sha8>.*`. read: refuses without a design output of the same scorer sha256, without
    `fee_reread.json`, or if `out/READ.started` exists (a second start refuses, even after a crash), and writes its
    results only when every number is computed. Every mode after selftest re-runs the backtest and checks the trade list
    against `trades.csv` byte for byte.
17. **Design rows:** every statistic and row of the read on design trades, spot bars and spot ticks (no halves: years
    are shown; no cross-check, since the spot bars are the design source; no fee re-read row); the eight PASS items are
    printed as values, not judged (items 3 and 6 n/a).
18. **Verdict:** PASS if items 1-8 all hold as written (item 1: S >= 0.00015; a coin or half with no kept trade fails
    its item). The file's FAIL note (S below +0.01% or more than 5% unfilled) is printed when it applies.
