# PREREG: Stop-Loss & Profit-Taking Rules — Live SPX Intraday & Dip-Buy Calls v2.0

- **Logged at (system clock, AEST):** `2026-11-27 20:17:16 +10:00`
- **Author:** Antigravity (executing Claude brief of `2026-11-27 20:01 AEST`)
- **Status:** Pre-registered BEFORE running any broker search, Part 2 dip-buy calculation, or Part 3 intraday simulation. Amendments permitted only before results, and must be logged here.
- **Rules of Work:** Research only. No orders, no broker logins, no paid data, no package installs. New files only in `D:\0dte\ibkr_analysis\anatomy` prefixed `ag_stops_` (plus this PREREG and final report). Zero edits to existing files, cron jobs, paper books, or VPS. Confidential owner files strictly untouched.

---

## Part 1: Broker & Exchange Execution Facts (Primary Sources Only)

Verify from primary sources only (IBKR, moomoo, Cboe, OCC) and tag every claim `SOURCE` (with URL) or `UNVERIFIED`:
1. **IBKR & moomoo US options:** supported stop types (stop, stop-limit, trailing, bracket, OCO); option stop trigger price methods (last, bid/ask, double bid/ask); exchange-held vs broker-simulated; regular vs extended hours; stop-market slippage risk in wide 0DTE quotes.
2. **SPX 0DTE (`SPXW`):** last trading time, PM cash settlement, automatic settlement at expiration, broker order-type restrictions on `SPXW`.
3. **SPY calls near expiry:** OCC automatic exercise-by-exception threshold (`$0.01` ITM), IBKR & moomoo liquidation/DNE deadlines for cash / no-margin accounts unable to fund `100` shares (~`$60,000`/contract).
4. **Overnight gaps on Dip-Buy v2.0:** empirical overnight adverse gap distribution across the `85` v2.0 trades (`2016–2025`), measured from entry-day close to next-day open (and worst overnight open-vs-prior-close gap during each trade's holding window).

---

## Part 2: Dip-Buy Calls v2.0 — Minute-Level Stops & Half-Sales

### Data & Conventions (Reusing `ag_exit_model_v2.py` Loaders)
- **Quotes:** `anatomy\optB_out_v1\spy_intraday_calls_v2trades_v1.parquet` (`date, minute, symbol, bid, ask`; `85` trades `2016–2025`: `18 A`, `21 B`, `46 C`).
- **Trade plan:** `anatomy\optB_out_v1\spy_intraday_v2trades_plan_v1_trades.csv`.
- **SPY 1m bars:** `D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet` (`m = 570` = `09:30`).
- **Timestamp & Fill Rule:** Quote row `minute = m` is the market at END of SPY bar `m` (`570..958`). Decision made on data through minute `T` fills at the `bid` of the first quote row with `minute >= T + 1` (strictly later elapsed minute across holding days `1..L`) and `bid > 0`. No sale on entry day (`t = 0`). Unsold portion exits at the trigger's baseline exit (or last finite bid of day `L`).
- **Return & Growth:**
  - Full-sale return: `r = (sale_bid - paid_ask_close - 0.014) / paid_ask_close`.
  - Half-sale return (`H50`, `H100`, `H50+S70`): `r = 0.5 * r_half1 + 0.5 * r_half2`, where each half pays proportional round-trip commission `$0.014 / contract` (`r_half = (bid_half - paid - 0.014) / paid`).
  - Money/year at `10%` sizing: `sum(ln(1 + 0.10 * r)) / years * 100` (`years = 4.0` for `2016–2019`; `years = 6.0` for `2020–2025`, matching `ag_exit_model_v2.py`).

### Step 0 Verification Gate (Stop if Mismatch)
- Reproduce exact `ag_exit_trades_v2.csv` baseline (`base_ret_pct`, `base_exit_day`, `base_exit_min`) on all `85` trades (`A+B` and `C`, for `2016–19` and `2020–25`). Stop immediately if any trade deviates.

### Pre-Registered Arms (`N = 6` Fixed — Nothing Added After Results)
Every arm keeps the trigger's normal baseline exit (day 5 close for A; first close `> 5-SMA` up to day 10 for B/C) for any unsold portion. Stops and half-sales are checked at **every 1-minute quote** (`m = 570..958`, days `t = 1..kb`, strictly before baseline exit):

| Arm | Rule |
|---|---|
| `S50` | Sell all if call `bid <= 0.50 * paid` at any minute `T` (fill at first positive bid `>= T + 1`) |
| `S70` | Sell all if call `bid <= 0.30 * paid` (`-70%`) at any minute `T` (fill `>= T + 1`) |
| `SL` | Sell all if SPY 1-minute `close < entry_day_low` at any minute `T` (fill `>= T + 1`) |
| `H50` | Sell half the first time call `bid >= 1.50 * paid` at any minute `T` (fill `>= T + 1`); hold other half to normal baseline exit |
| `H100` | Sell half the first time call `bid >= 2.00 * paid` at any minute `T` (fill `>= T + 1`); hold other half to normal baseline exit |
| `H50+S70` | `H50` and `S70` active simultaneously (if `H50` triggers first, remaining half still obeys `S70` and normal baseline exit; if `S70` triggers first, sells all) |

### Part 2 Scoring & Pass Rule
- Paired against baseline on identical trades. **Primary line:** `A + B` (`39` trades). **`C` (`46` trades)** reported separately.
- Report per arm: `Δ money/yr` (`2016–19` and `2020–25`), trades better / worse, `90%` paired trade-bootstrap CI (`2,000` resamples), result excluding the 2 best trades, worst single trade, max drawdown at `10%` sizing; and for stop arms (`S50, S70, SL, H50+S70`), count of **stopped-then-recovered** trades (`base_ret > 0`).
- **CONFIRMED** ONLY if `Δ money/yr > 0` in **BOTH** `2016–19` AND `2020–25`, AND the `90%` paired trade-bootstrap CI is strictly **`> 0`**. Note explicitly that testing 6 arms creates multiple-testing risk.

---

## Part 3: Intraday SPX 0DTE — Exit Structure Efficiency on a Planted Edge

### Data & Compute (`train2`, `nice`, max `4` workers)
- **Primary dataset:** `train2:~/mm/in/owner_spy_chain_20251103_20261030/options/<date>.parquet` (`249` full trading days `2025-11-03 .. 2026-10-29`; `2026-10-30` excluded as partial), joined to `train2:~/mm/in/moomoo/1m/SPY/*.parquet` (`time_key` = bar END in NY time).
- **Splits:** Build `2025-11-03 .. 2026-04-30` | Check `2026-05-01 .. 2026-10-29`.
- **Optional Replication:** Top 3 exits (by Build edge kept) replicated on real `SPXW` 0DTE quotes `train2:~/spxday/quotes/<date>.parquet` (`2024-01 .. 2025-10`) using **strictly ATM strikes within `10` points of spot** (`|K - S| <= 10`) to prevent any `[day_low - 10, day_high + 10]` strike-selection look-ahead!

### Entries & Planted Edge Design
- Random decision minutes uniformly in `10:00 .. 15:00 NY`, `20` entries per trading day (~`4,980` entries total; fixed seed).
- At each decision minute `T`, pick nearest-ATM same-day 0DTE SPY Call or Put (50/50 coin flip).
- **Fill Rule:** Buy at `ask_px_00` of first quote row stamped strictly after decision minute (`ts_recv >= T + 1 min`, with `ask > 0`, `bid > 0`, `(ask - bid)/mid <= 0.50`). Mark every subsequent minute at `bid_px_00` (with `$0.014` round-trip commission per contract, or raw bid/ask + commission clearly stated). When an exit rule triggers at minute `t_trig`, sell at `bid_px_00` of first valid quote `>= t_trig + 1 min` (strictly zero look-ahead!). All positions force-closed at `15:55 NY` quote at latest.
- **Planted Edge:** For each entry, assign hidden horizon `H ∈ {10, 20, 30, 45, 60}` minutes (balanced across all 5 horizons). Label entry `right` if `SPY(T + H) > SPY(T)` (Call) or `<` (Put). Construct planted hit-rate sets at **`50%` (no edge), `55%`, `60%`, and `65%`** by stratified re-weighting/sampling of right vs wrong entries per day & per `H`. Exits NEVER see `H` or the label.

### Pre-Registered Exits (`N = 12` Fixed)
1. `T15`: Time exit at `15` min
2. `T30`: Time exit at `30` min
3. `T60`: Time exit at `60` min
4. `TC`: Time exit at `15:55` quote
5. `S35+T30`: Cut if `bid <= 0.65 * entry_ask` (`-35%`), else out at `30` min
6. `S50+T60`: Cut if `bid <= 0.50 * entry_ask` (`-50%`), else out at `60` min
7. `P50+S35+T30`: Take `+50%` (`bid >= 1.50 * entry_ask`), else cut `-35%`, else out at `30` min
8. `P100+S50+T60`: Take `+100%` (`bid >= 2.00 * entry_ask`), else cut `-50%`, else out at `60` min
9. `G`: After `bid >= 1.20 * entry_ask` (`+20%`), sell when gain gives back `30%` of best gain so far (`bid <= entry_ask * (1 + 0.70 * best_gain_pct)`), else out at `60` min
10. `U+T30`: Sell if SPY moves `0.15%` against trade vs entry SPY price, else out at `30` min
11. `E1`: Owner's style (`+8%` / `-11%` / `5` min)
12. `E2`: Owner's style (`+8%` / `-11%` / `15` min)

### Part 3 Scoring & Pass Rule
- Per exit & per planted level (`50%, 55%, 60%, 65%`): mean `%` of premium after bid/ask, median, win rate, 5th percentile, worst day.
- **Edge kept** = `mean(55% / 60% / 65%) - mean(50%)`, reported both **mixed over `H`** AND **per individual `H ∈ {10, 20, 30, 45, 60}`** (to catch horizon-matching traps!).
- **Pass rule:** Exit ranks consistently across Build and Check (report Spearman rank correlation of edge-kept across all 12 exits between Build and Check) and beats alternatives with day-block bootstrap (`1,000` resamples by trading day).

---

## Part 4: Playbooks
Deliver two 1-page actionable playbooks ("SPX Intraday" and "Dip-Buy Calls v2.0") inside `AG_REPORT_2026-11-27_stops-and-profit-taking_v1.md`, with every line explicitly tagged `TESTED`, `SOURCE`, `BOOK RULE` (citing `anatomy\.claude\skills` McMillan / Passarelli / Augen), or `OPERATIONAL CHOICE`.
