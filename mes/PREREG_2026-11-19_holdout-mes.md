# Pre-registration: MES NoiseArea Frozen Holdout Check (2024-01-01 .. 2025-11-03)

**Pre-registered:** 2026-11-19 ~19:02 AEST (before opening `2024+` rows in the ES parquet file).  
**Owner Approval:** Explicitly authorized on 2026-11-19 ("All recommendation taken" -> Recommendation `d`). Paper-only research (`USD 2,000` capital benchmark).

## 1. Frozen Rule & Data Scope
- **Rule (`Config 1` ONLY — zero variants, zero parameter edits):** Exact frozen implementation in `D:\0dte\mes\fwd\noise_area_mes.py` (`sha256` verified `c78f046c460b6d879603817fc8932128101c0b4db9cb9da6e28b6e46b4acc007`):
  - `StrategyConfig(lookback_days=14, band_mult=1.0, grid_step_min=30, first_mark_min=600, last_entry_min=930, flatten_min=955, hard_stop_pct=0.005, max_trades_day=1, sides=(1,), regime="vix14", slip_pts_per_side=0.25)`
  - Long-only; prior trading day `VIX close >= 14`; 14-day full-session average `|close(m)/open(09:30) - 1|` band around `max(open(09:30), roll_adjusted_prev_close)`; entry checks every 30 min (`10:00 .. 15:30 ET`) using completed bar `m - 1`, filling at bar `m` open; exits on completed bar close `< VWAP`, resting `0.50%` bracket stop checked on intra-bar low, or `15:55 ET` flatten.
  - Costs for 1 MES (`$5`/pt): `0.25 pt/side` slippage (`$2.50`) + `$1.24` RT commission = `$3.74` RT (`pnl_1t`), with `0.50 pt/side` (`pnl_2t`) reported beside.
- **Data:**
  - `D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet`
  - `D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv`
  - Late-`2023` bars (`2023-10-01 .. 2023-12-31`) used solely as causal warm-up for the rolling 14-day sigma/range/prev-close anchor into Jan 2024; **holdout evaluation covers `2024-01-01 <= d <= 2025-11-03` ONLY**.
- **Other Locks Unchanged:** `2024–2025` SPY stock/option files and `2024+` Mag 7 / broad stock files remain **locked and unopened**. `fwdmes` on `train2` stays untouched.

## 2. Measure & Pre-Committed Expectations (Confirmation Only)
- As stated in `D:\0dte\mes\PREREG_2026-11-19_forward-mes.md`: at the `2016–2023` frozen rate (`53` trades/yr, `+$11.09` mean, `$76.9` SD), `~1.8` years yields **`~95` trades** and **`expected t ~ 1.4`**, which sits below the `t >= 2.3` run threshold for a pass/fail gate.
- Accordingly, this single-shot run is **out-of-sample confirmation & characterization only** (no Config 2 / Config 3 checks, no stop/gate/time tweaks afterward):
  - Report: trade count (`n`), trading days, gross return (bp), win rate (%), net `pnl_1t` mean/total/PF/`t`/Sharpe/maxDD/worst day, `pnl_2t` total, `2024` vs `2025` year split, exit breakdown (`VWAP / EOD / STOP`), and risk vs `USD 2,000` (worst trade & scaled to `ES = 7,417`).
- Directional benchmark for out-of-sample consistency: positive net `pnl_1t` in both `2024` and `2025`, net mean > `$0`, and gross bps / win rate consistent with the `2016–2023` rule behaviour.

## Results (run 2026-11-19 ~19:02 AEST, `holdout_mes_2024_2025.py`, `holdout_mes_2024_2025.log`)

**OUTCOME: DID NOT HOLD OUT OF SAMPLE (negative in 2024–2025).**

- `noise_area_mes.py` sha256 verified: `c78f046c460b6d879603817fc8932128101c0b4db9cb9da6e28b6e46b4acc007`
- Holdout sessions (`2024-01-01 .. 2025-11-03`): `474` total, `456` full (`>= 300m`), `0` missing `vix_prev`, `357` `VIX >= 14` gated full sessions.
- **Holdout 2024–2025 (`n = 117` trades across `117` days):**
  - Gross: **`-0.6 bp`**, Win rate: **`38.5%`** (vs `45%` in `2016–2023`)
  - Net (`pnl_1t`, `$3.74` RT): **`-$4.82` / trade**, total **`-$564`**, PF **`0.85`**, **`t = -0.69`** (week-clustered **`-0.69`** across `66` ISO weeks), Sharpe **`-0.51`**, max drawdown **`$1,462`**, worst day **`-$150`** (`-$149.99` single trade)
  - Net (`pnl_2t`, `$6.24` RT): **`-$856`** total
  - By year (`pnl_1t`):
    - `2024`: `n = 55`, gross `+1.1 bp`, win `38.2%`, net `-$1.01` (`-$56` total, PF `0.96`, `t -0.11`, maxDD `$700`)
    - `2025 (to 11-03)`: `n = 62`, gross `-2.1 bp`, win `38.7%`, net `-$8.20` (`-$508` total, PF `0.77`, `t -0.81`, maxDD `$1,226`)
  - Exits: `VWAP 67` (`-$36.11` avg), `EOD 44` (`+$61.26` avg), `STOP 6` (`-$139.99` avg).
  - **2026 scale (`ES = 7,417`) vs `USD 2,000` capital:** mean `-$5.86` / trade, total `-$686`, max drawdown **`$1,886`** (`94%` of `$2,000`), worst single trade **`-$190`**.

