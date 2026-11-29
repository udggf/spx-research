# Runbook: one-shot lockbox (2024-25) confirmation of C2f - PREPARED 23 Nov 2026 (nothing sealed read)
Use ONLY if C2f passes its full test (`PREREG_STAGE3_C2F_fulltest_v1.md`) and the owner explicitly opens the lockbox, once.
- Token: `lockbox_2024_25`, given both as `--owner-opened` and as the environment variable `OWNER_OPENED_HOLDOUT`.
- Period: 2024-01-01 .. 2025-11-02. The Massive holdout (from 2025-11-03) is a separate token and stays sealed.

## Steps
| # | Step | Tool | Status |
|---|---|---|---|
| 0 | Write a short lockbox pre-registration BEFORE opening: the frozen C2f bundle (sha), the pass rule (net P&L > 0 after costs and the same account rails, + a bootstrap P(total < 0) < 5%, both heads together), and what counts as a fail | doc | to write after the full test |
| 1 | Build the 2024-25 minute matrix (same frozen code; the 2016-23 prefix must equal v1 cell for cell) | `minute_matrix_holdout_v1.py` (laptop: L4s holds the confidential rule) | prepared 22 Nov, self-test PASS |
| 2 | Make the 2024-25 C2 decision rows (599 / 689 / 779 / 869; early closes 599 / 689) from the holdout MarketWorld, exactly as C2 | the scorer | to write once the frozen C2f model exists |
| 3 | Build the 12 order-flow inputs at those rows (history from 60 days earlier) | `lockbox_C2f_inputs_v1.py` | **prepared 23 Nov: self-test PASS (2023 reproduced to 5.6e-17); refuses without the token** |
| 4 | Score the frozen C2f model once (no refit, frozen threshold and margin), replay with the engine and the account rails, and report against step 0 | the scorer | after the full test |

## Seal rules
- Nothing in 2024-25 is read before step 1. Every 2016-23 tool cuts at 2023-12-31.
- The flow builder filters inside pyarrow, so sealed rows never load without the token.
- One opening, one score. A failed lockbox result is final for C2f; no re-fit on 2024-25.
