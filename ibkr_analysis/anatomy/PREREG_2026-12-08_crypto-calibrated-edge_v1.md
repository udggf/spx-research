# PREREG: buy on a recalibrated chance (8 Dec 2026, ~12:30 AEST, Claude) - written before any calibration is fitted or scored

**Owner, 8 Dec:** "Go all approved just continue". Follows the fee-limit and edge-stake tests: trades with 3 - 5c of model edge are weak, so the
models' chances look too high in that range.

## Data
- Calibration fit: walk-forward chances of S1-base (`p`) and M2 (`p_m2`) with the new-rule proxy label `up`, BTC + ETH, windows from 1 Jan 2026 to
  15 Nov 2026 (`wf_s1base_preds.parquet`, `wf_mech_base_preds.parquet`). Isotonic regression of the label on the side chance, one per model, fitted
  once and applied unchanged (the same map for SOL / XRP).
- Scored on all windows 16 Nov - 4 Dec, four coins, recorded asks, actual results, at the published fee (as `crypto_cap_real_fee_v1.py`).

## Rules (live rule's shape: a model clears when its side chance - ask - 0.07 ask (1 - ask) >= margin; order if one clears and they do not oppose)
- R0: raw chances, margin 0.03 (the live rule). C1: calibrated chances, margin 0.03. C2: calibrated, margin 0.02. C3: calibrated, margin 0.01.

## Reading and bar
- Trades, won, mean a trade, total, Sharpe, worst day, drop, weeks; calibration table (raw against calibrated) on the fit windows.
- PROPOSED to the owner only if: Sharpe at least 1.0 above R0's; total at least 90% of R0's; better than R0 in two of three weeks. Best by Sharpe.
  It would then be read on the forward rows before any change to the pilot.

## Expected, written first
- Calibration shrinks the chances toward 0.5; at margin 0.03 far fewer trades (higher quality); at 0.01 - 0.02 a similar count to R0. Chance one
  qualifies ~25%.
