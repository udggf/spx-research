> **Filing note (Claude, 24 Nov 2026 23:37 AEST / 13:37 UTC, clock-read):** plan written by Gemini from
> `PROMPT_GEMINI_2026-11-25_dip-buy-downtrend-filter_v1.md`, amended with six fixes, and pasted by the owner. Gemini cannot run
> code. Owner: "You takeover", so Claude files the text below verbatim, before any result, and then implements and runs it in
> `optB_gemini_dip_filter_v1.py`. The plan says the engine was "copied untouched": in fact Claude writes the script, reusing the
> engine's data, indicator and edge code and adding the watch, exit and next-open logic the plan defines. Any reading of an
> ambiguous point is written in the script docstring.

# Pre-Registration: SPY Daily Dip-Buy Structural Filter & Re-entry Tests (v1 — Amended)

- **Date locked:** 2026-11-24 23:34 AEST
- **Workspace:** `D:\0dte\ibkr_analysis\anatomy`
- **Engine:** Copied untouched from `optB_partY_dip_vs_continuation_v1.py` into `optB_gemini_dip_filter_v1.py`
- **Inputs (read-only):**
  - `optB_out_v1\stitched_daily_now.csv`
  - `optB_out_v1\stitched_div_now.csv`
  - `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` (Track 1 diagnostic only; covers `1990-01-02` to `2026-11-20`, dates formatted `MM/DD/YYYY`)
  - `D:\0dte\market_data\hf_gemini\cboe_vix3m_daily_pre20251103.csv` (Track 1 diagnostic only; covers `2009-09-18` to `2025-10-31` only)
- **Outputs:** `optB_out_v1\gemini_*` only
- **Total lines:** 10 lines (2 baselines + 8 pre-registered candidate lines; <= 12 cap; zero grid searches)

---

## 1. Common Definitions (Strictly Causal on Dividend-Adjusted OHLC)

All indicators on day `t` use data up to day `t`'s close only.
- `EMAs`: `EMA20`, `EMA60`, `EMA120`, `EMA250` computed identically to the copied engine.
- `SMA5`, `SMA200`, `RSI2` (Wilder, alpha = 1/2): computed identically to the copied engine.
- **v1.0 signal on day `t`:** `(RSI2[t] + RSI2[t-1] < 35)` AND `(Close[t] > SMA200[t])`.
- **Single-day EMA break of `e` on day `t`:** `(Close[t-1] > e[t-1])` AND `(Close[t] < e[t])`, for `e` in `{EMA20, EMA60, EMA120, EMA250}`.
- **Two-EMA break day (`two_ema_break[t]`):** count of `e` in `{EMA20, EMA60, EMA120, EMA250}` with a single-day EMA break on day `t` is `>= 2`.
- **EMA rejection of `e` on day `t` (`rej(e, t)`):** `(Close[t-1] < e[t-1])` AND `(High[t] >= e[t])` AND `(max(Open[t], Close[t]) <= e[t])`.
- **v1.2 skip condition on day `t`:** `rej(EMA20, k)` or `rej(EMA60, k)` is true for any `k` in `[t-5, t]`.
  - When skipped on signal day `t0`, define the **target rejecting EMA `e*`** as the EMA (`EMA20` or `EMA60`) with the most recent rejection in `[t0-5, t0]` (tie-breaker if both rejected on the same most-recent day: `EMA20`).
- **Normal exit:** first trading day `t > t_entry` with `Close[t] > SMA5[t]`.
- **Position rules:** one position at a time; no entry on an exit day; $0.009/share round-trip cost.
- **Execution sensitivity:** every line is executed and reported at (A) signal-day close (primary reading) AND (B) next trading day's open (`Open[t+1]`) for any entry or exit decision that requires day `t`'s close.

---

## 2. Track 1 — Read-Only Feature Separation Audit (0 Strategy Lines)

On the exact 266 trades of **v1.1**, compute the following strictly causal features at entry day `t`:
1. `fall_3d_atr`: `(Close[t-3] - Close[t]) / ATR14[t]`
2. `fall_5d_atr`: `(Close[t-5] - Close[t]) / ATR14[t]`
3. `gap_down_atr`: `(Close[t-1] - Open[t]) / ATR14[t]`
4. `close_pos_in_range`: `(Close[t] - Low[t]) / max(High[t] - Low[t], 1e-9)`
5. `dist_below_ema20_atr`: `(EMA20[t] - Close[t]) / ATR14[t]`
6. `dist_below_ema60_atr`: `(EMA60[t] - Close[t]) / ATR14[t]`
7. `days_since_50d_high`: trading days since `max(High[t-49..t])`
8. `emas_lost_5d`: count of `e` in `{EMA20, EMA60, EMA120, EMA250}` with `Close[t-5] > e[t-5]` and `Close[t] < e[t]`
9. `days_since_rej_20_60`: trading days since last `rej(EMA20)` or `rej(EMA60)` (capped at 20 if none)
10. `rel_volume_20`: `Volume[t] / SMA20(Volume)[t]`
11. `vix_chg_1d`: `VIX[t] - VIX[t-1]` (from `VIX_History.csv`, `1990-01-02` to `2026-11-20`, `MM/DD/YYYY`)
12. `vix_chg_5d`: `VIX[t] - VIX[t-5]` (from `VIX_History.csv`, `1990-01-02` to `2026-11-20`, `MM/DD/YYYY`)
13. `vix_vix3m_ratio`: `VIX[t] / VIX3M[t]` (**reported strictly on `2009-09-18` to `2025-10-31` only**, with exact trade counts reported for Discovery and Validation)

**Evaluation protocol (no rules fitted in this run):**
- Split v1.1 trades into **Discovery (`1994-01-01` to `2019-12-31`, base loser rate ~24%)** and **Validation (`2020-01-01` to `2026-11-20`, base loser rate ~26%)**.
- For each feature, report Winner median vs. Loser median, Winner mean vs. Loser mean, Rank-Biserial effect size, and Mann-Whitney U p-value in both halves.
  - **Multiple-testing rule:** Treat all Mann-Whitney U p-values as **descriptive only** (13 features tested). No feature is promoted on its p-value.
- **Fixed losing-side quartile tail:**
  - Identify the losing side from Discovery only: if `Discovery loser median > Discovery winner median`, the losing-side tail is `feature >= Q75_Discovery` (75th percentile of all Discovery v1.1 trades for that feature); if `Discovery loser median < Discovery winner median`, the losing-side tail is `feature <= Q25_Discovery` (25th percentile of all Discovery v1.1 trades). If Discovery medians are equal, direction is undefined and the feature cannot be marked consistent.
  - Apply that **exact fixed Discovery cut-off unchanged** to Validation (`2020-now`). Report tail trade count, tail loser count, and tail loser rate in both halves.
- Flag a feature as **consistent** ONLY if ALL THREE hold:
  1. Same sign of `(loser median - winner median)` in both Discovery and Validation;
  2. Tail loser rate `>= 40%` in that fixed losing-side quartile in both Discovery and Validation;
  3. At least `5` losers in that tail in Discovery AND at least `5` losers in that tail in Validation.

---

## 3. Track 2 & Track 3 — Pre-Registered Strategy Lines (10 Lines Total)

### Baselines
- **Line 1 — v1.1 (baseline):** v1.0 signal AND `not two_ema_break[t]`; normal exit.
- **Line 2 — v1.2 (reference):** v1.1 AND no `EMA20`/`EMA60` rejection in `[t-5, t]`; normal exit.

### Track 2: Re-entry After a v1.2 Rejection Skip
When a v1.1 signal on day `t0` is skipped solely due to the v1.2 rejection rule (and the strategy is flat), open a pending watch window for `t` in `[t0+1, t0+N]` storing `e*`.
- **Watch cancellation & fresh-signal precedence:**
  - If a **new v1.1 signal** fires on day `t` during an active watch, **cancel the existing watch and handle day `t` as a fresh v1.1 signal** (if not skipped by the v1.2 rejection rule, enter normally on day `t`; if skipped by the v1.2 rejection rule, open a new watch window starting from `t` with the newly computed `e*` and fresh `N`-day horizon).
  - Otherwise, cancel the watch immediately if `Close[t] > SMA5[t]`, `Close[t] <= SMA200[t]`, or `two_ema_break[t]` is true.
- **Re-entry lines:**
  - **Line 3 — v1.3a (Body reclaim, N=3):** v1.2 + enter during watch (`N = 3`) on first day `t` where `min(Open[t], Close[t]) > e*[t]` AND `Close[t] < SMA5[t]` AND `Close[t] > SMA200[t]` AND `not two_ema_break[t]`; normal exit.
  - **Line 4 — v1.3b (Body reclaim, N=5):** identical to **v1.3a** with `N = 5`.
  - **Line 5 — v1.3c (Green-close reclaim, N=5):** identical to **v1.3b**, replacing body reclaim with `(Close[t] > e*[t]) AND (Close[t] > Open[t])`.

### Track 3A: Multi-Day Two-EMA Shock Protection
- **Line 6 — v1.4a (3-day shock cooldown):** v1.1, but skip if `two_ema_break[k]` is true for ANY `k` in `[t-3, t]`; normal exit.
- **Line 7 — v1.4b (5-day cumulative two-EMA loss):** v1.1, but skip if `emas_lost_5d[t] >= 2` (at least 2 of EMA `{20, 60, 120, 250}` had `Close[t-5] > e[t-5]` and `Close[t] < e[t]`); normal exit.

### Track 3B: Second-EMA & Broken-EMA Rejection Exit
Define **owner's candle-reading exit** for a trade entered on day `t0`:
- Initialize `S_init = {e in {EMA20, EMA60, EMA120, EMA250} : Close[t0-1] > e[t0-1]}`.
- Initialize `broken = {e in S_init : Close[t0] < e[t0]}` (captures an EMA broken on entry day `t0`).
- On each holding day `t > t0`:
  1. If `Close[t] > SMA5[t]`: exit at `Close[t]` (normal exit takes priority).
  2. For each `e` in `S_init`, if `(Close[t-1] > e[t-1])` AND `(Close[t] < e[t])`, add `e` to `broken`.
  3. **Second-EMA exit:** if `len(broken) >= 2` AND `Close[t]` is currently below at least 2 EMAs in `broken`, exit at `Close[t]`.
  4. **Rejection exit:** if for any `e` in `broken`, `rej(e, t)` is true, exit at `Close[t]`.

Lines:
- **Line 8 — v1.5a (v1.2 + candle-reading exit):** v1.2 entry + owner's candle-reading exit.
- **Line 9 — v1.5b (v1.3b + candle-reading exit):** v1.3b entry (body reclaim `N = 5`, with the same watch cancellation/fresh-signal rule above) + owner's candle-reading exit.
- **Line 10 — v1.5c (v1.1 + second-EMA exit only):** v1.1 entry + normal exit OR Step 3 (Second-EMA exit) only (no rejection exit, no v1.2 skip — isolates the second-EMA stop).

---

## 4. Fixed Reading & Required Outputs

1. **Primary BETTER reading (judged on close execution):** A candidate line is judged **BETTER** than v1.1 ONLY if BOTH hold on close execution:
   - Edge a year is strictly higher than v1.1 (close) in **all four periods**:
     - P1 (`1994–2007`) > `+3.96`
     - P2 (`2008–2015`) > `+1.56`
     - P3 (`2016–2023`) > `+1.94`
     - P4 (`2024–20 Nov 2026`) > `+6.20`
   - Worst single trade is **no worse** than v1.1 (close) in any of P1–P4.
2. **Next-open comparison:** Report every line executed at next trading day's open (`Open[t+1]`) benchmarked directly against **v1.1 executed at the next open** (edge a year: P1 `+3.32`, P2 `+1.57`, P3 `+2.19`, P4 `+5.46`).
3. **Re-entry firing count & rarity rule:** For every re-entry line (`v1.3a`, `v1.3b`, `v1.3c`, `v1.5b`), report the exact number of times the re-entry rule fired over `1994–2026` (and per period). Any re-entry line with **fewer than 10 re-entries** over `1994–2026` is classified **"too rare to judge"** (neither pass nor fail).
4. **Required tables (close AND next-open):**
   - Per line: edge a year in P1–P4, 2020-now CAGR and largest drop, worst trade (overall and per period), total trades, and (where applicable) re-entry count.
   - False positives per period: v1.1 winners dropped & profit given up; v1.1 losers avoided & loss saved; (for re-entry lines) recovered winners vs. re-admitted losers.
   - Trade-by-trade audit on the **ten 2020-now losers** and the **15 worst trades since 1994**.

---

## RESULT
*(To be appended with AEST timestamp only after executing `optB_gemini_dip_filter_v1.py`.)*

### RESULT (24 Nov 2026 ~23:40 AEST, clock-read 13:41 UTC; run by Claude: `optB_gemini_dip_filter_v1.py` -> `optB_out_v1\gemini_run_v1.log`, `gemini_result_v1.json`, `gemini_track1_features_v1.csv`, `gemini_trades_*_v1.csv`): NOTHING BEATS v1.1; v1.2 STAYS THE BEST CANDIDATE
- **Engine check:** v1.1 reproduces exactly (close +3.96 / +1.56 / +1.94 / +6.20; next open +3.32 / +1.57 / +2.19 / +5.46), and so does v1.2 (+3.85 / +2.53 / +2.56 / +5.43).
- **Primary reading (close), edge a year P1 / P2 / P3 / P4, 2020-now CAGR / drop:**

  | Line | P1 | P2 | P3 | P4 | 2020-now | Re-entries | Verdict |
  |---|---|---|---|---|---|---|---|
  | v1.1 | +3.96 | +1.56 | +1.94 | +6.20 | +5.55% / 6.2% | — | baseline |
  | v1.2 | +3.85 | +2.53 | +2.56 | +5.43 | +6.66% / 6.2% | — | not better (2/4) |
  | v1.3a / v1.3b / v1.3c | — | — | — | — | — | 1 / 1 / 0 | too rare to judge |
  | v1.4a | +3.85 | +2.26 | +1.86 | +4.81 | +5.35% / 6.2% | — | 1/4 |
  | v1.4b | +3.33 | +1.29 | +1.64 | +4.92 | +5.12% / 6.2% | — | 0/4 |
  | v1.5a | +3.00 | +2.13 | +2.28 | +4.74 | +6.14% / 4.0% | — | 2/4, worst worse in P1 (-4.29%) and P3 (-4.19%) |
  | v1.5b | +3.04 | +2.13 | +2.28 | +4.74 | +6.14% / 4.0% | 1 | too rare to judge (as v1.5a) |
  | v1.5c | +2.49 | +1.64 | +1.63 | +6.20 | +5.38% / 5.8% | — | 1/4, worst -7.66% |

  The re-entry lines fire 1, 1 and 0 times: the bounce that reclaims the EMA nearly always closes above the 5-day average first, which cancels the watch.
- **Next open:** the same picture; no line beats v1.1 at the next open.
- **Audit:**
  - The candle-reading / second-EMA exit trims 18 Jan 2022 (-3.19% -> -2.14%), 20 Sep 2023 and Mar 2018.
  - It deepens Jul 2007 (-2.65 -> -4.29%), Jul 1998 (-1.97 -> -3.41%), Oct 2018 (-2.58 -> -3.31%), Feb 2018 (-3.67 -> -4.19%) and Feb 2020 (v1.5c: -4.85%).
  - The skips in v1.2 / v1.4 / v1.5a remove 20 Sep 2023, 19 Oct 2023, 25 Feb 2020 and 14 Nov 2025 (v1.2), but not the four "invisible" losers.
- **Track 1:** no feature is consistent.
  - In 1994-2019 nothing separates losers from winners at entry: every |r| <= 0.15, and every losing-side quartile holds 22-29% losers (base 24%).
  - Since 2020 several features lean the expected way, but none holds in the earlier half:
    - days since the last EMA20/60 rejection: losers median 6 days, winners 20; r -0.34; tail 9/18 losers;
    - days since the 50-day high: r +0.29;
    - distance to the EMA60: r +0.25;
    - gap down: r -0.24.
  - The VIX change and VIX/VIX3M ratio do not separate in either half.
- **Engine note:** this engine marks an open position at the last date. v1.1 bought 17 Nov 2026 at the close (signal; 732.44) and is open at 689.81 on 20 Nov (-5.8%), which is why its 2020-now CAGR reads +5.55% here and +6.47% in Parts T / Y (closed trades only). v1.2 skipped 17 and 18 Nov (an EMA rejection within 6 days).
- **Reading:** the separation of losers from winners at entry exists only since 2020 and is carried by rejection recency, the v1.2 idea. Nothing else measured on the signal day tells a losing dip from a winning one across 33 years. v1.1 stays; v1.2 stays the forward-paper candidate.
