# Pre-Registration: `v4` Part 1 — Market-Only Candidate Tests on Clean Pool D (`PREREG_2026-11-30_v4_part1_market_poolD_v1.md`)

- **Filed:** `2026-11-30 22:46 AEST` (strictly BEFORE computing any return or option price on Pool D)
- **Script:** `D:\0dte\ibkr_analysis\anatomy\ag_v4_part1_market_poolD_v1.py`

## 1. Clean Pool D & Exact Day Count
- **Source:** `ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet` (`283` RTH days `>= 2025-10-13`).
- **Excluded:** `37` `v3` US-hours test days (`>= 2025-10-13`), `35` distinct `s045–s079` dates, and all `400` Playback dates.
- **Exact Pool D:** **`141` days** (`H1` = first `70` days, `H2` = last `71` days), of which **`120` days** (`>= 2025-11-03`) have local Databento SPY 0DTE `cbbo-1m` option quotes (`claude_spy0dte_quotes_v1.py`).
  - Flagged closing-auction days (e.g., Russell rebalance `2026-06-26`): all entries stop at `<= 15:30` NY (`m <= 930`) and exits cap at `<= 15:55` NY (`m <= 955` vs `959` auction bar — we cap exits at `m <= 958` so the `16:00` closing-auction bar `m = 959` is flagged and never distorts intraday `5–15m` holds!).

## 2. Exact Candidates (`<= 3` Families) & Causal Definitions
At decision minute `t` (New York minutes since midnight, `570 = 09:30`), all features use strictly closed 1m bars `<= t - 1` (`entry_px = close[t - 1]`):
1. **`M1_put_bot3rd` (Rank 1 — Puts in Bottom Third of Day's Range, `S3 / W5`):**
   - Grid: `t in {600, 605, ..., 930}` (`10:00–15:30` NY), flat-only sequential execution per day (next entry allowed only after prior trade exits).
   - Signal: `hod = max(high[570..t-1])`, `lod = min(low[570..t-1])`, `rng = hod - lod`. Enter **PUT (`side = -1`)** if `rng >= 0.20` and `(close[t-1] - lod) / rng < 1/3`.
   - Paired baseline (`B1`): Put entries on the same grid when `rng >= 0.20` and `(close[t-1] - lod) / rng >= 1/3` (middle + top third).
2. **`M2_call_10_11` (Rank 2 — Calls `10:00–11:00` NY, `S4`, + `30m` Direction Sub-Test):**
   - Grid: `t in {600, 605, ..., 655}` (`10:00–10:55` NY), flat-only sequential per day.
   - **`M2a` (Primary — Unconditional `10:00–11:00` Calls):** Enter **CALL (`side = +1`)** at each flat grid point in `10:00–10:55`. Paired baseline (`B2`): Call entries on the same flat-only 5-min grid across all other RTH hours (`575..595` and `660..930`).
   - **`M2b` (`10:00–11:00` Calls WITH last-30m move):** Enter CALL in `10:00–10:55` only if `close[t-1] > close[t-31]`.
   - **`M2c` (`10:00–11:00` Calls AGAINST last-30m move):** Enter CALL in `10:00–10:55` only if `close[t-1] <= close[t-31]`. (Paired diff `M2b - M2c` resolves `BRIEF` Idea 1 vs `REPORT` Correction #2.)
3. **`M3_fast5m_mom` (Rank 3 — First-5-Minute / Fast-Impulse Momentum, `S1 / S2`):**
   - **`M3a` (Primary — Opening 5-Minute Momentum at `09:35` NY):** At `t = 575`, let `d5 = close[574] - open[570]`. Enter CALL (`+1`) if `d5 > 0`, PUT (`-1`) if `d5 < 0` (`1` trade/day max). Paired baseline (`B3a`): Opposite sign (`fade opening 5m`).
   - **`M3b` (Companion — Intraday 5m `1.5x ATR` Impulse Continuation, `10:00–15:30` NY):** On flat-only 5m grid `600..930`, let `o5 = open[t-5]`, `h5 = max(high[t-5..t-1])`, `l5 = min(low[t-5..t-1])`, `c5 = close[t-1]`, `rng5 = max(h5 - l5, 1e-6)`. Enter CALL if `(c5 - o5) >= 1.5 * ATR20_5m(t-1)` and `(c5 - l5)/rng5 >= 0.75`; enter PUT if `(o5 - c5) >= 1.5 * ATR20_5m(t-1)` and `(h5 - c5)/rng5 >= 0.75`. Paired baseline (`B3b`): Opposite sign (`fade impulse`).

## 3. Exits, Controls, Real 0DTE Options & Binding Pass Bar
- **Exits tested per `S1 / W4`:**
  1. **`E2_15` (Primary):** `FastMarketSimulator.e2_exit_min(d, t, side, cap=15)`, capped at `m <= 958`.
  2. **`f10` (`Fixed 10m`):** `min(t + 10, 958)`.
  3. **`f5` (`Fixed 5m`):** `min(t + 5, 958)`.
  *(Total Look Count in Part 1 = `6` sub-rules × `3` exits = **`18` looks**, all reported in full.)*
- **Mandatory Controls on Every Cell:**
  1. **Day-block circular-shift timing null** (`2,000` draws, seed `20261130`, shifting each day's trade pattern across the `575..930` 5-min grid while preserving clustering & sides; for `M3a` `t=575` single-trade-per-day, circularly shifts `t` across `{575, 580, ..., 930}`).
  2. **Always-Long** (`side = +1`) and **Always-Short** (`side = -1`) at the exact same entry minutes.
  3. **Day-level paired difference** (`variant_day_mean - baseline_day_mean`, with paired `t`-stat).
  4. **Without best 2 days** AND **symmetric trim** (drop best 2 days AND worst 2 days).
  5. **Real Databento SPY 0DTE ATM options** (`2025-11-03+`, `120` days, `claude_spy0dte_quotes_v1.py`, ATM nearest `S0`, ask in -> bid out, `NaN bid = $0`), reported for BOTH **`lag = 0` (on-time)** and **`lag = 1` (1-min late)**, showing: `mean %`, `median %`, `mean without best 3 trades`, and **Flat-Size Dollar Total (`sum(opt_ret% / 100 * $2,305)`)**.
- **Binding Pass Bar (ALL required):**
  1. `SPY mean > 0`, day-clustered `t >= 2.0`, day-block shift `p <= 0.05`, and **both halves `H1 > 0` and `H2 > 0`**;
  2. Beats directional control (for `M1` puts: beats `Always-Long` & paired `B1`; for `M2` calls: paired `M2 - B2 > 0`; for `M3`: beats `Always-Long` & `Always-Short`);
  3. Real 0DTE options (`lag = 1` and `lag = 0`): **`mean without best 3 trades > 0`**.

---
## RESULTS (`ag_v4_part1_market_poolD_v1.py`, `2026-11-30 22:54 AEST`, `18` Looks Total)

- **Verdict: FAIL (`0 of 18` candidate×exit cells passed).**
- **Key Strategic Answer (Claude Question #1):** Neither `10:00–11:00` NY Calls (`M2a/M2b/M2c`), nor mechanical Puts in the bottom third of the day's range (`M1`), nor mechanical 5-minute momentum (`M3a/M3b`) pays on the market alone once real 0DTE option spreads/theta (`mean without best 3 trades`) and timing controls are applied. **The owner's `+$15,191` (`+$5,993` flat) in `10:00–11:00` Calls and `+$8,466` (`+$8,733` flat) in bottom-third Puts come from his live discretionary timing, NOT a passive hour/range anomaly.**
- **Closing-auction flags (`>= 0.25%` jump at `m=959`):** `[('2026-06-25', 0.322%), ('2026-11-20', 0.281%)]` (all exits capped at `m <= 958`, unaffected).

### Full 18-Look Scorecard on Clean Pool D (`141` SPY days, `120` 0DTE-priced days `>= 2025-11-03`, Flat Unit = `$2,305`)

| Rule | Exit | `N` | SPY Mean | `t_cl` | `p_shift` | `H1` / `H2` | Always-Long | Paired Diff (`t`) | Ex-Best-2d (`t`) | Opt `lag=0` (`Ex3`) | Opt `lag=1` (`Ex3`) | Flat `$` (`lag=1`) |
|---|---|---:|---:|---:|---:|---|---:|---|---:|---|---|---:|
| `M1_put_bot3rd` | `E2_15` | 988 | +0.0097% | +1.60 | 1.000 | `+0.0032%` / `+0.0155%` | -0.0127% | -0.0650% | +0.0047% | -0.6% (`-1.3%`) | -1.3% (`-1.9%`) | -$23,058 |
| `M1_put_bot3rd` | `f10` | 1654 | +0.0065% | +1.63 | 1.000 | `+0.0041%` / `+0.0086%` | -0.0065% | -0.0457% | +0.0029% | -0.8% (`-1.2%`) | -1.2% (`-1.7%`) | -$36,686 |
| `M1_put_bot3rd` | `f5` | 3084 | +0.0030% | +1.40 | 1.000 | `+0.0018%` / `+0.0041%` | -0.0030% | -0.0280% | +0.0011% | -1.0% (`-1.1%`) | -1.2% (`-1.4%`) | -$67,939 |
| `M2a_call_10_11` | `E2_15` | 517 | -0.0159% | -2.10 | 0.977 | `-0.0164%` / `-0.0153%` | -0.0159% | -0.0162% | -0.0195% | -1.7% (`-2.6%`) | -1.5% (`-2.5%`) | -$15,471 |
| `M2a_call_10_11` | `f10` | 846 | -0.0081% | -1.53 | 0.957 | `-0.0086%` / `-0.0075%` | -0.0081% | -0.0072% | -0.0100% | -0.2% (`-0.7%`) | -0.2% (`-0.7%`) | -$2,862 |
| `M2a_call_10_11` | `f5` | 1692 | -0.0040% | -1.54 | 0.962 | `-0.0043%` / `-0.0038%` | -0.0040% | -0.0037% | -0.0050% | -0.6% (`-0.8%`) | -0.6% (`-0.8%`) | -$18,216 |
| `M2b_call_10_11_with30m` | `E2_15` | 297 | -0.0078% | -0.81 | 0.939 | `-0.0205%` / `+0.0057%` | -0.0078% | -0.0551% (`-4.19`) | -0.0117% | -0.3% (`-1.6%`) | -0.3% (`-1.5%`) | -$1,769 |
| `M2b_call_10_11_with30m` | `f10` | 442 | -0.0064% | -0.97 | 0.987 | `-0.0113%` / `-0.0015%` | -0.0064% | -0.0529% (`-5.37`) | -0.0088% | -0.6% (`-1.4%`) | -0.2% (`-1.0%`) | -$2,209 |
| `M2b_call_10_11_with30m` | `f5` | 768 | -0.0019% | -0.55 | 0.962 | `-0.0045%` / `+0.0007%` | -0.0019% | -0.0295% (`-5.05`) | -0.0032% | -0.5% (`-0.9%`) | -0.3% (`-0.8%`) | -$4,938 |
| `M2c_call_10_11_against30m` | `E2_15` | 310 | -0.0175% | -1.69 | 0.775 | `-0.0079%` / `-0.0278%` | -0.0175% | +0.0551% (`+4.19`) | -0.0203% | -1.2% (`-2.5%`) | -1.1% (`-2.4%`) | -$6,702 |
| `M2c_call_10_11_against30m` | `f10` | 447 | -0.0106% | -1.46 | 0.667 | `-0.0049%` / `-0.0162%` | -0.0106% | +0.0529% (`+5.37`) | -0.0129% | -0.1% (`-1.0%`) | -0.3% (`-1.1%`) | -$2,600 |
| `M2c_call_10_11_against30m` | `f5` | 783 | -0.0062% | -1.63 | 0.713 | `-0.0033%` / `-0.0089%` | -0.0062% | +0.0295% (`+5.05`) | -0.0073% | -0.6% (`-0.9%`) | -0.7% (`-0.9%`) | -$9,574 |
| `M3a_open5m_mom` | `E2_15` | 138 | +0.0119% | +0.66 | 0.212 | `-0.0045%` / `+0.0278%` | +0.0118% | +0.0165% | +0.0007% | -0.6% (`-2.9%`) | +1.4% (`-1.9%`) | +$3,660 |
| `M3a_open5m_mom` | `f10` | 138 | +0.0079% | +0.53 | 0.246 | `-0.0037%` / `+0.0192%` | -0.0087% | +0.0158% | -0.0008% | -2.1% (`-4.1%`) | -0.6% (`-3.4%`) | -$1,530 |
| `M3a_open5m_mom` | `f5` | 138 | +0.0081% | +0.82 | 0.150 | `+0.0106%` / `+0.0056%` | +0.0120% | +0.0162% | +0.0029% | +0.3% (`-0.7%`) | -0.2% (`-1.3%`) | -$640 |
| `M3b_imp5m_cont` | `E2_15` | 160 | +0.0118% | +0.88 | 0.386 | `-0.0007%` / `+0.0233%` | -0.0158% | +0.0097% | +0.0007% | -0.8% (`-4.3%`) | -2.3% (`-5.2%`) | -$7,066 |
| `M3b_imp5m_cont` | `f10` | 170 | +0.0084% | +0.74 | 0.352 | `+0.0033%` / `+0.0133%` | -0.0053% | +0.0034% | -0.0026% | -4.5% (`-6.5%`) | -1.3% (`-3.3%`) | -$4,015 |
| `M3b_imp5m_cont` | `f5` | 174 | +0.0046% | +0.61 | 0.368 | `+0.0159%` / `-0.0065%` | +0.0025% | -0.0045% | -0.0014% | -2.0% (`-3.7%`) | -3.2% (`-4.4%`) | -$10,371 |

*(Ultra-strict `112`-day subset on `E2_15` gave the same verdicts: `M1` `SPY +0.0106%, t=+1.46, Opt1 ex3 -2.5%`; `M2a` `SPY -0.0195%, t=-2.19, Opt1 ex3 -3.7%`; `M3a` `SPY +0.0257%, t=+1.18, Opt0 ex3 -1.0%, Opt1 ex3 +0.44%` — fails `t >= 2.0`.)*

