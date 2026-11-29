# Pre-Registration — Batch 2: Weekly-Option Negative Tail Jump Variation (AFT 2017 NTJV)

**Status:** Pre-registered BEFORE writing test code or computing any 5-day SPY returns.  
**Batch size:** 1 test (Test 2 of max 10 total budget).  
**Batch t-bar:** `2.0` (power check requirement: `expected t >= 2.0 + 0.3 = 2.30`).

---

## Test 2: `B2_AFT_NTJV_5D`

### 1. Primary Source
- **Citation:** Torben G. Andersen, Nicola Fusari, and Viktor Todorov (2017), *"Short-Term Market Risks Implied by Weekly Options"*, *The Journal of Finance*, 72(3), 1335–1389.
- **Links:** https://onlinelibrary.wiley.com/doi/10.1111/jofi.12495 | https://ideas.repec.org/a/bla/jfinan/v72y2017i3p1335-1389.html
- **Literature verification tag:** `REPORTED` (Table 2 5-day ahead predictive regression findings — `NTJV` positively and significantly forecasts 5-day excess S&P 500 returns independently of spot variance `V`, with combined `V + NTJV` achieving `R^2 = 6%` over Jan 2011 – Aug 2015 — confirmed via Northwestern University Kellogg and AEA/RePEc web summaries; exact individual decimal `t`-statistic from the paywalled *JF* Table 2 PDF was not directly readable and is transparently derived conservatively from `R^2 = 6%` below).
- **Distinction from excluded/tested signals:** Distinct from `"put/call and skew sorts"` (cross-sectional stock skew or negative-sign skew sorts) and `"0DTE variance risk premium"`. AFT (2017) models the **time-series weekly-option left-tail jump variance** (`NTJV`) predicting **positive** 5-day-ahead index risk-premium compensation. Our entire `2018–2023` sample is **100% out-of-sample** relative to the paper's `2011–2015` sample (including `2020–2023`).

### 2. Exact Pre-Registered Rule (Zero Lookahead)
- **Inputs:** `D:\0dte\two_tier\hf_dte15_2018.parquet` through `hf_dte15_2023.parquet` (explicit `2018..2023` files only; filtered immediately upon load to `d < 2024-01-01`).
- **Option snapshot window (strictly pre-entry):** `15:40–15:53` ET (`940 <= m <= 953`, bar-start stamps). Every option trade completes at or before `15:53:59` ET — at least 60 seconds strictly before the `15:55` ET SPY entry price (`close` of the `15:54` bar).
- **Target weekly expiry & strikes:**
  1. Filter to puts (`right == 'P'`), `bdte in {3, 4, 5}`, and `close >= 0.05`.
  2. For each `(d, bdte, strike)`, take the last trade bar in `940 <= m <= 953`.
  3. Reference spot $S_d$ = last `spot` value observed on day $d$ in `940 <= m <= 953`.
  4. Filter to left-tail OTM puts with moneyness $0.70 \le K / S_d \le 0.98$.
  5. Choose the largest `bdte` in `{5, 4, 3}` on day $d$ that has at least `3` distinct left-tail OTM put strikes.
- **Model-free left-tail jump variance proxy (`LTV`):**
  $$\text{LTV}_d = \frac{2}{\tau_d} \sum_{i=1}^{M} \frac{\Delta K_i}{K_i^2} P_d(K_i), \qquad \tau_d = \frac{\text{bdte}_d}{252}$$
  where strikes are sorted ascending $K_1 < K_2 < \dots < K_M$, with standard CBOE/Carr-Madan trapezoidal spacing $\Delta K_1 = K_2 - K_1$, $\Delta K_M = K_M - K_{M-1}$, and $\Delta K_i = \frac{1}{2}(K_{i+1} - K_{i-1})$ for $1 < i < M$.
- **Direction:** Continuous signal $x_d = \text{LTV}_d$, standardized across all eligible observations (`b` = bp of 5-day SPY return per +1 SD of $\text{LTV}_d$). Pre-registered sign: **`b > 0`** (elevated weekly left-tail crash risk -> higher 5-day-ahead equity risk premium).
- **Entry time:** `15:55` ET on trading day $d$ (`p_1555` = close of bar starting `15:54`; full sessions `>= 380` bars only).
- **Exit time:** `15:55` ET on trading day $d + 5$ (5 trading days later; full sessions `>= 380` bars only).
- **Return definition:** 5-trading-day dividend-adjusted SPY return in basis points (`ret_bp = 10000 * ((P_{d+5, 15:55} + sum_divs) / P_{d, 15:55} - 1)`), adding back all SPY dividends from `spy_dividends.csv` (filtered `< 2024-01-01`) with $d < \text{ex\_date} \le d + 5$.

### 3. Published Effect Size & Power Check
- **Published effect (AFT 2017, Table 2, 5-day ahead):** Jan 2011 – Aug 2015 (`4.67` years, ~`234` non-overlapping 5-day weeks). Combined `V + NTJV` achieves `R^2 = 6%` with `NTJV` statistically significant independently of `V`.
- **Conservative implied single-predictor published `t`:** Attributing half of the combined 5-day `R^2` (`R^2_NTJV = 3%`) across `N_eff = 234` non-overlapping weeks yields:
  $$t_{\text{pub, conservative}} = \sqrt{\frac{0.03}{0.97} \times 232} = 2.68$$
- **Our sample (`2018–2023`):** `6.0` years (~`1,400` daily overlapping observations, ~`280` non-overlapping 5-day weeks — verified on option inputs alone prior to touching SPY returns).
- **Expected `t` calculation:**
  $$t_{\text{expected}} = 2.68 \times \sqrt{\frac{280}{234}} = 2.68 \times 1.094 = \mathbf{2.93}$$
- **Economic magnitude vs `4 bp` hurdle:** At typical 5-day SPY volatility ($\sigma_{5d} \approx 240\text{ bp}$), `R^2 = 3%` ($r = 0.173$) implies $b \approx +41.6\text{ bp}$ per 1 SD, well above the `4 bp` break-even bar.
- **Power bar for 1-test batch:** `2.0 + 0.3 = 2.30`.
- **Power check result:** `2.93 >= 2.30` (**PASS**).

### 4. Statistical Model & Pass Criteria
- OLS regression: $\text{ret\_bp}_{d \to d+5} = a + b \cdot z(\text{LTV}_d) + \varepsilon_{d+5}$, with Liang-Zeger standard errors clustered by ISO week (secondary Newey-West(5) `t` also logged as a diagnostic for overlapping 5-day windows; official PASS/FAIL uses ISO-week clustered `t`).
- **PASS requires ALL FIVE:**
  1. `b > 0` and `t >= 2.0`
  2. `b > 0` in both halves (`2018–2020` and `2021–2023`)
  3. `b > 0` in at least `4 / 6` years (`2018–2023`)
  4. `b > 0` in `2022–2023`
  5. `b >= 4.0 bp`

---

## Results (Appended After Execution)

Executed via `python -I run_batch2_aft_ntjv.py` (exact output saved in `batch2_aft_ntjv.log`).

- **Sample:** `2018-01-05` to `2023-12-21`, `n = 1,370` eligible days (continuous signal), `312` ISO-week clusters.
- **LTV distribution:** `mean = 0.00417`, `sd = 0.00711`, `median = 0.00251`, `p99 = 0.02891`.
- **Full-sample OLS (ISO-week clustered):** `a = 27.74 bp`, `b = +17.54 bp` per 1 SD, `se = 33.06 bp`, **`t = 0.53`** (batch bar `2.0`).
- **Secondary diagnostic (Newey-West lag 5):** `b = +17.54 bp`, `t_NW5 = 0.65`.
- **Halves:**
  - `2018–2020`: `n = 635`, `b = +16.03 bp` (`t = 0.44`)
  - `2021–2023`: `n = 735`, `b = +24.36 bp` (`t = 0.56`)
- **2022–2023:** `n = 485`, `b = +13.72 bp` (`t = 0.28`)
- **By year (all 6 years positive, using full-sample standardized `x`):**
  - `2018`: `n = 176`, `b = +39.82 bp` (`t = 0.78`)
  - `2019`: `n = 224`, `b = +161.18 bp` (`t = 1.93`)
  - `2020`: `n = 235`, `b = +12.54 bp` (`t = 0.31`)
  - `2021`: `n = 250`, `b = +176.86 bp` (`t = 2.96`)
  - `2022`: `n = 244`, `b = +113.98 bp` (`t = 1.62`)
  - `2023`: `n = 241`, `b = +104.15 bp` (`t = 1.74`)
- **Share moving signal's way:** all days `45.9%`; active tail `|x| >= 1 SD`: `64.5%`.
- **Five PASS checks:**
  1. `b > 0` and `t >= 2.0`: **FAIL** (`t = 0.53`)
  2. `b > 0` in both halves: **PASS** (`+16.03`, `+24.36`)
  3. `b > 0` in `>= 4/6` years: **PASS** (`6/6`)
  4. `b > 0` in `2022–2023`: **PASS** (`+13.72 bp`)
  5. `b >= 4.0 bp`: **PASS** (`+17.54 bp`)
- **VERDICT: FAIL.** Diagnostic note only (no variants tested, per Hard Rule 4): extreme right-skew in raw variance units during March 2020 (`max = 0.175` vs `median = 0.0025`) dominates full-sample OLS leverage, and pooling high-LTV bear-market 2022 with low-LTV bull-market 2023 produces Simpson's paradox (`+114 bp` in 2022 and `+104 bp` in 2023 vs `+13.7 bp` pooled). Per Hard Rule 4, no log/sqrt/winsorized/demeaned variants of LTV/NTJV will be run on this dataset.

