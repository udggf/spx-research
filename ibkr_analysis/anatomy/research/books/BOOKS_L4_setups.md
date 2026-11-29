# Layer 4: Setup / Playbook (Book Extractions)

**Scope:** Named, computable trading setups (reversal, breakout, mean-reversion, cross-market divergence, volatility carry) built on top of Layers 1–3.

---

### Method 4.1 — Pivot-Point Intraday Directional Setup

```
Layer: 4 (cross-ref L2 Method 2.1, L5, L8 Method 8.3)
Method name: Pivot-Point Breakout-from-Center Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.14, p. 55 (Eq. 3.63)
What it claims to identify or do: Identifies an intraday bullish setup when price trades above the daily center pivot C (targeting R) and a bearish setup when price trades below C (targeting S).
Exact rule:
  Using C, R, S from Method 2.1:
  - Bullish setup active when current price P > C (and P < R).
  - Bearish setup active when current price P < C (and P > S).
Timeframes it applies to: Intraday (1m, 5m, 15m, 1h) using daily pivot levels.
Inputs needed: Prior day H/L/C, current intraday price P (SPY / ES).
Parameters the author leaves open: Minimum distance above/below C to avoid open chop is not specified; stop-loss is not specified. [Suggestion: require bar close beyond C by >= 5 bps or 0.2 * ATR_15m.]
How the author says to confirm it: Not specified in Section 3.14.
Author's claimed result, if any: None stated.
How it could be measured:
  - On 2022 and 2023 separately, measure probability of reaching R before S (given P crosses above C) and S before R (given P crosses below C) vs random intraday entry times.
Conflicts: Fails in tight range-bound days where price repeatedly whipsaws across C.
```

---

### Method 4.2 — Donchian Channel Reversal vs Breakout Setup (Volume-Confirmed)

```
Layer: 4 (cross-ref L2 Method 2.2, L3 volume)
Method name: Donchian Channel Boundary Reversal / Breakout Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.15, p. 55 (Eq. 3.66)
What it claims to identify or do: Identifies either a mean-reversion bounce setup when price hits a Donchian channel boundary or a trend-breakout setup when price penetrates through the boundary.
Exact rule:
  Using B_up and B_down from Method 2.2:
  - Variant A (Channel Mean-Reversion, Eq. 3.66):
    Long setup if P <= B_down (book writes P = B_down); Short setup if P >= B_up (book writes P = B_up).
  - Variant B (Channel Breakout, prose p. 55):
    Long breakout setup if P > B_up; Short breakout setup if P < B_down.
Timeframes it applies to: Daily (book); [Suggestion: 1m, 15m, 1h, 4h, daily].
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Lookback T, volume surge threshold ("increase in the traded volume" is not given a numeric multiplier). [Suggestion: volume > 1.5x or 2.0x 20-bar TOD average.]
How the author says to confirm it: Book states signal is more robust when the boundary touch/break occurs with an increase in traded volume.
Author's claimed result, if any: None stated.
How it could be measured:
  - Test Variant A (fade) vs Variant B (breakout) on 2022 and 2023 separately across 15m/1h/daily, conditioned on Layer 1 regime (sideways vs trend) and Layer 3 volume surge.
Conflicts: Variant A and Variant B take opposite sides at the same level; Layer 1 (regime) is required to arbitrate between them.
```

---

### Method 4.3 — Internal Bar Strength (IBS) Mean-Reversion Setup

```
Layer: 4 (cross-ref L3 Method 3.1)
Method name: IBS Extreme Mean-Reversion Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 4, Section 4.4, p. 90 (Eq. 4.10)
What it claims to identify or do: Identifies short-term overextended bars/sessions (close near high = short reversion; close near low = long reversion) across ETFs.
Exact rule:
  Compute IBS = (P_C - P_L) / (P_H - P_L) for the prior completed bar.
  - Cross-sectional (multi-ETF): Long bottom decile by IBS, Short top decile by IBS.
  - Single-instrument (SPY) adaptation: not specified by book. [Suggestion: Long SPY setup if prior-day IBS <= 0.15; Short SPY setup if prior-day IBS >= 0.85.]
Timeframes it applies to: Daily (book); [Suggestion: also test on 1h/4h bars].
Inputs needed: H, L, C (SPY; optionally QQQ, IWM, DIA, sector/megacap ETFs).
Parameters the author leaves open: Single-asset threshold, holding period (typically 1 bar / next close in IBS literature, though book leaves holding period open).
How the author says to confirm it: None specified.
Author's claimed result, if any: Cites Pagonidis (2014) for ETF IBS mean-reversion (author's claim, unverified).
How it could be measured:
  - Measure next-day (and next-session open-to-close) SPY return following daily IBS < 0.20 vs IBS > 0.80 vs random days in 2022 and 2023 separately.
Conflicts: In strong downward crashes (2022 bear market), buying low-IBS closes can catch falling knives unless gated by Layer 1 regime or Layer 6 risk governor.
```

---

### Method 4.4 — Cross-Market / Pairs Mean-Reversion Setup (SPY vs Peer Index/Megacaps)

```
Layer: 4 (cross-ref L6 dollar-neutrality)
Method name: Demeaned Pairs & Cluster Mean-Reversion Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Sections 3.8–3.10, pp. 48–52 (Eqs. 3.18–3.53)
What it claims to identify or do: Detects temporary price divergence between historically correlated instruments (e.g., SPY vs QQQ/IWM/DIA or megacap cluster) to bet on convergence.
Exact rule:
  1. Over lookback [t_1, t_2], compute log returns R_i = ln(P_i(t_2) / P_i(t_1)) for each asset i in a correlated pair or cluster of N assets.
  2. Compute cluster mean: R_bar = (1 / N) * sum_{i=1}^N R_i.
  3. Demeaned return: R_tilde_i = R_i - R_bar.
  4. Setup: Short "rich" asset(s) with R_tilde_i > 0, Buy "cheap" asset(s) with R_tilde_i < 0; position size proportional to -R_tilde_i (or weighted by 1/sigma_i^2 via Section 3.10 weighted regression, Eq. 3.49).
  5. Single-asset SPY directional read: [Suggestion: when SPY lags/leads the ES/QQQ/IWM/DIA/megacap cluster by |R_tilde_SPY| > 2 * rolling_std(R_tilde_SPY), flag a SPY relative-value mean-reversion setup.]
Timeframes it applies to: Daily or intraday (book leaves [t_1, t_2] general).
Inputs needed: Synchronized Close prices of SPY, QQQ, IWM, DIA, megacaps (Layer 0).
Parameters the author leaves open: Lookback window [t_1, t_2], entry z-score threshold (not specified), exit/convergence threshold (not specified). [Suggestion: test 15m/60m/1d lookbacks with |z| >= 2.0 entry and |z| <= 0.25 exit.]
How the author says to confirm it: Requires high historical correlation within the pair/cluster (e.g., same sector/index).
Author's claimed result, if any: None stated numerically.
How it could be measured:
  - Compute intraday R_tilde_SPY vs QQQ/IWM/DIA on 15m and 1h bars in 2022 and 2023; measure whether extreme SPY underperformance/outperformance reverts over the next 15m/60m vs random bars.
Conflicts: Fails when divergence is driven by a fundamental/structural regime shift (e.g., tech-only rally in QQQ vs small-cap weakness in IWM) rather than temporary noise.
```

---

### Method 4.5 — Futures Contrarian Overreaction Setup (Market-Activity Filtered)

```
Layer: 4 (cross-ref L3 Method 3.2)
Method name: Volume-Surge / Low-OI Contrarian Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 10, Section 10.3, p. 168 (Eqs. 10.7–10.11)
What it claims to identify or do: Fades recent sharp moves specifically when accompanied by rising volume (overreaction) and declining open interest (shallow market depth).
Exact rule:
  1. Filter to contracts in the upper half of v_i = ln(V_i / V_i') AND lower half of u_i = ln(U_i / U_i') (Method 3.2).
  2. Fade demeaned return: w_i = -gamma * (R_i - R_m), normalized by sum(|w_i|) = 1 (optionally scaled by 1/sigma_i or 1/sigma_i^2).
  3. Single-market ES/SPY adaptation: [Suggestion: fade an extreme 15m/1h/daily move (|R| > 2 * sigma) only when volume surges (v > 0.5) and open interest/depth is contracting.]
Timeframes it applies to: Weekly rebalance (book); [Suggestion: daily or 1h/4h adaptation].
Inputs needed: Prices, Volume, Open Interest.
Parameters the author leaves open: Lookback (book: 1 week), volatility scaling power (1/sigma vs 1/sigma^2).
How the author says to confirm it: Both high volume change AND low/falling open interest must be present (fn. 11).
Author's claimed result, if any: None stated numerically; cites Wang & Yu (2004) (author's claim, unverified).
How it could be measured:
  - Test fading extreme moves with high volume surge vs low volume surge in 2022 and 2023 separately.
Conflicts: Directly opposes breakout-with-volume setups (Method 4.2 Variant B); empirical testing must determine whether high-volume spikes on SPY mean-revert (exhaustion) or continue (breakout) at each timeframe.
```

---

### Method 4.6 — Leveraged ETF (LETF) End-of-Day Rebalancing & Volatility-Drag Setup

```
Layer: 4
Method name: Leveraged ETF (LETF) Daily Rebalancing Flow & Decay
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 4, Section 4.5, p. 91 (fn. 9)
What it claims to identify or do: Exploits the mechanical daily rebalancing of 2x/3x leveraged and inverse ETFs (which must buy when the market is up and sell when the market is down) and their resulting long-term volatility drag.
Exact rule:
  1. Book's core strategy (p. 91): Short both a leveraged ETF (e.g., 2x/3x long) and its matching leveraged inverse ETF (same leverage & index), parking proceeds in Treasuries to harvest volatility drag.
  2. Mechanical intraday flow implication (p. 91 & Shum et al. 2016 cited in fn. 9): On days with large intraday moves, LETFs must rebalance in the direction of the day's return near the close (buying into up days, selling into down days). [Suggestion: test late-day 15:00–15:55 ET momentum continuation on SPY when |ret_open_to_1500| > 1.0% and leveraged ETF volume surges.]
Timeframes it applies to: Daily / late-day intraday (15:00–16:00 ET).
Inputs needed: SPY & leveraged ETF 1-minute OHLCV (Layer 0).
Parameters the author leaves open: Threshold for large daily move (not specified), rebalancing frequency of the short-pair trade (not specified).
How the author says to confirm it: Book explicitly warns that shorting both LETFs carries severe short-term downside risk if one leg trends sharply in a single direction.
Author's claimed result, if any: None stated numerically; cites Avellaneda & Zhang (2010), Cheng & Madhavan (2010), Shum et al. (2016) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 separately, test whether SPY return from 15:00 to 15:55 ET continues the 09:30–15:00 direction more often than random on days when |09:30–15:00 return| > 1.0% (and leveraged ETF volume is elevated).
Conflicts: Shorting both LETFs fails in strong one-way trending markets (explicitly noted p. 91).
```

---

### Method 4.7 — Intraday Index-ETF Mispricing Arbitrage Setup

```
Layer: 4 (cross-ref L7 Method 7.2)
Method name: Intraday Arbitrage Between Same-Index ETFs
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 6, Section 6.4, p. 125 (Eq. 6.8)
What it claims to identify or do: Detects ephemeral bid-ask mispricing between two ETFs tracking the same index (e.g., SPY and IVV, or SPY and ES futures via cash-and-carry Sect. 6.2).
Exact rule:
  With predefined threshold kappa close to 1 (book example: kappa = 1.002, citing Marshall et al. 2013):
  - Buy ETF2, Short ETF1 if P_1^Bid >= P_2^Ask * kappa; liquidate when P_2^Bid >= P_1^Ask.
  - Buy ETF1, Short ETF2 if P_2^Bid >= P_1^Ask * kappa; liquidate when P_1^Bid >= P_2^Ask.
Timeframes it applies to: Sub-second / tick / 1m intraday.
Inputs needed: Live Bid and Ask quotes for both instruments (Layer 0 has SPY quotes Nov 2025–Jul 2026, not IVV).
Parameters the author leaves open: Threshold kappa (book example: 1.002).
How the author says to confirm it: Must exceed full bid-ask spread and execution costs; requires ultra-fast execution.
Author's claimed result, if any: Book explicitly warns (p. 125) that these opportunities are ephemeral and require fast execution infrastructure or slippage eats away all profits.
How it could be measured:
  - Not viable for a 1-minute retail bot without colocation; included for completeness and as a negative-scope warning (Method fails on 1m bars due to latency/slippage).
Conflicts: Explicitly noted as HFT-dominated (pp. 122, 125).
```

---

### Method 4.8 — Volatility Risk Premium (Short-Vol) & VIX Futures Basis Setup

```
Layer: 4 (cross-ref L3 Method 3.8, L5 Method 5.3, L8 Method 8.4)
Method name: VRP Short-Straddle Setup & VIX Basis Mean-Reversion Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 7, Sections 7.2 & 7.4, pp. 131–135 (Eqs. 7.1–7.3)
What it claims to identify or do: Harvests the persistent excess of implied volatility over realized volatility (VRP) in sideways markets, or trades VIX futures convergence to spot VIX.
Exact rule:
  1. VRP Short-Vol Setup (Section 7.4, p. 134):
     - Compute VRP = VIX_start_of_month - RV_SPY_month_to_date.
     - If VRP > 0, sell ATM S&P 500 option straddle (optionally gamma-hedged via Method 8.4).
  2. VIX Futures Basis Setup (Section 7.2, p. 131, Eq. 7.3):
     - Compute daily roll D = (P_UX1 - P_VIX) / T (T >= 10 business days).
     - Short UX1 if D > +0.10 (close when D < +0.05); Long UX1 if D < -0.10 (close when D > -0.05); hedge equity beta with E-mini S&P 500 futures via serial regression hedge ratio.
Timeframes it applies to: Daily / monthly (book).
Inputs needed: Daily VIX, SPY returns, S&P 500 options (or UX1 + ES futures).
Parameters the author leaves open: Exact option maturity (book notes ~1 month for straddles), gamma-hedge rebalance frequency (not specified), regression window for ES hedge ratio (not specified).
How the author says to confirm it: Explicitly warns that short-vol VRP setups ONLY profit in sideways markets and lose heavily during volatility spikes / equity sell-offs (p. 134); index options are preferred over single-stock options because index VRP is larger (fn. 13).
Author's claimed result, if any: None stated numerically; cites Simon & Campasano (2014), Bakshi & Kapadia (2003), Carr & Wu (2009) (author's claim, unverified).
How it could be measured:
  - Test on 2022 (bear/high-vol) vs 2023 (rally/low-vol) separately to verify the book's stated failure mode in high-vol sell-off regimes.
Conflicts: Explicitly fails in trending sell-offs and vol spikes.
```


---

### Method 4.9 — Scheduled Macroeconomic Announcement Day (FOMC / AD) Drift Setup

```
Layer: 4 (cross-ref L1 regime, L0 calendar)
Method name: Scheduled Macro Announcement Day (AD vs NDA) Equity Drift Setup
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 19, Section 19.5 ("Trading on Economic Announcements"), p. 265 (fn. 8–9)
What it claims to identify or do: Exploits the empirical pre-announcement / announcement-day equity risk premium on major scheduled macro release days (especially FOMC) versus non-announcement days.
Exact rule:
  1. Classify each trading day beforehand (strictly causal from official release schedule) as either an Announcement Day (AD, e.g., FOMC decision days, optionally CPI/NFP) or a Non-Announcement Day (NDA).
  2. Book's core rule (p. 265): Hold 100% broad equity index exposure (SPY ETF or MES/ES futures) on ADs, and stay 100% in cash/Treasuries on NDAs.
  3. Book notes (fn. 9, citing Stotz 2016) this base setup can be augmented with technical filters (Layers 1–3).
Timeframes it applies to: Daily / intraday session (pre-announcement drift up to 14:00 ET FOMC release, or full AD session).
Inputs needed: Scheduled macro event calendar (FOMC, CPI, NFP), SPY / ES prices.
Parameters the author leaves open: Exact list of qualifying macro announcements beyond FOMC, intraday entry/exit timestamps (e.g., prior close to 14:00 ET vs open to close), and technical confirmation filters.
How the author says to confirm it: Uses liquid index vehicles (ETFs/futures) rather than single stocks to minimize switching costs when toggling 0% <-> 100%.
Author's claimed result, if any: Cites Lucca & Moench (2012), Savor & Wilson (2013), and Stotz (2016) for higher average equity returns on ADs vs NDAs (author's claim, unverified).
How it could be measured:
  - Compare SPY intraday (open-to-14:00 ET and open-to-close) return distribution, win rate, and volatility on scheduled FOMC/CPI/NFP days vs non-announcement days separately in 2022 (Fed hiking cycle) and 2023.
Conflicts: FOMC days carry extreme 14:00–15:00 ET two-way jump volatility; holding through the actual 14:00 ET release differs sharply from pre-announcement drift and can violate tight Layer 8 stops.
```



---

## Book #2: *A Complete Guide to Volume Price Analysis* — Anna Coulling (1st ed., 2013)

---

### Method 4.10 — Accumulation (Buying Climax) & Distribution (Selling Climax) Reversal Setups

```
Layer: 4 (cross-ref L2 Method 2.3–2.4, L3 Methods 3.12–3.14, L5 Method 5.5)
Method name: VPA Climax Campaign Reversal Setup (Accumulation / Buying Climax & Distribution / Selling Climax)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 2 (p. 39), Chapter 4 (pp. 60–61, 86), Chapter 5 (pp. 92–130, Figs. 5.10–5.20), Chapter 6 (pp. 155–160)
What it claims to identify or do: Detects major trend reversals only AFTER an extended institutional accumulation (bottom) or distribution (top) campaign completes — avoiding premature entries on the first climax bar.
Exact rule:
  Core Super-Tanker Patience Rule (Principle 2, pp. 60–61, 86): NEVER enter on the first high-volume climax bar; large trends require sideways congestion ("cause") before reversing.
  1. BEARISH DISTRIBUTION / "SELLING CLIMAX" TOP REVERSAL (Figs. 5.16 & 5.19, pp. 114–117, 125–128):
     a. Prior Layer 1 state: extended uptrend.
     b. Precursor: Topping-Out Volume (Method 3.13) / initial Shooting Star with high-to-ultra-high volume.
     c. Campaign signature: Price enters sideways congestion (Method 2.3) and prints repeated (typically 2–3+) high/ultra-high-volume candles with NARROW bodies and DEEP UPPER WICKS (buyers repeatedly trapped at the ceiling as insiders distribute).
     d. Final confirmation: Low-volume Demand Test (Method 3.14) and/or high-volume clean breakdown below the congestion floor (Method 4.11) -> Enter SHORT.
  2. BULLISH ACCUMULATION / "BUYING CLIMAX" BOTTOM REVERSAL (Figs. 5.17 & 5.20, pp. 117–120, 128–130):
     a. Prior Layer 1 state: extended downtrend.
     b. Precursor: Stopping Volume (Method 3.13) / initial Hammer with high-to-ultra-high volume.
     c. Campaign signature: Price enters sideways congestion (Method 2.3) and prints repeated (typically 2–3+) high/ultra-high-volume candles with NARROW bodies and DEEP LOWER WICKS (panicked sellers absorbed at the floor as insiders accumulate).
     d. Final confirmation: Low-volume Supply Test (Method 3.14) and/or high-volume clean breakout above the congestion ceiling (Method 4.11) -> Enter LONG.
  Numeric thresholds (exact minimum congestion bars, exact climax count, volume multipliers): not specified by author. [Suggestion: require >= 6 bars in congestion, >= 2 climax wick bars with V_rel >= 1.6 and wick/range >= 0.50, followed by breakout bar closing outside zone with V_rel >= 1.3.]
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily, weekly); larger timeframe campaigns produce proportionally longer reversals (Wyckoff Cause & Effect, pp. 60–61, 113).
Inputs needed: OHLCV + Layer 1 prior trend + Layer 2 congestion floor/ceiling + Layer 3 VPA signals (Methods 3.12–3.14).
Parameters the author leaves open: Minimum campaign duration ("cause"), exact number of climax bars (book sketches 2–4 waves), exact volume/wick thresholds.
How the author says to confirm it: Confirm with (1) Low-Volume Supply/Demand Test (Method 3.14), (2) VAP dense horizontal node at the congestion zone (Method 2.4), and (3) multi-timeframe alignment (Method 3.15).
Author's claimed result, if any: Claims this repeating accumulation -> markup -> distribution -> markdown cycle governs all liquid markets (Ch. 5, pp. 92–130); no quantitative hit-rate or Sharpe reported (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 separately (15m and 1h SPY/ES), compare forward 10/30/60-bar reversal returns after (a) single climax bar entry vs (b) full multi-bar congestion + >=2 climax wick bars + breakout entry, checking whether patience improves expectancy and lowers stop-out rate.
Conflicts:
  - CRITICAL TERMINOLOGY REVERSAL (pp. 39, 114): Coulling names climaxes from the INSIDERS' perspective — she calls a market TOP a "Selling Climax" (insiders selling into retail buying) and a market BOTTOM a "Buying Climax" (insiders buying from panicking retail). Classic Wyckoff / David Weis use the EXACT OPPOSITE terms (Buying Climax = top, Selling Climax = bottom). Code labels MUST use unambiguous names (e.g., `TOP_DISTRIBUTION_CLIMAX` and `BOTTOM_ACCUMULATION_CLIMAX`) to prevent sign bugs when combining Coulling with Wyckoff books.
  - Author's own GLD failure case (Ch. 10, pp. 225–227): extreme panic selling (12x normal volume) can overwhelm initial accumulation/stopping volume and crash lower if upper-wick weakness candles follow.
```

---

### Method 4.11 — Volume-Validated Congestion Breakout Setup ("Clear Water" + Rising Volume + Retest)

```
Layer: 4 (cross-ref L2 Methods 2.3–2.4, L3 Methods 3.10–3.11 & 3.14, L5 Method 5.5)
Method name: VPA Congestion Breakout & Low-Volume Retest Setup
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 7 (pp. 176–184, Figs. 7.16–7.17), Chapter 10 (pp. 217, 219, 234–235), Chapter 11 (pp. 246–252, Figs. 11.10–11.11)
What it claims to identify or do: Separates genuine trend-launching breakouts out of sideways congestion from low-volume "fake-out" traps, offering either an immediate breakout entry or a secondary pullback-retest entry.
Exact rule:
  Given an established Layer 2 congestion zone [Floor, Ceiling] (Method 2.3) and/or heavy VAP node (Method 2.4):
  1. VALID BREAKOUT BAR ("Clear Water" + Volume Validation, pp. 176–179, 234–235, 247):
     - LONG trigger: Candle CLOSES decisively ABOVE Ceiling ("clear water" separation above the elastic band, NOT merely an intraday wick poke) with a medium-to-wide bullish body AND well-above-average / rising volume.
     - SHORT trigger: Candle CLOSES decisively BELOW Floor with a medium-to-wide bearish body AND well-above-average / rising volume.
     - Gap breakout nuance (p. 235): A normal breakout from congestion requires steady above-average and rising volume, whereas a GAP breakout requires well-above-average / ultra-high volume to confirm institutional commitment.
  2. FAKE-OUT FILTER (p. 176):
     - If price breaks above Ceiling or below Floor on LOW / below-average volume -> classify as a TRAP ("fake-out") -> DO NOT enter in breakout direction.
  3. SECONDARY PULLBACK-RETEST ENTRY (Figs. 7.17–7.18, pp. 180–184):
     - After a validated breakout, price frequently pulls back to retest the broken Ceiling (now Support Floor) or broken Floor (now Resistance Ceiling).
     - Enter on resumption if the pullback prints FALLING / LOW volume (or a Low-Volume Supply/Demand Test, Method 3.14) and bounces away from the level on RISING volume.
  Numeric thresholds for "clear water" gap and volume ratio: not specified by author. [Suggestion: "clear water" = Close beyond zone boundary by >= 0.25 * ATR_20; valid breakout V_rel >= 1.40 (gap breakout >= 1.80); fake-out V_rel <= 0.85; retest pullback mean V_rel <= 0.85.]
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily).
Inputs needed: OHLCV + Layer 2 congestion Floor/Ceiling & VAP node + Layer 3 relative volume & body spread.
Parameters the author leaves open: Minimum bars in congestion ("cause"), exact "clear water" clearance distance, exact volume ratios, maximum bars allowed for pullback retest.
How the author says to confirm it: Confirm with (a) Cause & Effect (longer congestion = larger expected breakout move, p. 171), (b) Low-Volume Supply/Demand Test just prior to or right after breakout (Method 3.14), and (c) slower-timeframe trend alignment (Method 3.15).
Author's claimed result, if any: Claims breakouts from congestion are where "ALL trends are born" and offer the best risk/reward entries (Ch. 7, pp. 162, 176); no quantitative backtest statistics (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (5m, 15m, 1h), detect every clean close outside Layer 2 congestion/Donchian zones and compare 10/30/60-bar continuation win rate & profit factor for High-Vol ("validated") vs Low-Vol ("fake-out") breakouts, and compare immediate breakout entry vs low-volume retest entry.
Conflicts: Mirrors Method 4.2 (Donchian Breakout) in structure, but adds Coulling's strict volume-surge validator and fake-out rejection (Book #1 Method 4.2 had no volume filter). Also note Book #1 Method 4.1–4.2 vs Coulling: Coulling treats low-volume breakouts as traps, whereas some academic momentum/breakout effects occur on quiet drifts — must test empirically on 2022–2023 SPY/ES.
```

---

### Method 4.12 — Dynamic Pivot Trend-Continuation Setup (Early Trend Entry & Low-Volume Pullback)

```
Layer: 4 (cross-ref L1 trend structure, L2 Method 2.3 Isolated Pivots, L3 Method 3.11, L8 Method 8.7)
Method name: Dynamic Isolated-Pivot Trend Continuation & Low-Volume Pullback Setup
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 8, pp. 188–202 (Figs. 8.10–8.15)
What it claims to identify or do: Enters trends early out of congestion and adds/joins on low-volume pullbacks using real-time 3-bar Isolated Pivots — replacing traditional 3-touch trendlines which Coulling argues fire too late (near distribution).
Exact rule:
  1. REJECTION OF TRADITIONAL 3-TOUCH TRENDLINES (Fig. 8.10, pp. 191–192):
     - Do NOT wait for 3 higher lows / 3 lower highs to draw a static trendline before entering; by the 3rd swing the trend is already late-stage.
  2. EARLY TREND TRACKING VIA 3-BAR ISOLATED PIVOTS (Figs. 8.11–8.15, pp. 195–201):
     - Start from a Volume-Validated Congestion Breakout (Method 4.11).
     - Track successive 3-bar Isolated Pivot Highs (PH) and Isolated Pivot Lows (PL) from Method 2.3:
       * Confirmed Uptrend progression: PH_2 > PH_1 AND PL_2 > PL_1 (higher isolated highs & higher isolated lows).
       * Confirmed Downtrend progression: PL_2 < PL_1 AND PH_2 < PH_1 (lower isolated lows & lower isolated highs).
  3. PULLBACK CONTINUATION ENTRY (pp. 197–200):
     - In an Uptrend: wait for pullback from PH_k down toward PL_k on FALLING / LOW volume (no Topping-Out Volume at PH_k); enter LONG when an Isolated Pivot Low PL_k forms (or price resumes upward) on RISING volume.
     - In a Downtrend: symmetric — wait for bounce from PL_k up toward PH_k on FALLING / LOW volume (no Stopping Volume at PL_k); enter SHORT when an Isolated Pivot High PH_k forms (or price resumes downward) on RISING volume.
  4. WEAK-TREND ABORT FILTER (p. 200):
     - If a breakout fails to form progressive higher/lower pivots OR moves on average/below-average volume, classify the move as lacking institutional energy (likely to revert into congestion) -> skip continuation entries.
  Numeric thresholds for pullback volume drop and resumption volume surge: not specified by author. [Suggestion: pullback median V_rel <= 0.85, resumption bar V_rel >= 1.25.]
Timeframes it applies to: Intraday (5m, 15m, 1h) and daily.
Inputs needed: OHLCV + Method 2.3 3-bar Isolated Pivots + Layer 1 higher-TF trend state + Layer 3 VPA volume trend (Method 3.11).
Parameters the author leaves open: Pullback depth limits, exact volume decline/resumption ratios, max pivot age.
How the author says to confirm it: Each new impulse leg must show rising volume (Method 3.11); slower benchmark timeframe must align with trend direction (Method 3.15).
Author's claimed result, if any: Qualitative comparison claiming dynamic pivot tracking captures the bulk of trends while static 3-touch trendlines enter at exhaustion (pp. 191–201); no numeric test results (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compare entering pullbacks on (a) 1st/2nd Isolated Pivot with low pullback volume vs (b) 3rd swing touch, measuring win rate, average R-multiple, and remaining trend excursion.
Conflicts: Layer 1's frozen swing detector uses N = 5/5/4/3/3 bars on each side (more lag, less noise) vs Coulling's N = 1 Isolated Pivot (faster, noisier on 1m/5m). Test both Layer 1 swings and Method 2.3 Isolated Pivots for pullback entries.
```

---

### Method 4.13 — VPA-Confirmed Congestion Chart Patterns (Triangles, "Coiled Spring" Pennant, Triple Top/Bottom)

```
Layer: 4 (cross-ref L2 Method 2.3–2.4, L4 Method 4.11, L5 Method 5.4 non-directional options)
Method name: VPA Falling/Rising Triangle, Pennant ("Coiled Spring") & Triple Top/Bottom Setups
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 11, pp. 256–262 (Figs. 11.13–11.17)
What it claims to identify or do: Adds strict volume validation to four classic congestion price structures (falling triangle, rising triangle, contracting pennant, triple top/bottom) to time directional breakouts or volatility-expansion trades.
Exact rule:
  All four patterns are specialized forms of Layer 2 congestion (Method 2.3) validated by Layer 3 volume:
  1. FALLING TRIANGLE — Bearish Bias (Fig. 11.13, pp. 256–257):
     - Series of LOWER Isolated Pivot Highs (PH_1 > PH_2 > PH_3...) pressing down against a FLAT horizontal support Floor.
     - Trigger SHORT only on clean "clear water" close BELOW Floor with WELL-ABOVE-AVERAGE / RISING volume (Method 4.11).
  2. RISING TRIANGLE — Bullish Bias (Fig. 11.14, p. 258):
     - Series of HIGHER Isolated Pivot Lows (PL_1 < PL_2 < PL_3...) pushing up against a FLAT horizontal resistance Ceiling.
     - Trigger LONG only on clean "clear water" close ABOVE Ceiling with WELL-ABOVE-AVERAGE / RISING volume (Method 4.11).
  3. PENNANT ("COILED SPRING") — Volatility Expansion, Direction Unknown (Fig. 11.15, pp. 258–260):
     - Simultaneous LOWER Isolated Pivot Highs AND HIGHER Isolated Pivot Lows (converging range contraction -> falling/low volume inside coil).
     - Author explicitly notes breakout direction is NOT predictable before release, and gives two computable playbooks:
       (a) Directional: wait for clean breakout outside either boundary with strong volume surge -> trade in breakout direction.
       (b) Non-Directional (p. 260): enter a direction-less volatility-expansion option structure (e.g., Long Straddle / Long Strangle, cross-ref L5 Method 5.4B) BEFORE the break to profit from explosive movement in either direction.
  4. TRIPLE TOP / TRIPLE BOTTOM — Dual Fade-or-Breakout Setup (Figs. 11.16–11.17, pp. 260–262):
     - Price tests and rejects the same horizontal Ceiling (Triple Top) or Floor (Triple Bottom) 3 times.
     - Fade trade: on the 3rd rejection accompanied by bearish/bullish VPA anomaly (e.g., high-vol Shooting Star / Hammer or falling volume into resistance) -> trade reversal toward opposite side of range.
     - Breakout trade: if the 3rd+ test breaks cleanly through on high volume (Method 4.11), flip bias and trade the breakout (strong move expected because 3 tests built large "cause").
  Numeric tolerances for "flat" floor/ceiling, minimum touches (book sketches 3+ touches), and breakout volume multiplier: not specified by author. [Suggestion: flat boundary tolerance = +/- 0.25 * ATR_20; Pennant range contraction = latest swing width <= 0.50 * initial swing width; breakout V_rel >= 1.40.]
Timeframes it applies to: 5m, 15m, 1h, 4h, daily.
Inputs needed: OHLCV + Method 2.3 Isolated Pivots + Layer 3 relative volume (+ option chain if trading Pennants via Method 5.4B).
Parameters the author leaves open: Boundary slope/flatness tolerance, minimum bar span of pattern, exact volume contraction/expansion thresholds.
How the author says to confirm it: Volume MUST validate the breakout (pp. 257–262); always check slower benchmark timeframe (Method 3.15) to avoid trading a counter-trend pattern break as a long hold.
Author's claimed result, if any: Qualitative pattern descriptions; explicitly notes Triple Top/Bottom rejections signal heavy institutional supply/demand zones (pp. 260–262) (author's claim, unverified).
How it could be measured:
  - Algorithmically detect converging-range coils (Pennants) and flat-level multi-touch tests (Triangles / Triple Tests) on 2022 and 2023 SPY/ES 15m & 1h bars; compare breakout directional hit-rate & realized volatility expansion with vs without Coulling's volume filter.
Conflicts: None (Pennant non-directional option recommendation directly aligns with Book #1 L5 Method 5.4B Long Straddle/Strangle).
```

---

### Method 4.14 — Opening Session "Trap-Up" Fade Setup (ES / Equity Open Volume Anomaly)

```
Layer: 4 (cross-ref L3 Method 3.16, L5 Method 5.5)
Method name: RTH Open Low-Volume "Trap-Up" Fade Setup
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 4 (pp. 67–69), Chapter 10 (pp. 238–239, Fig. 10.20 — ES 10-minute chart)
What it claims to identify or do: Exploits institutional distribution at the prior session's close followed by a low-volume opening rally ("trap-up") designed to draw retail buyers in before a selloff.
Exact rule:
  Evaluated on E-mini S&P 500 (ES) and SPY at the RTH session open (09:30 ET):
  1. PRIOR-SESSION CLOSE CONTEXT (Fig. 10.20, pp. 238–239):
     - Near the end of the prior session, price prints heavy distribution signatures: ultra-high-volume down candle / Shooting Star AND/OR a high-volume narrow-spread up candle (insiders selling into buyers).
  2. OPENING TRAP TRIGGER (pp. 68–69, 238–239):
     - At the next RTH open (first 1m/5m/10m bar), price surges upward on a WIDE-SPREAD bullish candle (or gap-up open),
     - BUT volume is LOW / AVERAGE — specifically substantially LOWER than the prior session's distribution/climax bar volume (and below normal open volume).
     - Action: Flag as an Opening Trap-Up (insiders NOT participating in the rally) -> DO NOT chase long; enter SHORT upon first bearish confirmation candle / break below the opening bar low (or Shooting Star rejection).
  3. VALIDATED OPEN CONTRAST (p. 239):
     - If the opening wide-spread up candle / gap-up occurs on HIGH / ULTRA-HIGH volume exceeding the prior session's distribution bar volume -> genuine institutional buying -> ABORT fade (treat as validated bullish breakout).
  Numeric thresholds for "prior close window", "wide spread", and "substantially lower volume": not specified by author. [Suggestion: prior-close window = last 60m of RTH; opening 5m/10m bar has B_norm >= 1.3 and TOD-adjusted V_rel <= 0.80 AND V_open < 0.70 * max(V_prior_close_60m).]
Timeframes it applies to: 1m, 5m, 10m, 15m intraday bars around 09:30 ET RTH open.
Inputs needed: Intraday 1m/5m/10m OHLCV for ES futures and SPY.
Parameters the author leaves open: Exact bar size (book example uses 10m ES, Fig. 10.20), exact prior-close lookback window, exact open-vs-prior-close volume ratio, exact short confirmation bar rule.
How the author says to confirm it: Confirm with a bearish reversal candle / rising volume on the first down leg immediately following the low-volume open surge; check higher-TF (15m/1h) resistance ceiling overhead.
Author's claimed result, if any: Claims this ES/equity opening trap-up occurs "time and time again" (pp. 68, 239); illustrated with one annotated ES 10m chart (Fig. 10.20) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY and ES RTH opens separately, filter all days where the first 5m/10m/15m bar is a wide bullish bar; stratify by (a) TOD-normalized volume (low vs high) and (b) prior-day final-hour high-volume distribution presence; measure forward 30m, 60m, and close returns.
Conflicts: Directly tests against Opening Range Breakout (ORB) long strategies — if verified on 2022–2023, low-volume wide-up opens could serve either as a standalone short fade OR as a critical VPA veto filter that disables long ORB trades.
```



---

## Book #3: *Trades About to Happen: A Modern Adaptation of the Wyckoff Method* — David H. Weis (1st ed., Wiley, 2013)

---

### Method 4.15 — Wyckoff Spring, Secondary Test of Spring, Gap-Up Spring, Terminal Shakeout & Failed-Spring Short Setup

```
Layer: 4 (cross-ref L1 trend regime, L2 Method 2.5, L3 Methods 3.18 & 3.20, L5 Method 5.6)
Method name: Wyckoff Spring Reversal, Secondary Test, Gap-Up Spring & Failed-Spring Short Setup
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 5 (pdf pp. 73–90, Figs. 5.1–5.15), Chapter 7 (pdf pp. 106–107), Chapter 8 (pdf pp. 110–111)
What it claims to identify or do: Exploits stop-hunting washouts below a trading-range support line that fail to attract follow-through selling ("buying at the danger point where risk is smallest"), and flips SHORT when a spring fails in a downtrend.
Exact rule:
  Given a Layer 2 horizontal support line S_line (bottom of a trading range of any size, pdf p. 73):
  1. POTENTIAL SPRING CONDITION:
     - Price penetrates below S_line by a "relatively small penetration" AND fails to produce downward follow-through (either closes back above/near S_line on the same bar OR stalls/reverses upward on the next 1–2 bars).
     - TOO-DEEP EXCLUSION FILTER (pdf pp. 74–75, Figs. 5.1–5.2): Exclude extreme wide-open crash breaks (book example: QQQ 4/4/2000 dropped 82% of the trading-range height / -12.5% below support on record volume -> RULED OUT as "Pyrrhic victory"; whereas QQQ 5/24/2000 dropped ~7% / ~40% of range height and closed strongly back above support -> VALID).
       Exact penetration ceiling: not specified numerically by author. [Suggestion: max spring penetration <= 0.40 * range_height AND <= 2.0 * ATR_20.]
  2. FOUR SPRING VARIANTS & ENTRY RULES:
     (a) Low-Volume Spring (pdf pp. 75–77, Fig. 5.3): Penetration occurs on LOW volume (supply vacuum) -> tends to rally immediately with LESS propensity for a secondary test -> enter LONG on reversal close above S_line or buy-stop above spring bar high (or gap-up open above prior high, p. 75).
     (b) High-Volume Spring + Secondary Test (pdf pp. 76–78, Figs. 5.2, 5.4): Penetration occurs on HEAVY volume with narrowing range / close off low (effort without reward) -> HIGH propensity for a Secondary Test -> wait for pullback holding near/above spring low (or minor undercut) on NARROWING RANGE and CONTRACTING VOLUME -> enter LONG on next bar open or stop above test bar high.
     (c) Gap-Up Spring (pdf p. 85 Fig. 5.12 Deere; p. 111 Fig. 8.2 Arch Coal): Demoralizing weak-close breakdown below S_line on low/modest volume followed immediately by a sharp GAP HIGHER + soaring volume -> enter LONG immediately in an uptrend (author: "rarely works in a downtrend", p. 85).
     (d) Terminal Shakeout (pdf pp. 40, 82–83): Deeper, multi-bar spring at the right edge of a prolonged range -> high-reward breakout catalyst after secondary test.
  3. TREND FILTER & FAILED-SPRING SHORT SETUP (pdf pp. 73, 84, 88–89, 106–107, Figs. 5.14–5.15, 7.6–7.7):
     - Springs in an UPTREND have the highest win rate (right-hand side of corrections, pp. 73, 84–85).
     - Downtrends are "littered with failed springs." If a potential spring (a) floats upward on narrow ranges / low volume without demand burst, OR (b) reverses on the next bar to close BELOW the spring bar's low -> enter SHORT immediately (stop above failed-spring bar high, pdf pp. 71, 88, 106).
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, daily, weekly, monthly).
Inputs needed: OHLCV + Layer 1 trend state + Layer 2 trading-range support line S_line.
Parameters the author leaves open: Maximum penetration depth, exact volume cutoffs for low-vol vs high-vol spring, maximum bars allowed for secondary test.
How the author says to confirm it: Confirm via (1) Layer 1 underlying trend (uptrend preferred for longs; downtrend for failed-spring shorts), (2) close position off the low & next-bar upward follow-through, and (3) prior vertical acceleration / crisscross zone alignment underneath S_line (pp. 61, 85).
Author's claimed result, if any: Claims "you can make a living by trading springs and upthrusts" (p. 73) and cites multiple historical swings (QQQ +$22, CAT +$4, Soybeans 5 multi-month springs); explicitly admits springs are less frequent statistically than double bottoms (p. 87) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (5m, 15m, 1h), detect every bar that pokes below a rolling Layer 2 support low by <= 0.4 * range_height and closes back above it; measure forward 5/15/30-bar expectancy split by (a) Layer 1 uptrend vs downtrend, (b) low-vol vs high-vol penetration, (c) immediate entry vs secondary-test entry, and (d) Failed-Spring short flip when the spring low breaks within 1–3 bars.
Conflicts: Contrasts with mechanical breakdown-shorting (e.g., Book #1 Method 4.2 Donchian breakdown) — a Donchian breakdown bar that closes back inside the range is a Weis Spring (LONG), not a short!
```

---

### Method 4.16 — Wyckoff Upthrust, Secondary Test of Upthrust & Trend-Filter Warning (False Upthrusts)

```
Layer: 4 (cross-ref L1 trend regime, L2 Method 2.5, L3 Methods 3.18 & 3.20, L5 Method 5.6)
Method name: Wyckoff Upthrust Failed-Breakout Short Setup & Uptrend False-Upthrust Filter
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 6 (pdf pp. 91–100, Figs. 6.1–6.9), Chapter 7 (pdf p. 105, Fig. 7.5)
What it claims to identify or do: Captures fast downside reversals when price pushes above a trading-range resistance line and fails to follow through, while strictly filtering out false upthrusts inside strong uptrends.
Exact rule:
  Given a Layer 2 horizontal resistance line R_line (prior swing high / top of trading range):
  1. PENETRATION SIZE BOUNDS (Ch. 6 pdf pp. 93–94):
     - Minimum bound: Tiny fractional pokes (book example: $0.18 above $60 = 0.3%) are secondary tests / double tops rather than true upthrusts (though fractional pokes can qualify on low-priced instruments or intraday 5m charts, pp. 93, 97).
     - Maximum bound (explicit author guideline, p. 93): New high > 10%–15% above prior high is a trend rally, NOT an upthrust. [Suggestion intraday: penetration above R_line between 0.10 * ATR_20 and 0.40 * range_height.]
  2. UPTHRUST CONFIRMATION SIGNATURES (pdf pp. 92–99):
     Price breaks above R_line AND displays ONE of:
     (a) Single-Bar Intraday Upthrust (Fig. 6.7 ES 5m, p. 97): Single bar pokes above R_line (often on low volume = stop hunt) and reverses to close back below R_line / near bar low.
     (b) Narrow-Range Breakout + Reversal Erasure (Figs. 6.2–6.3, pp. 92–93): Breakout bar narrows in range (or heavy volume with small progress = E/R, Fig. 6.8 p. 98), followed within 1–3 bars by an outside downward reversal OR wide-range high-volume down bar closing below the breakout bar's low.
     (c) Secondary Test of Upthrust (Figs. 6.7, 6.9, pp. 97, 99): Following initial upthrust drop, price rallies back toward R_line on LOW volume (no demand) or high volume with no reward -> enter SHORT on reversal with stop strictly above the upthrust high (or secondary test high).
  3. MANDATORY TREND FILTER (pdf pp. 91, 94, 100):
     - Author explicitly warns upthrusts are HARDER to trade than springs because public buying obscures institutional selling, and cites Livermore & O'Neil on bull-market breakouts.
     - Rule: "Supposed upthrusts in an uptrend rarely pan out. In a downtrend, however, upthrusts above a previous correction high flourish." (p. 91)
     - False-Upthrust Abort (Fig. 6.8 ES 5m, p. 98): If after entering short, down-bars narrow on low volume and hold above range support with midrange closes -> close short immediately (underlying uptrend absorbing supply).
Timeframes it applies to: 5m, 15m, 1h, daily, weekly, monthly (Weis notes weekly/monthly upthrusts yield larger downtrends while daily/intraday upthrusts often yield brief corrections, pp. 91, 97, 100).
Inputs needed: OHLCV + Layer 1 trend state + Layer 2 resistance line R_line.
Parameters the author leaves open: Exact intraday penetration min/max bounds, exact narrow-range / volume ratios, lookback window for secondary test.
How the author says to confirm it: Highest probability when (1) Layer 1 higher-TF trend is DOWN or top-heavy (prior bearish CHoCH bar on chart, e.g., SLW Fig. 6.1, S&P Fig. 6.5), (2) upthrust tests a prior breakdown/axis line (Fig. 6.7 p. 97), and (3) upthrust coincides with an up-channel / reverse-trendline overshoot (Method 2.6).
Author's claimed result, if any: Notes 6 monthly S&P upthrusts during the 2002–2007 bull run averaged 88-pt dips lasting <= 3 days (failing to end the bull trend), whereas the July & Oct 2007 upthrusts (after massive selling CHoCH) triggered -192 pts and -921 pts (pp. 94–96) (author's claim, unverified).
How it could be measured:
  - On 2022 (bear/choppy) vs 2023 (bull) SPY/ES separately (5m, 15m, 1h), test shorting resistance-poke reversals with and without Weis's Layer 1 trend filter — directly verifying whether upthrust shorts work in downtrends/sideways and lose in uptrends.
Conflicts: Directly tests against Book #1 Method 4.2 (Donchian Breakout long) and Book #2 Method 4.11 (Congestion Breakout long). Method 4.17 (Absorption) provides the explicit tie-breaker between a breakout (absorption) and a failed breakout (upthrust).
```

---

### Method 4.17 — Wyckoff Absorption Setup (Buyers at Resistance vs Sellers at Support) & "Bag-Holding"

```
Layer: 4 (cross-ref L2 Method 2.5, L3 Method 3.18, L4 Method 4.16, L5 Method 5.6)
Method name: Wyckoff Absorption Breakout/Breakdown Setup & Bag-Holding Trap
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 7 (pdf pp. 101–108, Figs. 7.1–7.7), Chapter 10 (pdf p. 155, Fig. 10.8)
What it claims to identify or do: Distinguishes bullish absorption at resistance (precursor to upward breakout) from bearish upthrusts, and bearish absorption at support (precursor to breakdown) from bullish "bag-holding" traps.
Exact rule:
  1. BULLISH ABSORPTION AT RESISTANCE (Ch. 7 pdf pp. 101–105, Figs. 7.1–7.4):
     Occurs as a shallow lateral consolidation pressing against or straddling a Layer 2 resistance line (often right above a recent high-volume vertical rise). Confirm via Weis's 6 clues (pdf p. 101):
     (1) Rising supports / progressively shallower pullbacks ("battering ram at the castle door", Fig. 7.4 ES 5m);
     (2) Volume increases near the top of the absorption zone;
     (3) Threatening bearish bars / outside downward reversals FAIL to produce downward follow-through;
     (4) Right-hand side presses tightly against resistance with clustered firm closes in the upper half of bar ranges (Fig. 7.2);
     (5) Minor upthrusts fail to break down;
     (6) Often resolves via a quick minor spring or outside upward reversal (Figs. 7.1, 7.3) -> Enter LONG on outside upward reversal or breakout close; stop below absorption low / reversal bar low.
     * Negation / Upthrust Tie-Breaker (Fig. 7.5 S&P, pdf p. 105): If two bullish recovery bars inside the top zone get completely erased on the following bars with the heaviest down-volume in the range -> absorption FAILED -> flip bias to Upthrust (Method 4.16).
  2. BEARISH ABSORPTION AT SUPPORT (pdf pp. 101, 106–108, Figs. 7.6–7.7):
     Occurs when price repeatedly HUGS the lower boundary of a trading range with:
     (1) Repeated inability to rally away from the support line;
     (2) Multiple failed springs (weak narrow-range / low-vol bounces quickly erased);
     (3) Persistently heavy down-volume hammering against the support floor -> imminent breakdown -> Enter SHORT on breakdown close (or gap down, p. 106) OR on the subsequent narrow-range, low-volume reflex rally testing the broken support (Fig. 7.7 p. 107).
  3. WYCKOFF "BAG-HOLDING" EXCEPTION (pdf pp. 101, 103, 155, Figs. 7.3, 10.8):
     If persistently heavy down-volume hammering against support makes ZERO additional downward progress and fails to follow through lower on the next bar(s) -> large operators are absorbing all panic selling ("trapping shorts") -> treat as bullish Spring/Absorption setup (stop just below the low, p. 103).
  Numeric thresholds (number of bars in absorption, minimum pullbacks, close-cluster span, volume ratios): not specified by author. [Suggestion: absorption window = 3–15 bars; rising lows = L_swing(2) > L_swing(1); pressing against resistance = >= 3 consecutive closes within 0.30 * ATR_20 of R_line with CLV >= 0.50; hugging support = symmetric with CLV <= 0.50.]
Timeframes it applies to: 5m, 15m, 1h, daily, weekly, monthly (Fig. 7.4 is ES 5m intraday; Figs. 7.1–7.3, 7.5–7.7 are daily).
Inputs needed: OHLCV + Layer 2 horizontal resistance/support lines + Layer 3 bar range/close/volume flags.
Parameters the author leaves open: Duration of absorption (typically "a few days or weeks" on daily, p. 102), number of failed upthrusts/springs, exact shallow-pullback threshold.
How the author says to confirm it: Author notes (p. 108) absorption is the hardest Wyckoff behavior to read, and singles out two strongest clues: (a) failure to follow through after threatening bars at highs (bullish absorption), and (b) repeated failed springs hugging lows (bearish absorption).
Author's claimed result, if any: Annotated examples (IMMR +50% in 11 days, MTL, ES 5m, X -$90, Silver -$1.88); no numeric statistics (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (5m, 15m, 1h), detect consolidations within 0.5 * ATR of a Layer 2 resistance (or support) line; score whether "rising lows + firm upper-half closes + no bearish follow-through" significantly predicts upside breakout vs breakdown (and symmetric "hugging lows + weak lower-half closes" predicts downside breakdown).
Conflicts: None — resolves the classic ambiguity between Method 4.11 (Breakout) and Method 4.16 (Upthrust) via computable multi-bar behavior at the boundary.
```

---

### Method 4.18 — High-Volume Breakout + Low-Volume Pullback-to-Vertical-Area (and Spring-on-Pullback) Setup

```
Layer: 4 (cross-ref L2 Method 2.5 Vertical Zone, L3 Methods 3.18–3.20, L4 Method 4.15, L5 Method 5.6)
Method name: Test of High-Volume Vertical Breakout & Spring-on-Pullback Setup
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 1 (pdf pp. 18–19, Fig. 1.1), Chapter 4 (pdf pp. 66–67, Fig. 4.10), Chapter 5 (pdf pp. 85–87, Figs. 5.12–5.13), Chapter 8 (pdf pp. 109–110, Fig. 8.1), Chapter 10 (pdf p. 158)
What it claims to identify or do: Enters an established trend at minimal risk by waiting for a high-volume breakout/breakdown to pull back into its vertical acceleration range on contracting range and volume (optionally ending with a minor spring/upthrust).
Exact rule:
  1. LONG VARIANT — Test of Breakout / Spring-on-Pullback (Fig. 4.10 X, Fig. 8.1 LPX, Ch. 10 p. 158):
     a. Impulse Breakout: Price breaks cleanly above a Layer 2 resistance line with WIDE True Range ("ease of upward movement") and HEAVY volume (Demand overcoming Supply, D/S), defining a Vertical Acceleration Zone [Low_DS, High_DS].
     b. Pullback Test: From the initial breakout high, price pulls back INTO the vertical breakout range (or onto the broken resistance line) with NARROWING bar ranges (bonus confirmation: Crabel 2Bar NR / 3Bar NR / ID-NR4, Method 3.19, p. 66) AND CONTRACTING volume (or contracting Weis Wave down-volume, p. 158).
     c. Optional Spring-on-Pullback ("one of my favorite setups", p. 110): If a minor support line forms during the pullback and price briefly dips below it on LOWER volume than prior dips and recovers with tightly clustered firm closes (LPX days 45–50) -> highest-conviction entry.
     d. Entry & Stop: Enter LONG on tightening bar close / next open / resumption breakout; place protective stop strictly below the pullback/spring pivot (p. 110, 158) or just below the base Low_DS of the D/S breakout bar(s) (p. 66).
  2. SHORT VARIANT — Test of Breakdown (Fig. 1.1, Fig. 7.7 p. 107, Ch. 10 p. 158):
     Exact inverse: heavy-volume wide-range breakdown below support (S/D) -> narrow-range, low-volume reflex rally back into the breakdown vertical zone / underside of broken Ice Line -> enter SHORT on reversal with stop immediately above the pullback pivot high.
  Numeric thresholds (breakout TR/vol surge, pullback depth limits, volume contraction ratio): not specified by author. [Suggestion: breakout bar TR >= 1.6 * median(TR_20) & V_rel >= 1.5; pullback retraces 25%–75% of vertical burst with mean pullback V_rel <= 0.75 and narrowest bar R <= 0.65 * median(TR_20).]
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, daily) — Weis notes intraday traders see numerous wave versions of this setup every session (p. 158).
Inputs needed: OHLCV + Layer 2 S/R lines + Layer 3 range/volume or Weis Wave metrics.
Parameters the author leaves open: Max bars between breakout and pullback test, exact contraction thresholds, whether to enter on pullback close vs stop above pullback bar high.
How the author says to confirm it: Best when aligned with Layer 1 primary trend and corroborated by Crabel 3Bar NR / ID-NR4 or low Weis Wave pullback volume (pp. 66, 158).
Author's claimed result, if any: Calls Spring-on-Pullback "one of my favorite setups" (p. 110) and states wave-based breakout/breakdown tests appear frequently every intraday session (p. 158); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (5m, 15m, 1h, daily), detect all high-volume wide-range breakouts/breakdowns out of Layer 2 ranges; compare (a) buying the breakout bar directly vs (b) buying the low-volume narrow-range pullback into the vertical breakout zone on win rate, R:R, and net Sharpe.
Conflicts: Offers an empirical test against immediate breakout entry (Book #1 Method 4.2 & Book #2 Method 4.11) — trades off missed runaway moves (no pullback) against tighter stops and fewer upthrust whipsaws.
```

---

### Method 4.19 — Weis Wave & Renko Intraday Setups (3–4 Wave SOT Reversal, Wave CHoCH + Low-Vol Pullback, Flat-Wave Compression Fade)

```
Layer: 4 (cross-ref L3 Methods 3.20–3.22, L5 Method 5.6, L8 Method 8.8)
Method name: Weis Wave & Renko Intraday Reversal / Continuation Playbook
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 9 (pdf pp. 130–145), Chapter 10 (pdf pp. 148–161, Figs. 10.1–10.12), Chapter 11 (pdf pp. 170–178, Figs. 11.9–11.17)
What it claims to identify or do: Uses causal Weis Wave cumulative volume/duration/speed and Volume+Duration Renko bricks to time low-risk intraday reversals and trend continuations on ES/SPY.
Exact rule:
  Using causal Weis Wave (Method 3.20, parameter theta) and/or Volume+Duration Renko (Method 3.22, brick size B):
  1. SETUP A — Wave CHoCH + Low-Volume Pullback ("Bread-and-Butter Wave Setup", pp. 148, 151–152, 158, 160, Figs. 10.1, 10.4, 10.12):
     - Bearish (Short): Following an uptrend (ideally with upthrust or SOT at resistance), first down-wave prints a bearish CHoCH (heaviest down-wave volume / longest downtime in recent N waves). Next up-wave fails to make a new high (or pokes barely higher) on SHARPLY LOWER wave volume ("no demand"). Enter SHORT as soon as price reverses down by theta (e.g., 0.50 pts on ES, p. 152) or breaks below the CHoCH down-wave low (p. 173–174); stop just above the prior peak (e.g., 0.75 pts risk on ES Fig. 10.4, p. 151).
     - Bullish (Long): Exact mirror — heaviest up-wave volume off a low/spring -> smallest low-volume down-wave ("springboard", pp. 145, 150, 160, 171, 178) -> enter LONG on reversal up by theta; stop just below pullback low.
  2. SETUP B — 3-to-4 Wave SOT Reversal (pp. 156–159, Figs. 10.9–10.11):
     - After exactly 3 or 4 consecutive impulse waves (measured by bar highs/lows, Method 3.21), final impulse exhibits Shortening of Thrust + either declining wave volume (exhaustion) OR heavy wave volume (effort without reward).
     - Veto if > 4 impulses (trend too strong) or if opposing a strong higher-TF breakout.
     - Enter on reversal turn from final impulse; stop just beyond the 3rd/4th impulse extreme (p. 158).
  3. SETUP C — High-Effort / Low-Angle Flat-Wave Fade (pp. 151, 154–155, Figs. 10.3, 10.7):
     - After a bearish CHoCH down-wave, market spends abnormally LONG duration and HEAVY cumulative volume creeping upward at a very shallow angle (tiny price progress = "effort with no reward / markdown springboard").
     - Enter SHORT on breakdown below the prior down-wave low (or wave reversal turn); stop above the flat up-wave high. (Mirror at lows = bag-holding compression -> LONG on upside break, Fig. 10.8 p. 155.)
  4. SETUP D — Renko Climax / Single-Brick CHoCH Setup (pp. 170–178, Figs. 11.9–11.17):
     - Enter SHORT when a high-volume / long-duration top brick (or a single down-brick whose volume exceeds the entire prior up-wave, Fig. 11.15) is followed by a confirming down-brick (stop just above the last up-brick high, p. 170).
     - Enter LONG after a heavy-volume absorption down-brick at higher lows followed by a low-volume pullback brick / breakout brick above horizontal resistance (pp. 171, 177–178).
  Numeric thresholds for CHoCH lookback N, low-volume pullback ratio, and flat-wave angle/volume cutoffs: not specified by author. [Suggestion: CHoCH = max opposing W_vol over last 5 opposing waves; low-vol pullback = W_vol <= 0.45 * prior_CHoCH_W_vol; flat wave = D_w >= 1.5 * median(D_w) AND W_vol >= 1.5 * median(W_vol) AND (L_w / D_w) <= 0.35 * median(L_w / D_w).]
Timeframes it applies to: Intraday 1m/3m/5m closes, tick bars, and Renko charts (plus daily waves for swing trading, Figs. 10.5–10.6).
Inputs needed: 1m/5m OHLCV (SPY / ES) feeding Methods 3.20–3.22.
Parameters the author leaves open: Wave reversal size theta, Renko brick size B, CHoCH lookback wave count, flat-wave ratio cutoffs.
How the author says to confirm it: Cross-check with dual-scale waves (fast theta inside slow theta, p. 160), SPY/ES market-leader wave (p. 176), and Layer 2 horizontal S/R levels.
Author's claimed result, if any: Annotated ES 5m trade risking 0.75 pts for +7.25 to +18.25 pts (Fig. 10.4, pp. 151–152), ES 100-tick +17 pts (Fig. 10.11, p. 159), ES 4-pt Renko +28 pts and +24 pts (Fig. 11.16, p. 177); no multi-year backtest (author's claim, unverified).
How it could be measured:
  - Implement Setups A–D strictly causally (entries ONLY at the close of the 1m bar that completes the reversal theta or Renko brick — ZERO lookahead!) on 2022 and 2023 SPY/ES separately; evaluate trade count, win rate, profit factor, and expectancy net of realistic slippage/spread.
Conflicts: Strict causality check required: because wave turning points are only known once price reverses by theta (or Renko reverses by 2*B), backtests MUST fill at the confirmation bar's price, NEVER at the wave extreme!
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 4.20 — AVWAP Cross Purchase / Short Sale (Buy Strength After Dip / Short Weakness After Rip & Breakout Quality Filter)

```
Layer: 4 (cross-ref L2 Method 2.7, L3 Methods 3.23–3.25, L5 Methods 5.7–5.8, L8 Method 8.9)
Method name: AVWAP Cross Purchase / AVWAP Cross Short Sale (Pullback Reclaim vs Dip/Rip & Narrow-Range Breakout Filter)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 1 (Chart 1.1, pdf p. 96), Part II Ch. 7 ("Buy Pullbacks and Breakouts?", "Buy Strength After the Dip", "Don't Short the Rip", "Breakout Trades", "Advantage of the AVWAP Entry", Charts 7.1–7.7, pdf pp. 223–241)
What it claims to identify or do: Enters trend continuations AFTER a counter-trend pullback/rally ends by buying the cross back above the AVWAP anchored from the pullback's peak (or shorting the drop below the AVWAP anchored from a counter-rally's trough), beating both risky dip-buying and late high/low breakouts.
Exact rule:
  1. LONG SETUP — "AVWAP CROSS PURCHASE" (Charts 7.1, 7.5–7.6, pdf pp. 225–227, 232–236):
     - Context: Primary trend is UP (Stage 2, price > rising 50-DMA / rising higher-TF AVWAP; NEVER take in a Stage 4 downtrend with declining 50-DMA, Chart 7.2 pdf pp. 227–228).
     - Pullback develops from swing peak H_pullback; anchor a corrective AVWAP_peak at H_pullback once pullback begins.
     - DO NOT buy while price is still falling below AVWAP_peak ("Entry A: buying the dip" is rejected — dip can turn into a 50% trend failure, Chart 7.1 pdf p. 227).
     - TRIGGER ("Entry B"): BUY when price crosses back ABOVE AVWAP_peak (confirming average buyer from the peak is now profitable and average short from the peak is trapped underwater).
     - INITIAL STOP: strictly BELOW the pullback's swing low ("most recent and relevant higher-low", pdf pp. 233, 236).
  2. SHORT SETUP — "AVWAP CROSS SHORT SALE" (Charts 7.3, 7.7, pdf pp. 229–230, 236–238):
     - Context: Primary trend is DOWN (Stage 4, declining 50-DMA / declining higher-TF AVWAP).
     - Counter-trend rally ("rip") lifts off swing trough L_rally; anchor a corrective AVWAP_trough at L_rally.
     - DO NOT short while price is still rising above AVWAP_trough ("Entry A: shorting the rip" is rejected — rallies can run +11% to +17%, Chart 7.3 pdf p. 230).
     - TRIGGER ("Entry B"): SHORT when price crosses back BELOW AVWAP_trough (confirming sellers regained control from the rally low).
     - INITIAL STOP: strictly ABOVE the rally's swing high ("most recent and relevant lower-high", pdf pp. 230, 237).
  3. BREAKOUT QUALITY FILTER ("WHERE HAS IT COME FROM?", Charts 7.4–7.5, pdf pp. 231–234, 238–239):
     - Compare Entry B (AVWAP Cross) vs Entry C (traditional breakout to new high / breakdown to new low):
       * Traditional breakouts are acceptable ONLY when emerging from a TIGHT / NARROW consolidation range where little energy was spent prior to the break (Chart 7.4, pdf p. 232).
       * Traditional breakouts AFTER a large prior run-up (author's example: "rallied 10+% in four days", pdf p. 231) are HIGH-RISK because early accumulators sell into breakout-chaser liquidity (pdf p. 238) -> either enter earlier on Entry B (AVWAP Cross), skip Entry C, or reduce size on Entry C (pdf p. 239).
     - If already long from Entry B, "trim and trail" (sell partial profits into the breakout chasers at Entry C, pdf p. 239).
  Exact bar-close confirmation rule for the AVWAP cross and numeric threshold for "tight range" vs "large prior run": not specified by author.
  [Suggestion: require bar close beyond AVWAP_peak / AVWAP_trough (optionally + higher-high / lower-low bar break); define extended breakout risk when prior 4-bar or 1-day move >= 2.0 * ATR before the breakout level.]
Timeframes it applies to: 5m, 15m, 30m, 65m, daily (Charts 7.1, 7.3, 7.5–7.7 use 30m, 65m, and daily).
Inputs needed: 1m OHLCV for AVWAP_peak / AVWAP_trough, Layer 1 primary trend + swing highs/lows, 50-DMA / intraday 5-DMA.
Parameters the author leaves open: Exact cross confirmation (intrabar cross vs bar close vs close + follow-through), minimum pullback depth before anchoring AVWAP_peak, and exact "narrow range" width cutoff.
How the author says to confirm it: Primary higher-TF trend must remain intact (no broken primary higher-low/lower-high) and AVWAP_peak should be flat-to-turning-up (or AVWAP_trough flat-to-turning-down) on reclaim (pdf p. 229).
Author's claimed result, if any: Walkthrough comparisons showing Entry B beating Entry C by 19% better entry price ($6.50 vs $7.74, Chart 7.6 pdf p. 236) and 14.3% better short entry ($160.50 vs $140.45, Chart 7.7 pdf p. 238) with tighter stops; no systematic backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m and 1h/65m pullbacks inside confirmed Layer 1 trends), run a head-to-head 3-way test of **Entry A (dip/rip limit)** vs **Entry B (AVWAP Cross from pullback extreme)** vs **Entry C (swing high/low breakout)** using identical structural stops — measuring win rate, avg R, Sharpe, and tail loss.
Conflicts:
  - Directly challenges BOTH classic breakout buying (Book #1 Method 4.2 Donchian, Book #2 Method 4.11) AND blind pullback/IBS dip-buying (Book #1 Method 4.3). Closely echoes Book #3's (Weis) preference to enter inside the turn ahead of the raw breakout, but replaces Weis's Spring/Weis-Wave CHoCH trigger with a purely objective AVWAP reclaim from the corrective extreme!
```

---

### Method 4.21 — The AVWAP Pinch (Dual-AVWAP Energy Compression Breakout)

```
Layer: 4 (cross-ref L2 Methods 2.7–2.9, L3 Method 3.23, L5 Method 5.8, L8 Method 8.9)
Method name: The AVWAP Pinch (Converging Primary + Counter-Trend AVWAP Breakout Setup)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 4 ("Pinch", Chart 4.12, pdf pp. 179–180), Part II Ch. 5 ("The AVWAP Pinch", Charts 5.1–5.8, pdf pp. 186–205), Part II Ch. 6 ("Combine the Handoff and Pinch", Chart 6.7, pdf pp. 218–221)
What it claims to identify or do: Detects volatility and order-flow compression as price "ping-pongs" inside a narrowing wedge bounded by a longer-term primary AVWAP and a newer counter-trend AVWAP, then enters strictly upon directional breakout free of the Pinch.
Exact rule:
  1. PINCH CONSTRUCTION (Charts 4.12, 5.1–5.2, 5.5–5.6, pdf pp. 179–180, 187–190, 197–199):
     - Anchor AVWAP_primary from the dominant longer-term trend origin (prior major swing low/high, earnings/macro gap, or Handoff pivot).
     - When a counter-trend correction begins (causally confirmed once price breaks a short-term lower-low in an uptrend or higher-high in a downtrend, pdf p. 187), anchor AVWAP_counter from the corrective swing extreme (swing high in an uptrend; swing low in a downtrend).
     - Pinch State: price oscillates ("ping-pongs") strictly BETWEEN converging AVWAP_primary and AVWAP_counter while price range and volume contract simultaneously (pdf p. 189). Can also overlay classic chart patterns (e.g., Inverted Head & Shoulders with red AVWAP from prior high + green AVWAP from Head low, Chart 5.5 pdf pp. 197–198).
  2. STRICT NO-TRADE-INSIDE-PINCH RULE (Charts 5.4, 5.6–5.7, pdf pp. 187, 193–200, 202):
     - "While the stock is in the Pinch, it is just a setup, NOT a reason to buy or sell."
     - Pinches MOST LIKELY resolve in the direction of AVWAP_primary (dominant trend), BUT failures in the opposite direction happen violently (Charts 5.4 & 5.7) — NEVER anticipate early inside the pinch!
     - Do NOT enter a Pinch setup immediately ahead of scheduled binary earnings/major shock events (Chart 5.7, pdf p. 199).
     - Do NOT trade the visual crossing of AVWAP_counter across AVWAP_primary (explicitly rejected as having no edge, Chart 5.3 pdf p. 193).
  3. BREAKOUT TRIGGER & STOP PLACEMENT (Charts 5.1–5.3, 5.8, pdf pp. 187–193, 201–203):
     - LONG TRIGGER: Price breaks ABOVE the upper Pinch boundary (AVWAP_counter) AND prints a near-term HIGHER-HIGH above the pinch consolidation.
       * Initial Stop: strictly BELOW the most recent relevant higher-low inside/at the bottom of the pinch.
     - SHORT TRIGGER: Price breaks BELOW the lower Pinch boundary (AVWAP_primary or AVWAP_counter) AND prints a near-term LOWER-LOW below the pinch consolidation (Charts 4.12 & 5.8).
       * Initial Stop: strictly ABOVE the most recent relevant lower-high / upper AVWAP resistance inside the pinch.
     - Tighter Pinch Advantage (pdf p. 203): narrower spread |AVWAP_primary - AVWAP_counter| at breakout permits a tighter stop and larger position size for the same constant R-Multiple risk (Method 6.6).
     - Fast "Range Break" Note (Chart 5.8, pdf pp. 200–202): if price exits the pinch via a sudden high-volume burst or small intraday gap, pullbacks may not appear immediately -> enter on the break directly.
  Numeric maximum width |AVWAP_primary - AVWAP_counter| defining a "tight pinch" and minimum oscillation bars inside pinch: not specified by author.
  [Suggestion: define active Pinch when AVWAP_primary and AVWAP_counter are converging (spread_t < spread_{t-5}), price has remained bounded (with porosity) between them for >= 5 bars, and spread_t <= 1.0 * ATR_20 (tight pinch <= 0.5 * ATR_20); trigger breakout on bar close outside the pinch + breaking the last 5-bar high/low.]
Timeframes it applies to: All timeframes — explicitly illustrated on 1m (Chart 5.8, first 50 min of day), 30m (Charts 5.2, 6.7), and daily (Charts 5.1, 5.5–5.7).
Inputs needed: 1m OHLCV, two causally anchored AVWAPs (primary + counter-trend), Layer 1 swing highs/lows, volume, ATR.
Parameters the author leaves open: Max width threshold of the pinch, min number of ping-pong bars/touches inside the pinch, whether counter-trend pinch breaks (Chart 5.4) should be shorted (author avoids fading primary trend in this book, pdf p. 196, but leaves it open to traders).
How the author says to confirm it: Breakout MUST be confirmed by price making an actual higher-high (long) or lower-low (short) outside the pinch; high relative volume confirms multi-timeframe commitment ("range break", pdf p. 200).
Author's claimed result, if any: Claims breaks out of tight Pinches offer "some of the lowest-risk, highest-probability trend continuation trades" (pdf p. 186); 1m Chart 5.8 shows > 2-pt drop in < 1 hour; no systematic backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES 1m, 5m, 15m, and 65m charts separately:
    1. Detect all causal Dual-AVWAP Pinches (anchored to consecutive Layer 1 swing low + swing high, or Daily VWAP + intraday high/low AVWAP) and test breakout win rate, forward drift, and R-multiple vs random breakouts.
    2. Stratify results by: (a) with-primary-trend vs against-primary-trend breakout, (b) pinch tightness (`<= 0.5 ATR` vs `0.5–1.5 ATR`), and (c) breakout bar `V_rel >= 1.5` vs `< 1.5`.
Conflicts:
  - Complements Book #2 Method 4.13 (VPA Triangles/Pennants) and Book #3 Method 3.19 (Crabel NR/Hinge compression) & Method 2.6 (Channel Apex), replacing subjective diagonal trendlines with two objective volume-weighted lines.
```

---

### Method 4.22 — AVWAP Handoff Continuation & Pinch-to-Handoff Sequence Setup

```
Layer: 4 (cross-ref L2 Method 2.9, L4 Method 4.21, L5 Method 5.7, L8 Methods 8.9–8.10)
Method name: AVWAP Handoff Momentum Continuation & Pinch-Then-Handoff Re-Entry Setup
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 6 ("Going Deeper: Entry and Exit with Uptrend/Downtrend Handoffs", "Handoffs in All Timeframes", "Combine the Handoff and Pinch", Charts 6.2, 6.4–6.7, pdf pp. 209–222)
What it claims to identify or do: Generates low-risk continuation entries and re-entries during accelerating trends by buying momentum bounces away from newly anchored Handoff AVWAPs (or shorting rejections off downtrend Handoffs).
Exact rule:
  1. UPTREND HANDOFF ENTRY (Charts 6.2, 6.5, 6.7, pdf pp. 210–211, 216–217, 219–221):
     - Context: Active uptrend with primary AVWAP_0 and >= 1 confirmed Handoff AVWAP_k (Method 2.9).
     - Pullback tests (or approaches) the newest active Handoff AVWAP_k (or falls back to prior layer AVWAP_{k-1} if Handoff_k breaks).
     - TRIGGER: Prefer Option B momentum confirmation — enter LONG ONLY AFTER price bounces away from the Handoff AVWAP and resumes upward momentum (odd-numbered green dots in Chart 6.2 pdf pp. 210–211; notice point 12 fails to bounce so NO entry triggers!).
     - INITIAL STOP: strictly BELOW the test pullback low ("prior even-numbered blue arrow", Chart 6.2 pdf p. 211).
  2. DOWNTREND HANDOFF ENTRY (Charts 6.4, 6.6, pdf pp. 214–218):
     - Context: Stage 4 downtrend with declining AVWAP_0 and >= 1 confirmed Handoff AVWAP_k.
     - Bounce rallies to/near the active Handoff AVWAP_k.
     - TRIGGER: Enter SHORT as price turns downward away from AVWAP_k (green dots 3, 5, 7, 9, 11 in Chart 6.4; red dot 3 in 2m Chart 6.6).
     - INITIAL STOP: strictly ABOVE the preceding rejection peak (lower-high); if price breaks above that peak, downtrend definition fails -> exit immediately (pdf p. 215).
  3. PINCH + HANDOFF RE-ENTRY SEQUENCE (Chart 6.7, pdf pp. 218–221):
     - After entering a Pinch breakout (Method 4.21) and getting stopped out on a trailing higher-low break, DO NOT buy blindly at deeper old AVWAPs while price is falling through them.
     - Wait until buyers establish a new higher-low and renewed strength -> anchor a fresh Handoff AVWAP and RE-ENTER (even if the re-entry price is nearly identical to the prior exit price, pdf p. 220).
  Exact momentum confirmation bar count/distance after Handoff test: inherits Option B (3–5 bars guideline, Method 5.7).
Timeframes it applies to: 1m, 2m, 5m, 15m, 30m, 65m, daily.
Inputs needed: 1m OHLCV, active Handoff AVWAP stack (Method 2.9), swing highs/lows.
Parameters the author leaves open: Exact bounce confirmation trigger (see Method 5.7), max number of successive Handoffs before trend exhaustion risk dominates (cross-ref Touch-Count Decay, Method 2.8).
How the author says to confirm it: Never enter merely on touch when no bounce develops (point 12 in Chart 6.2); require visible momentum away from the Handoff AVWAP so a clear preceding higher-low / lower-high stop anchor exists.
Author's claimed result, if any: Intraday 2m Chart 6.5 ($0.50/sh day-trade gain) and 30m Chart 6.7 (first leg +$7/+10%, avoided -$18 drawdown, re-entered at $94 with stop trailed to $111); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES 5m/15m trend days, compare standalone initial-VWAP pullback entries vs Handoff-layered continuation entries + disciplined stop-out-and-re-enter logic on total captured trend return and max intraday drawdown.
Conflicts: None with Books #1–#3.
```

---

### Method 4.23 — Multi-Day AVWAP (`2-Day` / `3-Day` AVWAP + Daily VWAP) Morning Continuation Setup (Ahead of Red-to-Green / Green-to-Red)

```
Layer: 4 (cross-ref L2 Method 2.7, L3 Method 3.23, L5 Method 5.7, L8 Method 8.10)
Method name: Multi-Day AVWAP (2-Day / 3-Day AVWAP + Daily VWAP) Morning Shakeout Continuation Setup
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 8 ("Multi-Day AVWAPs for Shorter-Term Traders", "Buy Red to Green?", "Day Three and Beyond", "Short Sales with Multi-Day AVWAPs", "Sell Green to Red?", Charts 8.1–8.7 & Footnote 1, pdf pp. 242–262)
What it claims to identify or do: Captures Day 2 (and Day 3–4) trend continuation right after morning opening profit-taking/shakeouts by entering when price holds the prior-day AVWAP and reclaims the new day's VWAP — systematically front-running "Red-to-Green" / "Green-to-Red" momentum traders with tighter stops.
Exact rule:
  DEFINITIONS (pdf pp. 246, 260 fn. 1):
  - AVWAP_2d(t) = cumulative 1m AVWAP anchored at 09:30 ET of Day 1 (e.g., at 10:00 ET on Day 2, it spans 390 + 30 = 420 minutes).
  - VWAP_today(t) = standard daily VWAP anchored at 09:30 ET of Day 2 (current day).
  - Similarly define AVWAP_3d(t) anchored at 09:30 ET of Day 1 on Day 3 (Charts 8.4 & 8.7).

  1. DAY-2 (AND DAY-3+) LONG SETUP — AHEAD OF "RED-TO-GREEN" (Charts 8.1–8.4, pdf pp. 243–252):
     - Day 1 Condition: Strong bullish momentum day — held above rising Day-1 VWAP and closed at or near the high of Day 1 (pdf pp. 243, 246).
     - Day 2 Morning Shakeout: Opens LOWER than Day-1 close ("red" on the day) due to profit-takers, early shorts, or market-maker bid-hunting.
     - Structural Hold: Price stabilizes and HOLDS ABOVE (or briefly tests with slight porosity and immediately recovers above, Chart 8.3) the rising AVWAP_2d from Day 1.
     - ENTRY TRIGGER (two variants):
       * Standard Early Trigger (Charts 8.1–8.2, pdf pp. 245, 248–250): BUY when price climbs back ABOVE VWAP_today AND VWAP_today flattens/turns rising while AVWAP_2d is rising (often occurs within minutes 3–5 of the open, ahead of the Day-1 close "Red-to-Green" level).
       * Safer Opening-Filter Trigger (Chart 8.3, pdf pp. 250–251): Wait the first 5–10 minutes after 09:30 ET to avoid early stop-runs, then BUY on a new intraday high above both VWAP_today and AVWAP_2d.
     - INITIAL STOP: strictly BELOW the morning low of Day 2 (if that low breaks, sellers took control from Day-1 start -> exit immediately, pdf p. 248).
  2. DAY-2 (AND DAY-3+) SHORT SETUP — AHEAD OF "GREEN-TO-RED" (Charts 8.5–8.7, pdf pp. 252–260):
     - Day 1 Condition: Sharp bearish trend day closing at or near the low of Day 1 below declining VWAP.
     - Day 2 Morning Pop: Opens HIGHER than Day-1 close ("green" on the day) due to bargain hunters, nervous short-covering, or market makers lifting bids to sell into strength.
     - Structural Hold: Rally stalls BELOW (or rejects off) the declining AVWAP_2d from Day 1 (or AVWAP_3d on Day 3, Chart 8.7).
     - ENTRY TRIGGER (three escalating options, Chart 8.6 pdf p. 258):
       * Option 1 (earliest): SHORT as price drops back BELOW VWAP_today;
       * Option 2 (dual confirmation): SHORT as price drops below BOTH VWAP_today AND AVWAP_2d (Charts 8.5, 8.7);
       * Option 3 (latest): SHORT as price crosses below Day-1 close ("Green-to-Red").
     - INITIAL STOP: strictly ABOVE the morning high of Day 2.
  Numeric cutoffs for "closed near Day-1 high/low" and max allowable morning undercut of AVWAP_2d: not specified by author.
  [Suggestion: define strong Day-1 close via IBS (Book #1 Method 3.2): Day-1 Long requires IBS >= 0.75 AND Day-1 return >= +0.75 * ATR_20d AND Close_1 > VWAP_1; Day-1 Short requires IBS <= 0.25 AND Day-1 return <= -0.75 * ATR_20d AND Close_1 < VWAP_1; Day-2 porosity undercut tolerance = 0.15 * ATR_15m.]
Timeframes it applies to: 1m and 2m (with 5m context) during the morning session (especially 09:30–10:30 ET) for day trades OR low-risk swing entries.
Inputs needed: 1m OHLCV (SPY / ES), Day-1/Day-2/Day-3 anchored VWAPs, prior day close (Red/Green reference).
Parameters the author leaves open: Exact Day-1 trend-strength cutoff, exact morning time window cutoff (after which the morning-shakeout thesis expires), and choice between 3–5m aggressive vs 5–10m delayed trigger.
How the author says to confirm it: Both VWAP_today and AVWAP_2d sloping in the trade direction at/right after entry (pdf p. 248); cover/sell partial position on quick intraday impulse and move stop to protect against turning into a loss (pdf pp. 256–257, 260).
Author's claimed result, if any: States he has seen this play out "thousands of times" (pdf p. 243); Chart 8.2 shows +11.9% intraday move, Chart 8.1 shows $0.40 better entry than Red-to-Green buyers; no statistical backtest (author's claim, unverified).
How it could be measured:
  - Directly testable on 2022 and 2023 SPY & ES 1m bars! Select all strong Day-1 trend days (top/bottom 25% daily return + IBS >= 0.75 / <= 0.25) where Day 2 opens counter-trend (Red after Green Day 1, or Green after Red Day 1).
  - Compare 3 entry triggers on identical morning-extreme stops: (a) Dual-VWAP reclaim (`VWAP_today` + holding `AVWAP_2d`), (b) 5–10m delayed reclaim, and (c) traditional Red-to-Green / Green-to-Red (prior close cross), measuring win rate, avg R, Sharpe, and EOD P&L.
Conflicts:
  - Complements Book #2 Method 4.14 (RTH Open "Trap-Up" Fade) with an exact dual-VWAP mechanism explaining WHY market makers shake down after bullish days / pop up after bearish days and giving a strictly computable entry/stop trigger rather than discretionary candle reading.
```

---

### Method 4.24 — AVWAP Gap Trading Playbook ("Chase the Gap or Wait for VWAP", Breakaway/Continuation/Exhaustion Gaps & Stage Filter)

```
Layer: 4 (cross-ref L0 Method 0.1, L2 Method 2.7, L3 Method 3.25, L5 Method 5.8, L8 Method 8.10)
Method name: AVWAP Gap Trading Suite (Wait-for-VWAP Opening Reclaim, Breakaway/Continuation Gap Retests & Gap Exclusions)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 2 (Charts 2.6–2.9, pdf pp. 110–112), Part II Ch. 4 (Chart 4.13, pdf pp. 180–182), Part II Ch. 9 ("AVWAP Gap Trading", Charts 9.1–9.13, pdf pp. 263–292)
What it claims to identify or do: Replaces risky opening-bell gap chasing (and counter-trend gap fading) with objective AVWAP reclaim/breakdown triggers across Common, Breakaway, and Continuation gaps, while filtering out Exhaustion, Stage 1/3, and ex-dividend gap traps.
Exact rule:
  GAP DEFINITION (pdf p. 264; Glossary pdf pp. 372–373):
  - Full Gap Up: Open_t > High_{t-1} (or Open_t > Close_{t-1} in Glossary); Gap Down: Open_t < Close_{t-1} (or Low_{t-1}).
  - Anchor AVWAP_gap strictly to the first 1m candle of the gap day (plus ES Overnight AVWAP on major SPY gap days, pdf p. 289).

  1. INTRADAY "CHASE THE GAP OR WAIT FOR VWAP" (Charts 2.6–2.9, 9.3–9.5, pdf pp. 110–112, 266–273):
     - NEVER buy a gap-up blindly on the open or short a gap-down blindly on the open (opening shakeouts/squeezes frequently stop out open-bell chasers).
     - BULLISH GAP-UP SETUP (Charts 2.6–2.7, 9.3, 9.5):
       * Price gaps up -> drops below opening Daily VWAP in early profit-taking shakeout -> stabilizes -> crosses BACK ABOVE Daily VWAP (e.g., before 10:00 ET, Chart 2.7).
       * Action: BUY on VWAP reclaim; initial stop strictly BELOW the intraday shakeout low ("low of the day").
       * Re-entry rule (Chart 9.5, pdf p. 272): if stopped out on a second quick dip and price reclaims VWAP again (~10 min later), RE-ENTER long with stop under the new day low.
     - BEARISH GAP-DOWN SETUP (Charts 2.8–2.9, 9.4):
       * Price gaps down -> bounces early (either failing below declining VWAP [Chart 2.9] OR briefly poking above VWAP/even turning positive [Chart 9.4]) -> breaks BACK BELOW Daily VWAP.
       * Action: SHORT on break below VWAP; initial stop strictly ABOVE the morning high ("high of the day").
  2. MULTI-DAY BREAKAWAY & CONTINUATION GAP RECLAIM (Charts 9.6–9.11, pdf pp. 273–285):
     - Breakaway Gap: emerges out of Stage 1 Accumulation or Stage 3 Distribution on heavy volume (often earnings/macro catalyst); usually does NOT fill — do NOT wait for gap fill (pdf pp. 273–275).
     - Continuation ("Measuring") Gap: occurs mid-trend in an established Stage 2 / Stage 4 trend; also frequently stays unfilled (pdf p. 280).
     - Multi-day entry trigger: after initial gap volatility/shakeout (which may dip below AVWAP_gap for hours or several days, Charts 9.7–9.11), enter LONG when price reclaims ABOVE AVWAP_gap and prints a higher-high (stop below pullback low), or SHORT when price breaks BACK BELOW AVWAP_gap after a post-gap bounce (stop above bounce high).
  3. MANDATORY STAGE & GAP-TYPE EXCLUSIONS (WHAT DOES NOT WORK):
     - Common Gaps in Stage 1 / Stage 3 (pdf p. 265): "For stocks stuck in Stage 1 Accumulation or Stage 3 Distribution, there is typically NO EDGE to trade a common gap." Trade common gaps ONLY in Stage 2 Uptrends or Stage 4 Downtrends!
     - Exhaustion Gaps (Charts 9.10–9.11, pdf pp. 281–285): gaps after a prolonged run that immediately reverse and close at the opposite extreme -> DO NOT trade against the primary trend; treat as Stage 1/3 transition warning.
     - Gap Fading (pdf pp. 289–290): author avoids blindly fading gaps against the primary trend (only buys gap-downs IN an existing Stage 2 uptrend once price reclaims VWAP!).
     - Ex-Dividend Gaps, ADRs & 24h Commodity ETFs (pdf pp. 286–289): EXCLUDE (Method 0.1).
  Numeric minimum gap size (%) and maximum time after open for intraday Wait-for-VWAP entry: not specified by author.
  [Suggestion: test gap filter |Open - PrevClose| >= 0.30% (or >= 0.35 * ATR_20d) on SPY/ES; restrict intraday Wait-for-VWAP entry window to 09:35–11:30 ET; classify Breakaway Gap when gap exits a >= 10-day consolidation range with first-30m volume >= 1.5x TOD median.]
Timeframes it applies to: 1m / 2m / 5m for opening "Wait for VWAP"; 15m / 65m / daily for Breakaway & Continuation gap AVWAP reclaims.
Inputs needed: 1m OHLCV (SPY + ES Globex overnight), Daily Stage/50-DMA regime, ex-dividend calendar, volume baseline.
Parameters the author leaves open: Min gap % threshold, intraday cutoff time, minimum shakeout depth below/above VWAP before qualifying as a valid reclaim, and exact label boundary between Common/Breakaway/Continuation/Exhaustion (author explicitly says "Don't focus on labels — use AVWAP from the gap objectively", pdf pp. 285–286).
How the author says to confirm it: Wait for actual cross back across Daily VWAP / Gap AVWAP + alignment with primary trend stage; check ES Overnight AVWAP on big SPY gap days (pdf p. 289).
Author's claimed result, if any: Author has used "Chase the Gap or Wait for VWAP" since 2005/2008 article (pdf pp. 27, 266); Chart 9.5 shows +6.7% day trade, Chart 9.6 shows +33% 15-month trend hold; no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES 1m data separately, isolate all RTH gap days (|gap| >= 0.30%, excluding ex-dividend days) and compare:
    (a) Buying/shorting the 09:30 open ("Chase the Gap"),
    (b) Fading the gap at 09:30, and
    (c) Shannon's "Wait for VWAP" reclaim/breakdown entry with day-extreme stop — stratified by Stage 2 / Stage 4 vs Stage 1 / Stage 3!
Conflicts:
  - Directly challenges classic "Fade the Gap / All Gaps Fill" rules (explicitly refuted for Breakaway & Continuation gaps, pdf pp. 274, 289–290).
  - Complements Book #3 Method 4.15 (Gap-Up Spring) and Method 5.6 (Gap-Liftoff stop at unchanged) by adding intraday VWAP shakeout timing rather than buying the raw opening bar.
```

---

### Method 4.25 — Structural Short Squeeze Setup (vs Knee-Jerk Squeeze Filter) & IPO Day-1 Minute-1/Minute-2 AVWAP Setup

```
Layer: 4 (cross-ref L2 Method 2.7, L3 Methods 3.25–3.26, L5 Method 5.8)
Method name: Structural Short Squeeze AVWAP Reclaim Setup (Plus Single-Stock IPO Minute-1/Minute-2 AVWAP Note)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 10 ("Two Types of Short Squeezes", "Structural Short Squeeze", Charts 10.6–10.9, pdf pp. 302–313), Part II Ch. 11 ("IPO Trades with the AVWAP", Charts 11.2–11.10, pdf pp. 314–330)
What it claims to identify or do: Distinguishes durable trend-aligned Structural Short Squeezes (double demand from longs + trapped shorts) from failing Stage 4 Knee-Jerk rallies, and notes exact Minute-1/Minute-2 AVWAP structure for newly listed equities.
Exact rule:
  1. STRUCTURAL SHORT SQUEEZE — FOUR MANDATORY CRITERIA (Part II Ch. 10, pdf pp. 307–311):
     - Criterion 1 (Trend): Daily Stage 2 Uptrend — AT A MINIMUM, price must be ABOVE a rising 50-DMA (stocks at/near all-time highs are best because zero overhead trapped-long supply exists).
     - Criterion 2 (No Easy Hedges): Absence of liquid short-hedging vehicles (options, convertibles, warrants, alternate share classes) increases short vulnerability.
     - Criterion 3 (Crowded Shorts): High Short Interest Ratio — SIR >= 5.0 (Days to Cover, Method 3.26).
     - Criterion 4 (AVWAP Pain-Point Trigger): Anchor AVWAP from the short-interest buildup origin or prior swing peak (Chart 10.8–10.9). Enter LONG ONLY when price crosses/holds ABOVE that AVWAP pain point (putting average short underwater) and breaks higher; place stop below most recent higher-low.
  2. KNEE-JERK SHORT SQUEEZE EXCLUSION (WHAT DOES NOT WORK, Chart 10.7, pdf pp. 306–307):
     - High SIR in a Stage 4 Downtrend (below declining 50-DMA) produces only brief, failing "knee-jerk" bounces where profitable shorts pile back in -> DO NOT buy Stage 4 short-squeeze bounces.
  3. IPO AVWAP SETUP NOTE (Single-Stock Equities Only, Part II Ch. 11, Charts 11.2–11.10, pdf pp. 317–329):
     - On IPO Day 1 (1m chart): anchor BOTH Minute-1 AVWAP (first opening print) AND Minute-2 AVWAP (excludes massive opening-print volume distortion that causes Minute-1 AVWAP to lag far below price in hot IPOs, Chart 11.2 pdf pp. 317–319). Buy momentum bounces off Minute-2 AVWAP with stop below pullback low.
     - From Day 2 through Years 1–4: drop Minute-2 anchor and trade solely off the single IPO Minute-1/Day-1 AVWAP (reclaims, pullbacks, Day-2 morning setup, and breakdown shorts below IPO AVWAP, Charts 11.3–11.10).
Timeframes it applies to: Daily + 30m/65m (Structural Short Squeeze); 1m -> 5m -> 10m -> 195m -> daily/weekly (IPO).
Inputs needed: Individual equity OHLCV, FINRA short interest + 10d ADV (Method 3.26), 50-DMA. (NOT directly applicable to SPY/ES/SPX trading — SPY fails Criterion #2 due to ultra-liquid SPX/SPY options and has no IPO day; logged for completeness and potential future single-stock / megacap extensions.)
Parameters the author leaves open: Max distance from all-time high, exact breakout/reclaim confirmation bar rule.
How the author says to confirm it: Strict adherence to all 4 criteria; never buy a high-SIR stock below a declining 50-DMA.
Author's claimed result, if any: Single-stock examples (Charts 10.8–10.9, Google 2004 IPO Chart 11.10); no statistical backtest (author's claim, unverified).
How it could be measured:
  - Skip for SPY/ES/SPX backtests; if ever applied to single-stock equity universe, test 2022–2023 Stage-2 + SIR>=5 + AVWAP-reclaim longs vs Stage-4 high-SIR bounces.
Conflicts: None with Books #1–#3.
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 4.26 — Volume-Confirmed Classical Pattern Breakouts & Pullback Flags/Pennants (Exact Volume Thresholds)

```
Layer: 4 (cross-ref L2 Method 2.10, L3 Methods 3.28–3.29)
Method name: Volume-Confirmed Classical Chart Patterns (Channels, Triangles, Cup & Handle, Rounding/H&S/Diamond & Flags/Pennants)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 8 ("Volume in Patterns", Figs. 8.1–8.14, pp. 93–111 [pdf pp. 112–130])
What it claims to identify or do: Filters classical consolidation, reversal, and continuation patterns with exact quantitative volume expansion/contraction thresholds to separate genuine institutional breakouts from false breaks.
Exact rule:
  1. HORIZONTAL / PARALLEL CHANNEL BREAKOUT (pp. 94–96, Figs. 8.1–8.2):
     - Price oscillates between parallel support and resistance ("coil"); longer coil duration -> more explosive break.
     - TRIGGER: Decisive price break outside channel + breakout bar volume **>= 150% of average volume during the trading range** (p. 95).
     - Second-chance pullback entry: low-volume drift back to broken resistance (now support) or broken support (now resistance) (pp. 95–96).
  2. SYMMETRICAL TRIANGLE BREAKOUT (Falling Resistance + Rising Support, pp. 96–97, Fig. 8.3):
     - Volume must steadily contract as swings narrow toward apex.
     - TRIGGER: Clear break of either trendline BEFORE apex + volume surge **>= 200% of recent low volume levels** (the closer to the apex, the larger the required volume surge, p. 96).
  3. ASCENDING & DESCENDING TRIANGLE BREAKOUTS (pp. 99–101, Fig. 8.5):
     - Volume contracts toward apex.
     - Ascending Triangle (Horizontal Resistance + Rising Support): upside break with volume **> 150% of normal volume** (p. 99).
     - Descending Triangle (Horizontal Support + Falling Resistance): downside break with volume **>= 140% of previous trading-range volume** (p. 101).
  4. CUP & HANDLE BREAKOUT (pp. 104–105, Fig. 8.9):
     - Forms in sideways/uptrend (or in downtrend only after > 30% prior rally, p. 104); shallow saucer cup (low-vol bottom, heavier-vol right ascent) + sideways/slightly down low-vol handle.
     - TRIGGER: Break above prior left-lip resistance with volume **>= 150% of typical volume** — HARD VETO: "If the stock breaks through without heavy volume, the pattern is NULL AND VOID" (p. 105).
  5. REVERSAL FORMATIONS (pp. 97–98, 101–107, Figs. 8.4, 8.6–8.8, 8.10–8.11):
     - Broadening Pattern (Rising Resistance + Falling Support): steadily growing volume as swings widen (mature/distribution volatility warning, pp. 97–98).
     - Rounding Bottom / Top: bowl-shaped price + bowl-shaped volume (volume dies at bottom/top, expands on turn, pp. 101–103).
     - Diamond Top (Broadening morphing into Symmetrical Triangle): short on heavy-volume breakdown of lower right trendline (pp. 103–104).
     - Head & Shoulders Top: heavy vol on Left Shoulder, LIGHTER vol on Head peak (climax divergence), expanding vol on decline off Head & Right Shoulder + heavy vol on Neckline break (pp. 105–107). Inverted H&S: volume declines on descents, expands on advances & neckline breakout.
  6. BULL & BEAR FLAGS / PENNANTS — CONTINUATION SUBPLOTS (pp. 108–111, Figs. 8.12–8.14):
     - Occurs inside an established intermediate/long-term trend.
     - HARD VOLUME CEILING: Volume at the START of the flag/pennant countertrend MUST be **< 115% of 50-day average volume**, AND volume must steadily FADE as the flag/pennant unfolds (p. 109).
     - INVALIDATION (p. 110): If volume expands during the flag OR price violates primary support/resistance, it is NOT a flag -> abort!
     - TRIGGER: Break back in primary trend direction on expanding volume.
Timeframes it applies to: Daily/multi-week primary patterns (Ch. 8); intraday 5m/15m/1h flags, channels, and triangles using TOD-normalized volume ratios (`150%`, `200%`, `140%`, `< 115%`).
Inputs needed: OHLCV, Layer 1/2 trendlines & range boundaries, 50-bar / range-average TOD volume baseline.
Parameters the author leaves open: Exact bar-length bounds for patterns, exact "decisive break" clearance distance, stop placement (pair with L8 Method 8.12 `AVSL` or structural pivot stops).
How the author says to confirm it: Volume expansion thresholds (`>= 140% / 150% / 200%`) on breakouts and volume contraction (`< 115%` and falling) inside flags/triangles are MANDATORY; breaks without volume are voided (p. 105).
Author's claimed result, if any: Cites Thomas Bulkowski (*Trading Classical Patterns*) historical S&P 500 outperformance & failure rates to reach +10% target: Symm. Triangle up +25% (15% fail) / down +16% (24% fail); Ascending +21% (17% fail); Descending short +16% (27% fail); Diamond Top short +24% (10% fail); H&S short +19% (18% fail); Inv H&S +25% (10% fail) (pp. 97–106 — external claims, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily), test Dormeier's exact numeric volume cutoffs (`>= 1.5x` on horizontal range breaks, `>= 2.0x` on converging triangle breaks, `< 1.15x` fading on pullback flags) vs unfiltered breakouts/flags on win rate, avg R, and false-breakout rate.
Conflicts:
  - Supplies the EXACT missing numeric volume cutoffs (`140%`, `150%`, `200%`, `< 115%`) that Book #2 (Coulling Method 4.11/4.13) left unspecified ("high" / "declining")!
  - Note contrast with Book #5 (Shannon Method 4.20) and Book #3 (Weis Method 4.18): Shannon warns raw breakouts after extended runs often fail; Dormeier agrees flags/coils should be tight with fading volume before high-volume breakout.
```

---

### Method 4.27 — Trending-Market `VPCI` Crossover Setup & `VPCI` Lower-Bollinger-Band V-Bottom Capitulation Setup

```
Layer: 4 (cross-ref L1 trend regime, L3 Method 3.36 VPCI, L8 Methods 8.12–8.13)
Method name: ADX + MACD + VPCI Trend-Confirmation Setup & VPCI Bollinger-Band V-Bottom Reversal Setup
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 17 ("Using VPCI", "The Study", "Other Applications: Comparing VPCI to OBV", Tables 17.3–17.4, Figs. 17.2–17.6 & 17.16–17.18, pp. 186–203 [pdf pp. 205–222])
What it claims to identify or do: Translates VPCI into two complete, directly computable SPY trading systems: (a) a low-drawdown trend-continuation setup gated by ADX + MACD + VPCI momentum, and (b) a selling-climax V-bottom capitulation setup.
Exact rule:
  1. SETUP A — TRENDING-MARKET VPCI CROSSOVER (Direct SPY System, pp. 199–203, Fig. 17.16, Tables 17.3–17.4):
     - Gate 1 (Trending Market Filter): 7-period Average Directional Index `ADX(7)` confirms trending regime (exact numeric ADX threshold used in TradeStation screenshot Fig. 17.16 is not printed in prose; [Suggestion: test `ADX(7) >= 20` and `>= 25`, OR substitute our frozen Layer 1 Confirmed Trend regime!]).
     - Gate 2 (Trend Direction Filter): Traditional `MACD(12, 26, 9)` confirms trend direction (`MACD > Signal` or `MACD > 0` for longs; inverse for shorts).
     - ENTRY TRIGGER (Long): `VPCI` crosses ABOVE `VPCIs` (smoothed `VWMA(VPCI, s)`), confirming fresh volume-price acceleration inside the trend.
     - EXIT TRIGGER (Long): `VPCI` crosses BELOW `VPCIs` (p. 200 — or pair with Layer 8 `AVSL` trailing stop, Method 8.12).
     - Note on Short-Term MA Crossover Variant (pp. 194–195): If gating a faster `5/20 SMA` crossover with `VPCI(5, 20)`, Dormeier notes `VPCI` often LEADS price so he used a 10-day lookback window on `VPCI` / 5-day lookback on `VPCIs` to catch prior confirmation ahead of the lagging MA cross.
  2. SETUP B — VPCI BOLLINGER-BAND "V-BOTTOM" CAPITULATION REVERSAL (pp. 186–189, Figs. 17.2–17.6):
     - Compute Bollinger Bands around `VPCI` (e.g., 25-bar MA +/- 2 SD of `VPCI`, Fig. 17.3 SPY chart).
     - TRIGGER: During a sharp panic sell-off, `VPCI` drops strictly BELOW its Lower Bollinger Band, then reverses upward and closes BACK ABOVE the Lower Bollinger Band (forming a sharp "V" shape).
     - Confirmation (Fig. 17.4, p. 188 & Fig. 17.11, p. 193): "Double confirmation" occurs when `VPCI` subsequently crosses ABOVE `VPCIs` (and/or reclaims zero line) as price confirms a turn.
Timeframes it applies to: Daily SPY (author's exact test, Feb 1993–2006); directly testable on 15m, 1h, and daily SPY/ES in 2022 and 2023.
Inputs needed: OHLCV (SPY / ES), `ADX(7)`, `MACD(12,26,9)`, `VPCI` / `VPCIs` (Method 3.36), Bollinger Bands on `VPCI`.
Parameters the author leaves open: Exact `ADX(7)` minimum cutoff, exact `(s, l)` VPCI pair in the SPY test (likely `5/20` or `5/28` as in Fig. 17.3), exact VPCI Bollinger Band SD multiplier (2.0 standard), and short-side symmetry for Setup A (SPY test was long-only).
How the author says to confirm it: NEVER deploy Setup A in flat/non-trending regimes (requires ADX / trending state); wait for clear price trend confirmation if VPCI fires in choppy price action (pp. 192–193, 199).
Author's claimed result, if any:
  - Setup A on **SPY (1993–2006, non-optimized, long-only, no dividends)**: `+8.11%/yr`, `35.63%` time invested, `7.42%` annual std dev (vs `17.75%` B&H), 5-yr Sharpe `0.74`, `65.15%` profitable trades, Profit Factor `2.47`, worst calendar year `-2.71%` (vs `-22.81%` B&H) (Tables 17.3–17.4, pp. 202–203 — author's claim, unverified).
  - Setup B (VPCI V-Bottom): marked every major S&P 500 intermediate bottom 2002–2009 (p. 188 — author's claim, unverified).
How it could be measured:
  - Directly replicate Setup A (both long-only and symmetric long/short) and Setup B on **2022** (bearish) and **2023** (bullish) SPY & ES separately on `15m`, `1h`, and `daily` bars, comparing against `MACD` alone and `OBV` (replicating Table 17.3 out-of-sample!).
Conflicts:
  - Setup B (VPCI V-Bottom buying into panic washouts) is an explicit contrarian capitulation exception that contrasts with Book #5 (Shannon's strict anti-contrarian rule against buying Stage 4 declines). Test Setup B separately in 2022 bear market vs 2023 bull market!
```

---

### Method 4.28 — Volume-Weighted Crossover Systems (`5/20 VWMA`, `12/26/9 TTI`) & `MFI ++` Intraday Futures Continuation

```
Layer: 4 (cross-ref L3 Methods 3.32 & 3.35, L8 Method 8.12)
Method name: VWMA (5/20) Crossover, TTI (12/26/9) Adaptive Thrust Crossover & MFI Green (++) Intraday Continuation
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 13 ("Market Facilitation Index", p. 142 [pdf p. 161]), Ch. 16 ("Volume-Weighted Moving Averages", "Trend Thrust Indicator", pp. 162–181 [pdf pp. 181–200])
What it claims to identify or do: Generates complete mechanical long/short trend entries and flips using volume-weighted moving average crosses, volume-squared adaptive MACD crosses, or intraday MFI `Green (++)` range-volume thrusts.
Exact rule:
  1. 5/20 VWMA CROSSOVER SYSTEM (Ch. 16, pp. 162–168):
     - LONG when `VWMA(C, 5)` crosses ABOVE `VWMA(C, 20)`.
     - SHORT (or exit long) when `VWMA(C, 5)` crosses BELOW `VWMA(C, 20)`.
     - Best domain (p. 168): high-volume and high-volatility markets (avoid low-volume large caps).
  2. 12/26/9 TTI ADAPTIVE CROSSOVER SYSTEM (Ch. 16, pp. 171–181):
     - Compute `Buff_Spread(12, 26)` and `Adaptive_Signal(9)` (Method 3.35).
     - LONG when `Buff_Spread` crosses ABOVE `Adaptive_Signal`.
     - SHORT when `Buff_Spread` crosses BELOW `Adaptive_Signal`.
     - Advantage: when volume confirms trend, the adaptive signal widens to stay in the trend; when volume fades, the signal tightens to exit/reverse early.
  3. INTRADAY MFI GREEN (++) CONTINUATION (Ch. 13, p. 142, citing Charley F. Wright on 30m S&P 500 Futures):
     - Detect an intraday `MFI Green (++)` bar (`MFI_t > MFI_{t-1}` AND `Volume_t > Volume_{t-1}`, Method 3.32) on 30m (or 15m/5m) bars.
     - Enter in the bar's directional thrust (break above Green-bar high for longs / below Green-bar low for shorts — exact stop/entry offset from Wright's article is not printed in Dormeier; [Suggestion: buy-stop 1 tick above Green-bar high if Close > Midpoint, sell-stop 1 tick below Green-bar low if Close < Midpoint, stop at opposite end of Green bar]).
Timeframes it applies to: Daily (`5/20 VWMA`, `12/26/9 TTI`); Intraday `5m / 15m / 30m / 1h` (all three systems, with TOD volume normalization for intraday MFI).
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Exact stop-loss overlay for `5/20 VWMA` and `TTI` (author tested always-in reversals without commissions to isolate indicator edge, recommending pairing with Layer 8 `AVSL` or Layer 4 regime filters in live trading); exact stop/exit rules for Wright's MFI `++` models.
How the author says to confirm it: Author explicitly warns (pp. 163, 167) that standalone `5/20 VWMA` only beat `SMA` on 58.3% of individual stocks and needs complementary confirmation (such as `VPCI`, Method 4.27, or `MPS` quadrant filtering, Method 4.29).
Author's claimed result, if any: `TTI` achieved `51.61%` win rate vs `34.67%` `MACD` across 60 stocks (100% win-rate beat, pp. 178–179); Wright's 30m S&P 500 Futures MFI `++` posted `312%–407%` and PF `1.49–2.12` (1986–1988, p. 142) (author's/cited claims, unverified).
How it could be measured:
  - Benchmark all three systems on 2022 and 2023 SPY & ES separately (after realistic spread/slippage), comparing always-in flips vs Layer 1 trend-gated + `AVSL`-stopped execution.
Conflicts:
  - Always-in crossover flips suffer heavy whipsaw in sideways/choppy regimes (confirmed by Book #1 Method 5.3 hysteresis & Method 8.2 fast-line flat buffer, and Book #5 Method 3.23 flat-AVWAP chop avoidance) -> ALWAYS gate crossover setups with Layer 1 trend state or Layer 3 ADX/VPCI filters!
```

---

### Method 4.29 — 5-Step Top-Down Market Positioning System (`MPS`): Breadth `MPS`, Persistent `VW-MACD` Sector Leadership & `VPCI × TTI` Extreme-Quadrant Rotation

```
Layer: 4 (cross-ref L3 Methods 3.35–3.37, L6 Method 6.7, L8 Method 8.13)
Method name: 5-Step Volume-Dictated Market Positioning System (Breadth MPS, VW-MACD Sector Persistence & VPCI-vs-TTI Quadrant Map)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 21 ("Putting It All Together: Volume-Dictated Strategies", Figs. 21.1–21.15, pp. 259–280 [pdf pp. 278–299])
What it claims to identify or do: Integrates broad-market trend, constituent VPCI sustainability, 2D price/volume breadth coordinates, persistent sector volume-momentum, and 2D VPCI-vs-TTI extreme-quadrant trajectories into a unified regime & selection strategy — explicitly showing that middle "equilibrium" zones underperform extremes.
Exact rule:
  FIVE-STEP TOP-DOWN WORKFLOW (pp. 260–280):
  1. Step 1 (Primary Broad-Market Trend): Identify secular/primary trend of S&P 500 / SPY (up, down, sideways).
  2. Step 2 (Trend Sustainability — Constituent VPCI Index, pp. 261–262): Confirm broad trend using the aggregate Constituent `VPCI Index` (Method 3.36).
  3. Step 3 (Broad-Market Breadth MPS, pp. 262–264, Fig. 21.2):
     - Plot market on a 2D map: X-axis = Advance-Decline Line (left = bullish A-D, right = bearish A-D); Y-axis = Cap-Weighted Up/Down Volume Line (up = bullish CWV, down = bearish CWV).
     - Optimal bullish state = Upper-Left quadrant (strong price breadth + strong volume breadth) AND trajectory moving NORTHWEST; worst bearish state = Lower-Right quadrant moving SOUTHEAST.
  4. Step 4 (Sector Leadership & Persistence, pp. 264–268, Figs. 21.3–21.6):
     - Rank sectors/ETFs by relative `VW-MACD` momentum versus S&P 500, THEN rank top-quartile sectors by **persistence** (longest continuous time spent in the top quartile ranks #1).
     - Watch animated 10-day momentum "tails": an inverted U-shaped tail above the 90th percentile signals fading momentum reverting toward the median (p. 266).
  5. Step 5 (Cross-Sectional / Asset MPS: `VPCI` Percentile [Y-axis] vs `TTI` Percentile [X-axis], pp. 269–280, Figs. 21.7–21.15):
     - Four Quadrants:
       * Upper-Left ("Hope / Strong Uptrend + Bullish Vol"): High TTI + High VPCI -> BEST long quadrant!
       * Lower-Left ("Greed / Uptrend + Bearish Vol"): High TTI + Low VPCI -> WORST/vulnerable overbought trap (especially if TTI starts sliding right)!
       * Lower-Right ("Panic / Downtrend + Bearish Vol"): Low TTI + Low VPCI -> Deep washout / V-bottom rebound zone ONLY when BOTH TTI and VPCI turn up together (p. 275).
       * Upper-Right ("Fear / Downtrend + Bullish Vol"): Low TTI + High VPCI -> Strong accumulation reversal once TTI crosses over into uptrend (`+5.11%` to `+8.91%`, pp. 276–277).
     - EXPLICIT ENTRY / EXIT PERCENTILE RULES (pp. 271, 277–280):
       * Enter on extreme edges: **Top 10% highest VPCI** (held until dropping below **50th percentile** median) outperformed all other single edges (`+10.41%` vs S&P `-2.04%` in Jan–Apr 2010 test, p. 271).
       * Best compound strategy (pp. 277, 280): Enter Upper-Left extreme (Top 10% TTI + Top 10% VPCI) and hold until losing BOTH trend & volume (crossing into Lower-Right) -> `+11.43%` avg return!
       * **EQUILIBRIUM AVOIDANCE RULE (pp. 277–279, Fig. 21.14):** Assets residing inside the middle "equilibrium box" (**VPCI percentile in `[30, 70]` AND TTI percentile in `[30, 70]`**) underperformed all extreme corners (`+1.01%`) -> treat equilibrium zone with caution / avoid!
       * **DIRECTION TRUMPS LOCATION (pp. 279–280):** Northwest trajectory (rising TTI + rising VPCI) dramatically outperforms Southeast trajectory (falling TTI + falling VPCI).
Timeframes it applies to: Weekly/daily cross-sectional portfolio rotation (author's S&P 500 test); **for our intraday SPY/ES bot**, Steps 1–3 (`Breadth MPS` using our Layer 0 megacaps + QQQ/IWM/DIA) and Step 5 (rolling time-series percentile of SPY's own `VPCI` & `TTI` avoiding the `[30, 70]` equilibrium box!) translate directly into a clean intraday/swing regime & setup gate!
Inputs needed: SPY + S&P 500 megacaps / QQQ / IWM / DIA 1m & daily OHLCV, `VPCI`, `TTI`, `VW-MACD`, Cap-Weighted Up/Down Volume.
Parameters the author leaves open: Exact rolling window for percentile ranking (`252`-day A-D cited on p. 262; weekly bars used in Step 5 test), exact exit threshold for "significantly out of the zone" (50th percentile median used in text).
How the author says to confirm it: Require BOTH volume (`VPCI`) and trend (`TTI`) direction moving Northwest together; avoid buying Lower-Left (high trend + weak volume) and avoid trading the `[30, 70]` equilibrium center.
Author's claimed result, if any: S&P 500 weekly test (Jan 1 – Apr 30, 2010 — **very short 4-month sample!**, S&P `-2.04%`): Top-10% VPCI `+10.41%`, Upper-Left -> Lower-Right `+11.43%`, Upper-Right -> Lower-Right `+8.91%`, Lower-Right V-turn `+4.54%`, Center `[30,70]` equilibrium `+1.01%`, Lower-Left losing trend `-0.56%` (pp. 271–279 — short-sample author claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY + Layer 0 megacaps separately:
    1. Build the intraday/daily **Breadth MPS** (Megacap A-D vs Cap-Weighted Up/Down Volume) and test SPY forward returns in Upper-Left (NW) vs Lower-Right (SE) vs out-of-sync quadrants.
    2. Compute rolling time-series percentiles of SPY `VPCI` and `TTI` and test whether avoiding the `[30, 70]` equilibrium box and trading only Northwest/Southeast extreme quadrants improves Sharpe!
Conflicts:
  - Equilibrium avoidance (`[30, 70]` middle box = low edge) aligns closely with Book #5 (Shannon's flat-AVWAP neutral chop avoidance) and Book #1 Method 5.3 (hysteresis deadband).
```


---

### Method 4.30 — Overnight vs Intraday Variance Premium & Weekend/Holiday Non-Trading Option Decay Setup

```
Layer: 4 (cross-ref L0 Method 0.1, L3 Method 3.39, L5 Methods 5.9–5.10, L7 Method 7.5)
Method name: Overnight Variance Premium & Weekend/Holiday Non-Trading Option Decay
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 5 ("Finding Trades with Positive Expected Value — Confidence Level 2: The Overnight Effect & The Weekend Effect", pdf pp. 95–99 / ebook pp. 94–98, citing Muravyev & Ni 2018 and Jones & Shemesh 2017)
What it claims to identify or do: Exploits the empirical sign flip between overnight/weekend option returns (strongly negative, where 100% of S&P 500 variance premium accrues) and regular-trading-hours intraday option returns (positive on average), proving that short-dated option sellers should hold across overnight/weekend intervals rather than selling purely intraday 0DTE options.
Exact rule:
  1. OVERNIGHT VARIANCE PREMIUM HARVEST (Ch. 5, pdf pp. 95–96 / ebook pp. 94–95, citing Muravyev & Ni 2018):
     - Empirical Structural Fact: On S&P 500 options, delta-hedged daily return averages -0.7%/day total, decomposing into:
       * OVERNIGHT (close-to-open): -1.0% per overnight (annualized realized volatility ~10.4%).
       * INTRADAY (open-to-close): +0.3% per trading day (annualized realized volatility ~15.9%).
     - Actionable Setup Rule:
       * DO NOT sell short-dated (e.g., 0DTE) options at the morning open expecting variance-premium decay during RTH — intraday variance premium is structurally NEGATIVE for sellers (buyers earn +0.3%/day delta-hedged).
       * INSTEAD, initiate short-volatility positions (delta-hedged straddles/strangles or defined-risk short spreads, Methods 5.9–5.10) near the afternoon close (e.g., 15:45–15:59 ET) on short-dated expirations to harvest overnight decay, and close/flatten or flip bias after the next morning open — OR, for multi-day short-vol trades, time entry right before close and exit after open to maximize overnight-to-intraday exposure ratio.
     - Regime Gate (from Method 3.39): Restrict short-vol deployment to VIX in [13, 24.15] and VIX futures contango (Basis_t > 0); exclude FOMC/CPI/NFP overnight releases unless explicitly trading event vol (Method 4.31).
  2. WEEKEND & 3-DAY HOLIDAY NON-TRADING DECAY SETUP (Ch. 5, pdf pp. 97–99 / ebook pp. 96–98, citing Jones & Shemesh 2017):
     - Empirical Structural Fact: Across equity options, option returns average -0.62% over weekends vs +0.18%/day on regular trading days, with even stronger negative returns over 3-day holiday weekends (attributable to calendar-time vs trading-time theta mispricing in option pricing models).
     - Actionable Setup Rule:
       * Sell short-dated options (e.g., Monday/next-week expirations on SPY/SPX) late Friday afternoon (especially ahead of 3-day US market holiday weekends) and cover/exit Monday morning after opening spreads normalize.
       * Conversely, avoid holding LONG short-dated options passively across weekends/holidays unless explicitly justified by a known catalyst.
Timeframes it applies to: Close-to-open overnight windows (15:45–16:00 ET to 09:30–09:45 ET next day) and Friday-close to Monday-open (or 3-day holiday) windows on SPY / SPX / ES options.
Inputs needed: SPY/SPX option bid/ask quotes near close (15:45–16:00 ET) and open (09:30–09:45 ET), underlying SPY/ES price for delta hedging (or defined-risk wing strikes), VIX & VX1 term-structure regime, US market holiday & macro-event calendar.
Parameters the author leaves open: Exact entry minute before 16:00 ET close and exit minute after 09:30 ET open; exact DTE (1DTE vs 2–5 DTE); delta-hedged vs unhedged defined-risk spread; overnight gap risk cap. [Suggestion: benchmark 1DTE (sell 15:50 ET Day T-1, exit 09:45 ET Day T) vs 0DTE intraday (sell 09:45 ET, exit 15:50 ET) vs Friday-to-Monday 3DTE/4DTE on 2022 and 2023 SPY/SPX options separately, strictly net of realistic bid-ask spreads!]
How the author says to confirm it: Confirm positive VIX contango and absence of extreme backwardation/macro-shock event risk (Method 3.39), and verify expected overnight decay exceeds round-trip bid-ask transaction costs (Method 7.6).
Author's claimed result, if any: S&P 500 delta-hedged option returns average -1.0% overnight vs +0.3% intraday (Muravyev & Ni 2018); equity option returns average -0.62% over weekends vs +0.18%/day on trading days, strengthening over 3-day holiday weekends (Jones & Shemesh 2017) (author's claim, unverified; note Sinclair explicitly warns transaction costs on frequent overnight flipping can be prohibitive unless captured structurally or via longer holds timed at close/open).
How it could be measured:
  - Split 2022 and 2023 SPY/SPX 1DTE/weekly ATM straddles and defined-risk iron flies into (a) pure RTH intraday (09:40–15:55 ET), (b) pure overnight (15:55–09:40 ET), and (c) Friday-close to Monday-open; measure gross and bid-ask-net Sharpe, win rate, skewness, and worst overnight gap.
Conflicts:
  - CRITICAL STRUCTURAL FINDING FOR THIS PROJECT: Directly explains why pure intraday 0DTE option selling struggles on SPY/SPX (intraday delta-hedged option return is +0.3%/day POSITIVE to buyers!) and provides an actionable alternative: either BUY intraday optionality when directional edge exists OR SELL across overnight/weekend intervals with capped wings.
  - Conflicts with generic short-vol rules (Book #1 Method 4.8) that treat calendar days uniformly without separating overnight vs RTH variance premia.
```

---

### Method 4.31 — FOMC Pre-Announcement Equity Drift (`T-2d` to `14:00 ET`) + Post-Announcement Vol Collapse (`14:00–14:45 ET`) & Macro-News Vol Crush

```
Layer: 4 (cross-ref L0 Method 0.1, L4 Method 4.9, L7 Method 7.6)
Method name: FOMC Two-Leg Play (Pre-FOMC Equity Drift + 45-Minute Post-FOMC Volatility Collapse) & Macro Vol Crush
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 5 ("Confidence Level 2: Federal Open Market Committee Announcements", pdf pp. 96–97 / ebook pp. 95–96) & Appendix 3 (pdf p. 231 / ebook p. 230), citing Lucca & Moench (2011), Fernandez-Perez et al. (2017), Chen & Clements (2007), Ederington & Lee (1996)
What it claims to identify or do: Captures two coupled institutional flows around scheduled FOMC meetings (pre-announcement equity drift and immediate 45-minute post-announcement volatility collapse) plus analogous post-release IV crushes after CPI, PPI, and Non-Farm Payrolls (NFP).
Exact rule:
  1. LEG 1 — PRE-FOMC EQUITY DRIFT (Ch. 5, pdf p. 97 / ebook p. 96, citing Lucca & Moench 2011):
     - Entry: Go LONG S&P 500 futures (ES/MES) or SPY 2 trading days prior to the scheduled FOMC rate announcement (author also notes Lucca & Moench documented the sharpest drift in the 24 hours immediately preceding 14:00 ET).
     - Exit: Close the long equity/futures leg immediately BEFORE the 14:00 ET FOMC release (to avoid binary directional announcement risk).
  2. LEG 2 — POST-FOMC 45-MINUTE VOLATILITY COLLAPSE (Ch. 5, pdf p. 97 / ebook p. 96; Appendix 3, pdf p. 231 / ebook p. 230, citing Fernandez-Perez et al. 2017):
     - Pre-release microstructure (Appendix 3, p. 230): VIX futures tend to rally in the 15 minutes immediately BEFORE 14:00 ET -> seller can work passive offers near the top of book going into 14:00 ET (Method 7.6).
     - Entry: SHORT front-month VIX futures (or short delta-hedged short-dated SPX/SPY straddle/iron fly) right at/just prior to the 14:00 ET announcement release.
     - Exit: Cover the short-vol / short-VIX-futures leg **45 minutes after** the announcement (14:45 ET) — author notes passive bid execution can be used on the cover as VIX futures trend lower after release.
  3. ANALOGOUS MACRO-EVENT VOL CRUSH (Ch. 5, pdf p. 97 / ebook p. 96):
     - Apply the post-release IV-collapse thesis selectively around scheduled CPI, PPI, and Non-Farm Payroll (NFP) releases (8:30 ET) when pre-release implied move exceeds historical realized post-release move. Exact entry/exit minutes for CPI/PPI/NFP: not specified by author. [Suggestion: test short 1DTE/0DTE SPX/ES vol entered 15–30m pre-release or immediately post-spike and covered 45–60m post-release, strictly separating 2022 inflation-shock CPI days from 2023!]
Timeframes it applies to: Event-driven around 8 scheduled FOMC meetings/year (T-2d to 14:00 ET and 14:00–14:45 ET) plus monthly NFP/CPI/PPI releases.
Inputs needed: Scheduled FOMC/CPI/PPI/NFP calendar (exact timestamps), ES/MES/SPY 1m OHLCV, VIX & VX1 1m quotes, short-dated SPY/SPX option chain.
Parameters the author leaves open: Exact entry time on T-2d (open vs close vs T-24h); exact stop-loss/wing cap on the 14:00–14:45 ET short-vol leg during Powell press conferences (14:30 ET); CPI/PPI/NFP exact entry/exit timing. [Suggestion: on 2022–2023 FOMC days, explicitly separate 14:00–14:30 ET (statement release) from 14:30–15:15 ET (Chair press conference, which caused violent 2022–2023 reversals!).]
How the author says to confirm it: Calendar-triggered structural risk-resolution event; no discretionary chart filter required, though pre-release VIX spike in the prior 15 minutes confirms heightened fear premium.
Author's claimed result, if any: Over 1994–2011, 80% of total S&P 500 equity excess returns occurred in the 24 hours before FOMC announcements (Lucca & Moench 2011); following FOMC announcements, VIX drops on average ~3% and front-month VIX futures drop ~1.4% within 45 minutes (Fernandez-Perez et al. 2017) (author's claim, unverified).
How it could be measured:
  - Test all 8 FOMC meetings in 2022 and all 8 in 2023 separately (note small n = 8/yr -> evaluate pooled with Rule-of-Three / bootstrap warning): (a) T-2d and T-1d to 13:59 ET MES drift, (b) 13:59–14:45 ET short VX1 / short 0DTE-1DTE SPY straddle, and (c) 14:00–14:29 ET vs 14:30–14:45 ET sub-windows.
Conflicts:
  - Directly refines Book #1 Method 4.9 (Macro Announcement Drift) by adding the exact 45-minute post-FOMC short-VIX-future vol-collapse leg and execution timing guidance (passive offer 15m pre-release, passive bid post-release).
  - CAUTION: 2022–2023 FOMC 14:30 ET press conferences frequently triggered huge second-wave moves; test 14:00–14:29 ET vs 14:00–14:45 ET explicitly!
```

---

### Method 4.32 — VIX Futures Term-Structure Contango/Backwardation & `VVIX` 90th/10th-Percentile Mean-Reversion Setup

```
Layer: 4 (cross-ref L3 Method 3.39, L4 Method 4.8, L6 Method 6.23)
Method name: VIX Term-Structure Directional Roll & VVIX Extreme-Percentile Mean-Reversion
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 4 (Figs. 4.1–4.3, pdf pp. 63–65 / ebook pp. 62–64) & Ch. 5 ("Confidence Level 3: VIX Term Structure" & "Confidence Level 2: Volatility of Volatility", pdf pp. 81–82, 99–100 / ebook pp. 80–81, 98–99, citing Simon & Campasano 2014; Park 2015; Kaeck 2017; Huang et al. 2018)
What it claims to identify or do: Trades systematic roll-yield and volatility-of-volatility overreaction in VIX futures and delta-hedged S&P 500 options using objective term-structure sign and 1-year VVIX percentile thresholds.
Exact rule:
  1. STRATEGY A — VIX FUTURES CONTANGO / BACKWARDATION RULE (Tier 3 Confidence; Ch. 4 Fig. 4.3 & Ch. 5 pdf pp. 81–82 / ebook pp. 80–81):
     - Compute daily VIX basis at close t: Basis_t = VX1_t - VIX_t (or VX2_t - VX1_t).
     - If Basis_t > 0 (contango): Enter/hold SHORT front-month VIX futures (VX1) or SHORT delta-hedged SPX/SPY volatility on day t+1 (capturing positive roll-down and variance premium).
     - If Basis_t < 0 (backwardation): Exit short-vol immediately and optionally go LONG front-month VIX futures / LONG SPX volatility (Simon & Campasano 2014).
     - Mandatory Vehicle Guard (Ch. 5, pdf pp. 78–81; Method 6.23): Execute via VIX futures or exchange-listed SPX/SPY options — NEVER via leveraged/inverse VIX ETNs (e.g., XIV/UVXY) that suffer forced daily rebalancing cascades and termination risk.
  2. STRATEGY B — VVIX 90TH / 10TH PERCENTILE MEAN-REVERSION (Tier 2 Confidence; Ch. 5, pdf pp. 99–100 / ebook pp. 98–99):
     - Compute rolling 252-trading-day (1-year) 10th percentile (Q10_t), 50th percentile / median (Q50_t), and 90th percentile (Q90_t) of CBOE VVIX.
     - SHORT-VOL ENTRY: When VVIX_t >= Q90_t, enter SHORT front-month VIX futures (or SHORT delta-hedged SPX straddle / defined-risk iron fly).
       * Exit: Close when VVIX_t <= Q50_t (reverts to trailing 1-year median).
     - LONG-VOL ENTRY: When VVIX_t <= Q10_t, enter LONG front-month VIX futures (or LONG delta-hedged SPX straddle).
       * Exit: Close when VVIX_t >= Q50_t (reverts to trailing 1-year median).
Timeframes it applies to: Daily close signal evaluation; multi-day swing holding periods (typically days to weeks until basis flips or VVIX reverts to 1-year median).
Inputs needed: Daily VIX, front/second-month VIX futures (VX1, VX2), CBOE VVIX, SPY/SPX option chains & futures for delta hedging.
Parameters the author leaves open: Exact minimum basis threshold (0 vs > 0.25/0.50 pts) to avoid flip-flop churn near flat term structure; exact roll day before VX1 expiry; exact hard stop / wing cap on VVIX short-vol entries if a crash continues past Q90_t. [Suggestion: roll VX1 5 trading days before settlement; test Basis_t dead-zone [0, +0.25, +0.50] and pair VVIX short entries with defined-risk wings from Method 5.10.]
How the author says to confirm it: Purely quantitative signal; combine with VIX quintile check (Method 3.39) to avoid shorting when VIX < 13.
Author's claimed result, if any: VIX futures were in contango 81% of days (2006–2019), and restricting short front-month VIX futures to prior-day contango dramatically raised cumulative return while avoiding crisis crashes (Figs. 4.2–4.3); VVIX >= 90th percentile short signal won 27 of 31 trades (+108 VIX pts) and VVIX <= 10th percentile long signal won 26 of 35 trades (+62 VIX pts) over 2007–2018 (author's claim, unverified).
How it could be measured:
  - Backtest Strategy A and Strategy B on 2022 and 2023 separately using SPY/SPX delta-hedged straddles, defined-risk iron flies, and VIX futures (measuring gross/net Sharpe, max drawdown, and skew), and also test VVIX Q90/Q10 as a regime filter on intraday MES/SPY setups.
Conflicts:
  - Expands Book #1 Method 4.8 (VIX Futures Basis) by explicitly adding the VVIX 90th/10th-percentile mean-reversion engine and banning VIX ETNs due to crowding/forced-rebalancing blowups (Method 6.23).
```

---

### Method 4.33 — S&P 500 Index Variance, Skewness & Implied Correlation Premia (Dispersion & High-VRP Timing Signal)

```
Layer: 4 (cross-ref L3 Methods 3.38–3.39, L5 Methods 5.9–5.10, 5.12)
Method name: Index Variance/Skewness/Correlation Risk Premia & High-VRP Equity Timing Signal
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 4 ("The Variance Premium — Equity Indices, Implied Skewness Premium, Implied Correlation Premium", pdf pp. 64–69 / ebook pp. 63–68, Tables 4.1–4.3) & Ch. 8 ("Covered Calls and Fundamentals", pdf pp. 155–159 / ebook pp. 154–158, Tables 8.5–8.6, Fig. 8.7)
What it claims to identify or do: Harvests three structural index option risk premia (variance, skewness, and implied correlation) and uses elevated index variance risk premium (VRP) as a forward bullish timing signal for covered-call / short-put equity exposure.
Exact rule:
  1. INDEX VARIANCE PREMIUM HARVEST (Ch. 4, Tables 4.1–4.3, pdf pp. 64–67 / ebook pp. 63–66):
     - Condition: Ensemble forecast RV_hat (Method 3.38) < ATM IV (or VIX), VIX in [13.0, 24.15], and VIX futures in contango (Method 3.39).
     - Action: Sell short-dated S&P 500 (SPX/SPY) ATM straddles/strangles or defined-risk spreads/iron flies (Methods 5.9–5.10), sized via skewness- and uncertainty-adjusted Kelly (Methods 6.21–6.22).
  2. IMPLIED SKEWNESS PREMIUM & "NO TEENY PUTS" RULE (Ch. 4, pdf p. 68 / ebook p. 67; Ch. 6 Tables 6.18–6.21):
     - Far-OTM index puts carry the highest variance premium ("ultimate sucker bets" for naked buyers — Hodges et al. 2003; Kozhan et al. 2011).
     - Action: NEVER buy far-OTM puts for directional speculation (buy ONLY as explicit risk-capping hedges, Method 5.10); harvest skew premium via defined-risk short put spreads, covered calls, or downside-hedged 20-delta risk reversals (Method 5.12), selecting the short strike that maximizes dollar skew premium over ATM-IV BSM fair value (Method 5.10).
  3. IMPLIED CORRELATION PREMIUM / DISPERSION (Ch. 4, pdf pp. 68–69 / ebook pp. 67–68, citing Driessen et al. 2009):
     - Structure: SHORT S&P 500 index volatility (SPX/SPY options) + LONG vega-weighted basket of constituent megacap single-stock volatility (directly computable on our Layer 0 megacap universe).
     - Economic thesis: Index implied correlation structurally exceeds realized correlation; dispersion delivers Sharpe comparable to naked index variance swaps with substantially lower return variance, though it still suffers sharp drawdowns in correlation-spike market crashes (correlations -> 1).
  4. HIGH-VRP BULLISH TIMING SIGNAL (Ch. 8, pdf p. 159 / ebook p. 158, citing Bollerslev & Zhou 2007; Bollerslev et al. 2014):
     - Because VRP and subsequent equity returns are positively correlated (elevated VRP accompanies temporary market dips), enter covered-call / short-put / bullish risk-reversal positions preferentially when VRP_t = IV_t - RV_hat_t is elevated (top historical quantiles) rather than compressed.
Timeframes it applies to: Daily / weekly / monthly positional horizons (with front-month / short-dated expirations carrying the highest annualized variance premium, Method 5.9).
Inputs needed: SPY/SPX option chain & ATM/25d IV, constituent megacap option chains (for dispersion), ensemble RV_hat (Method 3.38), VIX & VX1.
Parameters the author leaves open: Exact VRP_t percentile cutoff for the bullish timing signal; exact dispersion constituent count & weighting scheme (market-cap vs equal-vega vs top-N megacaps); exact delta-hedging frequency. [Suggestion: test VRP_t > 75th expanding percentile as a bullish/short-put timing gate on 2022–2023 SPY, and test a 10–20 megacap vega-neutral dispersion basket if constituent option chains are available.]
How the author says to confirm it: Confirm positive expected VRP (IV > ensemble RV_hat) and check CBOE BXM/BXY/BXMD baseline factor decomposition (Method 5.12).
Author's claimed result, if any: S&P 500 30-day VRP positive 85% of the time (1990–2018, mean +4.08 vol pts, Table 4.1); CBOE BuyWrite indices outperformed S&P 500 with lower vol and lower max drawdown from June 1988–July 2019 (Table 8.6: BXMD 30-delta calls 10.3% ann return / 14.7% vol / 46.9% max DD vs S&P 500 7.7% / 17.3% / 56.8%) (author's claim, unverified).
How it could be measured:
  - Test (a) VRP-gated SPY/SPX short-put / covered-call / risk-reversal entries vs ungated entries on 2022 and 2023 separately, and (b) test whether VRP_t > rolling 75th percentile predicts positive 1-day to 5-day SPY forward returns.
Conflicts:
  - Adds structural volatility-factor timing to directional setups across Books #2–#5; note that buying cheap long calls/puts on intraday breakouts fights the index variance premium unless directional edge overcomes IV - RV drag (explicitly quantified in Ch. 7 Table 7.3 / Method 5.11).
```

---

### Method 4.34 — Fundamental Factor Volatility ("Value Vol vs Growth Vol" 6-Factor S&P 100 Straddle Portfolio)

```
Layer: 4 (cross-ref L3 Method 3.38, L4 Method 4.33, L5 Method 5.9)
Method name: Fundamental Factor Volatility Cross-Sectional Straddle Portfolio (Value Vol vs Growth Vol)
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 5 ("Confidence Level 3: Fundamental Factors", pdf pp. 82–88 / ebook pp. 81–87, citing Di Pietro & Vainberg 2006; Cao et al. 2015)
What it claims to identify or do: Exploits systematic cross-sectional mispricing of single-stock implied volatility across six accounting/fundamental ratios by going long delta-hedged ATM straddles on cheap-vol quartiles and short on expensive-vol quartiles.
Exact rule:
  1. UNIVERSE & INSTRUMENT:
     - Liquid S&P 100 equities excluding financial companies (financials distort leverage/cash-flow ratios); second-month ATM straddles, weekly rebalanced and delta-hedged.
  2. SIX FUNDAMENTAL VOLATILITY FACTORS (RANK CROSS-SECTIONALLY INTO QUARTILES):
     - Price-to-Earnings (P/E): LONG vol on Bottom Quartile (Low P/E), SHORT vol on Top Quartile (High P/E).
     - Price-to-Cash-Flow (P/CF): LONG vol on Bottom Quartile (Low P/CF), SHORT vol on Top Quartile (High P/CF).
     - Market Capitalization (Size): LONG vol on Top Quartile (High Cap / Large), SHORT vol on Bottom Quartile (Low Cap / Small).
     - Return on Equity (RoE): LONG vol on Top Quartile (High RoE), SHORT vol on Bottom Quartile (Low RoE).
     - Return on Assets (RoA): LONG vol on Top Quartile (High RoA), SHORT vol on Bottom Quartile (Low RoA).
     - Debt-to-Equity (D/E): LONG vol on Top Quartile (High D/E), SHORT vol on Bottom Quartile (Low D/E).
     - Excluded/Weak factor: Price-to-Book (P/B) showed weaker standalone persistence than the 6 factors above (author notes P/B also discussed, pdf pp. 84–86).
  3. PORTFOLIO CONSTRUCTION:
     - Combine the six long/short quartile volatility sleeves into an equal-weighted (or risk-parity) cross-sectional delta-hedged straddle portfolio (reduces single-factor regime risk while staying roughly market/vega neutral).
Timeframes it applies to: Weekly rebalancing using second-month single-stock ATM options (not an intraday SPY/MES setup; applies strictly if expanding to our Layer 0 megacap single-stock option universe).
Inputs needed: Quarterly fundamental accounting data (P/E, P/CF, Market Cap, RoE, RoA, D/E — strictly point-in-time with reporting lag to avoid look-ahead bias), second-month ATM option chains on S&P 100 ex-financials, daily underlying prices for delta hedging.
Parameters the author leaves open: Exact portfolio weighting across the 6 factors, exact delta-hedging threshold/cadence, exact earnings-exclusion filter, and transaction-cost modeling (author warns single-stock option bid-ask spreads can be material). [Suggestion: restrict universe to the 20–30 most liquid S&P 100 megacaps with penny-wide option markets and exclude stocks with earnings inside the holding week.]
How the author says to confirm it: Cross-sectional factor ranking; verify that short-vol leg implied volatility is not depressed ahead of M&A/distress events.
Author's claimed result, if any: Across S&P 100 ex-financials (2000–2012, weekly 2nd-month delta-hedged ATM straddles), the combined 6-factor portfolio achieved an annualized Sharpe ratio of 1.44 (author's claim, unverified; gross of option bid-ask spreads).
How it could be measured:
  - Out-of-scope for pure intraday SPY/ES; if option chains for S&P 100 megacaps are acquired, test net of half-spread execution costs on 2022 and 2023 separately.
Conflicts:
  - Ch. 8 (pdf p. 158) notes an important trade-off: value/small-cap/low-beta stocks have stronger equity alpha but LOWER variance premia (making them better for long-vol / buying calls than for covered-call vol harvesting).
```

---

### Method 4.35 — Single-Stock Earnings Option Suite (PEAD Vertical Spreads, Pre-/Over-Earnings Straddles, Earnings Reversals & Peer Drift)

```
Layer: 4 (cross-ref L3 Method 3.38, L5 Method 5.12, L7 Method 7.6)
Method name: Earnings-Cycle Option Playbook (PEAD Verticals, Pre-Earnings Long Straddles, Over-Earnings Short Straddles, Reversals & Peer Drift)
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 5 ("Confidence Level 3: Post-Earnings Announcement Drift" & "Confidence Level 2/1: Earnings Straddles, Earnings-Induced Reversals, Pre-Earnings Drift", pdf pp. 88–95, 101–103 / ebook pp. 87–94, 100–102)
What it claims to identify or do: Expresses four documented single-stock earnings anomalies through volatility-aware option structures timed around the pre-earnings IV buildup and post-earnings IV collapse.
Exact rule:
  1. POST-EARNINGS ANNOUNCEMENT DRIFT (`PEAD`) VERTICAL SPREADS (Tier 3 Confidence; Ch. 5, pdf pp. 88–91 / ebook pp. 87–90):
     - Context: Immediately AFTER an earnings release, IV collapses to cheap levels while stock price underreacts to extreme earnings surprises (standardized unexpected earnings / price surprise).
     - Bullish Surprise Implementation: Buy short-dated **40-delta call / sell 10-delta call** vertical debit spread (captures post-earnings drift while cheap IV lowers entry cost and short wing caps cost).
     - Bearish Surprise Implementation: Buy short-dated **50-delta put / sell 20-delta put** vertical debit spread (captures negative drift while simultaneously selling overpriced downside put skew!).
  2. PRE-EARNINGS LONG STRADDLES vs OVER-EARNINGS SHORT STRADDLES (Tier 2 Confidence; Ch. 5, pdf pp. 91–95 / ebook pp. 90–94, citing Gao et al. 2017; Chung & Lewis 2017):
     - Pre-Earnings Long Straddle: Buy ATM straddle ~2 weeks before earnings and EXIT BEFORE the earnings release to capture rising pre-announcement IV buildup and pre-earnings drift without taking jump risk.
     - Over-Earnings Short Straddle: Sell ATM straddle immediately before the announcement (using passive fishing on the offer as IV rises into release, Method 7.6) and cover after the announcement IV crush. Warning: extreme negative skew & fat-tailed gap risk (size very conservatively via Methods 6.21–6.22; diversification across many names required).
  3. EARNINGS-INDUCED REVERSALS (Tier 1 Confidence; Ch. 5, pdf pp. 101–102 / ebook pp. 100–101, citing So & Wang 2014):
     - Liquidity providers demand elevated return compensation ahead of earnings -> stocks that dropped sharply over the 3 days BEFORE earnings tend to bounce on/after earnings, and vice versa. Exact entry/exit rule: fade pre-earnings 3-day extreme losers/winners across the announcement window (lower confidence — treat as secondary/exploratory).
  4. PRE-EARNINGS PEER DRIFT (Tier 1 Confidence; Ch. 5, pdf pp. 102–103 / ebook pp. 101–102, citing Ramnath 2002; Lee 2017):
     - When an industry leader reports a large earnings surprise, industry peers that have NOT yet reported experience directional drift prior to their own announcements (express via calls/call spreads or puts/put spreads in the leader's surprise direction).
Timeframes it applies to: Multi-day event windows around quarterly single-stock earnings (applicable only if extending the bot to our Layer 0 megacap single stocks — e.g., AAPL, MSFT, NVDA, AMZN, META, GOOGL; NOT applicable to index-only SPY/ES except as macro megacap-earnings awareness).
Inputs needed: Confirmed corporate earnings calendar (exact BMO/AMC timestamps), consensus EPS / surprise data, single-stock option chains (10d, 20d, 40d, 50d strikes), industry peer mapping.
Parameters the author leaves open: Exact PEAD surprise percentile cutoff and holding period (days to weeks); exact DTE for PEAD spreads; exact days-before-earnings entry for pre-earnings straddles; exact 3-day return cutoff for reversals. [Suggestion: for megacap watchlist testing, use top/bottom decile Day-0 earnings gap as objective surprise proxy, 14–30 DTE for PEAD 40/10 call or 50/20 put spreads, and exit at 50% max profit or 10 trading days.]
How the author says to confirm it: Confirm post-earnings IV has actually dropped relative to pre-earnings IV before entering PEAD spreads; ensure tight option spreads so slippage doesn't erase edge.
Author's claimed result, if any: Cites academic persistence of PEAD (Bernard & Thomas 1989/1990), pre-earnings straddle buildup (Gao et al. 2017), and earnings-induced reversals (So & Wang 2014); warns over-earnings short straddles have heavy left tails and low single-trade predictability (author's claim, unverified).
How it could be measured:
  - Secondary priority (single-stock megacaps only): test PEAD 40/10 call and 50/20 put spreads on Layer 0 megacap earnings dates in 2022 and 2023 separately, net of bid-ask spread.
Conflicts:
  - Directly warns in Ch. 3 (Method 3.38) that earnings-day jumps corrupt rolling historical volatility and MUST be stripped before forecasting baseline volatility.
```

---

## Book #9: *Day Trading with Short Term Price Patterns and Opening Range Breakout* — Toby Crabel (Traders Press, 1990)

### Method 4.36 — Contraction-Filtered `ORB` / `ORBP`, Missed-`EE` (`3/8–1/2` Pullback) & `5m` Counter-Move Climax Entry Suite

```text
Layer: 4 (cross-ref L2 Method 2.11 Stretch, L3 Methods 3.41–3.43, L6 Method 6.24, L8 Method 8.16)
Method name: Contraction-Filtered `ORB`/`ORBP` Breakout, `3/8–1/2` Missed-`EE` Pullback & `5m` Tick-Volume Climax Continuation Setup
Source: Crabel (1990), Ch. 1–3 (pdf pp. 13–14, 18, 21–22, 28–31), Ch. 16–25 (pdf pp. 134–201, visually verified S&P tables on pdf pp. 120, 174, 198)
What it claims to identify or do: Executes intraday trend-day breakouts ONLY on sessions primed by prior-day contraction (`ID`, `NR4`, `ID/NR4`, `NR7`, `Doji/NR4`, `2BarNR`, `3BarNR`), offering three complementary entry tactics: (1) direct `ORB`/`ORBP` stop entry, (2) `3/8–1/2` (or `1/3`) pullback entry after `Early Entry`, and (3) `5m` counter-move volume-climax reversal back into the opening move.
Exact rule:
  1. **Setup Prerequisite (Contraction Gate — `3.41` / `3.43`):**
     - Completed Day `t-1` satisfies at least one contraction state: `NR4`, `NR7`, `ID/NR4`, `Doji/NR4`, `2BarNR`, or `3BarNR` (or `ID` strictly on upside/trend-aligned `ORBP`; note bare `ID` downside ORB was weak on S&P `48%/45%`, `pdf p. 137`).
     - **Hard Exclusion:** Do NOT take breakout `ORB` entries after `WS4` or `WS7` expansion days (`3.41`).
  2. **Entry Tactic A — Direct `ORB` / `ORBP` Stop (`pdf pp. 13–14`):**
     - Place stop order at `Open_t + k * Stretch_t` (long) and/or `Open_t - k * Stretch_t` (short).
     - In a defined trend / clear Daily Bias (`3.44`), use **`ORBP`** (bias side only; cancel resting order if opposite `Stretch` trades first).
     - **Pure `EE` Filter (`pdf p. 21`):** Optionally cancel resting ORB orders if no breakout/Early Entry occurs within the first `5–10` minutes of RTH (`09:30–09:40 ET`).
  3. **Entry Tactic B — Missed-`EE` Retracement Entry (`pdf pp. 18, 21–22, 174`):**
     - If `Early Entry` (`EE1`/`EE2`) or initial post-`NR7` thrust occurs and you missed the initial breakout:
       * Enter on a **low-momentum (narrow `5m` bars) retracement of `3/8` to `1/2` (`37.5%–50%`)** of the established intraday range (or `1/3` retracement of the `80/160`-pt S&P move after `NR7`, `pdf p. 174`).
       * Place stop just beyond the **`5/8` (`62.5%`)** retracement level.
       * **Maximum Retest Limit (`pdf p. 18`):** Valid ONLY on the **1st and 2nd** pullback — **DO NOT take the 3rd retracement** ("becomes treacherous on the third retracement").
  4. **Entry Tactic C — `5m` Counter-Move Tick-Volume Climax Entry (`Ch. 3, pdf pp. 28–31`, S&P 5m example):**
     - After a strong initial move off the open (e.g., `>= 1.0 * Stretch` / `+160` S&P pts, establishing high close-above-open odds `88%`):
     - Wait for an extended counter-move lasting at least **`25–35 minutes`** (`5–7` five-minute bars).
     - Identify a **`5m` spike bar with the highest tick/bar volume in the preceding `7–10` periods** (panic liquidation of chased breakout entries).
     - **Strict Confirmation (`pdf p. 29`):** Enter ONLY when the next `5m` bar breaks above the spike bar's high (in an up-open day; below low on a down-open day) **AND price holds above that spike high without making a new low for `10–15 minutes`** (negate signal immediately if a new counter-move extreme prints before breaking the spike bar!).
Timeframes it applies to: `1m` / `5m` intraday execution on `SPY` and `MES` (exited at RTH close `16:00 ET` or held `1–5` days only per `8.16`).
Inputs needed: Daily contraction flags (`3.41`), `Stretch_10` (`2.11`), `5m` RTH OHLCV bars, and intraday running session high/low.
Parameters the author leaves open:
  - Exact `k * Stretch` entry trigger (`k = 1.0` default vs `80`/`160` fixed S&P pts) and exact `5m` pullback narrow-bar cutoff ("not specified" -> [Suggestion: benchmark `k in {0.5, 0.75, 1.0}` × `Stretch_10`; for Tactic B require pullback `5m` bars to have range `< 0.75 * R_{5m,1}` and no `EEF` bar]).
How the author says to confirm it: Compare contraction-filtered ORB performance directly against unconditioned Control ORB; require immediate getaway (`8.16`) and alignment with higher-TF trend (`pdf p. 176`: "the primary is the trend and overrides all other particulars").
Author's claimed result, if any: Visually verified S&P `1982–1988` same-day close (`0`-day) ORB win rates (`pdf pp. 120, 174, 185, 198`): `2BarNR` `Open+160`: `75%` (`$721/$460`); `3BarNR` `Open+160`: `74%` (`$914/$727`), `Open-160`: `67%` (`$637/$585`); `NR7` `Open+160`: `67%`, `Open-80`: `62%`; `ID/NR4` `Open+160`: `66%`; `Doji/NR4` `Open-160`: `67%` (all gross before slippage/commissions, unverified on 2022–2023).
How it could be measured: Backtest Tactics A, B, and C separately on `2022` and `2023` `SPY`/`MES` after realistic stop-order slippage (`1–2` ticks MES / `1–2¢` SPY + commissions), comparing contraction-gated vs unconditioned ORB and `WS4`/`WS7`-excluded ORB.
Conflicts: **Major nuance vs Coulling (`Book #2`, `3.14`) and Shannon (`Book #5`, `4.20`):** Crabel explicitly points out (`pdf p. 28`) that while `30m` pullbacks should be **low-volume**, on a **`5m` chart**, a **HIGH-volume spike climax** after a `25–35m` counter-move marks trapped late-chaser liquidation and signals trend resumption — reconciling low-vol pullback (higher TF) with capitulation volume spike (5m trigger)! Also note Tactic B's "max 2 pullbacks, never 3rd" mirrors Shannon's (`Book #5`, `Method 2.8`) AVWAP touch-count decay!
```

---

### Method 4.37 — S&P 500 Opening Gap + `ORB` Continuation vs `2-Tick` Gap-Re-Entry Reversal Setup

```text
Layer: 4 (cross-ref L4 Method 4.24 Book #5 AVWAP Gap Trading Suite, L2 Method 2.11, L8 Method 8.16)
Method name: S&P 500 Large-Gap Continuation `ORB` & `2-Tick` Gap-Back-Into-Prior-Range Reversal
Source: Crabel (1990), Ch. 2 (pdf p. 21), Ch. 31 "S&P Gaps and Opening Range Breakout (ORB)" (pdf pp. 253–258), & Ch. 32 "Gaps and ORB" (pdf pp. 259–265)
What it claims to identify or do: Exploits an **S&P-500-specific anomaly** discovered across 9 futures markets: while Bonds, Eurodollars, Gold, Cattle, and Beans systematically *fade* opening gaps, **S&P 500 increasingly CONTINUES in the direction of the gap as gap size grows** — paired with a precise early-reversal rule when a gap outside yesterday's range immediately fails back inside by `2 ticks`.
Exact rule:
  1. **Gap Definition (`pdf pp. 253, 260, 293`):**
     - `Gap_t = Open_t - Close_{t-1}` (open-to-prior-close gap; "traditional" gap = `Open_t > High_{t-1}` or `Open_t < Low_{t-1}`).
  2. **S&P 500 Gap-Continuation Rule (`Ch. 31, pdf pp. 253–258`):**
     - Across tested S&P gaps (`20, 40, 60, 80, 100, 150, 200, 300, 400` pts ≈ `0.08%` to `1.6%` of spot):
       * **The larger the gap, the higher the probability of continuation in the gap's direction AND the higher intraday volatility.**
       * Counter-gap ORBs become progressively less profitable and then **lose money** as gap size increases:
         - On **Gap Down `>= 100` pts (`~0.4%`)**: ALL four ORB triggers (`+160, +80, -80, -160`) tested as **Sales** (`pdf p. 256`) — fading rallies after large S&P gap-downs beat buying upside breakouts!
         - On **Gap Up `>= 200` pts (`~0.8%`)**: ALL four ORB triggers (`+160, +80, -80, -160`) tested as **Buys** (`pdf pp. 257–258`, e.g., Gap Up `250`: `Open-160` Buy `69%`, `Open+160` Buy `64%`; Gap Up `300`: `Open-160` Buy `71%`, `Open+160` Buy `60%`) — buying dips after large S&P gap-ups dominated shorting downside breakouts!
     - **Mid-Session Continuation Filter (`pdf p. 253`):** If a gap has NOT filled (or cannot re-enter Day `t-1`'s range) by mid-session (`~12:30 ET`), continuation odds into the close are high.
     - **Counter-Gap Exception (`pdf p. 253`):** On a large S&P gap, **IGNORE any ORB against the gap UNLESS it triggers within the first `5–7 minutes` (`09:30–09:37 ET`)**, AND if taken, **profits MUST be visible within `30 minutes` of entry** (otherwise exit!).
  3. **Intraday Gap-Outside-Range Re-Entry Reversal (`Ch. 2, pdf p. 21`):**
     - When `Open_t` is strictly **outside** Day `t-1`'s full range (`Open_t > High_{t-1}` or `Open_t < Low_{t-1}`), this sets up an intraday Upthrust (gap up) or Spring (gap down).
     - **Exact Trigger:** If price moves **`2 ticks`** back inside Day `t-1`'s range (`<= High_{t-1} - 2 ticks` on gap up; `>= Low_{t-1} + 2 ticks` on gap down) — especially coinciding with an `Early Entry` extreme — the market has a **`67%`** historical probability of closing beyond that penetration point (`pdf p. 21`)!
Timeframes it applies to: `1m` / `5m` RTH open on `SPY` and `MES` gap sessions.
Inputs needed: `Open_t`, prior day `(High_{t-1}, Low_{t-1}, Close_{t-1})`, `ATR(10)` (for scale-free gap normalization), and `Stretch_10`.
Parameters the author leaves open:
  - Scale-free modern gap-size cutoff corresponding to Crabel's `100–200` S&P pts (`1982–1988`) ("not specified" -> [Suggestion: bucket `|Gap_t| / ATR(10)` into `{<0.25, 0.25–0.50, 0.50–1.00, >1.00}` and test `%` gap buckets `{0.3%, 0.5%, 0.8%, 1.2%}` on `2022` and `2023` SPY/MES separately]).
  - Converting `2 ticks` re-entry inside prior day's range to modern `SPY` / `MES` tick size ("not specified" -> [Suggestion: `2` MES ticks (`0.50` ES pts) or `0.05%` of spot / `$0.05` SPY]).
How the author says to confirm it: Combine gap size with `Early Entry` (`3.42`) and check whether the gap holds past mid-session; never apply Bond/Gold gap-fade instincts blindly to the S&P 500 (`pdf p. 260`).
Author's claimed result, if any: S&P `1982–1988` (`pdf pp. 256–258`): Gap Down `>= 100` pts -> 100% of ORB cells (`+160` to `-160`) profitable as Sales; Gap Up `>= 200` pts -> 100% of ORB cells profitable as Buys (`60%–71%` on `250–300` pt gaps); `2-tick` re-entry back inside prior day's range -> `67%` close-beyond probability (`pdf p. 21`) (author's historical gross results, unverified on 2022–2023).
How it could be measured: Replicate Crabel's S&P Gap × ORB grid using `|Gap| / ATR(10)` buckets + test the `5–7 min` counter-gap exception and `2-tick` prior-range re-entry trigger on `2022` and `2023` `SPY`/`MES` separately.
Conflicts: **Remarkable independent confirmation of Brian Shannon (`Book #5`, `Method 4.24` "Wait for VWAP" Gap Suite)!** Both Shannon (`2023`) and Crabel (`1990`) independently reject "all gaps fill" retail lore on S&P/equities, showing that large S&P gaps strongly favor **continuation** and that counter-gap fades should only be touched on an immediate opening failure (`5–7 min` / `2 ticks` back inside range / failed VWAP reclaim)!
```

---

### Method 4.38 — Bear Hook & Bull Hook Narrow-Range Reversal-ORB Setups

```text
Layer: 4 (cross-ref L2 Method 2.11, L3 Method 3.41 contraction, L4 Method 4.36)
Method name: Bear Hook & Bull Hook One-Directional `ORBP` Setups
Source: Crabel (1990), Ch. 1 (pdf p. 13), Ch. 34 "Bull and Bear Hook Days" (pdf pp. 281–285), Ch. 35 "Bull Hook Days" (pdf pp. 287–289), & Appendix (pdf p. 294)
What it claims to identify or do: Isolates rare, high-conviction asymmetric contraction days ("Hook Days") that — unlike standard symmetric contractions — carry a strong **one-directional** next-day bias (`Bear Hook` -> downside; `Bull Hook` -> upside), explicitly warning traders NOT to take bi-directional ORBs after a Bear Hook.
Exact rule:
  1. **Bear Hook Day Definition (On Day `t-1` — `pdf pp. 281, 294`):**
     - `Open_{t-1} < Low_{t-2}` (opens strictly below previous day's low),
     - `Close_{t-1} > Close_{t-2}` (closes strictly above previous day's close), AND
     - `Range_{t-1} < Range_{t-2}` (narrowing daily range relative to previous day).
     - *(Note: `pdf p. 285` also notes "modified Bear Hooks" where `O_{t-1}` is not below `L_{t-2}` — stick to strict definition first.)*
     - **Next-Day Execution Rule (`pdf pp. 281–282`):** Trade **ONLY to the downside (`ORBP` Short)** on Day `t` (in `13/16` cross-market tests, even upside ORBs were profitable Sales!). On S&P `1982–1988` (`pdf p. 284`): `Open - 80` Short won **`75%`** (`n=16`), `Open - 160` Short won **`80%`** (`n=10`), though note `W/L` ratios were skewed (`0.55:1` / `0.24:1` due to 1980s bull-market outlier days!).
     - **Invalidation Exception (`pdf p. 281`):** Nullify Bear Hook bearishness ONLY if Day `t` gaps **above** the Bear Hook high, breaks above its open, AND holds the gap through mid-session.
  2. **Bull Hook Day Definition (On Day `t-1` — `pdf pp. 287, 294`):**
     - `Open_{t-1} > High_{t-2}` (opens strictly above previous day's high),
     - `Close_{t-1} < Close_{t-2}` (closes strictly below previous day's close), AND
     - `Range_{t-1} < Range_{t-2}` (narrowing daily range relative to previous day).
     - **Next-Day Execution Rule (`pdf pp. 287–289`):** Trade **preferentially to the upside (`ORBP` Long)** on Day `t` (cumulative cross-market gross profits `$30,051` buys vs `$7,854` sells).
     - **S&P 500 `1982–1988` (`pdf p. 289`):** `Open + 160` Buy **`64%`** (`W/L 2.14:1`, `n=14`), `Open + 80` Buy `55%` (**`W/L 3.00:1`**, `n=20`), and `Open - 80` flipped to Buy **`63%`** (`n=16`)!
     - **Enhancement Filter (`pdf pp. 287–288`):** Highest-probability Bull Hook occurs when trend is up, Day `t` **opens lower** than `Close_{t-1}`, Early Entry buying appears, and price reclaims `Close_{t-1}` (closing the gap).
Timeframes it applies to: Daily bars setting next-day `1m`/`5m` `ORBP` directional bias on `SPY` and `MES`.
Inputs needed: Daily RTH `(Open, High, Low, Close)` for Days `t-2` and `t-1`, plus Day `t` RTH `Open` and `Stretch_10`.
Parameters the author leaves open:
  - Sample size is small per single asset (`~10–20` occurrences per `6` years on S&P!) — whether to relax `Open < Low_{t-2}` to `Open < Close_{t-2}` ("modified Hook", `pdf p. 285`) ("not specified" -> [Suggestion: test strict Hook first on `2005–2023` multi-decade SPY/ES history to gather statistically adequate `n >= 50`, and log `n` strictly before promoting in `2022–2023`]).
How the author says to confirm it: Require Early Entry in the Hook's directional bias and intermediate trend alignment; never rely on small-`n` gross table alone (`pdf pp. 282, 287`).
Author's claimed result, if any: Bear Hook: `13/16` cross-market cells sell (`$41,768` sell vs `$13,728` buy; excluding S&P, only `$480` buy profit); S&P `Open - 160` `80%` win (`W/L 0.24:1` caveat!). Bull Hook: `$30,051` buy vs `$7,854` sell; S&P `Open + 80` `W/L 3.00:1`, `Open + 160` `64%` (`W/L 2.14:1`) (`pdf pp. 284, 287, 289`, author's historical gross results, small `n`, unverified).
How it could be measured: Backtest strict Bear Hook and Bull Hook `ORBP` entries (with `8.16` stops to fix the Bear Hook tail-loss `W/L 0.24:1` drag!) across `2005–2021` (for statistical power) and separately on `2022` and `2023` `SPY`/`MES`.
Conflicts: Note an important **small-`n` warning** (`Book #8`, `B8.L6.2` & `B8.L9.1`): on S&P `1982–1988`, Bear Hook had only `n = 10–16` trades and huge average losses (`$2,912` vs `$721` avg win on `Open-160` without stops!) — proving you MUST pair Bear Hook with an explicit stop (`8.16`) and verify on a larger multi-year sample before sizing up.
```

---

### Method 4.39 — Strict 4-Criterion Quantitative Upthrust & Spring Reversal Filter (With S&P 500 Bear-Trap Inversion Warning)

```text
Layer: 4 (cross-ref L4 Methods 4.15–4.16 Book #3 Weis Springs/Upthrusts, L8 Method 8.16 mid-range stop)
Method name: 4-Rule Quantitative Upthrust / Spring Reversal (`Day 3–6` Pivot Window) & Intraday Pullback Retest
Source: Crabel (1990), Ch. 33 "Upthrust and Spring Reversals" (pdf pp. 271–280) & Appendix (pdf pp. 296–297)
What it claims to identify or do: Translates Wyckoff's discretionary Upthrust and Spring concepts into four exact, unambiguous price criteria with a strict pivot-age limit (`<= 6` days) — while explicitly warning that **blind systematic daily-close entries FAIL on S&P 500 Upthrusts (`73%` loss rate for shorts!) and require intraday `30m`/`1h` retest execution + mid-range stops**.
Exact rule:
  1. **Exact 4-Rule Upthrust (`UP`) on Day `t` (`pdf pp. 271, 275, 297`):**
     - Price trades strictly above a prior **Pivot Top** (`High_p > High_{p-1}` and `High_p > High_{p+1}`) located **`2` to `5` days back** (`Day 3` to `Day 6` inclusive — **EXPLICIT CUTOFF:** pivots on `Day 7` or older REVERSED in testing, turning `64%` profitable as *buys*, `pdf p. 272`!), followed by a wide-spread downside reversal satisfying ALL 4 rules:
       1. `Close_t < min(Close_{t-1}, Close_{t-2})` (closes below both of the two prior closes);
       2. `Close_t < High_p` (closes back below the pivot top);
       3. `Close_t < Open_t` AND `Close_t < 0.5 * (High_t + Low_t)` (closes below open and daily mid-range);
       4. `Range_t > Range_{t-1}` (wide spread expansion vs prior day).
  2. **Exact 4-Rule Spring (`SP`) on Day `t` (`pdf pp. 276–279, 296`):**
     - Exact bullish mirror: price trades strictly below a prior **Pivot Bottom** located on `Day 3` to `Day 6`, AND:
       1. `Close_t > max(Close_{t-1}, Close_{t-2})`;
       2. `Close_t > Low_p`;
       3. `Close_t > Open_t` AND `Close_t > 0.5 * (High_t + Low_t)`;
       4. `Range_t > Range_{t-1}`.
  3. **CRITICAL S&P 500 WARNING & Mandatory Execution Filter (`pdf pp. 276–280`):**
     - **DO NOT trade daily-bar Upthrusts or Springs systematically on the close!** On **S&P 500 `1982–1988`**, selling the close of daily Upthrusts lost overwhelmingly (**buying** the close won **`73%`** of the time!, `pdf p. 276`), and Bonds Springs won only `49%` on close entry (`pdf p. 280`).
     - **Proper Usage:**
       * Use daily `UP`/`SP` as a **contextual bias / `ORBP` trigger** for the next `1–2` days ONLY if aligned with intermediate trend (`Ch. 1, pdf p. 14`), OR apply the exact 4 rules on **`30m` / `1h` intraday charts** (`pdf p. 276`).
       * Enter on the **low-momentum retest/pullback** in the bar(s) following the `UP`/`SP` rather than chasing the close (`pdf p. 276`).
       * **Hard Mid-Range Stop (`pdf pp. 276–277`):** Price must **NEVER close or rally back through the mid-range `0.5*(H+L)`** of the Upthrust (or drop below the mid-range of the Spring). Placing a stop `1 tick` beyond the Spring mid-range on Bonds Pattern 9 slashed average loss by `58%` (`$1,280 -> $539`) and quadrupled net profit (`+$682 -> +$2,747`)!
Timeframes it applies to: `30m` / `1h` intraday bars (recommended for systematic entry) and Daily bars (context/ORBP filter only) on `SPY` and `MES`.
Inputs needed: `30m`/`1h` or daily OHLC bars + pivot highs/lows (`N = 1` per Crabel Appendix `pdf p. 294`, or frozen L1 pivots).
Parameters the author leaves open:
  - Exact pullback entry fraction inside the `UP`/`SP` bar on `30m`/`1h` charts ("not specified" -> [Suggestion: limit entry at `25%–33%` retracement into the `UP`/`SP` bar, hard stop `1 tick` beyond `50%` mid-range, cancelled if bar breaks `50%` first]).
How the author says to confirm it: Validate pivot age (`<= 5` bars back, NOT `>= 6–7` bars), require mid-range to hold, and verify separately on S&P 500 in bear (`2022`) vs bull (`2023`) trends given the massive `73%` bull-market Upthrust short-trap risk!
Author's claimed result, if any: T-Bonds (`1978–1987`, 3-day hold): `Day 3–6` Upthrusts `68%` win (`56` trades, `+$18,690`), `Day 7` inverted to `64%` buy; Springs `49%` unstopped -> mid-range stop quadrupled Pattern 9 profit (`+$682 -> +$2,747`); **S&P 500 (`1982–1988`): daily Upthrusts inverted to `73%` BUY!** (`pdf pp. 272, 276–277`, author's historical results, unverified on 2022–2023).
How it could be measured: Test Crabel's exact 4-rule `UP`/`SP` (`pivot age 2..5 bars`) on `30m` and `1h` `SPY`/`MES` bars in `2022` and `2023` separately (both close entry vs pullback entry + `50%` mid-range stop), AND test whether daily Upthrusts still trap shorts in `2023` (bull) while working in `2022` (bear).
Conflicts: **Major empirical reality check on Book #3 (`Method 4.16` Weis Upthrusts)!** Weis already warned against shorting Upthrusts in uptrends (`4.16`), and Crabel provides hard S&P 500 data proving WHY (`73%` short-failure rate on daily S&P Upthrusts in a bull trend!), while giving Weis's `4.15`/`4.16` exact 4-criterion coding rules, a `Day 3–6` pivot-freshness bound, and the `50%` mid-range stop!
```
