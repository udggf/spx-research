# Pre-registration: Full-Grid Out-of-Sample Optimisation of "Dip-buy calls v2.0" (SPY Options)

- **Written:** 2026-11-25 13:08 AEST (before running any Step 0 or grid option script)
- **Author:** Antigravity (following `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-v2-grid-optimisation_v1.md`)
- **Workspace:** `D:\0dte\ibkr_analysis\anatomy` (research only; new files only; zero edits to existing files)
- **Confidentiality boundary:** Never open, read, or reference `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`, `reversal_0dte_quotes_v*.py`, or `optB_partAV_reversal_exit_v1.py`.

---

## 1. Engine, Data, and Execution Rules (Fixed)

- **SPY daily + dividends (1993–20 Nov 2026):** `optB_out_v1\stitched_daily_now.csv`, `optB_out_v1\stitched_div_now.csv`.
- **VIX daily closes:** `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` (`DATE` `%m/%d/%Y`, `CLOSE`, reindexed onto SPY trading dates `d`, exactly as in `optB_partAR_highvix_explore_v1.py`).
- **SPY EOD option quotes (2014–2025):** `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` (`right == "call"`, columns `date, expiry, strike, right, bid, ask`), window `2014-01-02` to `2025-12-23`.
- **Core signal engine:** Executed directly from the top of `optB_gemini_dip_filter_v1.py` (everything before `LINES = (`), giving `d, o, h, l, c, ac, ao, ah, al, r2, cum, sma5, sma200, rtr, ex5, above200, E, BRK, REJ, two, skip12, book, B0, COMM=0.009`.
- **Depth indicators (matching `optB_partAX` and `optB_partBB`):**
  - Bollinger band `(20, k)`: `ma20 = rolling(20).mean()`, `sd20 = rolling(20).std(ddof=0)` on `ac`; condition `B0(ac < ma20 - k * sd20)`.
  - Fall depth `m`: `sdr = Series(rtr).rolling(20).std(ddof=1).shift(1)` (prior 20 daily returns, zero look-ahead); condition `B0(rtr <= -m * sdr)`.
- **One position at a time (per trigger):** Scan trading days `i` in `[lo, hi]`; if `i <= busy` or signal is false, skip; else compute exit index `k` from SPY closes and set `busy = k`.
- **Exits:**
  - `X0` (normal exit): first close `k` in `range(i + 1, min(i + 11, n))` with `ac[k] > sma5[k]`, else `min(i + 10, n - 1)` (10-trading-day cap, matching `optB_partAX` and `optB_partBB`).
  - Fixed `N` trading days (`N` in `{1, 2, 3, 4, 5, 7, 10}`): `k = min(i + N, n - 1)`.
- **Option execution (`CO = $0.007`/share each side):**
  - Entry at signal close `d[i]`: earliest listed expiry `ex` with `(ex - d[i]).days >= md`.
  - Filter quotes on `(d[i], ex)` to `ask >= 0.05` and `ask >= bid`.
  - Select listed strike `K` nearest to `m * c[i]`; reject trade if `abs(K - m * c[i]) > max(2.0, 0.006 * c[i])`.
  - Entry price `a = ask`.
  - Expiry clamp: `kk = k` if `d[k] <= ex`, else last trading day `j` in `i + 1 .. k` with `d[j] <= ex`.
  - Exit price `b_end = bid` at `(d[kk], ex, K)`. If entry quote or final exit bid is missing or non-finite, drop the trade and record it in the dropped-quote count.
  - **Partial exit:**
    - `none`: `r = (b_end - a - 2 * CO) / a`.
    - `1.5x` or `2.0x` (`mult` in `{1.5, 2.0}`): scan `j` in `i + 1 .. kk` (inclusive) for the first close where `(d[j], ex, K)` has a finite `bid >= mult * a`. If found, half 1 exits at `b1 = bid[j]` and half 2 exits at `b2 = b_end`; otherwise both halves exit at `b_end`. Net return `r = 0.5 * ((b1 - a - 2 * CO) / a) + 0.5 * ((b2 - a - 2 * CO) / a)`. Missing intermediate quotes simply do not trigger an early partial sale; missing final exit quote at `kk` drops the trade.

---

## 2. Step 0 Baseline Reproduction Targets (Mandatory Gate)

Before running the grid, `ag_dip_grid_v1.py --step0` must reproduce every digit below:

| Line | Expected Trades | Expected Winners | Expected Mean / Trade | Extra Check |
|---|---|---|---|---|
| A: `1.05x >= 30d, 5 days` (`2014–2025`) | `20` | `75%` | `+50.9%` | `optB_partAX` ("F exit X4") |
| B: `1.02x >= 7d, X0` (`2014–2025`) | `33` | `61%` | `+38.5%` | Score `+8.89%` (`2014–19`), `+7.93%` (`2020–25`) |
| v1.2 all: `1.00x >= 7d, X0` (`2014–2025`) | `82` | `66%` | `+19.4%` | `2014–19 -1.4%`, `2020–25 +39.3%` |
| v1.2 SPY shares (`1994–2026`) | `215` | `79%` | `+0.70%` | `optB_partAN` engine |

If any digit fails to match, STOP and resolve before running the grid.

---

## 3. Full Grid Specification (96,480 Combinations Total)

Each trigger is searched on its own.

### Trigger A — Fear (`14,400` combinations)
- **Signal:** `B0(vix >= v_thr)` if `rsi is None`, else `B0(cum < rsi) & B0(vix >= v_thr)` (no 200-day average condition).
- `rsi`: `[25, 35, 45, None]` (4)
- `vix >=`: `[25, 28, 30, 32, 35]` (5)
- `strike`: `[1.00, 1.02, 1.03, 1.05, 1.07, 1.10]` (6)
- `expiry >=`: `[7, 14, 30, 45, 60]` (5)
- `exit`: `[X0, 1, 2, 3, 4, 5, 7, 10]` (8)
- `partial`: `[1.5x, 2.0x, none]` (3)
- **Count:** `4 * 5 * 6 * 5 * 8 * 3 = 14,400`
- **Baseline A:** `rsi=35, vix=30, strike=1.05, expiry=30, exit=5, partial=none`.

### Trigger B — Deep (`77,760` combinations)
- **Signal:** `base(rsi, ema_ver) & (bb_mask | fall_mask) & ~B0(vix >= 30)`, where `v1.0 = B0(cum < rsi) & above200`, `v1.1 = v1.0 & ~two`, `v1.2 = v1.1 & ~skip12`.
- `rsi`: `[25, 35, 45]` (3)
- `bb_k`: `[1.5, 2.0, 2.5, off]` × `fall_m`: `[1.0, 1.5, 2.0, off]` excluding `(off, off)` (15)
- `ema_ver`: `[v1.0, v1.1, v1.2]` (3)
- `strike`: `[0.97, 0.99, 1.00, 1.02, 1.03, 1.05]` (6)
- `expiry >=`: `[7, 14, 21, 30]` (4)
- `exit`: `[X0, 1, 2, 3, 4, 5, 7, 10]` (8)
- `partial`: `[1.5x, 2.0x, none]` (3)
- **Count:** `3 * 15 * 3 * 6 * 4 * 8 * 3 = 77,760`
- **Baseline B:** `rsi=35, bb_k=2.0, fall_m=1.5, ema_ver=v1.2, strike=1.02, expiry=7, exit=X0, partial=none`.

### Trigger C — Ordinary (`4,320` combinations)
- **Fixed reading of "not deep":** `base(rsi, ema_ver) & ~deep0 & ~B0(vix >= 30)`, where `deep0 = B0(ac < ma20 - 2.0 * sd20) | B0(rtr <= -1.5 * sdr)` (v2.0's deep-dip boundary, held fixed so Trigger C is tested independently).
- `rsi`: `[25, 35, 45]` (3)
- `ema_ver`: `[v1.0, v1.1, v1.2]` (3)
- `strike`: `[0.95, 0.97, 0.99, 1.00, 1.02]` (5)
- `expiry >=`: `[7, 14, 21, 30]` (4)
- `exit`: `[X0, 1, 2, 3, 4, 5, 7, 10]` (8)
- `partial`: `[1.5x, 2.0x, none]` (3)
- **Count:** `3 * 3 * 5 * 4 * 8 * 3 = 4,320`
- **Baseline C:** `rsi=35, ema_ver=v1.2, strike=1.00, expiry=7, exit=X0, partial=none`.

---

## 4. Scoring, Folds, and Fixed Judging Rules (Do Not Change After Running)

- **Score ("money a year at 10% sizing"):**
  `score = sum(ln(max(1 + 0.10 * r, 1e-9))) / years * 100`.
- **Folds (assigned by entry date `d[i]`):**
  - Trigger A: Fold 1 = `2014-01-02 .. 2021-12-31` (`8.0` yrs), Fold 2 = `2022-01-01 .. 2025-12-23` (`4.0` yrs). Min trades per fold = `6`.
  - Triggers B & C: Fold 1 = `2014-01-02 .. 2019-12-31` (`6.0` yrs), Fold 2 = `2020-01-01 .. 2025-12-23` (`6.0` yrs). Min trades per fold = `8`.
- **Rule 1–2 (Out-of-sample hold, BOTH directions):**
  - Minimum trades met in BOTH folds (`n_f1 >= min_trades` and `n_f2 >= min_trades`).
  - Choosing on Fold 1: in the top 10% (`score_f1 >= 90th percentile` of all combinations in that trigger with `n_f1 >= min_trades`, computed strictly without peeking at Fold 2) AND `score_f2 > baseline_score_f2`.
  - Choosing on Fold 2: in the top 10% (`score_f2 >= 90th percentile` of all combinations in that trigger with `n_f2 >= min_trades`, computed strictly without peeking at Fold 1) AND `score_f1 > baseline_score_f1`.
- **Rule 3 (1994–2013 SPY shares, no option quotes):**
  - Using the combination's own signal and exit (`X0` or fixed `N` days; partial exit does not apply to shares) on `1994-01-03 .. 2013-12-31`, net share return `ac[k]/ac[i] - 1 - 0.009/c[i]`:
  - `sh_n > 0` AND `sh_mean > 0` AND `sh_winners >= 60.0%`.
- **Rule 4 (Plateau — >= 70% of 1-step neighbours beat baseline on BOTH folds):**
  - A 1-step neighbour differs in exactly ONE setting by one step along its ordered axis:
    - `rsi`: `[25, 35, 45, None]` (A) or `[25, 35, 45]` (B, C)
    - `vix`: `[25, 28, 30, 32, 35]`
    - `bb_k`: `[1.5, 2.0, 2.5, off]` (skipping invalid `(off, off)`)
    - `fall_m`: `[1.0, 1.5, 2.0, off]` (skipping invalid `(off, off)`)
    - `ema_ver`: `[v1.0, v1.1, v1.2]`
    - `strike`: ordered grid list per trigger
    - `expiry`: ordered grid list per trigger
    - `partial`: ordered by profit-taking strictness `[1.5x, 2.0x, none]`
    - `exit`: fixed exits ordered `[1, 2, 3, 4, 5, 7, 10]`; dynamic `X0` (typical hold 2–4 trading days) is symmetrically adjacent to fixed `{2, 3, 4}`.
  - A neighbour counts as beating the baseline iff it has `>= min_trades` in both folds AND `score_f1 > baseline_score_f1` AND `score_f2 > baseline_score_f2`.
  - Pass Rule 4 iff `passing_neighbours / total_neighbours >= 0.70`.
- **Rule 5 (Grid information check — Spearman rank correlation):**
  - Spearman rank correlation (`Series.rank().corr()`) between `score_f1` and `score_f2` across all combinations in the trigger meeting `>= min_trades` in BOTH folds. (Also log Spearman across all combinations with `>= 1` trade in both folds as a diagnostic.)
  - If primary Spearman `rho < 0.20`, verdict is `"the grid cannot choose settings for this trigger"` and NO winner is named.
- **Rule 6 (At most one v2.1 candidate per trigger):**
  - Only if Rule 5 passes (`rho >= 0.20`).
  - Among combinations passing Rules 1–4, select the single combination with the highest of its two "other fold" scores: `max(score_f1, score_f2)` (tie-break by `min(score_f1, score_f2)`, then total trades). Also note in the report whether selecting by `min(score_f1, score_f2)` would change the candidate.
  - If nothing passes Rules 1–5, verdict is `"keep v2.0"`.
- **Post-Step-6 sizing check (ONLY for any v2.1 candidate):**
  - Realized 2014–2025 trades compounded from `$5,000` (matching `optB_partBA_sizing_v1.py`) at `5% / 10% / 15% / 25% / 40%` per trade: end value and largest peak-to-trough drop, beside the baseline (current v2.0 sizes: A 15%, B 10%, C 5%).
- **Sanity / hand-audit rule:**
  - Any winning candidate (and especially anything with mean `> +100%` or winners `>= 90%`) will have 5 individual trades audited by hand directly against raw parquet quotes.
