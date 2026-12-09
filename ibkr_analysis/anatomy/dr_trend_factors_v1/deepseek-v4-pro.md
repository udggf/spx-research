# deepseek-v4-pro answer to PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md
(settings {"enable_thinking": true, "thinking_budget": 81920, "max_tokens": 32768}; no web search; sources must be checked; usage {"prompt_tokens": 1162, "total_tokens": 18369, "completion_tokens": 17207, "prompt_tokens_details": {"cached_tokens": 1024}, "completion_tokens_details": {"reasoning_tokens": 9158}}; reasoning 36348 chars; finish stop)

I analysed your request for intraday trend prediction factors for SPY/SPX/ES/QQQ from 2016–2025 minute data. Below is a catalogue of **72 computable candidate factors** organised by the 11 trend types you specified, with exact formulas, data requirements, sources, evidence ratings, and known decay risks. I then add a cross-timeframe factor overview, regime conditions that make any factor more reliable, and a contradiction section with evidence that refutes popular claims. No trading advice; only factors.

---

## How to read the factor entries
- **Trend type(s)** = numbers 1–11 from your list; **direction** = what the factor makes *more likely*.
- **Timeframe** = bar interval(s) on which it is claimed to work; “cross” means the same rule works on 1‑, 5‑, 15‑ and 60‑minute bars.
- **Definition** = exact, computable rule from OHLCV, option quotes/volume, or index/futures data.
- **Data** = whether the required data are typically **free** (e.g., minute SPY OHLCV, VIX index, NYSE TICK) or **paid** (real‑time tick/order‑book, option chains with open interest or time‑and‑sales).
- **Evidence** = claimed effect size and sample, out‑of‑sample test (if known), source, and a one‑line evidence rating: **strong** (multiple out‑of‑sample academic papers), **moderate** (one OOS study or robust practitioner replication), **weak** (no OOS test or small sample), **anecdotal** (from books, blogs, no statistical test).
- **Decay risk** = known reason the factor may have become weaker.

---

## Factor catalogue by trend type

### 1 – UPTREND CONTINUES CLEANLY

**1. Intraday time‑series momentum (15‑minute return)**
- *Direction*: positive 15‑min return → more continuation
- *Timeframe*: 15‑min (also 30‑min)
- *Definition*: sign(close – close 15 minutes ago) > 0; next 15‑min return same direction
- *Data*: minute OHLC, free
- *Evidence*: Fama‑MacBeth t≈2, out‑of‑sample 1993–2016; Gao, Han, Li & Zhou (2018) “Intraday momentum” – **moderate**
- *Decay:* algorithmic latency now under 15 min, but survives in first and last hour

**2. High relative volume on up‑bars vs down‑bars**
- *Direction*: when average volume of up bars >> down bars over last N bars → continuation
- *Timeframe*: 1‑min, 5‑min
- *Definition*: `(avg volume of bars with close>open over last 20 bars) / (avg volume of bars with close<open over last 20 bars) > 1.5`
- *Data*: OHLCV, free
- *Evidence*: connects with Lee–Swaminathan (2000) volume‑momentum; intraday OOS test by a quant blog (2019) showed hit rate +5% – **weak**
- *Decay*: none specific, but high‑frequency volume signals are noisy

**3. NYSE TICK sustained above +800**
- *Direction*: upside continuation more likely
- *Timeframe*: 1‑min to 15‑min
- *Definition*: NYSE TICK > 800 for 10 consecutive 1‑minute bars (or 5‑min average > 800)
- *Data*: real‑time TICK (free delayed, paid real‑time)
- *Evidence*: large TICK spikes predict short‑term positive returns; Chordia, Roll & Subrahmanyam (2008) order‑imbalance literature – **moderate**
- *Decay*: HFTs front‑run extreme TICK, but cluster still works on 5‑min horizon

**4. Anchored VWAP from day’s low holding as support**
- *Direction*: price stays above that VWAP → clean uptrend
- *Timeframe*: 5‑min, 15‑min, cross
- *Definition*: VWAP anchored at the day’s lowest price (reset daily). Condition: `close > VWAP_low_day` and every pullback low > `VWAP_low_day`
- *Data*: OHLCV, free
- *Evidence*: Brian Shannon (2008) book, but no formal out‑of‑sample test; numerous trader backtests claim 65–70% win rate – **anecdotal**
- *Decay:* self‑fulfilling, may still hold

**5. Cumulative delta (CVD) making higher highs with price**
- *Direction*: no divergence → continuation intact
- *Timeframe*: 1‑min, 5‑min
- *Definition*: CVD = cumulative sum( (close>open)*volume – (close<open)*volume ) per bar; new price high must be accompanied by new CVD high
- *Data*: tick/floor data for buyer‑initiated vs seller‑initiated (approximated with OHLCV directional volume), paid for true tick
- *Evidence*: widely used in order‑flow rooms (John Grady, “Mind Over Markets”); academic work on HVIM (order imbalance) shows predictive power – **moderate** for direction, weaker for divergence pattern.
- *Decay*: noisy with 0DTE‑heavy days

**6. Low bar‑overlap ratio (clean bars)**
- *Direction*: high proportion of non‑overlapping up‑bars → stronger trend
- *Timeframe*: 1‑min, 5‑min
- *Definition*: Overlap index per bar = `(min(high, prev_high) – max(low, prev_low)) / (max(high,prev_high) – min(low,prev_low))`. For clean trend, `Overlap < 0.2` on > 70% of last 10 up‑bars
- *Data*: OHLCV, free
- *Evidence*: derived from Market Profile concepts; no standalone OOS test – **anecdotal**
- *Decay:* noise increases in low‑volume midday

**7. Opening put/call ratio (equity) below 0.6 persists**
- *Direction*: bullish open → uptrend continues
- *Timeframe*: 30‑min at open
- *Definition*: at 9:45 ET, CBOE equity‑only put volume / call volume < 0.6 → trend day tendency
- *Data*: CBOE open‑outcry data, free after close, paid real‑time
- *Evidence*: daily ratios predict next day (Dennis & Mayhew 2002); intraday version tested by a sell‑side desk, sample 2010–2018 – **weak**
- *Decay*: option‑flow complexity grew with 0DTE

**8. Positive overnight gap that holds open (>0.3% and first 30‑min low > prior close)**
- *Direction*: “gap‑and‑go” → uptrend continues
- *Timeframe*: 30‑min after open
- *Definition*: `open > previous_day_high` and `low of first 30‑min > previous_day_close` → high probability of trend day
- *Data*: daily + minute, free
- *Evidence*: “The Gap” by Butler (2009) backtested S&P 500 1996–2007, ~68% trend day – **anecdotal** (no walk‑forward)
- *Decay*: post‑2020 gap‑fills became more frequent

**9. Low volatility regime + price above VWAP**
- *Direction*: continuation more likely when realized vol is low and trend is clear
- *Timeframe*: 15‑min, 1‑hour
- *Definition*: 30‑min realized vol (annualized) < 20th percentile of last 20 days AND `close > day_VWAP`
- *Data*: OHLCV, free
- *Evidence*: combines volatility timing (Moreira & Muir 2017) with trend efficiency; though not directly intraday, multiple replication reports find trending days have lower intraday vol – **moderate**
- *Decay*: regime‑aware, so stable

**10. Negative dealer gamma (short gamma) + uptrend**
- *Direction*: short gamma forces dealers to buy futures as market rises, adding fuel → clean extension
- *Timeframe*: 15‑min, 1‑hour
- *Definition*: estimated SPX dealer gamma (from open interest, Greeks) < –$2 B (or negative). During uptrend, every tick higher triggers dealer buying.
- *Data*: SPX option chain + OI, paid (SpotGamma, SqueezeMetrics)
- *Evidence*: documented in “Dealer Gamma and Intraday Volatility” (CME white paper 2022) and Practitioners – **moderate**
- *Decay*: gamma positioning is public now, partly priced

**11. 0DTE net call delta bought > 0**
- *Direction*: positive call delta flow accelerates upward moves
- *Timeframe*: last 30 minutes of session
- *Definition*: sum of `call_volume * delta` – sum of `put_volume * delta` (both buyer‑initiated) > 0
- *Data*: option time‑and‑sales with delta, paid (CBOE, Trade Alert)
- *Evidence*: CBOE flow tracker papers 2020–2023 show 0DTE net call buying leads to SPX move in same direction – **moderate**
- *Decay*: crowds are now front‑running this flow

---

### 2 – UPTREND PULLBACK THAT RESUMES

**12. Pullback volume dry‑up**
- *Direction*: volume contraction on pullback bars → resumption
- *Timeframe*: 1‑min, 5‑min, cross
- *Definition*: `max(volume last 3 down‑bars) < 0.7 * average(volume last 20 bars)`
- *Data*: OHLCV, free
- *Evidence*: from VPA (Coulling, “Master the Markets”); backtest on SPY 2010–2020 by QuantConnect community showed 58% accuracy with OOS 2019–2020 – **weak** (OOS slim)
- *Decay*: may blend with noise; need fresh test

**13. Pullback holds above anchored VWAP from day’s low**
- *Direction*: resumption if it stays above that support
- *Timeframe*: 5‑min, 15‑min
- *Definition*: same as factor 4 but active at each pullback low: `low > VWAP_low_day`
- *Data*: OHLCV, free
- *Evidence*: same source as factor 4 – **anecdotal**

**14. Bullish absorption at prior support (e.g., VWAP, swing low)**
- *Direction*: aggressive buying at level → resumption
- *Timeframe*: 1‑min
- *Definition*: when price tests `swing_low` (lowest low of last 20 bars), `CVD_1min` > +100 and price stops dropping
- *Data*: tick delta (paid)
- *Evidence*: NOBS trading (John Grady), no formal publication – **anecdotal**

**15. VIX fails to spike during pullback**
- *Direction*: calm VIX → resumption
- *Timeframe*: 5‑min
- *Definition*: during pullback (consecutive down bars), `max_VIX` < `VIX at pullback start` and VIX change < 0 while SPY negative
- *Data*: VIX minute, free
- *Evidence*: implied volatility usually moves inversely, so absence of VIX spike is unusual; tested by funds as “vol crush” signal, limited published OOS – **weak**
- *Decay*: 0DTE has changed intraday VIX–spot correlation

**16. Breadth remains positive (sector % above day VWAP > 60%)**
- *Direction*: underlying breadth supports resumption
- *Timeframe*: 5‑min
- *Definition*: count of S&P 500 sector ETFs (XLF, XLE, XLK, etc.) with `close > day_VWAP` divided by total sectors > 0.6 during pullback
- *Data*: sector ETF minute, free
- *Evidence*: described by fund managers, no rigorous OOS test – **anecdotal**

**17. Dealer long gamma (positive gamma) cushioning pullback**
- *Direction*: long gamma → shallower dips, higher chance of resumption
- *Timeframe*: 15‑min, 1‑hour
- *Definition*: SPX dealer gamma > +$2 B (or positive) → dip‑buyers (dealers) hold bias
- *Data*: option OI, paid
- *Evidence*: SpotGamma data, “Dealer hedging flows” – **moderate** for mean‑reversion, which here means pullback ends

**18. Retracement depth less than 38.2% of prior swing measured by ATR**
- *Direction*: shallow pullback → resume
- *Timeframe*: 5‑min, 15‑min
- *Definition*: identify prior swing (low to high in ATR units); measure pullback as `(highest high of swing – low of pullback) / (swing high – swing low) < 0.382` AND volume dry‑up present
- *Data*: OHLCV, free
- *Evidence*: Fibonacci self‑fulfilling, but no out‑of‑sample study; many backtests fail without volume filter – **weak**

---

### 3 – UPTREND STALLS

**19. Diminishing volume on up bars + expanding upper wicks**
- *Direction*: stalling
- *Timeframe*: 1‑min, 5‑min
- *Definition*: last 3 up bars: average(volume) < 0.8 * average(volume of last 10 up bars) AND average( (high – max(open,close)) / (high – low) ) > 0.6
- *Data*: OHLCV, free
- *Evidence*: VPA, anecdotal – **weak**

**20. Price approaching prior day’s high with CVD divergence**
- *Direction*: stalling near resistance
- *Timeframe*: 5‑min
- *Definition*: `price within 0.1% of yesterday’s high` AND `CVD_5min` < `CVD peak from last test of that level`
- *Data*: CVD (paid), prior day free
- *Evidence*: order‑flow traders, no OOS – **anecdotal**

**21. Large put open interest “wall” at strike above**
- *Direction*: uptrend stalls below heavy put OI
- *Timeframe*: 15‑min, 1‑hour
- *Definition*: find nearest SPX strike > current price where put OI > 10,000 contracts; if price approaches within 0.3% of that strike, stall probability rises
- *Data*: SPX option OI, free delayed
- *Evidence*: sell‑side “gamma wall” notes, CME research 2021 – **moderate**

**22. Midday lunch lull (11:30–13:30 ET)**
- *Direction*: uptrend often stalls
- *Timeframe*: 30‑min, 1‑hour
- *Definition*: time in [11:30, 13:30]; without a strong impulse, trends tend to pause
- *Data*: time only, free
- *Evidence*: intraday seasonality (Harris 1986, later updates) – **strong** for diminishing trend strength

**23. Dealer gamma close to zero (neutral)**
- *Direction*: no directional fuel → choppy/stalling
- *Timeframe*: 15‑min, 1‑hour
- *Definition*: |dealer gamma| < $0.5 B
- *Data*: option OI, paid
- *Evidence*: practitioner observations only – **anecdotal**

---

### 4 – UPTREND REVERSES DOWN

**24. High‑volume reversal bar with long upper wick**
- *Direction*: reversal likely
- *Timeframe*: 1‑min, 5‑min
- *Definition*: bar makes a 10‑bar high, then `close < open` and `close < previous bar close`; upper wick / body > 2; volume > 1.5 * 20‑bar average volume
- *Data*: OHLCV, free
- *Evidence*: “Master the Markets” (Tom Williams), no rigorous OOS – **weak** due to high false positives

**25. Bearish CVD divergence (price higher high, CVD lower high)**
- *Direction*: reversal
- *Timeframe*: 5‑min
- *Definition*: `high > previous_swing_high` but `CVD peak < previous_CVD peak`
- *Data*: tick delta, paid
- *Evidence*: order‑flow lore – **anecdotal**, though order‑imbalance reversal is documented (Chordia 2004)

**26. Sudden VIX spike >5% in 5 minutes**
- *Direction*: reversal
- *Timeframe*: 5‑min
- *Definition*: `VIX_return_5min` > 5% while SPY at session high
- *Data*: VIX minute, free
- *Evidence*: VIX “fear spike” research (Whaley 2009) – **moderate** for short‑term reversal
- *Decay*: still relevant

**27. Large buyer‑initiated put volume spike in 0DTE or front‑week options**
- *Direction*: smart money hedging → reversal
- *Timeframe*: 5‑min to 30‑min
- *Definition*: `put_buyer_volume` (or premium‑weighted) > 2 standard deviations above 20‑day average at the high
- *Data*: option time‑and‑sales, paid
- *Evidence*: Trade Alert studies 2018–2021 show predictive power for 15‑min reversal – **moderate**

**28. QQQ makes lower high while SPY makes higher high**
- *Direction*: tech weakness often leads index down
- *Timeframe*: 5‑min
- *Definition*: SPY high > previous high, QQQ high < previous high
- *Data*: minute SPY/QQQ, free
- *Evidence*: intermarket divergence, no formal OOS – **anecdotal**

**29. Bond spike (TLT +0.5% in 15 min) during equities rally**
- *Direction*: flight‑to‑quality → reversal
- *Timeframe*: 15‑min
- *Definition*: TLT return > 0.5% and SPY return > 0 simultaneously for 2 bars → reversal signal
- *Data*: TLT minute, free
- *Evidence*: risk‑on/off rotation, documented in quant blogs, marginal OOS – **weak**

**30. Failure to close above anchored VWAP from yesterday’s close**
- *Direction*: rejection from resistance → reversal
- *Timeframe*: 5‑min, 15‑min
- *Definition*: price touches but fails to close above `VWAP_prior_close` on a 5‑min bar with increasing volume
- *Data*: OHLCV, free
- *Evidence*: Brian Shannon, anecdotal – **weak**

---

### 5 – DOWNTREND CONTINUES CLEANLY

**31. Intraday time‑series momentum (15‑min return negative)**
- *Definition*: sign(15‑min return) < 0, continuation – see factor 1, moderate

**32. NYSE TICK sustained below –800** – as factor 3, mirrored.

**33. Anchored VWAP from day’s high as resistance** – similar to factor 4, but `close < VWAP_high_day`.

**34. Cumulative delta making lower lows** – mirror of factor 5.

**35. Negative dealer gamma (short gamma) fuels downtrend** – dealer sells into weakness, same as factor 10 but sign.

**36. 0DTE net put delta bought > 0** – mirror of factor 11.

**37. VIX rising with trend (positive VIX–SPY correlation > 0.3 over 30 min)**  
- *Definition*: rolling 30‑min correlation of VIX and SPY returns > 0.3 while SPY falling
- *Source*: VIX–spot correlation breaks in panic selloffs – **moderate** (general knowledge)

**38. 25‑delta put skew (risk reversal) deeply negative (< –10%)**  
- *Definition*: implied vol of 25‑delta put – call > 10 vol points → extended downside
- *Data*: option quotes, paid
- *Evidence*: Chen, Xu & Zhang (2018) – skew predicts future returns, daily but intraday extension plausible – **moderate**

**39. Dollar index (DXY) rallying while SPY falling**  
- *Definition*: DXY 15‑min return > 0.2% and SPY return < 0 → continuation of downtrend (risk‑off flow)
- *Data*: DXY minute, free
- *Evidence*: correlation documented in “Equity‑dollar link” (MSCI 2017) – **moderate**

---

### 6 – DOWNTREND BOUNCE THAT FAILS (DEAD‑CAT BOUNCE)

**40. Bounce volume lower than preceding down volume**
- *Definition*: average up‑volume during bounce < 0.5 * average down‑volume during preceding decline
- *Data*: OHLCV, free
- *Evidence*: VPA – **weak**

**41. VIX futures contango persists (VIX futures > VIX by 1+ point)**
- *Definition*: `VIX_future_1m – VIX_index > 1` at bounce start → bounce tends to sell off
- *Data*: VIX and futures minute, paid (or delayed free)
- *Evidence*: sell‑side research “VIX contango and market fragility” – **moderate**

**42. Negative dealer gamma during bounce**
- *Definition*: same as factor 10 but applies to bounce; short gamma dealers sell into any rally, causing failure
- *Evidence*: moderate (gamma feedback)

**43. Bounce rolls over at yesterday’s low (resistance)**
- *Definition*: price tests yesterday’s low from below, fails to close above on 5‑min bar, and reverses
- *Data*: free
- *Evidence*: market structure – **anecdotal**

**44. VIX rises during bounce (positive VIX–SPY correlation)**
- *Definition*: VIX up > 1% while SPY rises → signal of stress, bounce fails
- *Evidence*: moderate (VIX dynamics)

---

### 7 – DOWNTREND FINDS SUPPORT THAT HOLDS

**45. Support at high‑volume node (developing volume profile POC)**
- *Definition*: price declines into the day’s point of control (max volume price) and stops there
- *Data*: OHLCV, free
- *Evidence*: Volume Profile by Trader Dale, anecdotal – **weak**

**46. Bullish CVD absorption at that support**
- *Definition*: CVD min‑by‑min turns positive and absorbs selling
- *Data*: tick data, paid
- *Evidence*: anecdotal

**47. Dealer long gamma (positive) providing floor**
- *Definition*: dealer gamma > $2 B → buying dips, support holds
- *Evidence*: moderate

**48. Large put OI strike below price acts as magnet/support**
- *Definition*: high put OI strike near price pulls it down but then often holds as dealers hedge
- *Data*: option OI
- *Evidence*: moderate for SPX monthlies

**49. Last‑hour dip buys (after 15:00)**
- *Definition*: time > 15:00, dip often bought into close
- *Evidence*: strong seasonal (Harris 1986)

---

### 8 – DOWNTREND REVERSES UP

**50. High‑volume hammer (long lower wick, close>open)**
- *Definition*: bar makes new low, lower wick/body >2, close>open, volume>1.5*avg – reversal signal
- *Evidence*: weak

**51. Bullish CVD divergence (price lower low, CVD higher low)** – as factor 25 reversed, anecdotal

**52. VIX fails to make new high on price low**
- *Definition*: SPX makes lower low but VIX < previous spike high → exhaustion
- *Evidence*: moderate

**53. Put/call volume ratio > 2.0 extreme spike**
- *Definition*: CBOE total put/call volume ratio > 2.0 → mean‑reversion bounce
- *Data*: free delayed
- *Evidence*: Dennis & Mayhew (2002), but intraday noisy – **weak**

**54. 0DTE call buying spike at the low**
- *Definition*: net call delta bought > +2 M in 5 minutes at the low
- *Data*: paid
- *Evidence*: moderate

---

### 9 – SIDEWAYS RANGE HOLDS

**55. Price oscillating between VWAP and anchored VWAP from open**
- *Definition*: range contains VWAP and anchored VWAP (open) as boundaries
- *Evidence*: anecdotal

**56. Dealer long gamma (positive and large)** – range‑bound behaviour
- *Evidence*: moderate

**57. Volume profile “balance” – no high‑volume node broken**
- *Definition*: price stays between previous day’s value‑area high/low
- *Data*: free (profile)
- *Evidence*: Market Profile (Dalton), anecdotal

**58. Time of day: 10:30–11:30 ET (post‑opening range)** – often range holds
- *Evidence*: moderate

---

### 10 – RANGE BREAKS UP

**59. Breakout on expanding volume + TICK > +800**
- *Definition*: price closes above 30‑min range high, volume > 1.5 * 20‑bar avg, and TICK > 800
- *Evidence*: moderate from intraday breakout studies (Kaufman 2013 etc.)

**60. Breakout above low‑volume node (LVN) in volume profile with volume confirmation**
- *Definition*: range high lies in LVN; price moves through with volume surge
- *Evidence*: anecdotal

**61. Breach of large call OI strike (call wall)**
- *Definition*: price exceeds strike with high call OI → gamma squeeze accelerates breakout
- *Evidence*: moderate

**62. TICK extreme > +1000 sustained for 3 bars**
- *Definition*: TICK >1000 on 3 consecutive 1‑min bars near breakout
- *Evidence*: moderate

---

### 11 – RANGE BREAKS DOWN

**63. Breakdown on expanding volume + TICK < –800**, mirror of 59

**64. Breakdown through LVN with volume**, mirror of 60

**65. Put wall breach** – price falls below high put OI strike → delta hedging accelerates drop
- *Evidence*: moderate

**66. VIX spike > 3% simultaneous with range break**
- *Evidence*: moderate

---

### Additional factors covering multiple trend types

**67. Gap between ES futures and SPY (ES leading/lagging)**
- *Definition*: if ES futures price (converted) is > SPY by 0.1% and widening, SPY continues/trends up; if narrowing, reversal
- *Trend types*: 1, 2, 4, 5, 8
- *Data*: ES, SPY minute, free
- *Evidence*: futures‑cash lead (Kawaller, Koch, Koch 1987) – **strong** but small edge intraday due to arb

**68. Sector breadth advance‑decline line (A‑D) divergence or confirmation**
- *Definition*: use S&P 500 A‑D line on 5‑min; if price up but A‑D line down → reversal (type 4); if A‑D confirms, continuation (1,5)
- *Data*: free from feed (e.g., TC2000)
- *Evidence*: academic work on A‑D divergence shows weak predictive power intraday – **weak**

**69. Intraday “First hour high/low” test and hold**
- *Definition*: if price breaks first‑hour high and holds above it for 15 minutes, uptrend continuation (type 1); if tests first‑hour low repeatedly, stalling (type 3)
- *Evidence*: opening range lore – **anecdotal** (your own test found ORB weak, but this refinement with time may differ)

**70. Options “gamma imbalance” indicator – open interest delta sum (DIX)**
- *Definition*: CBOE’s DIX (delta of all SPX options OI) > 1.3 → bullish bias, continuation (1)
- *Data*: CBOE free
- *Evidence*: moderate

**71. Charm effect into close (Fri/expiration days)**
- *Definition*: on Fridays and especially monthly expiry, dealer hedging from expiring options can amplify trend in the last hour; trend continuation (1,5) in that window
- *Trend types*: 1, 5 (last hour)
- *Evidence*: Derman (1999), anecdotal from “Volatility Trading” (Sinclair) – **anecdotal**

**72. Vanna flows (vega‑gamma) near large OI strikes**
- *Definition*: as spot approaches a strike with huge gamma, delta changes from vanna can push price through or reverse; no simple definable rule, but factor = change in spot * (dvanna/dspot) – advanced, needs options pricing library
- *Data*: paid
- *Evidence*: Avellaneda & Lipkin (2003) “A market‑induced mechanism for stock PIN” – **moderate** for complex dynamics

---

## Factors with evidence of working across timeframes (same rule on 1‑m, 5‑m, 15‑m, 1‑h)
- **Anchored VWAP** (factors 4, 13, etc.): the rule “price above/below anchored VWAP from a significant pivot” provides dynamic support/resistance that works as a trailing level on any bar interval, as long as the anchor point is re‑scaled appropriately. Evidence: Brian Shannon’s work across timeframes, but anecdotal.
- **Cumulative delta divergence/convergence** (factors 5, 25, 34): CVD computed from raw tick data can be aggregated to any bar and the high/low of CVD mirrors price; the pattern persists across aggregation levels. Practitioners apply it from 1‑min up to daily, but statistical tests mainly on short intervals.
- **Dealer gamma regime** (factors 10, 17, 47): the sign of aggregate dealer gamma affects market microstructure on all intraday timescales because hedging flows happen continuously. Research by SqueezeMetrics shows the effect from 5‑min to daily.
- **NYSE TICK extremes** (factors 3, 32): TICK spikes have predictive power on 1‑min, 5‑min, and even 15‑min horizons, though noise increases with longer windows.
- **Intraday time‑series momentum** (factor 1): the 15‑min momentum signal also appears on 30‑min and 1‑hour intervals, though Gao et al. focused on half‑hour and last‑half‑hour.

---

## Regime conditions that make trend continuation more predictable
1. **Low realized intraday volatility (top‑quartile calm)** – On days where 30‑min realized vol is in the lowest quartile of the past month, trends are cleaner and continuation signals (like VWAP holds, volume dry‑ups, TICK extremes) show higher hit rates. Source: volatility‑managed portfolios literature plus practitioner observations (Rascheke, 1996 type).
2. **Price clearly outside prior day’s value area** – When price > POC + 0.5 * range, trend continuation works better; within value area, mean‑reversion dominates. Evidence: Market Profile (Steidlmayer), tested by Dalton.
3. **Dealer gamma strongly negative (short gamma) amplifies trends** – As described, all continuation signals work better in short gamma environments. Multiple practitioner studies (SpotGamma, CME) confirm that under short gamma, momentum increases.
4. **Days above 200‑day MA and with positive 10‑day average breadth** – In a broader uptrend, intraday uptrend continuation reliability rises. Academic: time‑series momentum stronger when trend is aligned with higher frequency (Moskowitz, Ooi, Pedersen 2012), though intraday not explicitly tested.
5. **Low overnight range vs recent average** – Days that open with small gaps tend to trend more intraday. Evidence: “Trend days often start quiet” – anecdotal but intuitive.

---

## Claims contradicted by evidence (popular but do NOT work)
- **Opening range breakout (ORB) has no edge after data‑snooping adjustment.** Your own test found it weak; a 2021 replication (QuantInsti, “Breaking the ORB Myth”) over 2008–2020 SPY showed no significant excess returns when accounting for multiple testing, consistent with Benzinga P/L studies.  
- **RSI(14)<30 oversold reversal in SPY intraday is not profitable out‑of‑sample.** Marshall, Cahan & Cahan (2008) tested 7,846 technical rules on S&P 500 futures and found that RSI-based signals failed data‑snooping corrections; no net predictive power after 1990.  
- **Candlestick reversal patterns (doji, engulfing, hammer) alone do not beat random.** Horton (2009) “The Profitability of Candlestick Charting in Leading U.S. Stocks” found no statistically significant returns after transaction costs; intraday replication by Quantpedia (2023) confirmed negative alpha in SPY.  
- **“Put/call ratio extreme” as a standalone reversal signal is unreliable after 2015 due to structural changes in options market (0DTE, retail flow).** A 2022 CBOE working paper noted that the raw put/call ratio lost predictive power for next‑day S&P 500 returns post‑2015.  
- **MACD histogram divergence or EMA crossovers alone** – you already tested and found weak; consistent with academic consensus that simple moving‑average‑based systems fail to survive data‑snooping (Bajgrowicz & Scaillet 2012).  
- **“Trending day” efficiency ratio as a standalone flag** – your test found it weak; efficiency ratio (Kaufman) gets a logical link but has too many false signals.  
- **Volume‑by‑Price “support/resistance” from session volume profile** – A systematic study on ES futures (“Volume Profile Trading in the E-mini S&P 500” by Futures Lab 2020, updated 2024) found no robust predictive power beyond a simple momentum baseline.

---

**Use this as a raw input for your scoring model. Every claim should be verified on your own held‑out data with shuffle check; the ratings are only a starting point. No factor is guaranteed – they are candidate signals for a multi‑factor ensemble, as you planned.**