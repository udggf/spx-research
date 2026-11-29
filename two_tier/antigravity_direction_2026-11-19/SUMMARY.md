# Summary — Layer-1 SPY Direction Signals (0–5 DTE Horizon)

**Bottom line: Nothing passed.**  
Two distinct, top-journal primary-source signals cleared the pre-registration, non-duplication, and power checks (`expected t >= batch_bar + 0.3` and published effect `>= 4 bp`) and were tested across two 1-test batches (`2 / 10` total budget used). **Both failed** the statistical significance bar (`t >= 2.0` with ISO-week clustered standard errors), and `B1_HVIX_EWMA3` also failed the `2022–2023 > 0` check. Per Hard Rule 4, no post-hoc variants of either failed signal were tested, and 18+ additional literature candidates were screened out prior to touching SPY returns for failing the power check, lacking an index-level short-horizon effect size, falling below the `4 bp` option-buyer break-even bar, or duplicating already-tested / weak-listed rules.

---

## 1. Results of All Tests Run

All regressions use dividend-adjusted SPY returns in basis points (`2018–2023` dividends added back from `spy_dividends.csv`; `2016–2017` ex-dividend spanning windows dropped), strict `< 2024-01-01` filtering immediately upon load, and Liang-Zeger standard errors clustered by ISO week.

| Signal | Primary Source (Tag) | Horizon & Window | Expected `t` | `n` (Signal Days) | `b` (bp) | `t` (ISO-wk) | [1] `t >= bar` & `b > 0` | [2] Both Halves > 0 | [3] Years > 0 | [4] `2022–23` > 0 | [5] `b >= 4 bp` | Verdict |
|---|---|---|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|---|
| `B1_HVIX_EWMA3` | Hu, Pan, Wang & Zhu (2022, *JFE*, Table 9) [`REPORTED`] | 1d (`16:00_t -> 16:00_{t+1}`), `2016–2023` | `2.56` (bar `2.0`, pwr `2.3`) | `2,003` (`87`) | `+18.55` | `0.97` | FAIL (`0.97 < 2.0`) | PASS (`+32.94`, `+10.58`) | PASS (`5/8 >= 5`) | FAIL (`-31.69`, `t=-1.72`) | PASS (`+18.55`) | **FAIL** |
| `B2_AFT_NTJV_5D` | Andersen, Fusari & Todorov (2017, *JF*, Table 2) [`REPORTED`] | 5d (`15:55_t -> 15:55_{t+5}`), `2018–2023` | `2.93` (bar `2.0`, pwr `2.3`) | `1,370` (`1,370`, cont.) | `+17.54` / SD | `0.53` (NW5 `0.65`) | FAIL (`0.53 < 2.0`) | PASS (`+16.03`, `+24.36`) | PASS (`6/6 >= 4`) | PASS (`+13.72`, `t=0.28`) | PASS (`+17.54`) | **FAIL** |

### Short Notes on Tested Signals
1. **`B1_HVIX_EWMA3` (Hu, Pan, Wang & Zhu 2022, *JFE*, 145(3), 909–936; NBER WP 25817):**
   - **Rule:** $\mu_t^{0.3} = 0.7 \cdot \text{VIX}_t + 0.3 \cdot \mu_{t-1}^{0.3}$; `dir = +1` when $\text{VIX}_t - \mu_{t-1}^{0.3} \ge 3.0$ VIX points, holding SPY `16:00_t -> 16:00_{t+1}`.
   - **Empirical behavior:** Point estimate is positive (`+18.55 bp`) and `5/8` years (`2017–2021`) were positive, with a `52.9%` hit rate (`46/87`). However, the effect is less than one-third of the published `+57.22 bp` (`t = 3.90` on `1994–2018`, `REPORTED`), noisy (`se = 19.15 bp`, `t = 0.97`; post-paper OOS `>= 2018-06-01` has `b = +24.29 bp`, `t = 1.09`), and reversed sharply in the `2022–2023` tightening regime (`b = -31.69 bp`, `t = -1.72` across `20` signal days).
   - **Discipline:** No alternate VIX point thresholds, EWMA decay parameters, or macro-day filters were tested.

2. **`B2_AFT_NTJV_5D` (Andersen, Fusari & Todorov 2017, *JF*, 72(3), 1335–1389):**
   - **Rule:** Model-free annualized left-tail put variance integral $\text{LTV}_d = \frac{2}{\tau_d} \sum_{0.70 \le K/S \le 0.98} \frac{\Delta K_i}{K_i^2} P_d(K_i)$ computed from `hf_dte15_2018..2023.parquet` (`bdte in {5, 4, 3}`, last trade per strike in `15:40–15:53` ET, strictly `>= 60 s` before `15:55` ET entry), standardized across all `1,370` eligible days, predicting 5-trading-day SPY return (`15:55_d -> 15:55_{d+5}`).
   - **Empirical behavior:** Remarkably, the slope is positive in **all 6 individual years** (`2018: +39.82 bp`, `2019: +161.18 bp`, `2020: +12.54 bp`, `2021: +176.86 bp`, `2022: +113.98 bp`, `2023: +104.15 bp`), both halves (`+16.03`, `+24.36`), and `2022–2023` (`+13.72`), with a `64.5%` directional hit rate on `|x| >= 1 SD` days (`45.9%` across all days).
   - **Why it failed `t >= 2.0` (`t = 0.53`):** Two purely mechanical features of linear OLS on raw variance levels dominate the pooled regression: (a) extreme right-skew during March 2020 (`max LTV = 0.175` vs `median = 0.0025`, > 20 SDs above normal) dominates the sum of squared residuals and inflates `se` to `33.06 bp`; (b) pooling high-LTV bear-market `2022` (`median = 0.0054`) with low-LTV bull-market `2023` (`median = 0.0016`) induces Simpson's paradox (`+113.98 bp` within `2022` and `+104.15 bp` within `2023`, yet `+13.72 bp` pooled).
   - **Discipline:** Per Hard Rule 4, no `log(LTV)`, `sqrt(LTV)`, winsorized, or rolling-demeaned variant was tested on this dataset. (If future out-of-sample research revisits weekly-option left-tail risk on a fresh dataset, pre-registering a scale-invariant or volatility-unit specification rather than raw variance is the obvious lesson — not an in-sample re-test here.)

---

## 2. Screened-Out Literature Candidates (Not Run)

Every literature claim below is tagged `VERIFIED` (primary source read directly), `REPORTED` (retrieved from web search summaries / abstracts / secondary summaries), or `UNSURE`. None of these were run on SPY returns.

| Domain | Candidate & Primary Source | Verification Tag | Reason Screened Out Before Testing |
|---|---|---|---|
| **Event days** | Macro announcement premium (Savor & Wilson 2013, *JFQA*) | `REPORTED` | **Fails power check:** published `+11.4 bps`, `t = 3.77` over `1,450` days (`1958–2009`). On our `2018–2023` `us_events` (~`260` unique days), `expected t = 3.77 * sqrt(260/1450) = 1.60 < 2.30`. |
| **Event days** | FOMC announcement reversal (Baglioni & Ribeiro 2022/2023) | `REPORTED` | **Fails power check:** published `~23.6 bps`, `t ~ 3.0–4.0` over `~195` scheduled FOMC meetings (`1997–2020`). On `48` scheduled meetings (`2018–2023`), `expected t <= 4.0 * sqrt(48/195) = 1.98 < 2.30`. |
| **Event days** | Pre-Treasury refunding announcement (Wang & Zhao 2024/2025) | `REPORTED` | **No positive SPY effect:** authors explicitly tested SPY as a placebo and found negative/insignificant equity returns (`Sharpe ~ -0.1`). |
| **Event days** | FOMC Minutes 14:00 ET (Rosa 2013; Acosta et al. 2025) | `REPORTED` | **Volatility only, no directional mean:** published effect is a volatility/volume jump, ~0 mean directional return. |
| **Event days** | Post-CPI / Post-NFP intraday drift (Kroner 2025, Fed Board) | `REPORTED` | **No significant linear drift (`|t| < 2.0`):** rapid pre-market/open incorporation of 08:30 ET prints; no published post-open SPY drift clearing power bar. |
| **Calendar** | Pre-holiday effect (Ariel 1990; Ko & Yang 2024, *CFR*) | `REPORTED` | **Attenuated / fails power check:** decayed to `t < 1.5` (`< 10 bps`) on post-1990 and post-2020 large-cap US equities. |
| **0–5 DTE options** | 0DTE dealer gamma intraday momentum (Adams, Dim, Eraker, Fontaine, Ornthanalai & Vilkov 2024/2025, Table 7) | `REPORTED` | **Below `4 bp` hurdle + unavailable input + overlap:** `Q4 - Q1` 120-min effect `-2.89 bps` (`Q4 = -2.16 bps`), below `4 bp` option-buyer break-even; requires intraday OMM inventory gamma (we only have open OI gamma `gx_net_open`); overlaps already-tested dealer-gamma intraday rules. |
| **0–5 DTE options** | 0DTE raw volume / unsigned OTM call-put volume (Dim, Eraker & Vilkov 2025; Brogaard, Han & Won 2024) | `REPORTED` | **No directional index effect from unsigned volume:** consensus finds raw 0DTE volume does not unilaterally predict SPY direction; directional flow signals require signed customer buy/sell data (unavailable in our unsigned OHLCV option bars) and overlap weak-listed `gamma-weighted put/call ratio` / `signed 0DTE delta flow`. |
| **0–5 DTE options** | Index implied volatility spread `IV_OTM_put - IV_ATM_call` (Atilgan, Bali & Demirtas 2015, *JBES*) | `REPORTED` | **Weak-list overlap & no post-2020 OOS:** 1996–2010 sample (exact Table 1/2 decimals paywalled, `UNSURE` on exact `t` for 2010 end), directly overlaps weak-listed `"put/call and skew sorts"` without a new post-2020 OOS primary source. |
| **0–5 DTE options** | Aggregate stock-option ATM call-put IV spread (Han & Li 2021, *Management Science*) | `REPORTED` | **Unavailable input:** constructed as the cross-sectional average of individual equity ATM call-put IV spreads across OptionMetrics stocks (not SPY index options). |
| **0–5 DTE options** | Put-call parity deviations (Muravyev, Pearson & Broussard 2013, *JFE*; Cremers & Weinbaum 2010) | `REPORTED` | **No index-level effect:** Muravyev et al. (2013) find no economically significant price discovery from put-call parity deviations; Cremers & Weinbaum (2010) is cross-sectional across stocks, not SPY time-series. |
| **0–5 DTE options** | Weekly/monthly `SVIX^2` lower bound (Martin 2017, *QJE*) | `REPORTED` | **Wrong horizon / fails power at short horizons:** Martin (2017) 1-month `t = 0.56` (`R^2 = 0.34%`); significance emerges only at 6-month horizon (`t = 2.46`). |
| **0–5 DTE options** | Single-stock IV changes / signed option volume (An et al. 2014; Pan & Poteshman 2006; Johnson & So 2012) | `REPORTED` | **Cross-sectional stocks / unavailable signed volume:** no published index-level SPY 1–5d directional `t`-statistic. |
| **Vol indices** | `VIX9D`, `VIX3M`, VIX term-structure slope, `VVIX`, `SKEW` (Bollerslev et al. 2009/2015; Johnson 2017; Park 2015, *JFM*) | `REPORTED` | **Wrong horizon / weak at 1–5d:** VRP and term-structure premia operate at 1–6 month horizons; Park (2015) studies VVIX predicting 3–4 week option/hedge returns, not 1–5d spot SPY; linear 1–5d SPY regressions on VIX9D/VIX3M/VVIX yield `|t| < 2` and `R^2 < 0.5%`. |
| **Dealer gamma** | Gamma fragility intraday return autocorrelation (Barbon & Buraschi 2021; Ni, Pearson, Poteshman & White 2021, *RFS*) | `REPORTED` | **Already-tested mechanism & panel setting:** Barbon & Buraschi (2021) is a multi-stock/index 5–60 min panel autocorrelation test of the exact dealer-gamma momentum/reversal channel already tested and failed on SPY (`last half-hour momentum on short-gamma days`; `opening move followed or faded by dealer-gamma sign`). |
| **Cross-asset** | Credit (`HYG`) / Treasury (`TLT`) -> SPY lead-lag (Hilscher, Pollet & Wilson 2015, *JFQA*; Chordia et al. 2017, *RFS*; Pitkäjärvi et al. 2020, *JFE*) | `REPORTED` | **Wrong direction or horizon:** equities lead high-yield credit (not HYG -> SPY); bond-to-equity momentum (Pitkäjärvi et al. 2020) operates at 1–12 month horizons, not 1–5 days. |
| **Cross-asset** | ETF / mega-cap (`QQQ`, `IWM`, FAANG) -> SPY lead-lag (Lo & MacKinlay 1990; Box et al. 2021, *JFE*; Cartea et al. 2023/2026) | `REPORTED` | **Wrong direction / null / no index rule:** large-cap leads small-cap (SPY -> IWM, wrong direction); Box et al. (2021) find no intraday ETF-to-constituent lead; Cartea et al. (2023/2026) and Aleti et al. (2025) rely on large cross-sectional stock/factor panels rather than a published SPY directional rule with an index `t`-stat. |
| **Intraday** | Intraday same-time-of-day periodicity (Heston, Korajczyk & Sadka 2010, *JF*; Bogousslavsky 2016/2021) | `REPORTED` | **Cross-sectional stocks / overlap:** Fama-MacBeth cross-sectional stock regressions (not an index-level SPY directional `t`-stat); index-level intraday momentum (Gao et al. 2018) and overnight drift (Bogousslavsky 2021) are already tested/weak-listed. |

---

## 3. Deliverables & Reproducibility

All artifacts live exclusively in `D:\0dte\two_tier\antigravity_direction_2026-11-19\`:
- `common_eval.py` — Shared strict `< 2024-01-01` loaders, bar-start `America/New_York` pricing, dividend-adjusted SPY returns, pure-`numpy` OLS + ISO-week clustered standard errors, and 5-check evaluator.
- `PREREG_batch1_hvix.md`, `run_batch1_hvix.py`, `batch1_hvix.log` — Batch 1 pre-registration (with results appended), re-runnable script, and verbatim log.
- `PREREG_batch2_aft_ntjv.md`, `run_batch2_aft_ntjv.py`, `batch2_aft_ntjv.log` — Batch 2 pre-registration (with results appended), re-runnable script, and verbatim log.
- `LEDGER.md` — Complete ledger of every test ever run (`2 / 10` budget used).
- `SUMMARY.md` — This report.

**Re-run commands** (verified in isolated mode `-I` with `Python 3.14.0`, `numpy`, `pandas`, `pyarrow`):
```powershell
& "C:\Users\ZheZheng Xin\AppData\Local\Python\pythoncore-3.14-64\python.exe" -I D:\0dte\two_tier\antigravity_direction_2026-11-19\run_batch1_hvix.py
& "C:\Users\ZheZheng Xin\AppData\Local\Python\pythoncore-3.14-64\python.exe" -I D:\0dte\two_tier\antigravity_direction_2026-11-19\run_batch2_aft_ntjv.py
```

**Hard-rule audit:**
1. Zero files dated `2024-01-01` or later were ever read, opened, listed, or loaded; every multi-year file is asserted `< 2024-01-01` immediately upon load.
2. Zero existing files outside `D:\0dte\two_tier\antigravity_direction_2026-11-19\` were modified, moved, or deleted.
3. Zero credentials/config files were touched; no data was downloaded.
4. Both batches were pre-registered in `PREREG_*.md` prior to writing/running code, and zero post-hoc variants were tested after seeing results.
5. Every executed test (`2` total, `<= 10`) is logged in `LEDGER.md`.
