# Pre-registration: Forward Paper Line E1 — Fed Press-Conference Reversal (`fwd6040`)

**Pre-registered:** 2026-11-19 ~19:05 AEST (before the first scored meeting on 2026-12-09).  
**Owner Approval:** Explicitly approved on 2026-11-19 ("All recommendation taken" -> Recommendation `a`: pure SPY/MES direction line, no options). Paper only; no live orders, no broker, no keys.

## 1. Where & How It Runs
- **Host & Script:** `train2:~/fwd6040/fwd6040.py` (exact copy under `D:\0dte\two_tier\fwd6040\fwd6040.py`), invoked by the existing Mon–Fri cron schedule (`16:05–16:25 ET` = `07:05–07:25 AEST` in Nov–Mar).
- **Existing 60/40 Record Untouched:** Existing `signals.csv`, `trades.csv`, `R1`/`R2`, `L-stock`, `L-spread`, `L-long` logic and cron lines remain **100% unchanged**.
- **New Ledger:** Additive file `~/fwd6040/e1_fomc.csv` written once per scheduled rate-decision FOMC day (matching `ml/l1_batch3_divfix.py` `E1` verbatim in frozen causal form), plus raw 1-minute Yahoo SPY bars archived to `~/fwd6040/raw/<YYYY-MM-DD>_SPY_1m.json.gz`.

## 2. Exact Frozen Signal & Trade Rule
- **Eligible Dates (Scheduled 2-day FOMC Meetings w/ 14:00 ET Statement & Press Conference):**
  - 2026 (remaining): `2026-12-09`
  - 2027 (rate-decision meetings per Federal Reserve calendar): `2027-01-27`, `2027-03-17`, `2027-04-28`, `2027-06-09`, `2027-07-28`, `2027-09-15`, `2027-11-17` (note: `2027-10-26–27` is a dedicated Monetary Policy Strategy Meeting with no standard rate decision).
- **Prices (Yahoo Finance `SPY` 1-minute bars, bar-start `America/New_York` stamps, fetched after `16:05 ET`):**
  - `p_1359` = close of bar starting `13:58 ET`
  - `p_1429` = close of bar starting `14:28 ET`
  - `p_1520` = close of bar starting `15:19 ET`
  - `p_1600` = close of last regular-hours bar (`<= 15:59 ET`)
  - Also logged beside (execution-realistic open fills): `o_1429` (`open` of `14:29 ET` bar) and `o_1520` (`open` of `15:20 ET` bar).
- **Direction (`E1` reversal):**
  - Statement window return: `stmt_ret = p_1429 / p_1359 - 1`.
  - If `stmt_ret > 0`, `dir = -1` (short); if `stmt_ret < 0`, `dir = +1` (long); if `0`, no trade (`dir = 0`).
- **Primary Horizon & Metrics (`14:29 -> 15:20 ET`):**
  - `ret_bp = dir * (p_1520 / p_1429 - 1) * 1e4` (identical to `l1_batch3_divfix.py` E1).
  - `exec_bp = dir * (o_1520 / o_1429 - 1) * 1e4` (next-bar open fill check).
  - `close_bp = dir * (p_1600 / p_1429 - 1) * 1e4` (beside: hold to close).
  - `usd_2000 = 2000.0 * ret_bp / 1e4` (paper $2,000 SPY cash allocation before tiny equity spread) and `mes_net_usd = (ret_bp / 1e4 * S * 10 * 5.0) - 3.74` (illustrative 1-MES equivalent at `~10 * SPY` notional less `0.25 pt/side` slip + `$1.24` RT fee).

## 3. Power & Judgment
- **Backtest benchmark (`PREREG_2026-11-19_layer1-batch3-events-rebalancing.md`):** `n = 30` FOMC meetings (`Apr 2020–Dec 2023`): mean `+22.64 bp` (`t = +1.40`), `2022–2023` `+45.51 bp` (`t = +1.67`), `3 / 4` years positive, `57%` win rate; pre-COVID (`2018–Jan 2020`) was `-14.62 bp`.
- **Power:** Only `7–8` scheduled meetings per year (`1` left in 2026). At per-meeting SD `~85 bp`, reaching `t >= 2.0` needs `n >= 16` (`~2` years) at `+45 bp` or `n >= 32` (`~4` years) at `+30 bp`.
- **Verdict criteria (evaluated once `n >= 16` forward meetings accumulate):**
  1. Mean `ret_bp > 0` with `t >= 2.0` (`no intercept`, per-meeting HC1 SE);
  2. Positive in both chronological halves of forward meetings;
  3. Execution-fill `exec_bp` mean `> +2.0 bp` (clears MES `0.25 pt/side` + `$1.24` fee hurdle).
- Health check after first live meeting (`2026-12-09`, visible `2026-12-10 ~07:15 AEST`): verify `e1_fomc.csv` row written cleanly with complete `13:58..15:59 ET` bars and zero errors to existing `signals.csv` / `trades.csv`.

## Deployment & Dry-Run Check (2026-11-19 ~19:05 AEST)
- Deployed updated [fwd6040.py](file:///D:/0dte/two_tier/fwd6040/fwd6040.py) (`17,312` bytes) to `train2:~/fwd6040/fwd6040.py`.
- Verified compilation (`py_compile`) and end-to-end Yahoo `1m` fetch + parsing via `python3 ~/fwd6040/fwd6040.py --force --test-e1` (`2026-11-18`, `390` RTH bars parsed cleanly into `e1_fomc_test.csv`, then cleaned up `_test` artifacts so production `~/fwd6040` remains clean ahead of market close). Cron schedule untouched.
