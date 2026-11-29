# Pre-Registration: Stage 6 — Systematic SPY 1-DTE Strategy Search (Layer 1–9 + Multi-Timeframe 1m–1d + Owner Reversal Rule)

- **Date:** 2026-11-24
- **Author:** Antigravity
- **Objective:** Evaluate whether moving from `0 DTE` to **`1 trading-day DTE` (next trading day's expiration)** overcomes the 0DTE friction wall (`~8%` of premium) and unlocks a durable, post-cost third strategy complementing Playbook B and Playbook G3 — incorporating multi-timeframe (`1m, 5m, 15m, 1h, 4h, daily`) indicators and the owner's reversal rule (strictly local).

---

## 1. Chronological Splits & Physical Holdout Separation

- **Design / Discovery Set (`D1`):** `2022-01-03 .. 2023-12-29` (`~500` trading days; includes BOTH the `-25%` 2022 bear market AND the `+26%` 2023 daily-expiry bull market).
- **Sealed Out-of-Sample Holdout (`OOS`):** `2024-01-02 .. 2025-12-31` (`~496` trading days; includes 2024 low-VIX grind, Aug 2024 VIX spike, and 2025 tariff crash/recovery).
- **Physical isolation:** `D1` and `OOS` caches are written to separate parquet files; discovery scripts load ONLY `D1 (2022-2023)`. Sealed `OOS (2024-2025)` is opened **ONCE** per frozen finalist (max 3 finalists).
- **OPRA NBBO Cross-Check:** Any `OOS` survivor is additionally verified on real Databento OPRA NBBO quotes (`train2:/home/replay/mm/in/opra_e_overnight/` & `opra_b_calls/`) for overlapping dates and checked for exact spread realism.

---

## 2. Definition of `1 Trading-Day DTE` & Execution Cost Model

- **Contract Definition:** On trading day `d_t`, the `1-trading-DTE` option is the contract expiring on the **immediately following trading day `d_{t+1}`** (calendar DTE = `1` for Mon→Tue, Tue→Wed, Wed→Thu, Thu→Fri; calendar DTE = `3` for Fri→Mon, or `2/4` across holidays). *(Note: prior to May 2022 SPY only had Mon/Wed/Fri expiries, so Jan–Apr 2022 naturally includes Tue→Wed, Thu→Fri, and Fri→Mon `1-trading-DTE` contracts; May 2022 onward covers every trading day.)*
- **Strike Causality:** Strikes restricted strictly to `[k0 - 2, k0 + 2]` around entry spot `k0 = floor(S_entry + 0.5)`.
- **OPRA-Calibrated Execution Costs (measured directly on Databento `opra_e_overnight` 1DTE ATM `$0.50–$5.00` quotes: median `$0.01`, 75th-pct `$0.03`, mean `$0.0297`):**
  - **Base (`OPRA_mean`):** `$0.015/side` half-spread (`$3.00` round-trip spread) + `$1.40` comm (`$0.70/leg * 2`) = **`$4.40/trade` per 1-leg contract** (`$8.80/trade` for 2-leg straddle/spread).
  - **Conservative (`OPRA_p75`):** `$0.025/side` + `$1.40` comm = **`$6.40/trade` per 1-leg contract** (`$12.80` 2-leg).
  - **Heavy Stress (`STRESS_2x`):** `$0.035/side` + `$1.40` comm = **`$8.40/trade` per 1-leg contract** (`$16.80` 2-leg).
- **Conservative Trade-Bar Stop/TP Causality:** Signal at minute `m` → fill at `m + 1`. Intraday stops checked conservatively on worst bar excursion (`high` for shorts, `low` for longs), TPs checked conservatively on bar `close`, filled causally at `s + 1`. Overnight positions cannot stop out during closed hours (they gap straight to `09:30/09:35` next morning — 100% realistic!).

---

## 3. Research Families Tested on `D1 (2022-2023)`

1. **F1 — Overnight 1DTE VRP & Drift (Short 1DTE ATM Put / Call / Straddle / `$2` Credit Spread):** Enter `15:45–15:55` ET → exit next day `09:35`, `10:00`, `11:00`, or `15:50` (gated by L1 regime, L4 overnight IV vs trailing RV, L5 non-CPI/NFP/FOMC calendar, MTF `15m/1h/4h/daily` trend & owner anti-top/bottom detector, and weekday vs Fri→Mon split).
2. **F2 — Overnight Defined-Risk Long 1DTE Directional (Long Call / Put / `$2` Debit Spread):** Enter `15:50` on L1 uptrend / daily or intraday dip / MTF reversal → exit next morning `09:35 / 10:00 / 11:00` or next close.
3. **F3 — Owner Multi-Timeframe (`1m, 5m, 15m, 1h, 4h, daily`) Reversal Rule on 1DTE:** Trigger intraday (`10:00..15:45`) on single-TF & MTF confluences (`15m+1h`, `15m+4h`, `15m+1d`, `rvol`, candle patterns), holding `2h`, `same-day EOD`, **`Next 09:35`**, or **`Next 10:30`** (testing BOTH Long Call/Put AND Short Put/Call!).
4. **F4 — Same-Day Intraday 1DTE (Zero Overnight Risk, Lower Gamma than 0DTE):** Both Short 1DTE Put/Straddle (`10:00..14:30` → `15:55`) and Long 1DTE Breakout (`ORB + MTF 15m/1h`, `Zarattini Noise Breakout` using 1DTE instead of 0DTE).
5. **F5 — Single-Indicator Multi-Timeframe Matrix (`1m..1d`) on 1DTE:** Systematic sweep of `RSI1(6)`, `RSI2(12)`, `RSI(2)`, `BOLL z`, owner oscillator, `EMA trend`, `RVOL`, and candle patterns across all 6 timeframes.

---

## 4. Strict Pass Gates

- **Advance from `D1 (2022-2023)` to Sealed `OOS (2024-2025)`:**
  1. `N >= 60` trades across `2022-2023` (max 1 concurrent trade);
  2. Net Mean `> $0` AND 95% block-bootstrap `Lo95 > $0` AND `Ex2 > $0` at `OPRA_mean ($4.40/leg)`;
  3. **BOTH `2022` (bear) AND `2023` (bull) positive** (or `>= 5/8` quarters positive across the 8 quarters of `2022-2023`);
  4. Survives `OPRA_p75 ($6.40/leg)` AND `+1m` entry delay (`Net Mean > $0`, `Lo95 > $0`);
  5. Sits inside a smooth parameter/time/exit plateau (no isolated spike).
- **PASS Sealed `OOS (2024-2025)`:**
  1. `N >= 50` trades in `2024-2025`;
  2. Net Mean `> $0`, `Lo95 > $0` (or both `2024` and `2025` positive), AND **`Ex2 > $0`** at `OPRA_mean ($4.40/leg)`;
  3. Remains positive under **`OPRA_p75 ($6.40/leg)`** AND **`+1m` entry delay**!


---

## 5. Frozen Stage 6 (`1-DTE`) Finalists (Pre-Registered BEFORE Opening Sealed `OOS 2024-2025`)

After completing the 1,090-candidate search and zero-drop plateau/stress audit strictly on `D1 (2022-2023)`, **three genuinely distinct 1-trading-DTE finalists** are frozen for a **single** sealed `OOS (2024-2025)` evaluation:

1. **`S6-F1` (All-Regime Delta-Neutral Weekend 1-Trading-DTE Short ATM Straddle — `Fri/Pre-Holiday 15:50 -> Next Trading Day 15:50`):**
   - **Rule:** On any trading day where `cal_dte >= 3` (Fridays & pre-holiday sessions before a 3+ calendar-day market closure), at `15:50` (`m_sig=949 -> 15:51`), sell the next trading day's ATM Straddle (`k0` Call + `k0` Put). Exit on expiry day at `15:50` (`S6-F1` primary; also record `S6-F1-L9` companion with Monday intraday causal `1.75x` stop-loss + `50%` take-profit).
   - **Economic Thesis:** Market makers price 3.0 calendar days of variance into Friday→Monday straddles due to weekend headline-gap hedging demand, while actual Sat–Sun realized variance is a fraction of 2 trading days. Confirmed on `D1`: Weekdays `Mon–Thu` lost `-$11.44`, while Weekends `Fri/Pre-Hol` earned `+$82.03` (`Lo95=+$47.12`, `Ex2=+$72.29`, `2022:+$84.3`, `2023:+$79.7`, `7/8` quarters, survives `STRESS_2x $16.80` at `+$74.03`).

2. **`S6-F2` (Zero-Overnight Defined-Risk 1-DTE Intraday Long ATM Call Breakout — `ORB_UP + MTF 15m/1h EMA + VWAP + RVOL >= 1.2`):**
   - **Rule:** First minute `m` in `10:00..15:00` where `close > ORH + 5bp`, `close > VWAP`, `ema_tr_15m > 0`, `ema_tr_1h >= 0`, `rvol_5m >= 1.2` -> Buy **1-trading-DTE** ATM Call (`k0`) at `m + 1`. Layer 9 causal `50%` stop-loss + `2.0x` take-profit (`s -> s+1`), hard flat exit same-day `15:50`. Max 1 trade/day.
   - **D1 (`2022-2023`):** `N=177`, `Win=49.7%`, `Mean=+$15.61` (`Lo95=+$4.89`, `Ex2=+$11.33`, `2022:+$30.2`, `2023:+$7.1`, `Q=7/8`, `Worst=-$178.4`), passes `OPRA_p75`, `STRESS_2x` (`+$12.54`), and `DELAY_1m` (`+$17.09`).

3. **`S6-F3` (Overnight 1-DTE Short 1-OTM Call in Uptrend — `UP200 + Non-Macro`, `15:50 -> Next 11:00`):**
   - **Rule:** When `close > SMA200` and tomorrow is not CPI/NFP/FOMC, sell next trading day's `k0 + 1` OTM Call at `15:51`, buy back next day at `11:00`.
   - **D1 (`2022-2023`):** `N=215`, `Win=67.0%`, `Mean=+$13.52` (`Lo95=+$3.66`, `Ex2=+$11.76`, `7/7` quarters positive), passes `OPRA_p75` and `DELAY_1m`.


---

## 6. Sealed `OOS (2024-2025)` & Real OPRA NBBO Cross-Check Verdicts (Executed 2026-11-24)

| Finalist | Mechanism | D1 `2022-2023` (OPRA-Mean) | Sealed OOS `2024-2025` (OPRA-Mean) | ALL `2022-2025` | Verdict |
|---|---|---|---|---|---|
| **`S6-F1`** | **Weekend (`cal_dte>=3`) `Fri 15:50 -> Mon 15:50` Short ATM Straddle** | `N=99`, `+$82.03` (`Lo95=+$46.81`, `2/2` yrs, `Q=7/8`) | `N=101`, **`+$12.98`** (`2024:+$25.61`, `2025:+$0.10`, `2/2` yrs, **`Ex2=-$2.25`**, `Lo95=-$24.24`, `$100k L6 Sharpe=0.97`) | `N=200`, `+$47.16` (`Lo95=+$18.23`, `4/4` yrs, `Sharpe=1.67`) | **STRONGEST 1DTE CANDIDATE — CONDITIONAL WATCHLIST ONLY** (Missed strict OOS `Ex2>0` by `$2.25`; real OPRA NBBO `2016-2021` crisis Fridays lost `-$65.18` with `$30.59` spreads!) |
| `S6-F1-L9` | Weekend Straddle + Mon `S1.75 TP50` | `N=100`, `+$59.87` (`2/2` yrs) | `N=101`, **`-$16.13`** (`0/2` yrs — Mon morning panic stops sold bottoms!) | `N=201`, `+$21.68` (`Lo95=-$6.13`) | **REJECT (Failed OOS)** |
| `S6-F2` | Intraday 1DTE `ORB_UP + MTF 15m/1h` Long Call (`S50/TP200`, same-day `15:50`) | `N=177`, `+$15.61` (`2/2` yrs, `Q=7/8`) | `N=229`, **`-$2.91`** (`2024:-$6.66`, `2025:+$0.82`, `Ex2=-$9.78`) | `N=406`, `+$5.16` (`Lo95=-$3.08`) | **REJECT (Failed OOS)** |
| `S6-F3` | Overnight `UP200 non-macro` Short 1-OTM Call (`15:50 -> Next 11:00`) | `N=215`, `+$13.52` (`2/2` yrs, `Q=7/7`) | `N=397`, **`-$7.23`** (`0/2` yrs) | `N=612`, `+$0.06` | **REJECT (Failed OOS)** |

### Real Databento OPRA NBBO Cross-Check on `opra_crisis_fridays` (`76` Crisis Weekends, `2016-2026`)
- `2016-2021` (pre-daily, `N=42`): `Win=45.2%`, `Net=-$65.18`, `Mid=-$34.60`, real OPRA cost `$30.59`, `Worst=-$1,314.8`.
- `2022-2023` (`N=27`): `Win=66.7%`, `Net=+$69.76`, `Mid=+$86.78`, real OPRA cost `$17.02`.
- `2024-2026` (`N=7`): `Win=71.4%`, `Net=+$424.49`, `Mid=+$457.00`, real OPRA cost `$32.51`.

### Owner Reversal Rule & MTF (`1m..1d`) on `1-DTE`
- `F3_REVERSAL_1DTE` (`132` variants across `1m..1d` + MTF confluences, holding same-day EOD, `Next 09:35`, `Next 10:30`): **`0` passed `D1 (2022-2023)`**. Best cell was again `REV_BOT_full_15m__SHORT_EOD` (`N=75`, `+$8.37`, `Lo95=-$6.76`, `2022:+$6.9`, `2023:+$10.0`).
- `F5_MTF_IND_1DTE` (`76` single-indicator MTF variants): **`0` passed `D1`**.
