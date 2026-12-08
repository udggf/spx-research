# PREREG: DIA busy-hour buy at 1 point, forward paper record (v1)

Written 8 Dec 2026 12:22 AEST (02:22 UTC). Owner, 8 Dec: "Continue the other dia path". Paper only, shares only; no order is ever placed. Not part of Model V1.

## Why
On past data with SPY's points and nothing refitted, the card at 1 point in DIA's busy hours earned +82c a trade after cost (278 trades, score 2.96, both periods positive), with about 26 trade days a year that SPY's part 4 does not trade (`PREREG_2026-12-08_busy-hour-buy-other-funds_v1.md`). That was a beside-reading among 12, so it is judged on new days only.

## Rule (to be frozen in `dia_frozen_v1.json` before the first stored session)
- Decision times 10:35, 11:35, 12:35, 13:35, 14:35 ET on DIA's own 1-minute bars.
- Votes, vote cuts and points: the frozen SPY hourly card, `hc_frozen_v1.json`, read through the same code (`hc_fwd_record_train2_v1.card`), on DIA's decision rows.
- Busy hour: DIA's last-60-minute movement above DIA's own cut per slot, the 2/3 quantile on 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023 (the values the other-funds run printed: 10:35 0.00417, 11:35 0.00322, 12:35 0.00276, 13:35 0.00253, 14:35 0.00265; recomputed to full precision by the freeze step, no returns involved).
- MAIN: buy at net >= 1 point in a busy hour. BESIDE: net >= 2 points.
- Entry at the close of minute t+1, exit at the close of minute t+61, in cents per $680 of DIA, 9c cost. Counts from the New York session of 8 Dec 2026.

## Data chain (new files only; the SPY chain is not touched)
- DIA 1-minute bars: moomoo history to 25 Nov 2026, then Yahoo (same public endpoint and cleaning as SPY), stored in `dia_fwd/`.
- Volume factors for Yahoo DIA: measured once on days both sources have (a small read-only moomoo pull of DIA for 27 Nov - 7 Dec 2026 made on 8 Dec, used ONLY for this measurement, never for scoring).
- Decision rows: the unchanged A16 feature code run on DIA (`fwd_DIA.npz`), as the SPY forward prep does.

## Checks before the record starts
1. Feed check: Yahoo DIA against moomoo DIA on the common days (close, bar alignment, volume factors).
2. Card parity on an open period (Oct - Dec 2023): the recorder's own path against a direct computation from `ag_a16_DIA.npz` with the same frozen points. Must match exactly.
3. An independent review of the new code (the author does not audit their own code); its findings fixed or answered before the cron line goes in.

## Reading (fixed now)
- First look at 15 main trades (counts and the plain mean only). Verdict at 45 main trades: HOLDS if after-cost mean > 0 and day-unit score >= 1.5; otherwise FAILS. Also reported at the verdict: trades on days SPY's part 4 did not trade.
- A stored session is never rescored. No change to the rule before the verdict.

## Files
`dia_fetch_bars_train2_v1.py`, `dia_feed_check_train2_v1.py`, `dia_forward_prep_train2_v1.py`, `dia_fwd_record_train2_v1.py`, `dia_frozen_v1.json`, folder `dia_fwd/`.
