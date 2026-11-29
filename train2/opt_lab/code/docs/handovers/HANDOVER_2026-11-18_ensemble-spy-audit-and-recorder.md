# Handover: `ensemble_spy` Model, Audit Repairs, and `+/-10%` Option Recorder (2026-11-18)

**Branch:** `fix/audit-2026-11-18` (in `C:\Users\ZheZheng Xin\.gemini\antigravity\worktrees\0dte-workbench\read_github_repository`)  
**Production State:** Nothing armed or live (`agent/rule.yaml` keeps `name: stand_aside`, menu untouched, all risk/size caps unchanged).  
**Sealed Data Boundary:** **79 sealed evaluation nights (`2026-07-10` to `2026-10-29`)** remain reserved for the owner's single clean evaluation. Every script reading Databento OPRA databases enforces a hard date cap of **`2026-07-09`**. The **`120` check nights (`2026-01-15` to `2026-07-09`)** are spent from iterative development and must not be used for new model/feature searches.

---

## 1. Architecture Overview

### Active Prototype: `ensemble_spy` (System B)
- **Stage 1 — Primary Triggers (`FactorState`):** Evaluates SPY 1-minute bars (`09:30` ET warmup, session tracking from `09:45` ET bar-end, entries strictly between `10:15` and `14:45` ET with `5-bar` same-side spacing) for Momentum (`ma_fast_above/below_slow`, `macd_hist_rising/falling`, `adx_strong`, `vol_rising`) or Reversal (`bb_above_upper`/`bb_below_lower` or `rsi_high`/`rsi_low`, plus `rsi_rising/falling` or `bull/bear_candle`).
- **Stage 2 — 4-Model Stacked Meta-Ensemble:** Combines L2 Logistic (`0.30`), HistGBM (`0.25`), XGBoost (`0.20`), and scaled L2 Ridge (`0.25`) over **8 causal features** exported to [agent/ensemble_spy.json](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/ensemble_spy.json):
  - `['is_rev', 'is_mom', 'signed_ret_5m', 'signed_ret_15m', 'signed_ret_30m', 'iv_rv_ratio', 'ma_align', 'macd_align']`
- **Trade Execution Contract ([core/decision/rule.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/rule.py)):**
  - Selects `round(spot)` ATM `0DTE` Call/Put (requiring both `C` and `P` quoted within `<= 120s` and ask `>= $0.25`).
  - Plain `45`-minute hold (`stop_fraction: null` -> `stop_premium: 0.0`, `target_multiple: null` -> `100x` target, `hold_minutes: 45`, `time_exit: '15:34'`).
  - Post-hoc `clv_veto` is disabled by default (`clv_veto: false` in `agent/rule.yaml`).
  - Any `NaN`, `inf`, `None`, missing feature, or stale quote (`age_seconds > 120`) fails closed and returns `stand_aside`.
- **Parity & Threshold Provenance:**
  - Source pickle SHA-256: `78cb7da39082c31942e3405f8e5f38e464847d91dd42011fa4c3960be45a1cbe` (`trained_ensemble_bundle.pkl`)
  - Exported JSON SHA-256: `655e2e5a2aa59f3fae9462e7bfff48a11df96c26f9970cc527bb36f597d3c691` (`agent/ensemble_spy.json`)
  - Max abs parity difference across `1,869` events: `7.145475e-04`.
  - Walk-forward fold thresholds (`train_q75`): `0.376–0.418`; full `165`-night in-sample `q75`: `0.4259`.

### Retired Prototype: System A (`train_spy_full_crypto_ensemble.py`)
- Permanently **RETIRED** in both script header and parquet metadata (`48,290` rows x `200` features): `49.9%` minute accuracy / `AUC 0.49` across `34,320` check minutes (`70–76%` train vs `46–53%` test). Do not export or wire anywhere.

### Multi-Market `+/-10%` Option Chain Recorder (`tools/record_multi_options.py`)
- **US Equities & ETF (`SPY`, `NVDA`, `TSLA`, `AAPL`, `MSFT`, `AMZN`, `GOOGL`, `META`):** Scrapes **delayed** CBOE chains (`cdn.cboe.com/api/global/delayed_quotes/...` via `curl`), strictly within `+/-10%` of spot and `<= 21` DTE during US regular hours (`09:30–16:00 ET`), filtering strictly to `option_root == symbol` (rejecting binary roots `B1SPY`/`B1VDA`/`B1SLA`), recording `feed_ts_utc`, `received_ts_utc`, `is_delayed=1`, `data_type=3`, and SQL `NULL` for missing fields.
- **KOSPI 200 (`K200` on `KSE`):** Uses `readonly=True` IB Gateway (`reqMarketDataType(3)`, zero order imports) during Korean hours (`09:00–15:45 KST`), handling `[None]` qualification results and `NaN` fields safely, committing per 40-contract batch, normalizing expiry to `YYYY-MM-DD`, enforcing `--max-dte`, and storing `multiplier` and `trading_class`.

---

## 2. Complete Index of All Used Files & Links

### A. Worktree Files (`fix/audit-2026-11-18`)

| Role | Commit | File Link |
| :--- | :---: | :--- |
| Pure-Python Ensemble Scorer & Extractor | [`8be9162`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/ensemble.py) | [core/decision/ensemble.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/ensemble.py) |
| Exported Ensemble Weights & Scaler JSON | [`8be9162`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/ensemble_spy.json) | [agent/ensemble_spy.json](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/ensemble_spy.json) |
| `EnsembleSpy` Rule & Label-Aligned Entry Logic | [`4e2c1f9`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/rule.py), [`116722a`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/rule.py) | [core/decision/rule.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/rule.py) |
| Rule Config (`name: stand_aside`, `ensemble_spy:` block) | [`4e2c1f9`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/rule.yaml) | [agent/rule.yaml](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/rule.yaml) |
| Ensemble & Rule Unit/Parity Tests | [`116722a`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tests/test_ensemble_spy.py) | [tests/test_ensemble_spy.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tests/test_ensemble_spy.py) |
| Multi-Market `+/-10%` Option Recorder | [`f8cff5c`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tools/record_multi_options.py) | [tools/record_multi_options.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tools/record_multi_options.py) |
| Recorder Unit & Offline K200/CBOE Tests | [`f8cff5c`](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tests/test_record_multi_options.py) | [tests/test_record_multi_options.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tests/test_record_multi_options.py) |
| Core Factor Library & Decision Schema (Dependencies) | Base repo | [agent/factors.yaml](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/agent/factors.yaml), [core/factors.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/factors.py), [core/greeks.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/greeks.py), [core/decision/contract.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/contract.py), [core/decision/validate.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/decision/validate.py), [core/bench.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/bench.py), [core/book.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/book.py), [core/orders.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/core/orders.py), [tools/factor_lab.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tools/factor_lab.py), [tools/signal_screen.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tools/signal_screen.py), [tests/test_rule.py](file:///C:/Users/ZheZheng%20Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository/tests/test_rule.py) |

### B. External Scripts (`D:\0dte\market_data\`, Outside Git)

| Script | Status | Purpose & Key Changes | Link |
| :--- | :---: | :--- | :--- |
| `build_spy_opra_events.py` | Active | Regenerates `spy_opra_ml_events.csv` (`max_diff=0`) & builds repaired/deduplicated `spy_opra_ml_events_clean.csv` (`<= 2026-07-09`) | [build_spy_opra_events.py](file:///D:/0dte/market_data/build_spy_opra_events.py) |
| `spy_options_ensemble.py` | Active | System B walk-forward ensemble with `120s` exit quote window, `unpriced` counter, `+0m`/`+1m` entry pricing, nightly Sharpe | [spy_options_ensemble.py](file:///D:/0dte/market_data/spy_options_ensemble.py) |
| `reproduce_system_b_veto.py` | Reference | Saved reproduction of base vs `s_t2_clv0_1m >= 0` veto comparison with B.1/B.2 disclosures | [reproduce_system_b_veto.py](file:///D:/0dte/market_data/reproduce_system_b_veto.py) |
| `export_ensemble_spy_json.py` | Active | Exports `trained_ensemble_bundle.pkl` -> `agent/ensemble_spy.json` & writes `ensemble_spy_export.sha256` | [export_ensemble_spy_json.py](file:///D:/0dte/market_data/export_ensemble_spy_json.py) |
| `multi_market_ensemble.py` | Active | Enriches 1DTE quotes honestly (`NaN` + missing flags to `spy_opra_ml_events_1dte.csv`); deterministic seeds/`nthread=1` | [multi_market_ensemble.py](file:///D:/0dte/market_data/multi_market_ensemble.py) |
| `test_crypto_ta_on_spy_opra.py` | Active | Builds spread-filtered (`<= 0.5%`), RTH (`09:30–16:00`), clock-aligned `5m/15m/1h` TA panel (`spy_opra_crypto_ta_events_clean_d1d2.csv`) | [test_crypto_ta_on_spy_opra.py](file:///D:/0dte/market_data/test_crypto_ta_on_spy_opra.py) |
| `run_daily_signals.py` | Active | Fits bundle `<= 2026-07-09`; dynamic capture date & standard-root option picker (`is_standard_root`) | [run_daily_signals.py](file:///D:/0dte/market_data/run_daily_signals.py) |
| `backtest_spy_real_opra.py` | Active | OPRA multi-DTE tester now capped at `<= 2026-07-09` with `dropped_count` and `Half1`/`Half2` labels | [backtest_spy_real_opra.py](file:///D:/0dte/market_data/backtest_spy_real_opra.py) |
| `backtest_options_suite.py` | Active | Multi-market (`^KS200`, `SPY`, `NVDA`, Mag 7) daily bar & option spread simulator | [backtest_options_suite.py](file:///D:/0dte/market_data/backtest_options_suite.py) |
| `update_market_data.py` | Active | Downloads/updates `options_workbench.db` (`1d`/`5m`/`1m` bars & CBOE option snapshots) | [update_market_data.py](file:///D:/0dte/market_data/update_market_data.py) |
| `record_multi_options.py` | Active | Standalone mirror of `tools/record_multi_options.py` | [record_multi_options.py](file:///D:/0dte/market_data/record_multi_options.py) |
| `train_spy_full_crypto_ensemble.py` | **RETIRED** | Retired System A script with audit retirement notice, fixed 45m spot bug, & deterministic seeds | [train_spy_full_crypto_ensemble.py](file:///D:/0dte/market_data/train_spy_full_crypto_ensemble.py) |

### C. Databases, Caches, Model Artifacts, & Cross-Repo Feature Modules

| Artifact | Size / Details | Link |
| :--- | :--- | :--- |
| Primary Base Factors CSV | `9.4 MB` (`59,192` rows, `170` dev/check nights `<= 2026-07-09`) | [factors.csv](file:///D:/0dte/factors.csv) |
| OPRA 0DTE SQLite DB | `4.60 GB` (`2025-11-03 -> 2026-10-29`; capped `<= 2026-07-09` in scripts) | [databento.db](file:///D:/0dte/databento/databento.db) |
| OPRA 1DTE SQLite DB | `4.76 GB` | [databento-1dte.db](file:///D:/0dte/databento/databento-1dte.db) |
| OPRA 2DTE SQLite DB | `4.75 GB` | [databento-2dte.db](file:///D:/0dte/databento/databento-2dte.db) |
| Multi-Market Workbench DB | `25.5 MB` (Yahoo/CBOE bars + chains) | [options_workbench.db](file:///D:/0dte/market_data/options_workbench.db) |
| `+/-10%` Option Recorder DB | `2.6 MB` (`4,912` standard-root US rows currently logged, `is_delayed=1`) | [vps_options_10pct.db](file:///D:/0dte/market_data/vps_options_10pct.db) |
| Recorder Log File | Per-cycle counts, warnings & timestamps | [record_multi_options.log](file:///D:/0dte/market_data/logs/record_multi_options.log) |
| Production Pickle Bundle | `363 KB` (`spy_intraday`, `k200_swing`, `spy_swing`) | [trained_ensemble_bundle.pkl](file:///D:/0dte/market_data/trained_ensemble_bundle.pkl) |
| Pickle & JSON Hash Record | SHA-256 checksums for `B.5` | [ensemble_spy_export.sha256](file:///D:/0dte/market_data/ensemble_spy_export.sha256) |
| Original Candidate Events CSV | `1,869` rows, `165` nights | [spy_opra_ml_events.csv](file:///D:/0dte/market_data/spy_opra_ml_events.csv) |
| Clean Deduplicated Events CSV | `1,831` rows (`19` duplicate C/P pairs removed, 45m move recomputed) | [spy_opra_ml_events_clean.csv](file:///D:/0dte/market_data/spy_opra_ml_events_clean.csv) |
| Honest 1DTE Enriched Events CSV | `1,869` rows (`NaN` + missing flags instead of `0.55`/`0.65`) | [spy_opra_ml_events_1dte.csv](file:///D:/0dte/market_data/spy_opra_ml_events_1dte.csv) |
| Clean TA Events CSV (`D.1+D.2`) | `1,869` rows x `152` cols (spread `<=0.5%`, RTH, clock-aligned) | [spy_opra_crypto_ta_events_clean_d1d2.csv](file:///D:/0dte/market_data/spy_opra_crypto_ta_events_clean_d1d2.csv) |
| Legacy TA Events CSV | `1,869` rows x `226` cols (pre-D.1/D.2) | [spy_opra_crypto_ta_events.csv](file:///D:/0dte/market_data/spy_opra_crypto_ta_events.csv) |
| System A Parquet (**RETIRED**) | `13.2 MB` (`48,290` x `200`, `retired_status` stamped) | [spy_full_59k_crypto_ta_panel.parquet](file:///D:/0dte/market_data/spy_full_59k_crypto_ta_panel.parquet) |
| Imported `crypto_touch` TA Modules | Read-only external imports | [updown_ta.py](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/lab/updown_ta.py), [updown_t4.py](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/lab/updown_t4.py), [updown_pat.py](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/lab/updown_pat.py) |

---

## 3. Verification & Next Operations Checklist

1. **Test Suite Status (`26/26` passing on branch `fix/audit-2026-11-18`):**
   ```powershell
   & "C:\Users\ZheZheng Xin\0dte-workbench\.venv\Scripts\python.exe" -m pytest tests/test_record_multi_options.py tests/test_ensemble_spy.py tests/test_rule.py -v
   ```
2. **Continuous Option Chain Recording (US Delayed + Read-Only IBKR K200):**
   Run only with owner supervision when IB Gateway is open on port `4002` (US regular hours `09:30–16:00 ET`; KSE hours `09:00–15:45 KST`):
   ```powershell
   & "C:\Users\ZheZheng Xin\0dte-workbench\.venv\Scripts\python.exe" tools\record_multi_options.py --db D:\0dte\market_data\vps_options_10pct.db --band-pct 0.10 --max-dte 21 --interval-sec 300 --ib-port 4002
   ```
3. **Pending Owner Decisions / Next Steps Before Any Live Promotion:**
   - Decide whether to promote `ensemble_spy` into a standalone clean walk-forward `core/bench.py` candidate on the **`120` development/check nights (`2026-01-15 -> 2026-07-09`)** or train fresh walk-forward weights before touching the **`79` sealed evaluation nights (`2026-07-10 -> 2026-10-29`)** (`agent/ensemble_spy.json` currently uses in-sample weights across the `165` dev+check nights with `q75=0.4259`, whereas walk-forward `train_q75` ranges `0.376–0.418`).
   - Run the first live IB Gateway connectivity check for `K200` on `KSE` with the owner present (per Audit Item `G.7`, not yet tested against live IB Gateway).
   - Optionally migrate `D:\0dte\market_data\*` to `D:\IBKR\` from an elevated/un-sandboxed PowerShell session if desired.
