# Pre-Registration: Antigravity Crypto 4-Model Upgrade Suite (2026-11-25)

- **Date:** 2026-11-25
- **Author:** Antigravity
- **Workspace:** `train2:/home/replay/ctouch/ag_v4_models_20261125/` (strictly isolated; zero edits to live VPS daemons or Claude's existing files).
- **Goal:** Build, strictly walk-forward validate, and compare 4 concrete crypto upgrades approved by the owner:
  1. **Model #2 (`hs_meta_v1`):** Purpose-built Head Start "Hold vs Fade" probability & dynamic-cap model (replacing unconditional `v3` inside Head Start).
  2. **Model #1 (`updown15_v4`):** Non-TA Microstructure + Derivatives + Deribit-IV + Calibrated upgrade to `updown15_v3`.
  3. **Model #3 (`hourly_hs_v1`):** Deribit-IV + UTC-Seasonality + RV Hybrid volatility & fair-value pricing model for hourly Chainlink-TWAP Head Start.
  4. **Model #4 (`inwindow_exit_v1`):** Volatility-scaled survival-probability early exit / risk manager for 15m Head Start trades.

---

## 1. Strict Chronological Splits (Matching Existing Audit Standard)

- **Historical Pre-Tape Training (Model #1 `v4` only):** `2025-01-01 .. 2026-07-31` (`~110,000` 15m BTC & ETH windows; validation/calibration on `2026-06-01 .. 2026-07-31`) — **ZERO overlap** with the Polymarket tape!
- **Tape Selection (`55d`):** `2026-08-07 .. 2026-09-30` (used for fitting/tuning Models #2, #3, #4 and selecting operating thresholds).
- **Sealed Tape Confirmation (`44d`):** `2026-10-01 .. 2026-11-13` (touched **ONCE** per frozen model; exact same split as `M15_UPGRADES_repro.md`).
- **Sealed Live Forward (`10d`):** `2026-11-16 .. 2026-11-25` (`vps` live `headstart_paper` & `updown_paper_v42` books, where available).

---

## 2. Non-Negotiable Realism & Evaluation Gates

- **Causality:** Every feature uses strictly `ts <= t_decision` (`t0 - 6s` for Head Start, `t0 - 60s` for pre-open `v4`, `t0 + 60k` for minute-`k` in-window). Zero future bars, zero look-ahead normalization.
- **Fees & Slippage:** Evaluate under BOTH conservative **`0.07` fee** (`p*(1-p)*0.07` per share, or exact `m15_audit_rows` `pnl` / `pnl_lv` columns) AND **live Gamma fee** (`0.05` BTC / `0.01` ETH), with `1c` worse fill slippage and `lag=3s` already baked into `m15_audit_rows.parquet` / `hs_inwindow_trades.parquet`.
- **Promotion Gate (on Sealed Confirmation `1 Oct – 13 Nov`):**
  - **Model #2 (`hs_meta_v1`):** Must beat baseline `A0_hs50f_cap56` (`+$361`, `Sh +3.52`) AND/OR `A2_cap53` (`+$455`, `Sh +6.21`) on risk-adjusted PnL:DD / Sharpe / Brier score with `Ex2 > 0` and day-bootstrap `P < 0.05` (or strict Brier/log-loss improvement on `hs50f` decisions).
  - **Model #1 (`updown15_v4`):** Must beat `updown15_v3` on Sealed Confirmation **out-of-sample AUC & Brier/Log-Loss** (especially top 5–10% confidence tails) AND/OR deliver higher Sharpe & cleaner calibration as standalone / Head Start confirmation filter.
  - **Model #3 (`hourly_hs_v1`):** Must beat current `1.40 * sigma_L1` baseline on Sealed Confirmation **volatility forecast RMSE/QLIKE** AND **hourly Head Start Brier score / calibration error**.
  - **Model #4 (`inwindow_exit_v1`):** Must improve Sealed Confirmation **PnL, Sharpe, or Max DD / tail loss** over hold-to-expiry (`hs_inwindow_trades.parquet`) without degrading total EV.


---

## Final Locked Outcomes & Verdicts (25 Nov 2026)

Full results & deployment specs recorded in [REPORT_AG_2026-11-25_crypto-4models_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/REPORT_AG_2026-11-25_crypto-4models_v1.md).

1. **Model #1 (`updown15_v4` + Non-TA meta-gate on `v3`):** **REJECT.** Standalone `v4_hybrid` (`Sel -$23`, `Conf +$535, Sh +2.07`) failed to beat `v3` (`B0`: `Sel +$2,111 Sh +7.53`, `Conf +$988 Sh +4.45`). Non-TA meta-gate on `v3` failed Pre-Tape (`N=3,466`) -> Conf validation (`AUC=0.4516`).
2. **Model #2A (`hs_v3_tail_veto`):** **RETRACTED / REJECT.** Pre-review reconciliation against `early_flag.parquet` (`p_early` at `t0-10s`) caught that the initial script used `pred_refit` (`t0`, post-HS minute). On causal `p_early`, `lean > 0.03` was profitable in both halves (`Sel +$63.3`, `Conf +$33.0`). Retracted; `headstart_paper.py` `v1.18` untouched.
3. **Model #2B (`hs_meta_v1` — Pre-Tape `M2_logit_pure_e25` dynamic cap & `z_h_iv`):** ~~**SHADOW.** Strong Sealed Conf (`N=44, Win=70.5%, q=0.538, +$495.2, Sh +8.34, DD $90, P=0.001`), beating every static cap, but held at SHADOW pending live log verification because pure `p_pure` lagged inside fixed `cap56` during Sel.~~ **NO CLAIM (Claude review):** Selection winner (`HS_M2_z_iv_e40`, `+$703` Sel) fell to `+$284` on Conf (below `cap53` `+$455`), while `HS_M2_logit_pure_e25` lost to `cap53` on Sel (`+$463` vs `+$498`) and was chosen after looking at Conf (`-$35` Sel / `+$40` Conf paired vs `cap53`). Review: [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md).
4. **Model #3 (`hourly_hs_v1` — `sig_iv_rv_utc` + `p_cal_zivrv`):** ~~**PROMOTE.** Cut Sealed Conf 1h vol QLIKE by `-24.2%` (`2.558 -> 1.938`), fixed `std(z)` (`1.474 -> 1.142`), cut fair-value ECE by `67–74%` on `H1a/H1b/H1c`, and flipped `p_hat >= 0.59` from `-$186` to `+$73`. (Multi-feature `p_logit_full` overfit -> REJECTED.)~~ **REJECT (Claude review):** Against a Dev-rescaled baseline (`QLIKE 2.176`), `sig_iv_rv_utc` improves QLIKE by `-0.238` (CI `[-0.649, +0.095]`; UTC-hour adds `+0.006` and shifted on 1 Nov DST), probability Brier is worse than flat `0.50` on Conf and on 332 real forward hours (`18–24 Nov`: `49.4%` win, book beats models, "edge" trades lose), `EstPnL@53c` assumed fake fills, the drop-in spec had a `1.27x` `rv6h_bp`/`v6_bp` mismatch, and the unlogged 3A/3B/3C table is withdrawn. Review: [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md).
5. **Model #4 (`inwindow_exit_v1`):** **REJECT (EV-exit/EV-add).** Pre-tape survival probability beat market bid on Conf Brier (`0.1538 vs 0.1705`), but every EV-exit/EV-add rule lost to simple `Fixed STOP k=3 c<=-5bp` and `Fixed ADD k=3 c>=+5bp ask<=0.80` on Sealed Conf.
