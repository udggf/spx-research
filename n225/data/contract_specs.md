# Nikkei 225 Index Derivatives (Osaka Exchange / JPX) — Contract Specifications & Regime Timeline

Sources: Official JPX/OSE specification pages cached under `raw/jpx/` (`spec_225options.html`, `spec_225mini_options.html`, `spec_225futures.html`, `spec_225mini_futures.html`, `spec_trading_hours.html`, `spec_price_limit_cb.html`, `spec_price_range.html`, `spec_fees.html`, `holidaytrading_en.html`) and JPX regulatory release notices. All times are **Japan Standard Time (JST, UTC+9; no daylight saving time)**.

---

## 1. Options Comparison: Regular Nikkei 225 Options vs. Nikkei 225 mini Options

| Specification | Nikkei 225 Options (Regular) | Nikkei 225 mini Options (Trade Target) |
|---|---|---|
| **Underlying Index** | Nikkei Stock Average (Nikkei 225) | Nikkei Stock Average (Nikkei 225) |
| **Listing / Launch Date** | **June 12, 1989** *(Weekly regular options launched May 25, 2015, then transformed into mini Options on May 29, 2023)* | **May 29, 2023** *(Friday weeklies + 2nd-Fri monthlies)*<br>**May 26, 2025** *(Wednesday weekly expiry contracts added)* |
| **Contract Multiplier** | **JPY 1,000** per index point (`Option Price x ¥1,000`) | **JPY 100** per index point (`Option Price x ¥100`, exact `1/10` of regular) |
| **Exercise Style** | European (exercisable only at expiration) | European (exercisable only at expiration) |
| **Settlement Method** | Cash settlement vs official **Special Quotation (SQ)** on SQ Day | Cash settlement vs official **Special Quotation (SQ)** on SQ Day |
| **Current Tick Size** | `<= JPY 300`: **JPY 1** (`JPY 1,000`)<br>`> JPY 300`: **JPY 5** (`JPY 5,000`) | `<= JPY 300`: **JPY 1** (`JPY 100`)<br>`> JPY 300`: **JPY 5** (`JPY 500`) |
| **Contract Months / Expiries** | **Quarterly** (Jun/Dec nearest 16; Mar/Sep nearest 3; up to 8 yrs)<br>**Monthly** (nearest 8 contract months, up to 12 mos)<br>*(All expire 2nd Friday monthly SQ)* | **11 contract expiries concurrently:**<br>• **2nd-Friday Monthly:** Nearest 3 contract months<br>• **Friday Weekly (non-2nd Fri):** Nearest 4 Fridays<br>• **Wednesday Weekly:** Nearest 4 Wednesdays *(since May 26, 2025)* |
| **Strike Price Intervals** | • Nearest 3 months: **JPY 125** (`±24` strikes)<br>• 4th month+: **JPY 250** (`±16` strikes)<br>• Plus on-demand application-based strikes | • **JPY 125** (`±24` strikes around base price)<br>• Plus on-demand application-based strikes *(Friday expiry contracts only)* |
| **Last Trading Day & SQ Day** | **Last Trading Day:** Business day preceding 2nd Friday<br>**SQ Day:** 2nd Friday *(moved back to preceding business day if non-business day)* | **Last Trading Day:** Business day preceding each Wed or Fri<br>**SQ Day:** Every Wednesday & Friday *(moved back to preceding business day if non-business day)* |
| **SQ Calculation Rule** | Official opening price of each Nikkei 225 constituent on SQ Day morning (`09:00+ JST`); Note: SQ often differs from the `09:00` index print when constituents open after `09:00:00` | Identical Nikkei 225 SQ calculation methodology |
| **Settlement Price Rule** | 1) Last traded price, etc. from `15:30` to `15:45` Day Session end<br>2) Theoretical price if none *(last biz day of each quarter uses theoretical price)* | 1) Last price from `15:30` to `15:45` Day Session end<br>2) Theoretical price if none *(last biz day of each quarter uses theoretical price)* |
| **J-NET / Flexible / Holiday Trading** | J-NET min `1 unit` (`0.0001` tick); Flexible Options available; **Holiday Trading available** | J-NET min `10 units` (`0.0001` tick); Flexible Options unavailable; **Holiday Trading available** |
| **Published Exchange + Clearing Fees** | Value-based bps on traded premium (standard OSE/JSCC participant schedule: `5.0 bps` trading + `0.5 bps` clearing) | Fixed per contract: **JPY 4** OSE trading + **JPY 1** JSCC clearing = **JPY 5/contract** (`JPY 13/contract` exercise/assignment) |

---

## 2. Futures Reference (Nikkei 225 Large & Nikkei 225 mini)

| Specification | Nikkei 225 Futures (Large) | Nikkei 225 mini Futures |
|---|---|---|
| **Listing Date** | **September 3, 1988** | **July 18, 2006** |
| **Contract Multiplier** | **JPY 1,000** × index | **JPY 100** × index |
| **Tick Size & Value** | **JPY 10** (`JPY 10,000` / contract) | **JPY 5** (`JPY 500` / contract) |
| **Contract Months** | Quarterly Jun/Dec (nearest 16) + Mar/Sep (nearest 3) | Quarterly Jun/Dec (10) + Mar/Sep (3) + Monthly nearest 3 |
| **Last Trading Day & SQ** | Business day before 2nd Friday; cash settled at 2nd-Friday SQ | Business day before 2nd Friday; cash settled at 2nd-Friday SQ |
| **Static Price Limits (SCB)** | Normal **±8%**, 1st Expansion **±12%**, 2nd **±16%** (expands in one direction up or down) | Normal **±8%**, 1st Expansion **±12%**, 2nd **±16%** |
| **Dynamic Circuit Breaker (DCB)** | **LTP ±0.8%** continuous (`±3.0%` Opening Auction, `±1.5%` Closing Auction) | **LTP ±0.8%** continuous (`±3.0%` Open, `±1.5%` Close) |

---

## 3. Options Price Limits (Static SCB & Dynamic DCB)

- **Static Price Limits (SCB, recalculated quarterly in Mar/Jun/Sep/Dec on 20-day average leading futures reference price):**
  - Reference `< JPY 50`: Normal **4%** (`+3%` 1st, `+3%` 2nd expansion)
  - `JPY 50 – JPY 200`: Normal **6%** (`+3%`, `+3%`)
  - `JPY 200 – JPY 500`: Normal **8%** (`+3%`, `+3%`)
  - `>= JPY 500`: Normal **11%** (`+3%`, `+3%`) *(expands in BOTH directions for options)*
- **Dynamic Circuit Breaker (DCB Price Range, Regular & Mini Options):**
  - `< JPY 100`: `±JPY 25` | `100–<200`: `±JPY 50` | `200–<500`: `±JPY 100` | `500–<800`: `±JPY 125` | `800–<1000`: `±JPY 150` | `1000–<2000`: `±JPY 200` | `>= 2000`: `±JPY 250`

---

## 4. Historical Rule & Session-Time Timeline (2010–2026, JST)

| Effective Date | Category | Exact Change |
|---|---|---|
| **2009-12-30 / 2010-01-04** | Calendar / Half-days | TSE abolished year-end & New Year half-day morning-only sessions; full-day trading applies from 2010 onward |
| **2011-02-14** | Trading Platform & Hours | OSE **J-GATE** launched: Index Futures/Options Day `09:00-15:15`, Night `16:30-03:00+1d JST` |
| **2011-11-21** | Cash Equity Hours | TSE extended morning equity session close `11:00 -> 11:30` (`09:00-11:30`, `12:30-15:00`) |
| **2015-05-25** | Weekly Options Launch | Regular Nikkei 225 Weekly Options launched (`JPY 1,000` multiplier, non-2nd-Friday Friday expiries) |
| **2016-07-19** | Trading Hours Extension | **J-GATE 2.0**: OSE index derivatives Day open moved earlier `09:00 -> 08:45` (`08:45-15:15`); Night extended `03:00 -> 05:30+1d JST` |
| **2018-07-17** | Options Tick Size | Partial granular ticks introduced for N225 Options (`<=100: ¥1`, `100-1000: ¥5`, `>1000: ¥10`; later refined to `<=300: ¥1`, `>300: ¥5`) |
| **2020-10-01** | Cash Market Outage | TSE cash equities halted all day due to arrowhead system failure; **OSE derivatives remained open** |
| **2021-09-21** | Night Session Extension | **J-GATE 3.0**: OSE Night session extended **`05:30 -> 06:00+1d JST`** (`16:30-06:00+1d`) |
| **2022-09-23** | Holiday Trading | JPX Derivatives Holiday Trading introduced (open on designated Japanese national holidays) |
| **2023-05-29** | **Mini Options Launch** | **Nikkei 225 mini Options (`JPY 100`)** & Micro Futures listed; regular Weekly Options transitioned into mini Options (`¥125` strike interval operational rule updated Aug 2023) |
| **2024-11-05** | **TSE arrowhead 4.0 & OSE Hours** | TSE cash close extended `+30 min` (`15:00 -> 15:30`); OSE index derivatives **Day Session extended `15:15 -> 15:45`** (`08:45-15:40` Zaraba, `15:40-15:45` pre-close/closing auction), **Night Session start shifted `16:30 -> 17:00`** (`17:00-06:00+1d JST`) |
| **2025-05-26** | **Wednesday Weeklies** | **Wednesday Expiry contracts** launched for **Nikkei 225 mini Options** (first Wed SQ `2025-05-28`; weekly SQ PDF switched from week-ordinal labels to exact `YYYY年M月D日限` dates) |
