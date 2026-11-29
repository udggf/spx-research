# Pre-Registration — Batch 1: Heightened VIX Uncertainty-Resolution Premium (HVIX)

**Status:** Pre-registered BEFORE writing test code or computing any SPY returns.  
**Batch size:** 1 test (Test 1 of max 10 total budget).  
**Batch t-bar:** `2.0` (power check requirement: `expected t >= 2.0 + 0.3 = 2.30`).

---

## Test 1: `B1_HVIX_EWMA3`

### 1. Primary Source
- **Citation:** Grace Xing Hu, Jun Pan, Jiang Wang, and Haoxiang Zhu (2022), *"Premium for Heightened Uncertainty: Explaining Pre-Announcement Market Returns"*, *Journal of Financial Economics*, 145(3), 909–936 (NBER Working Paper No. 25817).
- **Links:** https://www.nber.org/papers/w25817 | https://doi.org/10.1016/j.jfineco.2021.09.017
- **Literature verification tag:** `REPORTED` (Table 9 values `+57.22 bps`, `t = 3.90`, `n = 202` over Sep 1994 – May 2018 retrieved via search snippets of NBER WP 25817; EWMA recursion independently cross-checked on `cboe_vix_daily_pre20251103.csv` over `1994-09-01 .. 2018-05-31`, reproducing `n = 203` HVIX days vs published `n = 202`).
- **Distinction from excluded/tested signals:** Distinct from already-tested `"VIX open jump >= 10% -> up"` (intraday open % jump) and weak-listed `"VIX spike z-score"` (standardized z-score). This is a flagship *JFE* (2022) rule using raw EWMA VIX point deviation (`>= 3.0` VIX points) over a 1-day close-to-close window. Moreover, June 2018 – December 2023 (including 2020–2023) is strictly out-of-sample relative to the paper's May 2018 sample end.

### 2. Exact Pre-Registered Rule (Zero Lookahead)
- **Input:** Daily CBOE VIX close (`CLOSE`) from `D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv`, filtered immediately upon load to `date < 2024-01-01`.
- **Signal recursion:** Starting from the beginning of the CBOE VIX history (`1990-01-02`, with $\mu_0^{0.3} = \text{VIX}_0$):
  $$\mu_t^{0.3} = 0.7 \cdot \text{VIX}_t + 0.3 \cdot \mu_{t-1}^{0.3}$$
  Compute $\Delta^{\text{ewma}}_t = \text{VIX}_t - \mu_{t-1}^{0.3}$.
- **Threshold & Direction:** Discrete signal on trading day $t$:
  $$\text{dir}_t = \begin{cases} +1 & \text{if } \text{VIX}_t - \mu_{t-1}^{0.3} \ge 3.0 \text{ VIX points} \\ 0 & \text{otherwise} \end{cases}$$
- **Entry time:** `16:00` ET close of day $t$ (close of the last 1-minute bar of session $t$ in `D:\0dte\two_tier\ml\spy_stock_to2023.parquet`; zero lookahead since CBOE VIX closes at 16:00/16:15 ET and SPY options trade until 16:15 ET).
- **Exit time:** `16:00` ET close of the next trading day $t+1$.
- **Return definition:** Dividend-adjusted SPY return in basis points (`ret_bp = 10000 * ((P_{t+1} + div) / P_t - 1)`), adding back 2018–2023 dividends from `spy_dividends.csv` (filtered `< 2024-01-01`) when $t < \text{ex\_date} \le t+1$, and dropping 2016–2017 windows spanning any of the 8 verified 2016–2017 ex-dividend dates (`2016-03-18, 2016-06-17, 2016-09-16, 2016-12-16, 2017-03-17, 2017-06-16, 2017-09-15, 2017-12-15`).
- **Eligible sample:** All trading days $t \in [\text{2016-01-04}, \text{2023-12-28}]$ with valid VIX close on day $t$ and valid dividend-adjusted SPY close-to-close return from $t$ to $t+1$.

### 3. Published Effect Size & Power Check
- **Published effect (Hu, Pan, Wang & Zhu 2022, Table 9):** `+57.22 bps`, Newey-West `t = 3.90`, `n_pub = 202` HVIX days (Sep 1994 – May 2018).
- **Our sample signal count (verified on VIX alone prior to touching SPY returns):** `n_ours = 87` HVIX days in `2016–2023`.
- **Expected t calculation:**
  $$t_{\text{expected}} = 3.90 \times \sqrt{\frac{87}{202}} = 3.90 \times 0.6563 = \mathbf{2.56}$$
- **Power bar for 1-test batch:** `2.0 + 0.3 = 2.30`.
- **Power check result:** `2.56 >= 2.30` (**PASS**). Published effect (`+57.22 bps`) easily exceeds the `4 bp` option-buyer break-even hurdle.

### 4. Statistical Model & Pass Criteria
- OLS regression: $\text{ret\_bp}_{t \to t+1} = a + b \cdot \text{dir}_t + \varepsilon_{t+1}$, with Liang-Zeger standard errors clustered by ISO week.
- **PASS requires ALL FIVE:**
  1. `b > 0` and `t >= 2.0`
  2. `b > 0` in both halves (`2016–2019` and `2020–2023`)
  3. `b > 0` in at least `5 / 8` years (`2016–2023`)
  4. `b > 0` in `2022–2023`
  5. `b >= 4.0 bp`

---

## Results (Appended After Execution)

Executed via `python -I run_batch1_hvix.py` (exact output saved in `batch1_hvix.log`).

- **Sample:** `2016-01-04` to `2023-12-28`, `n = 2,003` eligible days, `87` HVIX signal days, `417` ISO-week clusters.
- **Full-sample OLS (ISO-week clustered):** `a = 4.87 bp`, `b = +18.55 bp`, `se = 19.15 bp`, **`t = 0.97`** (batch bar `2.0`).
- **Halves:**
  - `2016–2019`: `n = 998`, `sig = 31`, `b = +32.94 bp` (`t = 1.20`)
  - `2020–2023`: `n = 1,005`, `sig = 56`, `b = +10.58 bp` (`t = 0.41`)
- **2022–2023:** `n = 500`, `sig = 20`, **`b = -31.69 bp` (`t = -1.72`)**
- **By year:**
  - `2016`: `n = 248`, `sig = 7`, `b = -30.73 bp` (`t = -0.90`)
  - `2017`: `n = 247`, `sig = 3`, `b = +2.26 bp` (`t = 0.18`)
  - `2018`: `n = 251`, `sig = 15`, `b = +59.49 bp` (`t = 1.17`)
  - `2019`: `n = 252`, `sig = 6`, `b = +72.49 bp` (`t = 3.81`)
  - `2020`: `n = 253`, `sig = 25`, `b = +31.82 bp` (`t = 0.56`)
  - `2021`: `n = 252`, `sig = 11`, `b = +38.66 bp` (`t = 2.01`)
  - `2022`: `n = 251`, `sig = 18`, `b = -17.46 bp` (`t = -0.79`)
  - `2023`: `n = 249`, `sig = 2`, `b = -91.14 bp` (`t = -18.08`)
- **Share of signal days moving signal's way:** `52.9%` (`46 / 87`).
- **Post-paper OOS diagnostic (`>= 2018-06-01`):** `n = 1,404`, `sig = 70`, `b = +24.29 bp`, `se = 22.32 bp`, `t = 1.09`.
- **Five PASS checks:**
  1. `b > 0` and `t >= 2.0`: **FAIL** (`t = 0.97`)
  2. `b > 0` in both halves: **PASS** (`+32.94`, `+10.58`)
  3. `b > 0` in `>= 5/8` years: **PASS** (`5/8`: 2017–2021)
  4. `b > 0` in `2022–2023`: **FAIL** (`-31.69 bp`)
  5. `b >= 4.0 bp`: **PASS** (`+18.55 bp`)
- **VERDICT: FAIL.** No variants of HVIX / VIX spike thresholds will be tested.

