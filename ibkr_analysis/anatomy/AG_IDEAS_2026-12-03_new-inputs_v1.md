# Eight Non-Candle Inputs to Separate Continuation from Snap-Back on SPY (1–15m Horizon)

**Author:** Antigravity, 3 Dec 2026. **Reply to:** `PROMPT_2026-12-03_antigravity-search-new-inputs_v1.md`. No fitting, no reserved-period reads (`2021` and `2025-11-20..2026-12-02` excluded).

**Why not repeat R1–R7:** All bar-shape reversal votes, Bulkowski/engulfing turns, swept-wick failed breakouts, 1m/15m quick cuts, `ATR(9)/ATR(50)+ADX(14)` regimes, multi-TF divergence, binary low-vol traps (0.3% rate), 9-equity peer counts, and 0DTE *trade* flow (75% retail momentum-chasing) failed. Separation requires **path smoothness**, **within-bar execution location (`turnover`)**, **macro vs basket repricing**, and **dealer option *quotes* / order-book liquidity**.

**Notation:** decision bar $t$ (minute $m(t) \in [585, 940]$), push sign $s = \text{sign}(b_5) \in \{+1, -1\}$, within-day 20-bar range $\text{ATR}_{20, t}$, strictly causal baseline over prior 20 sessions $[d-20, d-1]$ at minute $m(t)$.

---

### 1. Diurnal Bipower Continuous-vs-Jump Volatility State *(same-minute baseline; not an ATR ratio)*
- **Formula:** Within-day 1m log returns $r_k = \ln(C_k / C_{k-1})$ over $k \in [t-14, t]$ (zero-padded across bar 0): $\text{RV}_t = \sum_{k=t-14}^t r_k^2$, $\text{BV}_t = \frac{\pi}{2}\sum_{k=t-13}^t |r_k||r_{k-1}|$. Compare continuous variance to the prior 20 sessions at minute $m(t)$:
  $$\widetilde{\text{BV}}_t = \ln\!\left(\frac{\text{BV}_t + 10^{-10}}{\text{med}_{d'\in[d-20, d-1]}(\text{BV}_{d', m(t)}) + 10^{-10}}\right), \qquad \text{JS}_t = \frac{\max(\text{RV}_t - \text{BV}_t, 0)}{\text{RV}_t + 10^{-10}}$$
- **Data:** `~/mm/in/moomoo/1m/SPY/*.parquet` (`close`, 2018–2025 allowed).
- **Evidence (Strong):** Barndorff-Nielsen & Shephard (2004 *JFEc*; 2006 *Econometrica*); Boudt, Croux & Laurent (2011 *JEF* — diurnal volatility periodicity); Christensen, Oomen & Podolskij (2014 *JFE*); Bollerslev, Li & Todorov (2016 *JFE*).
- **Separation:** Removes the morning U-shape that broke `ATR(9)/ATR(50)`. High $\widetilde{\text{BV}}_t$ with low $\text{JS}_t$ marks multi-bar variance expansion (**continues**); high $\text{JS}_t$ on normal $\widetilde{\text{BV}}_t$ flags a 1-bar "no-news" liquidity air-pocket (**snaps back**).

### 2. Push Execution-Price Skew (`Close` vs True 1-Minute `Turnover / Volume` VWAP)
- **Formula:** Moomoo stores exact dollar `turnover` (100% populated in RTH, unused in A1–N6). Clip bar execution VWAP $V^{\text{px}}_k = \text{clip}(\text{turnover}_k / \max(\text{volume}_k, 1), L_k, H_k)$ to drop ~5% off-exchange print lags; compute 5m push VWAP $\text{VWAP}^{(5)}_t = \big(\sum_{k=t-4}^t V^{\text{px}}_k \cdot \text{volume}_k\big) / \max(\sum_{k=t-4}^t \text{volume}_k, 1)$ and $X_{\text{exec}, t} = s \cdot (C_t - \text{VWAP}^{(5)}_t) / \text{ATR}_{20, t}$.
- **Data:** `~/mm/in/moomoo/1m/SPY/*.parquet` (`turnover, volume, high, low, close`, 2018–2025 allowed).
- **Evidence (Moderate):** Berkowitz, Logue & Noser (1988 *JF*); Chordia & Subrahmanyam (2004 *JFE*); Easley, López de Prado & O'Hara (2012 *RFS* — volume-weighted price location).
- **Separation:** Candles hide *where* inside the bar volume traded, and R5's session VWAP sits hours away. If passive sellers absorbed heavy buying near the high and $C_t$ ticked off ($X_{\text{exec}, t} < 0$), buyers are immediately trapped (**snaps back**); $X_{\text{exec}, t} > 0$ means aggressive flow cleared the top (**continues**).

### 3. Push-Tip Turnover Absorption (Continuous Kyle-Lambda Decay)
- **Formula:** Diurnally normalized 1m dollar turnover $\tilde{\tau}_k = \text{turnover}_k / \max(\text{med}_{d'\in[d-20, d-1]}(\text{turnover}_{d', m(k)}), 1)$. Measure signed progress per unit of normalized turnover at the push tip ($t-1..t$) minus the launch ($t-4..t-2$):
  $$X_{\text{abs}, t} = \frac{s(C_t - C_{t-2}) / \text{ATR}_{20, t}}{\frac{1}{2}(\tilde{\tau}_t + \tilde{\tau}_{t-1}) + 0.2} - \frac{s(C_{t-2} - C_{t-5}) / \text{ATR}_{20, t}}{\frac{1}{3}(\tilde{\tau}_{t-2} + \tilde{\tau}_{t-3} + \tilde{\tau}_{t-4}) + 0.2}$$
- **Data:** `~/mm/in/moomoo/1m/SPY/*.parquet` (`close, high, low, turnover`, 2018–2025 allowed).
- **Evidence (Moderate–Strong):** Kyle (1985 *Econometrica*); Llorente, Michaely, Saar & Wang (2002 *RFS*); Bollerslev, Li & Xue (2018 *Rev. Econ. Studies* — public-news jumps have low volume-volatility elasticity and continue, whereas high-volume churn reverts).
- **Separation:** Replaces R1's 0.3%-firing binary trap with a continuous ratio on every push: surging turnover with flattening price progress ($X_{\text{abs}, t} \ll 0$) indicates limit-order absorption (**snaps back**); steady or rising price/turnover efficiency ($X_{\text{abs}, t} \ge 0$) indicates an empty book (**continues**).

### 4. Cross-Asset Rates–Credit–Volatility Macro Confirmation (Adaptive Regime Beta)
- **Formula:** 5m diurnally standardized returns $z_{i, t} = \ln(C_{i,t}/C_{i,t-5}) / \max(\text{sd}_{d'\in[d-20, d-1]}(r^{(5)}_{i, d', m(t)}), 10^{-5})$ for $i \in \{\text{SPY, HYG, TLT, VXX}\}$, using causal prior-20-day OLS slope $\beta_{\text{TLT}, d-1}$ of $z_{\text{TLT}}$ on $z_{\text{SPY}}$ (adapts across 2020 risk-off vs 2022 inflation regimes):
  $$X_{\text{macro}, t} = \frac{1}{2}\big[s(-z_{\text{VXX}, t}) + s(z_{\text{HYG}, t} - \beta_{\text{TLT}, d-1} z_{\text{TLT}, t})\big] - 0.5|z_{\text{SPY}, t}|$$
- **Data:** `~/mm/in/moomoo/1m/{SPY,HYG,TLT,VXX}/*.parquet` (`close`, 2018–2025 allowed).
- **Evidence (Moderate–Strong):** Pasquariello & Vega (2007 *RFS*); Bollerslev, Li & Xue (2018 *RES*); Ben-David, Franzoni & Moussawi (2018 *JF*).
- **Separation:** R3's 9-equity peer count is tautological via ETF arbitrage. True macro repricing moves `VXX`, `HYG`, and `TLT` together ($X_{\text{macro}, t} \ge 0 \Rightarrow$ **continues**); isolated equity flow leaves credit/vol lagging ($X_{\text{macro}, t} \ll 0 \Rightarrow$ **snaps back**).

### 5. ETF Replicating-Basket Arbitrage Wedge (`SPY` vs 9 Equity Constituents)
- **Formula:** Causal prior-20-session ridge weights $\hat{w}_{d-1}$ regressing 1m SPY log returns on 9 equity peers (`QQQ, IWM, DIA, SMH, XLF, XLE, NVDA, AAPL, MSFT`). 3m residual $e_t = \ln(C_{\text{SPY},t}/C_{\text{SPY},t-3}) - \sum_{j=1}^9 \hat{w}_{j, d-1}\ln(C_{j,t}/C_{j,t-3})$, scaled by prior-20-day residual SD $\sigma_{e, d-1}$: $X_{\text{wedge}, t} = s \cdot e_t / \max(\sigma_{e, d-1}, 10^{-5})$.
- **Data:** `~/mm/in/moomoo/1m/{SPY,QQQ,IWM,DIA,SMH,XLF,XLE,NVDA,AAPL,MSFT}/*.parquet` (2018–2025 allowed).
- **Evidence (Strong):** Hasbrouck (2003 *JF*); Marshall, Nguyen & Visaltanachoti (2013 *JFE*); Ben-David, Franzoni & Moussawi (2018 *JF*).
- **Separation:** Captures *signed mispricing* rather than direction count. When sweeps or 0DTE hedging push SPY past its basket ($X_{\text{wedge}, t} > 0$), AP arbitrage pulls SPY back (**snaps back**); when components lead ($X_{\text{wedge}, t} < 0$), SPY catches up (**continues**).

### 6. Put–Call Parity Synthetic Spot Dislocation (`S_syn - S_spot`)
- **Formula:** At nearest strike $K^* = \text{round}(C_{\text{SPY}, t})$ (0DTE if traded, else nearest expiry) with Call/Put quotes in $(t-30\text{s}, t]$ (`opra_0dte` mid) or minute-$t$ closes (`hf_spy_options`), $S^{\text{syn}}_t = K^* + M^C_t(K^*) - M^P_t(K^*)$ and $b_t = S^{\text{syn}}_t - C_{\text{SPY}, t}$. De-carry: $X_{\text{pcp}, t} = s \cdot \big(b_t - \text{med}_{k\in[t-15, t-1]}(b_k)\big) / \text{ATR}_{20, t}$.
- **Data:** `~/mm/in/opra_0dte/*.parquet` (2016–2023 allowed) & `~/mm/in/hf_spy_options/hf_spy_options_2022..2025.parquet` (**filter 2025 file strictly to NY date `<= 2025-11-19`**; raw ends `2025-12-31`).
- **Evidence (Strong):** Cremers & Weinbaum (2010 *JFQA*); Muravyev, Pearson & Broussard (2013 *JFE*); Goncalves-Pinto, Grundy, Hameed, van der Heijden & Zhu (2020 *Management Science*).
- **Separation:** R4 tested retail 0DTE *trade flow* (~75% momentum-chasing, Beckmeyer, Branger & Gayda 2023). Option *quotes* anchor fundamental value: when spot outruns $S^{\text{syn}}_t$ ($X_{\text{pcp}, t} < 0$), it flags transient spot pressure (**snaps back**); when $S^{\text{syn}}_t$ leads ($X_{\text{pcp}, t} \ge 0$), options confirm repricing (**continues**).

### 7. Intraday Constant-Moneyness Option Skew Shift & ATM Spread Ratio
- **Formula:** At dynamic equal-distance OTM strikes $K_+(C_k) = \lceil C_k + 1.5\,\text{ATR}_{15\text{m}, k}\rceil$, $K_-(C_k) = \lfloor C_k - 1.5\,\text{ATR}_{15\text{m}, k}\rfloor$, log wing ratio $\text{RR}_k = \ln\!\big(M^C_k(K_+) / \max(M^P_k(K_-), 0.01)\big)$ and 5m shift $X_{\text{skew}, t} = s \cdot (\text{RR}_t - \text{RR}_{t-5})$. On `opra_0dte`, add ATM spread ratio $\text{Spr}_t = \text{med}_{(t-1\text{m}, t]}(\text{ask}-\text{bid})_{\text{ATM}} / \max(\text{med}_{(t-20\text{m}, t-5\text{m}]}(\text{ask}-\text{bid})_{\text{ATM}}, 0.01)$.
- **Data:** `~/mm/in/hf_spy_options/hf_spy_options_2022..2025.parquet` (`<= 2025-11-19`) & `~/mm/in/opra_0dte/*.parquet` (2016–2023 allowed).
- **Evidence (Moderate–Strong):** Xing, Zhang & Zhao (2010 *JFQA*); Easley, O'Hara & Srinivas (1998 *JF*); Christoffersen, Goyenko, Jacobs & Karoui (2018 *RFS*).
- **Separation:** Re-centering $K_\pm$ removes delta drift. When SPY rallies ($s=+1$) while OTM calls lag OTM puts ($X_{\text{skew}, t} < 0$), dealers price snap-back protection (**snaps back**); wing expansion in the push direction ($X_{\text{skew}, t} > 0$) prices tail continuation (**continues**).

### 8. 1-Second Order Flow Imbalance (OFI) & Microprice Queue Skew *(SEALED IN 2026 — FORWARD ONLY)*
- **Data Guard:** `~/mm/in/spy_bbo1s/equs-mini-*.bbo-1s.csv.zst` (130 files, **`2026-04-30..2026-10-29`**) is **100% inside the reserved year — DO NOT OPEN NOW.** Use only on post-`3 Dec 2026` forward quotes or if pre-`2025-11-20` BBO data is acquired.
- **Formula:** Over 1s top-of-book quotes $(b_\tau, q^b_\tau, a_\tau, q^a_\tau)$ in $(t-60\text{s}, t]$:
  $$e_\tau = q^b_\tau\mathbb{I}_{b_\tau\ge b_{\tau-1}} - q^b_{\tau-1}\mathbb{I}_{b_\tau\le b_{\tau-1}} - q^a_\tau\mathbb{I}_{a_\tau\le a_{\tau-1}} + q^a_{\tau-1}\mathbb{I}_{a_\tau\ge a_{\tau-1}}, \qquad X_{\text{ofi}, t} = s \cdot \frac{\sum_{\tau} e_\tau}{\frac{1}{60}\sum_\tau (q^b_\tau + q^a_\tau)}$$
  paired with microprice skew $X_{\text{mp}, t} = s \cdot \frac{(q^b_t a_t + q^a_t b_t)/(q^b_t + q^a_t) - 0.5(a_t + b_t)}{\max(a_t - b_t, 0.01)}$.
- **Evidence (Strong):** Cont, Kukanov & Stoikov (2014 *JFEc*); Stoikov (2018 *Quant. Finance*); Brogaard, Hendershott & Riordan (2019 *JF*).
- **Separation:** Directly measures whether opposing best quotes reload against the push ($X_{\text{ofi}, t} < 0, X_{\text{mp}, t} < 0 \Rightarrow$ **snaps back**) or deplete ($> 0 \Rightarrow$ **continues**).

---

**Recommended test order (standalone pre-registered checks at SPY push extremes, `2019–2020` look / `2022–2024` check):**
1. **Batch 1 (Inputs 1–5):** Pure 1m moomoo (`2018–2025` allowed), zero option join, full coverage, Holm/Bonferroni across 5 tests.
2. **Batch 2 (Inputs 6–7):** Option quote/bar checks on `hf_spy_options` (`<= 2025-11-19`) + `opra_0dte` (`2016–2023` allowed).
3. **Hold out (Input 8):** Keep `spy_bbo1s` unopened until the reserved year opens or pre-`2025-11-20` BBO data exists.
