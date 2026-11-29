# KOSPI 200 Index Derivatives — Contract Specifications & Regime Timeline

Sources: Official KRX Global Specifications (`raw/krx_open/spec_k200_options.html`, `spec_k200_futures.html`, `spec_mini_k200_options.html`, `spec_derivatives_hours.html`, `spec_options_settlement.html`, `spec_night_session_regulation.html`) plus verified regulatory notices. All times are **Korea Standard Time (KST, UTC+9, no DST)**.

---

## 1. KOSPI 200 Index Options (Monthly & Weekly)

| Specification | Current Value (as of Nov 2026) | Notes / Source |
|---|---|---|
| **Underlying Asset** | KOSPI 200 Index | Capitalization-weighted index of 200 major KRX KOSPI stocks |
| **Contract Multiplier** | **KRW 250,000** per index point | Effective **2017-03-27** (was KRW 500,000 from 2012-03-09; KRW 100,000 prior) |
| **Exercise Style** | **European** | Exercisable only at expiration |
| **Final Settlement** | **Cash settlement** | Cash difference vs official **KOSPI 200 closing index** on the final trading day (established via closing auction; **no TWAP / no opening SQ**). Cash deadline T+1 12:00 (customer) / 16:00 (member-exchange). |
| **Tick Size & Value** | `< 10.00` pts: **0.01 pt** (`KRW 2,500`)<br>`>= 10.00` pts: **0.05 pt** (`KRW 12,500`) | Verbatim from KRX `GLB0201040202` *(note: Mini KOSPI 200 Options use 3 tiers: `<3` pt 0.01, `3-10` pt 0.02, `>=10` pt 0.05; Mini multiplier is KRW 50,000 since 2017-03-27 vs KRW 100,000 from July 20, 2015 launch)* |
| **Daily Price Limits** | 3-stage dynamic expansion: **+-8%**, **+-15%**, **+-20%** of base price | Stage 1 (`+-8%`) only during pre-market (`08:45-09:00`) & Night Session |
| **Contract Months (Monthly)** | 6 consecutive months + 2 quarterly + 2 half-yearly + 1 yearly (11 total) | Quarterly cycle: Mar, Jun, Sep, Dec |
| **Strike Intervals (Monthly)** | Nearest 3 months: **2.5 pt** (`ATM +- 120 pt`)<br>4th-8th months: **5.0 pt**<br>Farthest 3 months: **10.0 pt** | On listing: 5 pt (non-Q/Mar/Sep) or 10 pt (Jun/Dec) across `ATM +- 120 pt`, later densified |
| **Weekly Contracts** | **2 expiries/week**: Monday Weekly & Thursday Weekly (`ATM +- 120 pt`, **2.5 pt** interval) | Listed Mon -> expires next Mon; listed Thu -> expires next Thu. **Omitted** when expiry coincides with the 2nd-Thursday Monthly option. |
| **Last Trading Day (Expiry)** | **Monthly**: 2nd Thursday of contract month<br>**Thu Weekly**: Every Thursday except 2nd Thu<br>**Mon Weekly**: Every Monday | **Holiday rule:** Monthly & Thu Weekly **brought forward** to preceding trading day if holiday; Mon Weekly **pushed back** to next trading day if holiday. |
| **Position Limit** | Individual: 10,000 delta; Others: 20,000 delta | Enforcement Rules of Derivatives Market Business Regulation Annex 23 |
| **Listing Dates** | Monthly: **1997-07-07**<br>Thu Weekly: **2019-09-23** (first expiry **2019-09-26**)<br>Mon Weekly: **2023-07-31** (first expiry **2023-08-07**) | Mini KOSPI 200 Options listed **2015-07-20** |

---

## 2. KOSPI 200 Index Futures (Reference for Underlying & Basis)

| Specification | Current Value (as of Nov 2026) | Notes |
|---|---|---|
| **Listing Date** | **1996-05-03** | KRX `GLB0201040201` |
| **Contract Multiplier** | **KRW 250,000** per index point | Effective **2017-03-27** (was KRW 500,000 from 1996-05-03 to 2017-03-26) |
| **Tick Size & Value** | **0.05 point** (`KRW 12,500`) | Same across regular & night sessions |
| **Contract Months** | 4 quarterly (Mar, Jun, Sep, Dec) + 2 half-yearly + 1 yearly (7 total) | Front month rolls on/before 2nd Thursday of Mar/Jun/Sep/Dec |
| **Last Trading Day & Settlement** | **2nd Thursday** of contract month; Cash settlement T+1 | Settled to official KOSPI 200 closing index on final trading day |

---

## 3. Historical Rule-Change & Trading-Hours Timeline (KST)

| Effective Date | Category | Exact Change |
|---|---|---|
| **2012-03-09** | Multiplier | KOSPI 200 Options multiplier raised `KRW 100,000 -> KRW 500,000` per point |
| **2015-07-20** | Product Launch | Mini KOSPI 200 Futures & Options listed (`KRW 100,000` multiplier initially) |
| **2016-01-15** | Mini Tick Size | Mini K200 Options tick size refined (`<3 pt: 0.01`, `3-10 pt: 0.02`, `>=10 pt: 0.05`) |
| **2016-08-01** | Trading Hours | KRX regular hours extended **+30 min**: Equities `09:00-15:00 -> 09:00-15:30`; Derivatives `09:00-15:15 -> 09:00-15:45` (Expiry day `14:50 -> 15:20`) |
| **2017-03-27** | Multiplier | Standard K200 Futures & Options halved **`KRW 500,000 -> KRW 250,000`**; Mini halved `KRW 100,000 -> KRW 50,000` |
| **2019-09-23** | Weekly Options | **Thursday Weekly** K200 Options listed (first expiry **2019-09-26**) |
| **2023-07-31** | Hours + Mon Weekly | Equity index derivatives open moved 15 min earlier **`09:00 -> 08:45 KST`** (open auction `08:30-08:45`, close `15:45`, expiry `15:20`); **Monday Weekly** K200 Options listed (first expiry **2023-08-07**) |
| **2025-06-09** | Night Session | KRX launched **in-house Derivatives Night Session (`18:00-06:00+1d KST`)**, replacing Eurex linkage (`18:00-05:00`). Opening auction `17:50-18:00`, continuous `18:00-05:50`, closing auction `05:50-06:00`. Trade date assigned to `T+1` (session end date). Covers K200 Futures, Monthly Options, Thu & Mon Weeklies, Mini K200, KOSDAQ 150, USD, 3Y/10Y KTB Futures. |
| **2025-10-02** | Night Closure | KRX closed the `18:00` night session on Chuseok long-holiday eve (`GLB0501110000`) |
| **2026-09-14** | Equity After-Market | KRX launched real-time continuous equity After-Market **`16:00-20:00 KST`** (replacing `16:00-18:00` batch auction). Planned `07:00` KRX pre-market postponed to late 2027 (Nextrade ATS operates `08:00-08:50` pre-market & `15:40-20:00` after-market on eligible equities). |

### Current Standard Derivatives Session Schedule (KST)
- **Normal Trading Day:** `08:30-08:45` Opening Call Auction -> `08:45-15:35` Continuous -> `15:35-15:45` Closing Call Auction.
- **Expiration (Last Trading) Day (expiring series only):** `08:30-08:45` Opening Call -> `08:45-15:20` Continuous (no `15:35-15:45` auction; settles vs cash KOSPI 200 `15:20-15:30` closing auction). Newly listed next-month / next-week contracts start trading from the **Night Session at `18:00`** on expiry day.
- **CSAT (Suneung) Day:** Delayed +1 hour: Derivatives `09:45-16:45` (expiry `16:20`); Cash Equities `10:00-16:30`.
- **First Trading Day of Year:** Opening delayed +1 hour (`09:45` derivatives / `10:00` cash), normal closing (`15:45` / `15:30`).

---

## 4. Published Exchange & Clearing Fee Schedule (KRX + KSD, pre-brokerage)

Reported baseline rates per side on traded value (`유관기관 제비용`, excluding brokerage commissions):
- **KOSPI 200 Options (Monthly & Weekly):** Trading fee **0.010944%** + Clearing/Settlement fee **0.00171%** = **0.012654%** of traded premium value *(low-premium options below `0.42` pts may incur minimum flat won fees such as `KRW 13`/contract depending on member schedule)*. Exercise fee: `0.010944%`.
- **KOSPI 200 Futures:** Trading fee **0.00021%** + Clearing/Settlement fee **0.00004104%** = **0.00025104%** of notional traded value *(slightly adjusted rates apply on night/linked sessions)*.
