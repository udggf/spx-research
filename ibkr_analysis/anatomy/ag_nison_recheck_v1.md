# Antigravity Recheck of Claude's Nison Pattern Work (28 Nov 2026)

**One-line verdict:** **Claude's main conclusion stands** (standalone Nison patterns do not predict SPY intraday, even after fixing every detector, confirmation, horizon, and power gap), **but Claude missed a major `candle_metrics.py` piercing-pattern bug (59% fake signals), ignored Nison's confirmation/invalidation rules, and ran an underpowered 398-cell screen** — and Nison's real value alongside your strategy looks like **HTF level-reaction location**, not pattern direction.

> Full bar-anatomy & Nison 2nd ed. pattern guide (requested separately): [ag_nison_book_guide_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_nison_book_guide_v1.md). Pre-registration (written before any code ran): [ag_nison_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_nison_prereg_v1.md). Independent code: [ag_nison_recheck_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_nison_recheck_v1.py).

---

## 1. Checks 1–7 Summary

| # | Check | Status | Evidence |
|---|---|---|---|
| **1** | Detector used right | **Wrong** | Finished bars & `bar_index` are right, and keeping windows did not change 0 survivors. **But** `candle_metrics.py:596` (`piercing_pattern`) never checks `open < prev_close` (**58.6% fake**; 93.2% fail strict `< prev_low`; same bar tagged both `piercing_pattern` & `harami` on `2022-01-04 10:20 5m`). Claude also ignored `s.status` (`awaiting_confirmation`/`candidate`) and `s.invalidation_price`. |
| **2** | No look-ahead | **Confirmed** | Strictly finished bars (`bars(..., False)`), entry `c0` from `m < t`, outcomes strictly `>= t`, `levels()` uses 15m 11-bar pivots strictly `<= t`. Zero leak in all 3 scripts. |
| **3** | Baselines | **Confirmed** | Same-half base (B1), time-of-day matched base (B2), and day-trend OLS (B3) differ by `<= 0.3` pts on top cells (`bearish_separating_line` 1h 15m: `+17.3%` / `+17.6%` / `+18.3%`). Switching baselines rescues nothing. |
| **4** | Statistics | **Wrong** *(binomial)* / **Confirmed** *(BH)* | BH 10% step-up code (`nison_pattern_screen_v1.py:54-55`) is **correct**. Naive point-level binomial p-values are **wrong** (11 marks/day cluster: median `VIF = 1.07`, mean `1.22`, up to `3.86` on 4h/D). Day-clustered re-run still yields **0 positive BH survivors**. |
| **5** | Power | **Unclear** *(on screen alone)* | Under BH 10% across ~400 cells (`VIF=1.07`), 80% power needs **36.8 pts** at `n=40`, **23.3 pts** at `n=100`, **10.4 pts** at `n=500`, **7.4 pts** at `n=1,000`. Claude's screen only ruled out giant edges, NOT small 2–4 pt edges. **Check #6 closed that gap** (`n > 2,000`/half). |
| **6** | Coverage (Nison-proper) | **Confirmed** *(after fix)* | Claude omitted next-bar confirmation, invalidation, 1h/4h level clusters, Springs/Upthrusts, and to-close (`15:55`) horizon. We pre-registered 3 focused Nison-proper tests (`n = 2,090–2,542`/half): **all 3 FAIL** (`-1.6%` to `+1.7%` vs TOD base). |
| **7** | Alongside his strategy | **Confirmed** *(direction)* / **New lead** *(location)* | Raw Nison direction at his level does **not** help his calls (unedited full-screen `n=70`: Agrees `55.6%` vs None `67.4%`; Desk+TB `n=144`: `48.0%` vs `57.3%`). **New finding:** our Nison-proper `N1/N2/N3` active-reaction flag separated **location** sharply — BOTH Agrees (`83.3%`, `+16.3%` opt) and Disagrees (`75.0%`, `+24.4%` opt) beat None (`50.0%`, `-4.5%` opt). |

---

## 2. Every Bug & Flaw Found in Claude's Code and `candle_metrics.py`

1. **Major detector bug (`candle_metrics.py:596`, `piercing_pattern`):** Checks `bar.close > p.midpoint and bar.close < p.open` without checking `bar.open < p.close` (or `< p.low`, Nison p. 88). On 2022–2026 SPY, **1,389 of 2,369 detections (58.6%) opened above `prev_close`**. On `2022-01-04 10:20 5m` (`OHLC 478.95/479.39/478.81/479.16`), the exact same bar fired BOTH `piercing_pattern` AND `harami` (geometrically impossible). Same omission at line `614` (`on_neck`/`in_neck`/`thrusting`); line `641` (`harami`) uses `(ptrend == "down") or (trend == "down")`, mislabeling mixed trend flips as bullish.
   - *Impact on 600-day Standouts:* Raw `candle_metrics` piercing = `53.62%` (`+0.11` pts, `n=869`, boot `51.2%`; Claude got `52.0%`, `n=870`). **True `open < prev_close` piercing = `57.14%` (`+3.63` pts, `n=315`, boot `84.9%`)** — still fails Claude's `+5` pts / `99%` bar, so FAIL stands, but Claude tested ~64% noise.
2. **Ignored `s.status` and `s.invalidation_price` (`nison_study_pdf_v1.py:29-30`, `nison_pattern_screen_v1.py:26-27`):** Counted `awaiting_confirmation` patterns (`hanging_man`, `shooting_star`, `inverted_hammer`, `harami`, `belt_hold`, `doji`, `tweezers`) without next-bar confirmation, kept `status="candidate"` (`dark_cloud_cover_failed_midpoint`), and accepted 3-bar-old signals already closed past `s.invalidation_price`.
3. **Inconsistent window handling:** Study #1 (`nison_study_pdf_v1.py:29`) dropped `"window"`; Screen #3 (`nison_pattern_screen_v1.py:26`) kept `rising_window`/`falling_window` (overnight gaps). Dropping windows leaves 0 positive BH survivors unchanged.
4. **Naive binomial test (`nison_pattern_screen_v1.py:37-39, 49`):** Treated 11 marks/day as independent (`VIF` up to `3.86` on 4h/D). Day-clustering makes p-values wider, reinforcing 0 positive survivors.
5. **Level code misses Springs/Upthrusts (`bot_v3_owner_reads_v1.py:38-39`):** `below = [x for x in lows if x < last]` strictly drops a support level if price wicked even `\$0.01` below it (exact Nison/Wyckoff Spring).
6. **Hold calls diluted "You followed" (`nison_study_pdf_v1.py:67`):** Scored `Hold` as `False` for both bullish and bearish patterns rather than splitting directional calls from waits.

---

## 3. Our Independent Screen & 3 Pre-Registered Nison-Proper Tests

- **Independent 2022–2026 Screen** (1,058 days — 529 FIND / 529 CONFIRM; real-trade files never opened; 11,638 pts; 65,459 signals; 476 cells `n >= 40`, 444 non-window):
  - **0 positive-direction BH 10% survivors** under naive binomial, day-clustered B1, or day-clustered TOD B2 (with or without windows). All 3 BH survivors pointed the **wrong way** (bearish patterns where SPY rose: `dark_cloud_cover_failed_midpoint` 4h, `bearish_engulfing` D). Best positive cell (`bearish_separating_line` 1h 15m) had `q = 0.148` (FAIL).
- **Check #6 — 3 High-Power Nison-Proper Tests** (fresh, next-bar confirmed, non-invalidated, true piercing fix, Daily trend / 1h+4h levels / Springs, tested on 60m and to-close `15:55`):

| Nison-Proper Rule | Horizon | FIND `n` | FIND vs TOD | CONFIRM `n` | CONFIRM vs TOD | Boot > 0 | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| **N1:** Fresh + Next-Bar Confirmed + Daily Trend | 60m / EOD | 2,170 | `+1.01%` / `-0.41%` | 2,104 | `+1.68%` / `+1.31%` | `88.9%` / `74.4%` | **FAIL** |
| **N2:** 1h/4h Level + Candle Cluster | 60m / EOD | 2,542 | `+1.23%` / `-1.62%` | 2,476 | `-0.34%` / `-0.63%` | `39.6%` / `36.0%` | **FAIL** |
| **N3:** Nison Spring / Upthrust at 1h/4h Level | 60m / EOD | 2,105 | `-0.22%` / `-0.88%` | 2,090 | `-0.30%` / `-0.71%` | `39.5%` / `31.2%` | **FAIL** |

Even at `n > 2,000` per half (able to see ~3–4 pt edges), standalone mechanical Nison rules show **zero SPY edge**.

---

## 4. Check #7: "Alongside Your Strategy" & The New Way Forward

On your clean answered calls (`NaN bid = \$0`; 470 real-trade set excluded per rule):

| Full-Screen Unedited Calls (`n=70`, `62` priced) | Bucket | Calls (`opt`) | SPY 60m Win | SPY Mean | Own-Exit Opt | Fixed-60 Opt |
|---|---|---:|---:|---:|---:|---:|
| **Claude Nison-at-level (raw)** | Agrees | 9 (9) | `55.6%` | `+0.172%` | `+6.42%` | `-0.86%` |
| | None / mixed | 43 (37) | `67.4%` | `+0.074%` | `+5.48%` | `+7.58%` |
| | Disagrees | 18 (16) | `50.0%` | `-0.012%` | `+7.56%` | `-6.06%` |
| **Nison-Proper (`N1/N2/N3` active)** | **Agrees** | **12 (11)** | **`83.3%`** | **`+0.117%`** | **`+16.25%`** | **`+17.35%`** |
| | **Disagrees** | **16 (15)** | **`75.0%`** | **`+0.178%`** | **`+24.39%`** | **`+14.46%`** |
| | **None / mixed** | **42 (36)** | **`50.0%`** | **`+0.006%`** | **`-4.53%`** | **`-6.44%`** |

**The New Way (how to actually use Nison with your bot):**
1. **Drop Nison as a directional buy/sell signal.** Even when fixed, patterns alone are ~50/50 on SPY, and on your calls `Disagrees` (`75%` SPY, `+24%` opt) worked just as well as `Agrees` (`83%`, `+16%`).
2. **Use Nison as a LOCATION + BAR-ANATOMY GATE, not a pattern name:** Notice why BOTH `Agrees` and `Disagrees` crushed `None/mixed` (`~79%` SPY / `+21%` opt on `n=26` vs `50%` / `-4.5%` on `n=36`). When `N1/N2/N3` fires, price is at an **active 1h/4h level or confirmed inflection** rather than mid-range dead air — and **you** already read direction better than any textbook pattern name.
3. **Feed continuous bar anatomy, not 30 binary pattern flags:** Instead of brittle pattern labels (which broke on `piercing_pattern`), keep continuous Nison bar-part ratios (body %, upper/lower wick %, close location, confirmation close, distance to 1h/4h level including Springs) — which already power the frozen `Hybrid-MustHave` bot.
4. **Next step (hypothesis only, `n=62` is small):** Do NOT touch the frozen bots before `s045–s079`. After `s045–s079` is scored, pre-register a single test of **"Location Gate (trade only at active HTF level reaction, skip mid-range `None`)"** as a Wait/Unclear filter.
