# PREREG 2026-11-28: Independent Recheck of Nison Candle-Pattern Work & Nison-Proper Tests (v1)

**Clock time at registration:** `2026-11-28 23:25 AEST` (`Australia/Brisbane`, verified via Python `zoneinfo`). Written strictly BEFORE running `ag_nison_recheck_v1.py` and BEFORE opening ANY of Claude's Nison code or result files (`nison_study_pdf_v1.py`, `nison_standouts_confirm_v1.py/.out`, `nison_pattern_screen_v1.py/.out/_find.csv`, `bot_v3_owner_reads_v1.py`). Research only, laptop local only, prefix `ag_nison_`.

## 1. Strict Hygiene & Data Rules
- **Forbidden files NEVER opened:** `spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`, `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`, `agent_blind_trade_MAPPING_do_not_share.json`, and `s045–s079` answers.
- **Note on the "470 set" in Check #7:** Because the 470 set includes moomoo/IBKR real-trade entries from `owner_real_trades_decompose_v1.csv` (explicitly forbidden), Check #7 uses ONLY clean non-real-trade answered moments: Replay Desk `m069–m119` (`51` full-screen), SPX Desk `s000–s044` (`45` full-screen, reported with & without the 6 edited moments), Replay Desk `m000–m068` (`69`), and Teach-back R1 `t000–t029` (`30`) = `195` clean answered moments.
- **Unified clean 1m SPY candles:** Exact `UnifiedSpyStore` (`hf_spy_stock_1m_clean.parquet` `< 2018-11-20`, `moomoo\1m\SPY\*.parquet` `time_key - 1 min` clamped via `spy_clean_wicks_v1.clean` `>= 2018-11-20`, regular hours `570..959`, full days `size >= 385`).
- **Option pricing:** ATM at `t+1` ask, latest valid quote `<= exit_min` bid with **`NaN bid = \$0.00`** (`extract_quotes_v2.parquet` for Replay Desk, `extract_quotes_spxdesk_v1.parquet` for SPX desk).
- **Date exclusions for fresh screens:** Exclude every date in `replay_desk_key_v1.json` (`m000–m119`), `teachback_key_v1_LOCAL_ONLY.json` (`t000–t029`), and `spx_desk_key_LOCAL_ONLY.json` (`s000–s079` dates only — answers never read).

---

## 2. Independent Checks 1–5 (Built Strictly from Written Rules)

1. **Check 1 — Detector usage & geometry audit (`candle_metrics.py` unmodified):**
   - Run unmodified `candle_metrics.detect()` on the last **40 FINISHED candles** (`end <= t`; NO forming `1h / 4h / D` candles!) of `1m, 5m, 15m, 1h, 4h, D`.
   - Signal qualifies under Claude's written rule if `bar_index >= len(bars) - 3` (last 3 bars) AND `context_satisfied == True` AND `direction in ("bullish", "bearish")`.
   - Audit two detector nuances directly: (a) effect of including vs excluding `rising_window` / `falling_window` (and whether `piercing_pattern` without `bar.open < p.close` in `candle_metrics.py` line 596 inflates intraday counts); (b) `status == "confirmed"` vs `"awaiting_confirmation"`.
   - Hand-audit **5 detected patterns per major family** (single-bar umbrella/star, 2-bar engulfing/piercing/harami, 3-bar star/crows/soldiers, window/continuation) on real SPY timestamps.

2. **Check 2 — Zero look-ahead:**
   - Assert every finished bar has `end <= t`, `15m / 60m` SPY outcomes measure `close(t + h - 1) / close(t - 1) - 1` (starting at last closed 1m bar `t-1`, strictly causal), and our independent `levels()` implementation (yesterday's H/L + 8-day `15m` swing highs/lows with `>= 40%` opposing tail OR tested `>= 2×` within `0.25 × 15m ATR`, using ONLY finished `15m` bars ending `<= t`; "at level" = within `1.0 × 15m ATR` of support below for bullish / resistance above for bearish) uses zero data `>= t`.

3. **Check 3 — Baselines (957-day screen `2022-01-01..2026-11-25`, 11 marks/day `10:00..15:00` every 30m, random 50/50 FIND/CONFIRM split `seed=20261129`):**
   - Compare every cell's effect under **3 baselines**:
     - `(B1)` Half-wide base follow-rate (Claude's written rule),
     - `(B2)` **Time-of-day (TOD) matched base rate** (subtracting the exact half-specific base rate for each signal's own 30m bucket `10:00..15:00`),
     - `(B3)` **Day-trend-controlled OLS** (regressing signed follow outcome on signal indicator + prior-1h SPY return + prior-day SPY return, with day-clustered SEs).

4. **Check 4 — Statistics & Day-Clustered Testing:**
   - Run exact Benjamini-Hochberg step-up (`q = 0.10`) over all cells with `n >= 40` (`× 2` horizons) using BOTH:
     - `(S1)` Naive point-level two-sided binomial p-value (matching Claude's written rule), AND
     - `(S2)` **Day-clustered z-test** (averaging excess follow indicator per active day, computing `SE = sd_day / sqrt(n_days)` — properly accounting for up to 11 correlated points/day) + `10,000`-rep day-block bootstrap on top candidates.
   - Also independently replicate the 600-day (`2016–2026`, `seed=20261128`) Standouts test (`piercing_pattern` and `bullish_harami` on `1m, 15m, 1h, 4h`, 60m horizon).

5. **Check 5 — Power Analysis:**
   - Compute analytical & day-clustered Minimum Detectable Effect (`MDE`, 80% power) across `n in {40, 100, 250, 500, 1000}` under `BH 10%` across `~400` cells (`p <= 0.00025`) vs a focused `6`-test family (`p <= 0.017`), quantifying plainly whether "0 survived" means "no edge" or "underpowered".

---

## 3. Check 6 — Three Pre-Registered Nison-Proper Tests (Same `2022–2026` FIND / CONFIRM Split)

Addressing what Claude's blind single-pattern screen missed from Nison's book:
1. **`N1_Fresh_Confirmed_TrendAligned`:** Strictly **fresh** (`bar_index == 39` if `status == "confirmed"`, OR `bar_index == 38` AND bar `39` closes beyond the pattern's Nison confirmation level if `status == "awaiting_confirmation"` — e.g. below hanging man/harami/doji body for bearish, above inverted hammer/harami/doji body for bullish), **NOT invalidated** by any subsequent close, AND **aligned with the major trend** (Daily close above 20-day mid for bullish, below for bearish — honoring Nison pp. 32, 268!). Pooled across `5m, 15m, 1h` (excluding `piercing_pattern` false-positives where `open >= prev_close`), tested at `60m` AND **to-the-close (`15:55`)**.
2. **`N2_HTF_Level_Confluence`:** Confirmed Nison signal OR **Nison candle cluster** (`>= 2` bars in last 5 with `>= 40%` rejecting shadow in trade direction) specifically at a **higher-timeframe (`1h / 4h`) major S/R level** (yesterday H/L + 20-day `1h` swing points tested `>= 2×` or tail `>= 40%`, within `0.5 × 1h ATR`), tested at `60m` AND **to-the-close (`15:55`)**.
3. **`N3_Nison_Spring_Upthrust` (New Way — Nison Ch. 11, pp. 200–205):** Wyckoff/Nison **Spring** on `15m` or `5m`: a finished bar's low breaks strictly below a prior multi-touch / prior-day support level intrabar (`low < level`) AND **closes back above the level** (`close > level`, bullish close/tail), with `1h` not in freefall; mirror **Upthrust** above resistance (`high > level` and `close < level`). Tested at `60m` AND **to-the-close (`15:55`)**.

- **Pass bar for each of `N1 / N2 / N3` (6 tests = 3 methods × 2 horizons):** On FIND, `n >= 40`, TOD-adjusted excess follow-rate `>= +3.0%`, day-clustered `p < 0.05`; on CONFIRM (independent half!), `n >= 40`, TOD-adjusted excess `>= +2.0%`, same sign, and `>= 95%` of `10,000` day-block bootstrap resamples `> 0`.

---

## 4. Check 7 — "Alongside His Strategy" (Clean Answered Desk Calls Only)
On `m069–m119` (`51`), `s000–s044` (`45`, all & ex-6-edited), `m000–m068` (`69`), and `t000–t029` (`30`):
- Compare his Buy/Sell calls split into 3 buckets: **(i) Nison-at-level agrees**, **(ii) No Nison-at-level signal**, **(iii) Nison-at-level disagrees** — evaluated on BOTH **60m SPY directional return** AND **real ATM option return (`NaN bid = \$0.00`, own holds & fixed 60m)** on the `64` (`62` ex-ed) priced full-screen desk calls!
- Also test the same 3-way split using our cleaner **Nison-Proper (`N1 / N2 / N3`)** confluence signal!
