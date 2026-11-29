# Pre-Execution Rule Reading & Literal Implementation Choices (`NOTES.md`)

Written **before** running the data audit (`AUDIT.md`) or the test (`run_test.py`), per Rule 3 ("choose the most literal reading, write your choice into NOTES.md BEFORE running, and do not try alternatives after seeing results").

---

## 1. Scope & Blinding Lock

- **Scope:** Train period ONLY (`E <= 2023-06-30`).
- **Validation & 2024+ Lock:** Events with `E >= 2023-07-01` are excluded before any computation. Option parquet files (`<TICKER>_2016..2023.parquet`) and SPY calendar parquet (`spy_stock_to2023.parquet`) are loaded with an explicit predicate filter `ts < 2023-07-01 04:00:00+00:00` (strictly `< 2023-07-01 00:00:00 America/New_York`), so no bars or timestamps dated `2023-07-01` or later are read or summarized. No `2024+` files exist or are touched.
- **No contamination:** Nothing under `D:\0dte\mag7\ml\` or any file matching `*runup*` outside `D:\0dte\mag7\antigravity_runup_replication\` is accessed.

---

## 2. Trading Calendar (`spy_stock_to2023.parquet`)

- Convert `ts` (UTC, bar start) to `America/New_York` (`ET`).
- Keep regular-session bars with `09:30 <= time < 16:00` ET (minute-of-day in `[570, 959]`).
- A calendar date in `ET` is a trading day iff it has `>= 200` such 1-minute bars (and date `<= 2023-06-30`).
- Produces a sorted ordered list `trading_days` of US trading dates.

---

## 3. Universe & Earnings Event Mapping (`universe_200.csv`, `earnings_broad.csv`)

- **Universe:** All `178` tickers in `D:\0dte\mag7\data\universe_200.csv` (already includes Mag 7 at ranks `1..7` and remaining tickers ranked by `size_2022_mb`). Notice `rank <= 50` in `universe_200.csv` is identical to the top 50 by `size_2022_mb` (`min >= 10.7` MB vs `10.4` MB at rank 51).
- **Event filtering:** Read `earnings_broad.csv` rows with `filing_date <= '2023-06-30'`. Keep only rows where ticker is in `universe_200.csv`, `kind == 'earnings'`, and `timing in {'after_close', 'before_open'}` (`intraday` dropped and counted; `other_202` dropped and counted).
- **Event day `E`:**
  - `timing == 'after_close'` (`accepted >= 16:00 ET`): `E = filing_date` (require `E` in `trading_days`; otherwise drop and count).
  - `timing == 'before_open'` (`accepted < 09:30 ET`): `E = trading_days[bisect_left(trading_days, filing_date) - 1]` (the immediately preceding trading day before `filing_date`).
- **Train cutoff:** Keep events with `E <= 2023-06-30` (events mapped cleanly inside Train; drop any `E < trading_days[3]` and count).

---

## 4. Trade Rules (`E-3` to `E`)

- **Entry day `D`:** `D = trading_days[idx(E) - 3]`.
- **Option files loaded for `(ticker, D)`:** Since raw files are organized by **expiry year**, an option held from `D` through `E` with `<= 14` calendar days to expiry can have its expiry in year `D.year` or `D.year + 1` (e.g., late-December entries). Load `<TICKER>_<y>.parquet` for `y in {D.year, D.year + 1}` (whichever exist with `y <= 2023`), applying `ts < 2023-07-01 04:00:00+00:00` at parquet load. If neither file exists, drop event and count (`no_option_file`).
- **Duplicate bar handling:** If `(ts, right, strike, expiry)` appears more than once in raw data (audited in `AUDIT.md`), deduplicate deterministically keeping the last record before extracting entry/exit trades.
- **Entry window:** Bars on date `D` (`ET`) with `15:40 <= time < 15:45` (`15:40, 15:41, 15:42, 15:43, 15:44` bar start timestamps, `volume > 0`). Within each `(expiry, strike, right)`, take the `close` price of the chronologically latest bar in `15:40-15:44`.
- **Expiry selection (literal two-step order):**
  1. Among all candidate expiries present in the loaded ticker option data (traded with `ts <= D 23:59:59 ET` or listed in the loaded file for that year), keep those strictly after `E` (`expiry > E`) with `(expiry - D).days <= 14`.
  2. Pick the **nearest** expiry (`min(expiry)`). If none exists, drop event and count (`no_expiry_le_14d`).
- **ATM Strike selection:**
  - On that single chosen `expiry`, find all strikes where **both** `right == 'C'` and `right == 'P'` have at least one trade in the `D` entry window `15:40-15:44 ET`. If none, drop event and count (`no_paired_strike_at_entry`).
  - Pick the strike minimizing `abs(call_entry - put_entry)`. Break exact ties deterministically by choosing the smallest strike.
- **Exit window (`E`, `15:45 ET`):**
  - On trading day `E` (`ET`) for the chosen `(expiry, strike)`, evaluate each leg (`C` and `P`) independently:
    1. Take the latest trade `close` in `15:40 <= time < 15:45` (`15:40-15:44`).
    2. If missing for that leg, fall back to the latest trade `close` in `15:00 <= time < 15:45` (`15:00-15:44`).
    3. If still missing for either `C` or `P`, drop event and count (`missing_exit_trade`).
- **Split-spanning check:** As flagged in `AUDIT.md`, any trade whose `[D, E]` hold window spans a detected stock split date for that ticker is logged/flagged clearly. (Literal rule: straddle strike selection at `D` and exit at `E` assume contract strike continuity unless adjusted across an ex-split date; we check if any `earnings` event spans an ex-split date inside `[D, E]`.)

---

## 5. Costs, Returns, and Statistical Tests

- Option prices in the parquet files are **per share** (1 contract = 100 shares).
- **Commissions:** `$0.65` per contract each way, both legs = `$0.0065` per share per leg per side (`$0.013` per straddle per side).
- **Baseline Net Return (`r`):**
  - Buy at `last + $0.02`, sell at `last - $0.02`, plus `$0.0065` commission per leg each way:
    - `cost_in = (C_in + 0.02 + 0.0065) + (P_in + 0.02 + 0.0065) = C_in + P_in + 0.053`
    - `proc_out = (C_out - 0.02 - 0.0065) + (P_out - 0.02 - 0.0065) = C_out + P_out - 0.053`
    - `r = (proc_out - cost_in) / cost_in`
- **Gross Return (`r_gross`):**
  - `(C_out + P_out - C_in - P_in) / (C_in + P_in)`
- **5% Slippage Cost Stress ("beside") (`r_slip5pct`):**
  - Replace the `$0.02` half-spread with `5%` of each leg's price, keeping `$0.65`/contract commissions:
    - `cost_in_5 = 1.05 * (C_in + P_in) + 0.013`
    - `proc_out_5 = 0.95 * (C_out + P_out) - 0.013`
    - `r_slip5pct = (proc_out_5 - cost_in_5) / cost_in_5`
- **Clustered SE & t-statistic:**
  - Cluster ID = ISO calendar week of `E` (`f"{E.isocalendar().year}-W{E.isocalendar().week:02d}"`).
  - With `N` events, `G` distinct week clusters, sample mean $\bar{r}$, and cluster sum residuals $S_g = \sum_{i \in g} (r_i - \bar{r})$:
    $$\widehat{\mathrm{Var}}_{\text{cluster}}(\bar{r}) = \frac{G}{G - 1} \cdot \frac{1}{N^2} \sum_{g=1}^{G} S_g^2, \qquad t = \frac{\bar{r}}{\sqrt{\widehat{\mathrm{Var}}_{\text{cluster}}(\bar{r})}}$$
- **Two Date Halves:** Sort usable train events ascending by `(E, ticker)` and split at `N // 2` (`first_half = [:N//2]`, `second_half = [N//2:]`).
- **PASS Rule (Train):** `mean(r) > 0`, `t >= 2.0`, AND `mean(r) > 0` in both halves. Else FAIL. No parameter tuning or alternative rules.
- **Timing Check:** On used `after_close` events (`accepted_et` in `16:00–23:59` on `E`), count how many experienced a `> 25%` overnight loss into day `E` defined literally as: overnight straddle return from `E-1` closing window (`15:40-15:44`, fallback `15:00-15:44`) to `E` opening window (`first paired trade in 09:30-09:59 ET` for both legs on `E`, else report unmeasurable count) `< -0.25`.
