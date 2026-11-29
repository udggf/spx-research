# Stage 3 L3g - cross-asset moves and the volatility curve on top of C2f (Claude, 23 Nov 2026; owner "Gi" = go to plan A + B)
Fixed BEFORE any outcome is touched. Diagnostic-to-candidate test, same paired design as L3f.

## Why
- Order flow (L3f) was the first information that is not SPY's own price and volume, and it raised C2's direction ranking
  (0.534 -> 0.549 / 0.554).
- Other free independent sources on disk cover 2016-23:
  - minute bars of credit (HYG), bonds (TLT), a volatility ETP (VIXY) and tech (QQQ);
  - CBOE's daily volatility indices.
- Question: do they add direction information on top of C2f?

## Data (every read cut at New York date 2023-12-31; the lockbox is never read)
- **Minute bars:** `D:\0dte\market_data\hf_gemini\{qqq,tlt,hyg,vixy}_stock_1m_pre20251103.parquet` (from 2016-01-04).
- **Daily indices:** `cboe_vix_daily`, `cboe_vix3m_daily`, `cboe_vix9d_daily`, `cboe_vvix_daily`, `cboe_skew_daily`
  (`*_pre20251103.csv`).
- **SPY:** `B_close` / `B_open` of the audited matrix.
- **Not used:** event days (calendar only from 2018), ES / NQ futures (they start 2016-05-29), VIX1D (from 2022).

## The L3g inputs (16, fixed; C2 decision rows m = 599 / 689 / 779 / 869, decision time m + 1)
- **Causality:** only 1-minute bars stamped <= m, which closed by the decision.
- **Stamp convention:** checked first, by the lag-0 vs lag-1 correlation of QQQ and SPY minute returns.
- **Gaps:** a missing minute takes the last close of the same session.
- **Session start:** "session" = since the 09:30 bar's open. A 60-minute window that would reach before 09:30 starts at 09:30
  instead.

| # | Input | Definition |
|---|---|---|
| 3 | `X_qqq_rel_{15m,60m,sess}` | QQQ return minus SPY return over the window (tech leadership) |
| 3 | `X_tlt_{15m,60m,sess}` | TLT return (rates) |
| 3 | `X_hyg_{15m,60m,sess}` | HYG return (credit) |
| 3 | `X_vixy_{15m,60m,sess}` | VIXY return (the volatility ETP) |
| 1 | `X_vix_vix3m_prev` | log(VIX / VIX3M), previous close (term structure) |
| 1 | `X_vix9d_vix_prev` | log(VIX9D / VIX), previous close |
| 1 | `X_vvix_prev` | VVIX, previous close |
| 1 | `X_skew_prev` | SKEW, previous close |

C2 heads take raw values.

## Paired fast gate
**Rows, model and validation:** exactly C2f.
- C2 rows and labels; C2's 41 fixed inputs + the 12 L3f flow inputs from
  `stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet`.
- The same model, 28 splits, per-split HMM (seed 42 + split) and uniqueness weights.

**Sanity:** the C2f baseline must reproduce the L3f result within 0.0005 (long 0.5489, short 0.5539), or the run stops. This also
confirms that the saved flow table equals the fast gate's inline flow.

**Candidate C2fx** = C2f + the 16 L3g inputs. Long and short heads at 97.5% each.
- **Q1:** AUC >= 0.53, the interval excludes 0.50, and at least 6 / 8 years above 0.50.
- **Q2:** the paired Delta AUC over C2f has an interval excluding 0, and is positive in at least 5 / 8 years.
- **Only Q1 AND Q2 makes C2fx a full-test candidate** (its own short pre-registration and the owner's word). Otherwise C2f stays as
  it is.

**Reported only:** the mean absolute contribution share of the L3g inputs, the deciles, and the in-sample gap.

## Ledger and prior
- **Strict N:** 428,593 -> 428,595 (C2fx long, C2fx short).
- **Prior:**
  - Cross-asset lead-lag at minute horizons is small in liquid ETFs, and much of it is shared with SPY's own move.
  - The daily volatility curve mostly predicts volatility, not direction.
  - A modest or zero gain is the likely result.

## RESULT (23 Nov 2026, 12:55-13:02 AEST; train2, 423 s; `stage3_L3G_out_v1/`): NO GAIN, so C2f stays as it is
**Data checks:** all 16 inputs are present at all 7,996 rows. The stamp convention matches SPY (QQQ vs SPY minute-return
correlation 0.907 at lag 0 vs 0.03 at +-1).

**Sanity:** the C2f baselines reproduced the L3f result exactly (0.5489 / 0.5539). That also confirms the saved flow table equals the
fast gate's inline flow.

| Head | C2f | C2fx (+L3g) [97.5%] | Delta [97.5%] | Years Delta > 0 | Q1 | Q2 |
|---|---|---|---|---|---|---|
| long | 0.5489 | 0.5499 [0.5284, 0.5711] | +0.0010 [-0.0083, +0.0110] | 4 / 8 | PASS | **FAIL** |
| short | 0.5539 | 0.5562 [0.5339, 0.5769] | +0.0023 [-0.0070, +0.0121] | 4 / 8 | PASS | **FAIL** |

**Conclusion:** cross-asset minute moves (QQQ relative, TLT, HYG, VIXY) and the daily volatility curve (VIX / VIX3M, VIX9D / VIX,
VVIX, SKEW) add no direction information on top of C2f. C2fx is not a candidate.

**Ledger:** strict N 428,595.
