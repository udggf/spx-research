# Minute input matrix v1 - column dictionary (Claude, 22 Nov 2026; Wave 1A detailed, later waves by prefix)
Builder: `minute_matrix_v1.py` (Claude). Inputs are cut at 2023-12-31 when they are loaded: the panel, `spy_daily.csv`, VIX and
dividends. Rows exist for 2016-01-04 .. 2023-12-29 only. The 2024-25 lockbox and the Massive holdout are never read.
The matrix holds NO outcome column: no o30 / o60, no forward return, no trade result, no fitted hit rate.

## 1. Key, row meaning and files (every block, every wave)
| column | dtype | meaning |
|---|---|---|
| `date` | string `YYYY-MM-DD` | session date (ET) |
| `minute` | int16 | **569 = PRE-OPEN row**; 570..959 = the row at the CLOSE of the 1-minute bar that STARTS at `minute` (570 = 09:30 bar) |
| `t` | int16 | `minute - 570` (-1 on the pre-open row; 0..389) |
| `asof` | string `HH:MM` | clock time at which every value on the row is known: 09:30 for 569, 09:31 for 570, ..., 16:00 for 959 |

**Row rule:** a value appears on row (d, m) only if it is final at `asof`. A decision taken from row (d, m) can act at the open of
bar m+1 at the earliest.

**Consumer rules for the replay engine.** These are audit items for Antigravity's engine, from the completeness check:
1. **Open (MOO / 09:30) decisions read row 569** of that day, or the previous session's row 959. Row 570 already contains the 09:30
   bar's high, low, close and volume, which is 1 minute of look-ahead for an open order.
2. **A limit or stop formed from row m can fill on bar m+1 or later, never on bar m itself.** Today `engine.py` tests bar m's own
   high and low (`:587-599`, `:615-622`).
3. **Close (MOC) decisions read row 958 or earlier.**
4. **The key column is `minute`, with values 569..959.** Never join by `asof` or by a bar-start clock string.
5. **Calibration-only fields in `input_interface.py` must not use the L1_ .. L4_ prefixes** (`L1_calm_prev`, `L1_ruleA_daily`,
   `L2_support_dist_atr`, `L3_cs_bp`, ...). Please rename them `CAL_*`. Otherwise they collide with matrix columns that have
   different definitions.

**Row set.**
- Every session in the 1-minute file up to 2023-12-31: 2,012 sessions.
- No day is dropped by its end-of-day bar count.
- Full sessions: rows 569..959 (391 rows).
- The **15 scheduled early closes** come from the NYSE holiday calendar, which is known in advance. Their rows are 569..779 (09:30-12:59):
  2016-11-25, 2017-07-03, 2017-11-24, 2018-07-03, 2018-11-23, 2018-12-24, 2019-07-03, 2019-11-29, 2019-12-24, 2020-11-27,
  2020-12-24, 2021-11-26, 2022-11-25, 2023-07-03, 2023-11-24.
- Prints at or after 13:00 on those days are extended-hours trades and are discarded. 7 of these days were wrongly kept as full
  days before.

**Files.**
- Layout: `minute_matrix/v1/<block>/<year>.parquet`.
- Every block has exactly the same rows in the same order (date, minute), checked against `minute_matrix/v1/_rows/<year>.parquet`.
- Values are float32 unless stated. NaN = not computable yet (warm-up, not yet known, outside a frozen window); it never means 0.
  0 is a real value.

**Bar series behind the higher-timeframe columns.**
- Frozen grids (`context_lib.TF_ENDS`): 15m (26 bars), 1h (6 x 60 min + a 30-minute 15:30 stub), 4h (09:30-13:29, 13:30-15:59),
  daily, and the 1m series.
- On early-close days, the minutes after 12:59 are filled as flat synthetic bars (last price, volume 0) so the 390-minute grids are
  unchanged. These minutes have no matrix row. A real trader knows the afternoon is empty, so this is causal.
- A minute missing inside a session is forward-filled (last price, volume 0) and flagged `B_ffill` (see section 2).
- A higher-timeframe column on row (d, m) uses the last bar whose last minute index `endm <= t`. Lookup:
  `searchsorted(key, d*1000 + t, side='right') - 1` with `key = day*1000 + endm`.
- On the pre-open row, t = -1, so the lookup returns the previous session's last bar.
- **Daily, 4h and the last 1h bar of day d therefore appear only from row 959 of day d.**

## 2. Block `base` (prefix `B_`)
| column | dtype | known at / definition |
|---|---|---|
| `B_open`, `B_high`, `B_low`, `B_close`, `B_volume` | float32 | the 1-minute bar `minute` (NaN on 569) |
| `B_ffill` | int8 | 1 = no print in this minute (price carried, volume 0): halts (2020-03-09/12/16/18), feed gaps, 2019-08-12 after 15:31 |
| `B_ffill_run` | int16 | consecutive forward-filled minutes up to and including this one |
| `B_half_day` | int8 | 1 on the 15 scheduled early closes (known in advance) |
| `B_day_index` | int16 | 0 on 2016-01-04, +1 per session |
| `B_minutes_to_close` | int16 | minutes from `asof` to the session close (16:00, or 13:00 on early closes): 0 on the last row, 390 / 210 on 569 |
| `B_prev_close` | float32 | previous session's last 1-minute close (all rows) |
| `B_prev_close_off` | float32 | previous session's OFFICIAL close (`spy_daily.csv`), known after 16:00 the day before |
| `B_session_open` | float32 | 09:30 1-minute open (from row 570; NaN on 569) |
| `B_gap_bp` | float32 | (B_session_open / B_prev_close - 1) x 1e4, from row 570 |
| `B_hi_sofar`, `B_lo_sofar` | float32 | session high / low up to this bar |
| `B_vwap_hlc3` | float32 | cumulative 1-minute (H+L+C)/3 weighted by volume since 09:30. NOT the frozen Layer 3d "session VWAP" (bar OHLC/4) |
| `B_F{tf}_open/_high/_low/_volume` (tf = 15m, 1h, 4h, daily) | float32 | the FORMING bar of tf, from its first minute up to and including this one |
| `B_F{tf}_min_in` | int16 | minutes of the forming bar so far (1 .. bar length) |
| `B_F{tf}_done` | int8 | 1 on the bar's last minute (the bar is complete at this row's `asof`) |
| `B_age_{tf}` (tf = 15m, 1h, 4h, daily) | int16 | session minutes from the close of the last COMPLETED tf bar to `asof` (0 = it closed with this row; -1 = no bar yet). The 1m bar always closes with its row |

## 3. Block `L1` (prefix `L1_`; frozen Layer 1 v3)
Timeframes and N: `1m` 5, `15m` 5, `1h` 4, `4h` 3, `daily` 3. Swing high: h[i] > max of the N bars before and >= max of the N bars
after (lows mirrored).

**Known-at rule.** A pivot at bar i is known at the CLOSE of bar i+N, never at bar i. Every L1 column of tf is the value at the
close of the last completed tf bar.

| column (for each tf) | values | definition |
|---|---|---|
| `L1_state_{tf}` | -2, -1, +1, +2 | combined state (confirmed down, new down, new up, confirmed up); NaN during warm-up |
| `L1_ruleA_{tf}` | -1, 0, +1 | last two known swing highs AND lows higher (+1) / lower (-1) / else 0; NaN until 2 H and 2 L are known |
| `L1_ruleB_{tf}` | -1, +1 | sticky break of the latest known swing by a tf close; NaN before the first break |
| `L1_lastH_{tf}`, `L1_lastL_{tf}` | price | latest known swing high / low |
| `L1_prevH_{tf}`, `L1_prevL_{tf}` | price | the one before (Hs[-2], Ls[-2]) |
| `L1_labH_{tf}` | +1 HH, 0 EH, -1 LH | the latest H against the previous H |
| `L1_labL_{tf}` | +1 HL, 0 EL, -1 LL | the latest L against the previous L |
| `L1_dH_bp_{tf}`, `L1_dL_bp_{tf}` | bp | (B_close - lastH) / B_close x 1e4, and the same for lastL. Minute-fresh price against completed-bar levels; on 569 the price is B_prev_close |
| `L1_pivage_{tf}` | tf bars | completed tf bars since the latest pivot became known (0 = known at the last completed bar) |
| `L1_pivkind_{tf}` | +1 H, -1 L | kind of that latest known pivot |
| `L1_stage_{tf}` | tf bars | completed tf bars since `L1_state_{tf}` last changed |
| `L1_atr_bp_{tf}` | bp | ATR(14, Wilder EWM; context_lib) of the last completed bar, / its close x 1e4. A helper, not an identification item |

**Volatility reading (frozen Layer 1 companion).**
| column | definition |
|---|---|
| `L1_rv60_bp` | sqrt(sum of squared 1-minute log returns over the last min(60, t+1) minutes x 60 / min(60, t+1)) x 1e4. The first return of a day is open -> close of the 09:30 bar. NaN on 569 |
| `L1_rv60_n` | min(60, t+1): minutes actually in the window (before 10:29 the value is a scaled-up shorter window) |
| `L1_tod_prof` | **CAUSAL refit (owner item 3)** of the time-of-day factor. For day d: mean \|60-minute forward move\| at the 61 grid minutes (10:00..15:00 closes), over the previous <= 252 full sessions strictly before d, divided by their overall mean, then interpolated per minute (flat outside 10:00-15:00). NaN until 60 prior sessions exist. Early closes are excluded from the fit |
| `L1_volread_bp` | L1_rv60_bp x L1_tod_prof (the frozen reading, now causal) |

5m and 30m are not frozen timeframes and are not in L1. Antigravity's AFML block may carry them under its own prefix.

## 4. Block `L2` (prefix `L2_`; frozen Layer 2 levels + touch rule)
**Day levels**, known before the open, constant through the day:
- `PDH`, `PDL`, `PDC` (prior session's 1-minute high, low, last close);
- `PWH`, `PWL`, `wPOC`, `wVAH`, `wVAL` (prior W-FRI week);
- `PMH`, `PML` (prior calendar month);
- `POC`, `VAH`, `VAL` (prior session profile, $0.10 bins, 70% value area);
- `ORH`, `ORL` (the 09:30-09:59 range), known from **row 599** (asof 10:00), NaN before.

Early-close sessions count as real sessions for every day level. For example, PDH on the Monday after Thanksgiving is the Friday
half-day's high.

| column (for each level X of the 15) | definition |
|---|---|
| `L2_X_px` | level price (NaN while not known) |
| `L2_X_d_bp` | (B_close - level) / B_close x 1e4; on 569 against B_prev_close |
| `L2_X_touch` | **frozen touch rule** on this row: +1 = test from above (previous close above level + band, this bar's low <= level + band); -1 = mirror; 0 = no touch. Evaluated only for t = 30..330 (10:00-15:00 bars, frozen window), NaN outside. 30-minute lock after a touch (frozen). Uses the previous bar's close and this bar's high / low, final at this row's close |
| `L2_X_ntouch` | touches of X so far today, this row included. `L2_X_ntouch == 1 & L2_X_touch != 0` is the first touch |

**Touch band (CAUSAL refit, owner item 3).**
- `L2_M60_bp` = max(L1_rv60_bp x L1_tod_prof x scale_d, 3).
- scale_d = median \|60-minute forward move\| / median predicted move, both over the same previous <= 252 full sessions (strictly
  before d) at the 61 grid minutes.
- `L2_band_bp` = 0.1 x L2_M60_bp, and the band in price is level x band_bp / 1e4.
- NaN until 60 prior sessions exist, so there are no touches before then.
- The old 2022 forward-move fit is not used anywhere.

**Swing levels** (frozen Layer 2): every 15m, 1h, 4h and daily Layer 1 pivot becomes a level.
- It is active from its confirmation (known at the close of bar i+N) until the close of a bar OF ITS OWN timeframe beyond it.
- A 1-minute or lower-timeframe poke does not deactivate it.
- Per tf (`15m`, `1h`, `4h`, `daily`), over the levels active at this row:

| column | definition |
|---|---|
| `L2_sw{tf}_up1_d_bp`, `L2_sw{tf}_up2_d_bp` | distance of the nearest / second-nearest active level ABOVE B_close (bp, negative) |
| `L2_sw{tf}_dn1_d_bp`, `L2_sw{tf}_dn2_d_bp` | nearest / second-nearest active level BELOW (bp, positive) |
| `L2_sw{tf}_up1_kind`, `L2_sw{tf}_dn1_kind` | +1 = from a swing high (resistance origin), -1 = from a swing low |
| `L2_sw{tf}_up1_age`, `L2_sw{tf}_dn1_age` | tf bars since the level became known |
| `L2_sw{tf}_up1_ntouch`, `L2_sw{tf}_dn1_ntouch` | frozen-rule touches of that level since it became known (all days) |
| `L2_sw{tf}_n_up_1pct`, `L2_sw{tf}_n_dn_1pct` | count of active levels within 1% above / below. The 1% is an operational choice, not frozen; an A100 range can replace it |
| `L2_sw{tf}_touch` | touch side on this row by any active level of tf (same rule, window and lock as the day levels, per level). Frozen scan scope: levels within 3% of today's 09:30 open |
| `L2_sw{tf}_touch_fresh` | 1 if a level touched on this row had no earlier touch |

## 5. Block `L3a` (prefix `L3a_`; frozen Layer 3 step 3a)
For tf in `1m`, `15m`, `1h`, `4h`, `daily`. Slot baseline = median volume of the SAME slot over the previous 20 sessions. It is
known before the open, so the current slot's baseline is causal.

| column | definition |
|---|---|
| `L3a_rvol_{tf}` | volume / slot median, for the last completed bar |
| `L3a_cls_{tf}` | 0 low (<= 0.7), 1 normal, 2 high (>= 1.5), 3 ultra (>= 2.5) of that bar |
| `L3a_surge_{tf}` | 1 if that bar's volume > slot median + 2 SD (Dormeier) |
| `L3a_norm_now_{tf}` | slot median of the bar the current minute belongs to (known before the open) |
| `L3a_xform_ratio_{tf}` (15m, 1h, 4h, daily) | **extra, not frozen:** forming-bar volume so far / slot median. It is biased low early in a bar; read it with `B_F{tf}_min_in` |

NaN for the first 20 sessions (2016-01-04 .. 2016-02-01). Class and surge are NaN wherever rvol is NaN.

## 6. Block `L4` (prefix `L4_`; Wave 1A part = context + Playbooks B and E)
**Context known before the open.** VIX is lagged one full session (owner): the VIX close of day d is used from row 569 of day d+1.

| column | definition |
|---|---|
| `L4_vix_prev` | VIX close of the previous session |
| `L4_vix_prev_ewm` | EWM(alpha 0.05) of VIX closes up to the previous session |
| `L4_vix_pct252_prev` | percentile of the previous session's VIX within its previous 252 sessions (no future rows) |
| `L4_dow` | 0 = Monday .. 4 = Friday |
| `L4_tdom`, `L4_tdom_rev` | trading day of the month (1 = first) and trading days left in the month (0 = last), from the exchange calendar, known in advance |
| `L4_opex_week`, `L4_opex_day` | the week containing the 3rd Friday of the month / that Friday |

**Playbook B (Connors cumulative RSI(2) dip-buy).**
- Inputs: official daily bars, forward total-return adjusted (dividends up to day k only), as in `playbook_B_v1.py`.
- `_prev` columns are the frozen values at the previous session's official close.
- `_now` columns recompute the same formula with the current 1-minute close standing in for today's close, so they are causal on every
  row; on row 958 they are the MOC-decidable version. Today's dividend factor is used only if today is the ex-date: ex-dates are
  declared in advance.

| column | definition |
|---|---|
| `L4_B_cumrsi2_prev`, `L4_B_cumrsi2_now` | RSI(2) today + RSI(2) previous day, on adjusted closes |
| `L4_B_above200_prev`, `L4_B_above200_now` | adjusted close > its SMA(200) |
| `L4_B_signal_prev`, `L4_B_signal_now` | cumRSI2 < 35 AND above SMA(200) (the frozen base rule) |
| `L4_B_sma5_prev`, `L4_B_exit_now` | SMA(5) of adjusted closes; exit_now = the current adjusted price > SMA(5) with today's price included |
| `L4_B_relvol_prev` | official daily volume / median of the 20 sessions before (previous session) |
| `L4_B_supdist_prev` | (adjusted close - nearest support among daily swing low, previous-day low, previous-week low, SMA200) / ATR14 (previous session); NaN if none is below |
| `L4_B_ruleA_adj_prev` | Rule A (N = 3) on ADJUSTED OFFICIAL daily bars. Not L1_ruleA_daily, which uses panel 1-minute daily bars |

The 2016-19 median of Corwin-Schultz (`cs_med`) is in-sample and is NOT provided; the Corwin-Schultz value itself belongs to the
AFML block.

**Playbook E (late-day fade).** Values exist only on row 958 (asof 15:59), except `sd60`.

| column | definition |
|---|---|
| `L4_E_r10` | close of bar 958 / close of bar 949 - 1 (15:50 -> 15:59) |
| `L4_E_sd60` | SD of r10 over the previous 60 sessions (all rows of the day) |
| `L4_E_fire` | \|r10\| > 1.5 x sd60 (frozen base rule) |
| `L4_E_side` | -sign(r10) |
| `L4_E_posr` | (close 958 - session low) / (session high - low), over bars 570..958 |
| `L4_E_vrel` | volume of bars 950..958 / median of the same window over the previous 20 sessions |
| `L4_E_calm_prev` | previous VIX < 35 and previous VIX < its EWM (prior day) |
| `L4_E_ruleA_adj_prev` | Rule A on adjusted official daily bars, previous close |

**Wave 2 adds** `L4_s_<SETUP>_<tf>_age`, the 72 kit setups plus 4h Crabel ID. Each is the age in tf bars since the setup fired on a
completed bar; 0 = it fired on the last completed bar.

## 7. Blocks of other waves (prefix ownership - no two builders write the same prefix)
| prefix | builder | content |
|---|---|---|
| `L1_dalton_*`, `L2_dalton_*`, `L3_dalton_*` | Antigravity (Wave 1B) | Dalton AMT / market profile |
| `AFML_*` | Antigravity (Wave 1B) | FFD, Corwin-Schultz, Roll, Amihud, VPIN, entropy. FFD d* and entropy bins use expanding refits only (owner item 7) |
| `L3d_*`, `L3e_*` | Antigravity (Wave 1C) | momentum readings, volume flow, volume-weighted Weis wave as an extra |
| `L3b_*` | Claude (Wave 2) | 40 Nison codes as `L3b_<CODE>_<tf>_age`, plus `L3b_x_3WSsym_<tf>_age` (symmetric three white soldiers, extra) |
| `L3c_*` | Claude (Wave 2) | causal volume sequences (WV / SOT rebuilt as a stream). Confirmation `c` / climax `x` are stamped on the bar where they complete (owner item 2), with a `pending` state. Also Crabel states |
| `CAL_*` | Antigravity engine only | calibration fields; never in the matrix |
| `PRIOR_*` | separate lookup table `PRIOR_TABLE_v1.parquet` keyed by (source, code, tf), not broadcast into rows | Bulkowski chart / candle book claims, marked "author's claim; US stocks; book published 2021 with data through 2020" |

The own 2016-19 pattern rates (`PATTERN_PRIORS_own_2016_19_v1.csv`) are NOT inputs. They are hit rates against hindsight truth on
2016-19, so they are never known on a 2016-19 row.

## 8. Checks shipped with every block
1. **Look-ahead check.**
   - Rebuild with every input cut at 2020-12-31: all rows up to 2020-12-31 must be identical, cell for cell (NaN = NaN).
   - Rebuild cut INTRADAY at 2020-12-31 11:40 (row 700): all rows up to (2020-12-31, 700) must be identical. This catches any
     forming-bar leak.
2. Row-set identity against `_rows`; dtype table; NaN share per column per year.
3. 10 sample minutes printed per block for an eye check against a chart.

## 9. Wave 1A delivery (22 Nov 2026, 18:25 AEST)
**Where the files are:**
- Laptop: `D:\0dte\ibkr_analysis\minute_matrix\v1\{_rows,base,L1,L2,L3a,L4}\<year>.parquet` (SHA256SUMS_v1.txt beside them).
- train2: `~/mm/out/full/` (same files). Look-ahead builds: `~/mm/out/cutday/`, `~/mm/out/cutintra/`.

**Size:** 783,992 rows (1,997 full sessions x 391 + 15 early closes x 211). There are 293 feature columns, and the 4 key columns
repeat in every block:

| block | columns |
|---|---|
| base | 45 |
| L1 | 79 |
| L2 | 118 |
| L3a | 24 |
| L4 | 27 |

Every column with its dtype and NaN share is in `anatomy\MINUTE_MATRIX_COLUMNS_v1.csv`.

**Build:** `minute_matrix_v1.py build ...` on train2, 8 processes, 3 variants (full / cutday / cutintra): 70 s.
**Checks:** `minute_matrix_check_v1.py`, report `minute_matrix\v1\CHECK_v1.txt`.

1. **Look-ahead check.** Every block passed with 0 mismatched cells:
   - cut at 2020-12-31: L1 40.7 M cells, L2 59.8 M, L3a 13.7 M, L4 15.2 M, base 24.0 M;
   - cut intraday at 2020-12-31 11:40 (row 700): same blocks, 0 mismatches.
2. **Agreement with existing outputs.**
   - Daily Rule A at the 15:59 close equals the condition map on 100% of 1,951 days; 4h on 99.13%, 1h on 99.54%. The small
     differences come from the 15 early closes now being real sessions.
   - Daily rvol: median difference 0.003.
   - Playbook B: all 67 / 67 BASE entries have `L4_B_signal_prev = 1` on the next session.
   - Playbook E: matrix fire days = blotter entries exactly (238 / 238, none extra).
   - Day-level touches in 2022-23 equal the frozen touch file within a few per level, for example PDH 268 vs 269 and ORH 524 vs 524.
     The band is now causal.
   - Swing-level 4h and daily touches are higher than in the frozen file (237 vs 218, 180 vs 136 a year). The frozen run had only
     2022-23 data, so it had no older unbroken levels; the matrix keeps 2016-21 levels active until a close beyond them.
3. **Other values.**
   - Forward-filled minutes: 104 on 8 sessions (2019-08-12: 30; the four March 2020 halt days: 14 each).
   - ORH / ORL first known at minute 599.
   - The touch band starts 2016-03-31, after 60 prior sessions.
   - Columns that are mostly NaN by design: `L4_E_*` exist only on row 958; `L2_sw4h_up2` and `L2_swdaily_up2` are often empty in
     uptrends.

## 10. Wave 2 block `L3b` (delivered 22 Nov 2026, 18:45 AEST)
Builder: `minute_matrix_w2_v1.py`. Detector: the frozen `nison_patterns.detect`, unchanged. Trend input = the frozen Layer 1
state of the same timeframe.

**Columns** (`L3b_<CODE>_<tf>_age`), 205 in total:
- 40 codes x 5 timeframes (`1m`, `15m`, `1h`, `4h`, `daily`). `+` in a code is written `p`: `HMp`, `IHp`.
- Plus the extra `L3b_x_3WSsym_<tf>_age`, three white soldiers mirrored on the frozen three black crows: prior trend DOWN,
  where the frozen 3WS says "not up".

**Value:** completed tf bars since the code last fired on a COMPLETED bar.
- 0 = it fired on the last completed bar, so a 15m code shows 0 from the bar's closing row for the next 15 rows.
- 9999 = it has not fired since 2016-01-04.
- NaN = detector warm-up (first 20 bars of the series).

**Checks:**
- Look-ahead (cut 2020-12-31 and intraday 11:40): 0 mismatched cells in 102.5 M.
- Against the stored `nison_flags_<tf>.csv.gz`, share of stored flags reproduced: 1m 99.5%, 15m 99.3%, 1h 99.2%, 4h 98.8%,
  daily 99.3%. Every difference falls on the 15 early closes and the days just after them, which now use real half-day sessions
  (the detector carries 20-bar baselines).

## 11. Wave 2 block `L3c` (delivered 22 Nov 2026, ~19:05 AEST)
**Volume sequences** (rules of `sequences_v2.py`). 12 codes x 5 timeframes x 5 columns = 300 columns.

The 12 codes:
- bar-local: SV, TV, ST, STx, DT, DTx;
- swing-based: WV-, WV+, SOT-h, SOT-l, SOT+h, SOT+l, written `WVm`, `WVp`, `SOTmh`, `SOTml`, `SOTph`, `SOTpl`.

| column | meaning |
|---|---|
| `L3c_<code>_<tf>_age` | completed tf bars since the code's event bar (pattern known) |
| `L3c_<code>_<tf>_c_age` | bars since a confirmation. **Owner item 2:** stamped on the CONFIRMING bar (a close beyond the far end of the sequence within 3 bars; 1m / 15m same day), never on the event bar |
| `L3c_<code>_<tf>_cA` | 1 if the most recent confirmation was against a confirmed trend of the next timeframe up (the `!` tag), known at the event bar |
| `L3c_<code>_<tf>_x_age` | bars since a climax failure (volume >= 2.5x in the sequence, then the next bar closes beyond it in the old direction), stamped on that next bar |
| `L3c_<code>_<tf>_pend` | 1 while the most recent event awaits confirmation. It is cleared on the bar that confirms it or on the last-chance bar that does not |

**WV / SOT are rebuilt as a stream (owner item 1).**
- Each pivot is processed when it becomes known (pivot bar + N), against the alternating swing list as it stood at that moment.
- A later, more extreme pivot of the same kind replaces the last one from its own known bar on. Nothing is removed afterwards.

**Crabel states** (rules of `contraction_v1.py`):
- `L3c_<NR4|NR7|ID|IDNR4|2NR|3NR|4NR|8NR|WS4|WS7>_<15m|1h|4h|daily>_age`, 40 columns.
- `L3c_EE2_dir` from row 574 (09:35, first 5m bar), `L3c_EE1_dir` from row 579 (09:40). Both are NaN before then and in the
  10 / 20-day warm-up.
- `L3c_EEF`: 1 from the row where the early-entry failure happens (row 574 + 5k), 0 before; NaN on days without an early entry.
- `L3c_TDu` / `L3c_TDd`: the live trend-day state of the last completed 30m bar, from 11:00 (row 659).
- These five are manual-review items.

**Checks:**
1. Look-ahead (cut 2020-12-31 and intraday 11:40): 0 mismatched cells in 171 M.
2. Against the stored `sequences_flags_<tf>`: the bar-local codes match about 99%.
3. WV / SOT: the stream reproduces nearly every stored event (for example 15m WV- 706 / 716) and finds 10-15% more. Those are the
   events the stored files dropped through the later-pivot filter, which the inventory measured at 7.8-15.4%.
4. Confirmations, against the stored event tables, land on the same bar for 98.9% (15m), 98.0% (1h), 97.8% (4h) and 96.5% (daily);
   the "against" tags reproduce too.

## 12. Wave 2 block `L4s` (delivered 22 Nov 2026, 18:45 AEST)
**Source:** `a100_signals_v1.build_events`, the 72 setup x timeframe combinations that passed identification. That file holds the
owner's confidential rule, so the block is BUILT ON THE LAPTOP; only event ages leave it. The OWN_rev thresholds appear nowhere.

**Columns:** `L4s_<SETUP>_<tf>_age`, 72 in total: completed tf bars since the setup fired. 0 = it fired on the last completed bar;
9999 = not since the start; NaN before bar 260 (the kit's warm-up).

**Causal fixes against the kit:**
1. Harmonics (Bat / Crab / Gartley / XABCD / AB=CD) and the V-top take their X-A-B-C (or A-B) swings from the alternating list as
   it stood when the last swing became known. The kit used the final list, which drops a swing later replaced by a more extreme one.
2. CONNORS_R5 and GIOT_VIX90 use day t's VIX close, so they appear from the next session's row 569 (VIX lagged one session).
   Every other daily rule appears from row 959 of its day (the panel's 15:59 close).

**Not repeated here:** 4h Crabel ID is `L3c_ID_4h_age`.

**Checks:**
- Look-ahead (cut 2020-12-31 and intraday 11:40): 0 mismatched cells in 37.3 M.
- The unchanged kit builder run on the old day set: every combination's events are reproduced at 95.9-100%. The streamed
  harmonics and V-top add a few events the final-list version had dropped; the rest of the differences fall on the early closes.

## 13. Full matrix (Wave 1A + Wave 2), 22 Nov 2026 18:45 AEST
**Size:** 915 feature columns over 783,992 rows; 327 MB on disk.

| block | columns |
|---|---|
| base | 45 |
| L1 | 79 |
| L2 | 118 |
| L3a | 24 |
| L4 | 27 |
| L3b | 205 |
| L3c | 345 |
| L4s | 72 |

**Where:** laptop `D:\0dte\ibkr_analysis\minute_matrix\v1\`; train2 `~/mm/out/full/`. Checksums are in `SHA256SUMS_v1.txt`.
**Look-ahead:** every block passed with 0 mismatched cells at both cuts.
