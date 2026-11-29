# Layer 4 setups from open-access papers (intraday / short-horizon S&P 500)

Compiled 22 Nov 2026. Every number below is the authors' claim as printed in the source, not verified by us,
unless a line says otherwise. "Not specified" means the source gives no number. Our test window is SPY 1-minute
bars 2016-2023 (regular hours only unless stated).

## Index

| # | Paper | Access | Methods |
|---|---|---|---|
| P1 | Zarattini, Aziz & Barbon (2024/25), Beat the Market: intraday momentum on SPY | full text | 6 |
| P2 | Zarattini & Aziz (2023), VWAP: the Holy Grail for day trading systems | full text | 1 |
| P3 | Zarattini, Barbon & Aziz (2024), A profitable day trading strategy for the U.S. equity market (ORB, Stocks in Play) | full text | 2 |
| P4 | Gao, Han, Li & Zhou (2018), Market intraday momentum (JFE) | abstract only (rule details taken from P5's full-text replication) | 1 |
| P5 | Baltussen, Da, Lammers & Martens (2021), Hedging demand and market intraday momentum (JFE) | full text | 3 |
| P6 | Lucca & Moench (2011, rev. 2013), The pre-FOMC announcement drift (NY Fed SR 512) | full text | 1 |
| P7 | Boyarchenko, Larsen & Whelan (2020, rev. 2022), The overnight drift (NY Fed SR 917) | full text | 2 |
| P8 | Baltussen, Terstegge & Whelan (Jan 2024 version), The derivative payoff bias | full text (AFA conference copy) | 1 |
| P9 | Heston, Korajczyk & Sadka (2010), Intraday patterns in the cross-section of stock returns | full text (arXiv) | 1 |
| P10 | Baltussen, Da & Soebhag (Sep 2026 version), End-of-day reversal | full text (author site) | 1 |
| P11 | Lou, Polk & Skouras (2019), A tug of war: overnight versus intraday expected returns (JFE) | full text (author site) | 1 |
| - | Later-evidence sources used inside entries: Rosa (2022, JFM) abstract; Li, Sakkas & Urquhart (2022, JFM) abstract; Kurov, Wolfe & Gilbert (2021, FRL) abstract; NY Fed Liberty Street posts (2018, 2026) | abstract / blog only | 0 |

Total: 20 methods from 11 papers.

Not read in full: Gao et al. (2018) (no author-hosted or official free copy found; copies on forum and document-sharing
sites were not used), Rosa (2022), Li-Sakkas-Urquhart (2022), Kurov et al. (2021) (abstracts only). Zarattini & Aziz,
"Can Day Trading Really Be Profitable?" (SSRN 4416622, ORB on QQQ/TQQQ) was not opened; P3 builds on it.
No open-access academic paper with exact SPY opening-gap or gap-fill rules was found (search returned only practitioner
blogs and a thesis on single stocks); the closest open-access gap-type rule is P8 (3rd-Friday overnight spike and reversal).

---

## P1. Zarattini, Aziz & Barbon - Beat the Market (SPY intraday momentum)

```
Layer: 4
Method name: Noise Area breakout, base version (stop at the opposite band)
Source: Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", working paper, first version 10 May 2024, this version 3 Feb 2025; SSRN 4824172 / Swiss Finance Institute RP 24-97. Free PDF: https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content . Section 3 (pp. 6-11), Table 1, Table 4, Figures 1-4.
Access: full text
What it claims to identify or do: Treats moves from the open that are smaller than the usual move at that time of day as noise, and follows the market once price leaves that band.
Exact rule:
  1. For each of the previous 14 days (i = 1..14) and each clock time HH:MM, compute move = |Close(t-i, HH:MM) / Open(t-i, 09:30) - 1|.
  2. sigma(HH:MM) = average of those 14 moves for that clock time.
  3. Gap-adjusted bands for today: Upper(HH:MM) = max(Open(t, 09:30), Close(t-1, 16:00)) x (1 + VM x sigma(HH:MM)); Lower(HH:MM) = min(Open(t, 09:30), Close(t-1, 16:00)) x (1 - VM x sigma(HH:MM)). Base case VM = 1.
  4. Decisions only at HH:00 and HH:30 (first decision 10:00). If price is above Upper, go long; below Lower, go short; inside, stay flat.
  5. Exit when price crosses the opposite band (checked only at HH:00 / HH:30); on that cross, close and open the opposite position.
  6. Close everything at 16:00. No overnight positions.
  7. Size: shares = equity at end of day t-1 / Open(t, 09:30) (100% notional, no leverage).
  8. Costs: $0.0035 per share commission (about 20% of days at $0.0020 because of volume tiers) plus $0.001 per share slippage.
Timeframes / market / period tested: SPY, 1-minute OHLCV from IQFeed, May 2007 to April 2024; decisions on a 30-minute grid.
Inputs needed: SPY 1-minute OHLC (regular hours), previous close, 14-day history of the same-clock-time moves.
Parameters the authors leave open: lookback (14 days, not varied in the paper); decision grid (30 min, not varied); VM (Figure 9 tests a range; Sharpe best near 1.5, total return falls as VM rises; paper uses 1).
Reported result: total return 178%, annual 6.2%, vol 10.9%, Sharpe 0.61, daily hit ratio 54%, MDD 21%, alpha 7.1%/yr, beta -0.05 (Table 1); 5,494 trades, 1.3 trades/day, trade hit ratio 53%, worst trade -8.6% (13 Nov 2008), worst day -10.33%, negative skew (Table 4, Table A1). Net of commission and slippage; whole sample in-sample, no hold-out. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found. CXO Advisory and a TradingView script replicate the idea (not checked). The paper itself has no hold-out period.
How it could be measured on SPY 1-minute data 2016-2023: build the 390-minute sigma profile from the prior 14 sessions, compute bands each day, evaluate only at the :00/:30 bars (use the bar close at HH:MM, execute at the next bar open), flatten at 15:59/16:00. Drop half-days or handle their shorter profile. Report by year to see whether 2016-2023 differs from 2007-2015.
Notes: Uses absolute move in sigma, so bands are symmetric. Half-day sessions are not discussed. Their "Close(t-1, 16:00)" means the regular-hours close.
```

```
Layer: 4
Method name: Noise Area breakout with trailing stop at max/min(current band, VWAP)
Source: same paper as above, Section 3 (pp. 12-14), Figure 5, Table 2, Table 4.
Access: full text
What it claims to identify or do: Same entries as the base version but exits earlier when the move fails, using the current band and session VWAP as a trailing stop.
Exact rule:
  1. Entries exactly as the base version (bands, VM = 1, decisions at HH:00 and HH:30 only, first at 10:00).
  2. Long stop at time HH:MM = max(Upper(HH:MM), VWAP(HH:MM)); short stop = min(Lower(HH:MM), VWAP(HH:MM)). VWAP uses regular-hours data only.
  3. Stops are checked only at HH:00 / HH:30. If price is beyond the stop, close; a new position can be opened at a later half-hour mark if price is again outside the bands.
  4. Close all at 16:00. Size 100% of prior-day equity; same costs as base.
Timeframes / market / period tested: SPY 1-minute, May 2007 - April 2024, 30-minute decision grid.
Inputs needed: as base, plus session VWAP from 1-minute bars (their VWAP paper uses the average of high, low, close times volume).
Parameters the authors leave open: VM (as above); decision grid; whether VWAP or band alone is better (Figure 5 shows band-only as an intermediate step; full-sample stats are given only for band+VWAP).
Reported result: total 380%, annual 9.7%, vol 7.7%, Sharpe 1.24, daily hit 43%, MDD 12%, alpha 9.9%/yr, beta -0.03 (Table 2); 7,668 trades, 1.8 trades/day, trade hit 37%, worst trade -4.0% (18 Mar 2020), best +4.6% (Table 4); skew moves from -1.24 to +1.29; worst day -4.8%. Net of costs; in-sample. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found.
How it could be measured on SPY 1-minute data 2016-2023: as base; add cumulative session VWAP; compare base vs band-only vs band+VWAP stops on the same entries, by year.
Notes: The stop is evaluated on the 30-minute grid, not on every minute; an intrabar stop would give different results.
```

```
Layer: 4
Method name: Volatility-targeted sizing for the Noise Area strategy
Source: same paper, Section 3 (pp. 14-16), Table 3, Table 4, Figure 7.
Access: full text
What it claims to identify or do: Scales daily exposure so that SPY's recent daily volatility maps to a 2% target, capped at 4x leverage.
Exact rule:
  1. sigma_SPY(t) = sample standard deviation (divisor 13) of SPY daily returns over the previous 14 days.
  2. shares(t) = equity(t-1) x min(4, 0.02 / sigma_SPY(t)) / Open(t, 09:30).
  3. Entries and exits as the band+VWAP version.
Timeframes / market / period tested: SPY, May 2007 - April 2024.
Inputs needed: 14 prior daily returns (the paper writes ret(t-i); close-to-close is implied, not stated).
Parameters the authors leave open: target 2% (not varied); leverage cap 4 (set by broker rules); 14-day window (not varied).
Reported result: total 1,985%, annual 19.6%, vol 14.3%, Sharpe 1.33, daily hit 43%, MDD 25%, alpha 19.6%/yr, beta -0.07 (Table 3); worst trade -2.9% (31 Jul 2013), best +9.1% (10 Oct 2018) (Table 4). Net of costs; in-sample. Authors' claim, unverified.
Out-of-sample / later evidence: CXO Advisory repeats the headline numbers (secondary, not independent).
How it could be measured on SPY 1-minute data 2016-2023: daily close-to-close returns from the 16:00 bar; apply the multiplier to the same trade list; for an options (0DTE) project, read the multiplier as a risk-budget scaler, not share count.
Notes: A sizing overlay, not an entry signal; it changes returns mostly through leverage on calm days.
```

```
Layer: 4
Method name: Day filter by prior daily bar pattern (NR4, NR7, Triangle, inside/outside, trend, big tail, strong/weak close)
Source: same paper, Section 4.2 (pp. 18-20), Table 5.
Access: full text
What it claims to identify or do: Tests whether well-known daily bar patterns raise or lower the next intraday-momentum day's profit.
Exact rule (pattern definitions as printed; the strategy itself is the band+VWAP + vol-target version):
  - NR4: day range (high - low) is the smallest of the last 4 days. NR7: smallest of the last 7.
  - Inside day: high below the previous high and low above the previous low. Outside day: high above the previous high and low below the previous low.
  - Triangle: high below the highs of the previous 2 days and low above the lows of the previous 2 days.
  - Trend day: open below the 15th percentile of the day's range and close above the 85th percentile (bullish; reverse for bearish), and the range exceeds the 14-day average range.
  - Big tail: hammer or reverse hammer; open and close both in the top 75th percentile of the range (or the reverse).
  - Strong/weak close: close above the 90th percentile or below the 10th percentile of the range.
  - Rule suggested by the authors: trade every day, but consider larger size after NR4, NR7 or Triangle days.
Timeframes / market / period tested: SPY, May 2007 - April 2024; daily bars from the same data.
Inputs needed: daily OHLC.
Parameters the authors leave open: which pattern day is used (the text says sizing "after observing" the pattern, implying the prior day; not stated explicitly); size uplift not specified.
Reported result (avg PnL per day in bp, t-stat, hit, Sharpe): unconditional 2,620 days, 12 bp, t 5.34, 43%, 1.7; NR4 660 days, 22 bp, t 5.14, 45%, 3.2; NR7 367, 16 bp, t 3.07, 2.5; Triangle 664, 14 bp, t 3.19, 2.0; strong/weak close 422, 14 bp, t 2.04, 1.6; big tail 85, 19 bp, t 1.17; outside 260, 7 bp, t 1.05; inside 260, 5 bp, t 0.85; trend 215, -2 bp, t -0.24. In-sample; net of costs. Authors' claim, unverified.
Out-of-sample / later evidence: none found.
How it could be measured on SPY 1-minute data 2016-2023: tag each day by the prior day's pattern from daily OHLC built from 1-minute bars; compare the strategy's day PnL by tag with a t-test; correct for testing 8 patterns.
Notes: NR4 and NR7 overlap heavily with Triangle; the counts are days with a position, not all days.
```

```
Layer: 4
Method name: 5-day RSI as a dealer-gamma proxy for intraday momentum days
Source: same paper, Section 4.5 (pp. 23-24).
Access: full text
What it claims to identify or do: Low short-term RSI (market recently fell) proxies dealers being short gamma, which should favour intraday trend days.
Exact rule:
  1. Compute SPY 5-day RSI at the previous day's close.
  2. Regress the strategy's daily return (bp) on RSI(t-1). The paper gives no trading threshold; the implied use is to size up when RSI(t-1) is low and down when high.
Timeframes / market / period tested: SPY, May 2007 - April 2024.
Inputs needed: SPY daily closes.
Parameters the authors leave open: RSI length (5 used, not varied); RSI smoothing method not specified; no cut-off levels given.
Reported result: slope -3.25 bp of strategy return per RSI point, p = 0.001. In-sample. Authors' claim, unverified.
Out-of-sample / later evidence: P5 tests a direct gamma measure (net gamma exposure) and finds momentum in the last half hour only on negative-gamma days (see P5 entries); that is consistent with the sign but not a test of this proxy.
How it could be measured on SPY 1-minute data 2016-2023: compute RSI(5) on daily closes (state the smoothing used), bucket days into RSI terciles, compare intraday-momentum PnL; check the slope on 2016-2023 only.
Notes: RSI(5) is also a plain mean-reversion signal for the next day's close-to-close return, so the effect may not be gamma.
```

```
Layer: 4
Method name: VIX-at-open and weekday conditioning of intraday momentum
Source: same paper, Sections 4.1 and 4.3 (pp. 17-21), Figure 8, Table 6.
Access: full text
What it claims to identify or do: Intraday momentum earns more on high-VIX days and on Wednesday-Friday.
Exact rule: classify each day by the VIX value at the 09:30 open (thresholds read from Figure 8) and by weekday; compare strategy Sharpe ratios. No trading threshold is prescribed.
Timeframes / market / period tested: SPY and VIX 1-minute, May 2007 - April 2024.
Inputs needed: VIX at the open; weekday.
Parameters the authors leave open: VIX cut-offs (Figure 8 shows a ladder of thresholds; exact grid not printed in text).
Reported result: Sharpe about 1.50 for days with VIX above 6 (i.e. nearly all days) and about 3.50 for VIX above 40, falling again at higher levels (few observations). Weekday (avg bp, t, Sharpe): Mon 9 bp, t 1.84, 1.4; Tue 9, t 2.00, 1.4; Wed 18, t 3.42, 2.4; Thu 12, t 2.39, 1.6; Fri 13, t 2.39, 1.7. Authors link Wednesday to FOMC days. In-sample. Authors' claim, unverified.
Out-of-sample / later evidence: P4 abstract reports intraday momentum is stronger on more volatile and high-volume days (different rule, same direction). Rosa (2022, abstract) finds predictability is regime dependent.
How it could be measured on SPY 1-minute data 2016-2023: need VIX at 09:30 (1-minute VIX or the VIX open); bucket by VIX quantiles rather than fixed levels because 2016-2023 has few days above 40.
Notes: Data we may lack: intraday VIX. The weekday split has no stated hypothesis beyond FOMC Wednesdays.
```

---

## P2. Zarattini & Aziz - VWAP trend trading

```
Layer: 4
Method name: VWAP trend trading, stop-and-reverse on 1-minute closes
Source: Zarattini & Aziz, "Volume Weighted Average Price (VWAP): The Holy Grail for Day Trading Systems", working paper, Nov 2023; SSRN 4631351. Free PDF: https://concretumgroup.com/wp-content/uploads/2026/02/Volume-Weighted-Average-Price.pdf . Sections 2-3.7, Tables 1-4.
Access: full text
What it claims to identify or do: Price above session VWAP marks net buying pressure that tends to persist minute to minute; the system is always long above and short below.
Exact rule:
  1. VWAP = cumulative sum of ((high + low + close)/3 x volume) / cumulative volume, from 09:30, regular hours only.
  2. At 09:31:00 (after the first 1-minute bar closes): if price is above VWAP, buy; if below, sell short.
  3. Exit (and reverse) only when a 1-minute bar CLOSES on the other side of VWAP; a cross that does not close beyond VWAP is ignored. Entry/exit at the start of the next 1-minute bar.
  4. Always in a position from 09:31 to 16:00 (many trades per day). Close at 16:00.
  5. Size: 100% of equity, no leverage (stop distance is not fixed, so fixed-risk sizing is not used).
  6. Costs: $0.0005 per share commission; no slippage assumed.
Timeframes / market / period tested: QQQ and TQQQ, 1-minute bars, 2 Jan 2018 - 28 Sep 2023.
Inputs needed: 1-minute OHLCV.
Parameters the authors leave open: bar size (they say 5-minute bars could be used; not tested); commission level (footnote warns higher commissions hurt).
Reported result: QQQ: $25,000 to $192,656, total 671%, annual 43%, vol 18%, Sharpe 2.1, MDD 9.4%, alpha 38%/yr (t > 5), beta not different from 0 (Table 1). TQQQ: 8,242%, annual 116%, vol 54%, Sharpe 1.7, MDD 36.1% (Table 2). About 22,000 trades (21,967 on QQQ), commissions $6,547 on QQQ; trade hit ratio about 17% (Section 3.7). Net of commission, no slippage; in-sample. Authors' claim, unverified.
Out-of-sample / later evidence: none independent; QuantConnect user reproductions exist (not checked). P1 reuses VWAP only as a stop.
How it could be measured on SPY 1-minute data 2016-2023: run the identical rule on SPY; then add realistic costs (at least $0.001/share slippage as in P1, or half the 1-minute spread), because about 15 round trips a day make the result very cost sensitive.
Notes: Zero slippage with ~15 trades a day is the main weakness. Index ETF tested is QQQ, not SPY.
```

---

## P3. Zarattini, Barbon & Aziz - 5-minute ORB on Stocks in Play

```
Layer: 4
Method name: 5-minute opening range breakout in the direction of the first candle, stop at 10% of ATR
Source: Zarattini, Barbon & Aziz, "A Profitable Day Trading Strategy For The U.S. Equity Market", working paper, 16 Feb 2024; SSRN 4729284 / Swiss Finance Institute RP 24-98. Free PDF: https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content . Section 2 (pp. 5-11), Table 1.
Access: full text
What it claims to identify or do: The first 5 minutes show the day's supply/demand imbalance; trade a break of the 5-minute range only in that direction.
Exact rule:
  1. Universe filters each day: open > $5; 14-day average volume >= 1,000,000 shares; 14-day ATR > $0.50.
  2. First 5-minute bar (09:30-09:35): if close > open, place a buy stop at the 5-minute high (no shorts that day); if close < open, place a sell stop at the 5-minute low (no longs); if close = open (doji), no order.
  3. If filled, stop loss at 10% of the 14-day ATR from the fill price.
  4. No profit target; if not stopped, exit at 16:00.
  5. Size so that a stop-out loses 1% of capital on that position; total leverage capped at 4x.
  6. $25,000 start, $0.0035 per share commission; slippage not specified.
Timeframes / market / period tested: all US stocks (~7,000, survivorship-free, CRSP + IQFeed unadjusted intraday), 1 Jan 2016 - 31 Dec 2023.
Inputs needed: 1-minute (or 5-minute) bars, daily ATR(14), 14-day average volume.
Parameters the authors leave open: opening-range length (5, 15, 30, 60 min tested in Section 5); stop fraction of ATR (10% used; earlier QQQ paper studied others); profit target (none).
Reported result: all-stock base portfolio: total 29%, annual 3.2%, vol 6.6%, Sharpe 0.48, hit 41.4%, MDD 13%, worst day -0.8%, alpha 3.3%/yr, beta 0.01 (Table 1). Net of commission; in-sample. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found. The authors' earlier QQQ/TQQQ paper (SSRN 4416622, not read here) reports the same 5-minute ORB on QQQ.
How it could be measured on SPY 1-minute data 2016-2023: apply steps 2-5 to SPY alone (ATR from daily bars built from the minute data); stop-entry fill = first 1-minute bar whose high/low crosses the level, at the level or the bar open if gapped through; compare 5/15/30/60-minute ranges.
Notes: Tested on single stocks, not SPY; the all-stock version without a volume filter is weak.
```

```
Layer: 4
Method name: Relative volume of the opening range as a day/stock filter ("Stocks in Play"), with 5/15/30/60-minute variants
Source: same paper, Sections 3-5 (pp. 12-18), Figure 4, Tables 2-3.
Access: full text
What it claims to identify or do: Breakouts work when the opening range trades on unusually high volume versus the same window on recent days.
Exact rule:
  1. RelativeVolume(t) = volume in the first n minutes today / average volume in the first n minutes over the previous 14 days (n = 5 in the main case; n = 15, 30, 60 in the variants, each compared with its own window).
  2. Trade only when RelativeVolume >= 1.0 (100%), and only the top 20 stocks by RelativeVolume that day.
  3. Everything else as the base ORB (direction of the first n-minute candle, stop entry at the range high/low, 10% ATR stop, exit 16:00, 1% risk, 4x cap).
Timeframes / market / period tested: US stocks, 2016-2023.
Inputs needed: per-minute volume for the opening window and its 14-day history.
Parameters the authors leave open: RelVol threshold (100% used; Figure 4 shows PnL rising with RelVol); number of names (20); window length.
Reported result: average PnL per trade -0.02R when RelVol < 100%, 0.08R when > 100%, 0.38R when > 30x (Figure 4). Top-20 5-minute: total 1,637%, annual 41.6%, vol 14.8%, Sharpe 2.81, hit 48.4%, MDD 12%, worst day -1.61%, alpha 35.8%/yr, beta 0.00 (Table 2). 15-minute: 272%, 17.4%, Sharpe 1.43; 30-minute: 21%, 2.3%, Sharpe 0.21; 60-minute: 39%, 4.1%, Sharpe 0.40; equal-weight combo of four: 234%, 15.8%, Sharpe 1.99, MDD 7% (Table 3). Net of commission; in-sample. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found.
How it could be measured on SPY 1-minute data 2016-2023: for SPY there is no cross-section, so use step 1 as a day filter: trade the SPY 5-minute ORB only when the 09:30-09:35 volume is >= the 14-day average of the same window; test thresholds 1.0, 1.5, 2.0.
Notes: The SPY translation is ours, not the authors'. Opening volume in SPY is high on macro-news days (CPI, NFP), so the filter may mostly select news days.
```

---

## P4. Gao, Han, Li & Zhou - Market intraday momentum

```
Layer: 4
Method name: First half-hour (from prior close) predicts the last half-hour (Gao et al. rule)
Source: Gao, Han, Li & Zhou, "Market Intraday Momentum", Journal of Financial Economics 129(2), 2018, pp. 394-414. Abstract: https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 . Exact timing definitions below come from the full-text replication in P5 (Baltussen et al. 2021, Section 2, eqs. 1 and 12; Table 6), https://academicweb.nd.edu/~zda/intramom.pdf .
Access: abstract only (Gao et al.); rule as implemented in P5 (full text)
What it claims to identify or do: The return from yesterday's close to 30 minutes after today's open forecasts the sign of the last 30 minutes of the session.
Exact rule (P5 implementation):
  1. r_ONFH = Price(open + 30 min, today) / Close(yesterday) - 1 (for SPY/ES: 16:00 yesterday to 10:00 today).
  2. At 15:30: if r_ONFH > 0, be long from 15:30 to 16:00; otherwise short 15:30 to 16:00.
  3. Flat at 16:00. No size scaling, no stop.
Timeframes / market / period tested: Gao et al.: SPY high-frequency data 1993-2013 (abstract), plus ten other ETFs. P5: equity index futures, Dec 1974 - May 2020.
Inputs needed: prior close, 10:00 price, 15:30 and 16:00 prices.
Parameters the authors leave open: Gao abstract says the effect is stronger on high-volatility, high-volume, recession and major macro-news days (no thresholds in the abstract). Rosa (2022, abstract) says a version with signal thresholds beats an always-on version (thresholds not seen).
Reported result: P5 Table 6, equity index futures 1/N portfolio, gross of costs: annual 4.21%, vol 3.95%, Sharpe 1.07, daily success rate 0.55. Gao et al. numbers not read (abstract gives none). Authors' claim, unverified.
Out-of-sample / later evidence: Rosa (2022, J. Futures Markets 42(12), abstract only, https://ideas.repec.org/a/wly/jfutmk/v42y2022i12p2218-2234.html ): predictability disappears in the out-of-sample period; two regimes; thresholds help. Li, Sakkas & Urquhart (2022, J. Financial Markets 57, abstract only): intraday time-series momentum in most of 16 developed markets in and out of sample, stronger with low liquidity, high volatility and news. P1 (2025) says the classic last-30-minute rule is suboptimal and trades earlier.
How it could be measured on SPY 1-minute data 2016-2023: r_ONFH from the 16:00 bar of t-1 to the 09:59/10:00 bar; trade 15:30 to 15:59/16:00 close; report gross and after a cost of one cent per share per side; split by year and by realised-volatility tercile.
Notes: Open-access full text of Gao et al. was not found; their reported R-squared and strategy numbers were not read and are not quoted here.
```

---

## P5. Baltussen, Da, Lammers & Martens - Hedging demand and market intraday momentum

```
Layer: 4
Method name: Rest-of-day return (prior close to 15:30) predicts the last half-hour
Source: Baltussen, Da, Lammers & Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142(1), 2021, pp. 377-403. Author copy: https://academicweb.nd.edu/~zda/intramom.pdf . Section 2 eq. (2), Section 3.5 eq. (12), Table 2, Table 6, Figure 2.
Access: full text
What it claims to identify or do: The whole day's move up to 30 minutes before the close predicts the last 30 minutes in the same direction, which the authors tie to short-gamma hedging near the close.
Exact rule:
  1. r_ROD = Price(close - 30 min, today) / Close(yesterday) - 1 (S&P E-mini: uses the cash-session hours 09:30-16:00, so 16:00 yesterday to 15:30 today).
  2. If r_ROD > 0, long from 15:30 to 16:00; otherwise short.
  3. Flat at the close. No stops, no sizing rule.
  4. Data filters: drop non-business days, early-close days, days with volume under 100 contracts, non-positive prices.
Timeframes / market / period tested: over 60 futures (equity index, bond, commodity, currency), Dec 1974 - May 2020; S&P 500 futures in the equity group.
Inputs needed: prior close, 15:30 price, 16:00 price.
Parameters the authors leave open: none beyond the window definition; transaction costs not modelled (they say ES remains positive at a one-tick cost, number not given).
Reported result: Table 6, equity index futures 1/N portfolio, gross: annual 6.86%, vol 3.96%, Sharpe 1.73, success 0.55; always-long-last-half-hour benchmark 0.44%, Sharpe 0.11; buy-and-hold 8.76%, vol 17.29%, Sharpe 0.51. r_ROD beats r_ONFH in pooled regressions (highest t-value and OOS R-squared, Table 2) and in both 1974-1999 and 2000-2020 subsamples (Table 5). The predicted last-half-hour move reverts over the next days. Authors' claim, unverified.
Out-of-sample / later evidence: OOS R-squared reported with an expanding window (min 500 days) is positive for most equity contracts (Table B1, not read in detail). Rosa (2022, abstract) finds the related overnight-signal rule lost predictability out of sample. P10 (2026) finds the opposite sign for single stocks (reversal), at the stock level only.
How it could be measured on SPY 1-minute data 2016-2023: r_ROD from the t-1 16:00 close to the 15:29/15:30 bar; trade 15:30 to 16:00; gross and net; by year and by VIX tercile.
Notes: Results are for a 1/N futures portfolio; ES-only strategy numbers are not shown in Table 6.
```

```
Layer: 4
Method name: Agreement rule: trade the last half-hour only when the first half-hour and rest-of-day signs agree
Source: same paper, Section 3.2 eq. (11), Table 3, Table 6 (strategy "eta(r_ONFH, r_ROD)").
Access: full text
What it claims to identify or do: Requiring both signals to point the same way raises hit rate and Sharpe at the cost of fewer trades.
Exact rule:
  1. Compute r_ONFH (prior close to open + 30 min) and r_ROD (prior close to close - 30 min).
  2. If both > 0: long 15:30-16:00. If both < 0: short 15:30-16:00. If signs differ: no trade.
Timeframes / market / period tested: as above, Dec 1974 - May 2020.
Inputs needed: prior close, 10:00, 15:30, 16:00 prices.
Parameters the authors leave open: none.
Reported result: Table 6, equity index futures, gross: annual 5.47%, vol 3.42%, Sharpe 1.60, success 0.61. When the signs differ, r_ROD is the better predictor (Table 3). Authors' claim, unverified.
Out-of-sample / later evidence: none specific.
How it could be measured on SPY 1-minute data 2016-2023: as above; count the fraction of days traded.
Notes: Lower average return than the r_ROD-only rule but higher success rate.
```

```
Layer: 4
Method name: Condition last-half-hour momentum on dealers' net gamma exposure (NGE < 0)
Source: same paper, Section 4.1 eqs. (13)-(15), Figure 3, Tables 7-8.
Access: full text
What it claims to identify or do: Last-half-hour momentum in S&P 500 futures exists only when option market makers are net short gamma.
Exact rule:
  1. NGE(t) = sum over call strikes and maturities of [gamma x open interest x 100 x index level] minus the same sum over puts (sign convention: dealers long calls, short puts). The paper uses OptionMetrics, extended with SqueezeMetrics data to May 2020.
  2. Use NGE of the previous day (NGE(t-1)). If NGE(t-1) < 0, apply the r_ROD rule (long/short 15:30-16:00 by the sign of r_ROD). If NGE(t-1) >= 0, do not trade.
  3. Stronger version: momentum grows with how negative NGE (scaled by S&P 500 market value) is (Table 8); no threshold given.
Timeframes / market / period tested: S&P 500 futures, Jan 1996 - May 2020; 2,930 negative-NGE days, 3,158 positive.
Inputs needed: SPX option open interest and gammas by strike (or a vendor gamma series).
Parameters the authors leave open: sign assumption for dealer positions; scaling; threshold.
Reported result: slope of r_LH on r_ROD (x100): 6.63 (t 4.78), R-squared 3.58% when NGE(t-1) < 0; 0.82 (t 1.03), R-squared 0.05% when NGE(t-1) >= 0 (Table 7). Regression only, no strategy P&L for this split. Authors' claim, unverified.
Out-of-sample / later evidence: P1 uses a 5-day RSI as a cheap proxy with a consistent sign. P10 says gamma does not explain the stock-level end-of-day reversal.
How it could be measured on SPY 1-minute data 2016-2023: needs SPX option open interest by strike (not in our 1-minute SPY data). Proxy routes: P1's RSI(5); or a free daily gamma series if one exists with a usable licence.
Notes: Data we lack: option open interest and greeks. With 0DTE growth after 2022, open-interest-based NGE misses same-day options, so post-2022 results may differ.
```

---

## P6. Lucca & Moench - Pre-FOMC announcement drift

```
Layer: 4
Method name: Pre-FOMC drift: long S&P 500 in the 24 hours before a scheduled FOMC statement
Source: Lucca & Moench, "The Pre-FOMC Announcement Drift", Federal Reserve Bank of New York Staff Report 512, Sep 2011, revised Aug 2013 (published J. Finance 70(1), 2015). https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf . Section 3, Tables 2-3, Figure 1.
Access: full text
What it claims to identify or do: The S&P 500 rises on average in the 24 hours before scheduled FOMC statements, and nothing on average after them.
Exact rule:
  1. Scheduled FOMC meetings only (eight a year).
  2. Buy the S&P 500 at 14:00 ET on the day before the announcement; sell at 14:00 ET on announcement day (statement then came at about 14:15; none came before 14:10 in 1994-2011). Hold cash otherwise.
  3. Variants tested: prior close (16:00) to 14:00; close two days before to 14:00; 14:00 to 16:00 on announcement day; close-to-close on announcement day.
Timeframes / market / period tested: SPX intraday, Sep 1994 - Mar 2011 (131 meetings); daily data back to 1960 for older samples.
Inputs needed: FOMC calendar; S&P 500 / SPY prices at 14:00 and 16:00.
Parameters the authors leave open: exit time when the statement time changes (from 2011 statements came at 14:00 on press-conference days, so the window must end before 14:00).
Reported result: 2pm-to-2pm mean 48.8 bp (t > 4.5), SD 1.22%, vs 0.4 bp on other 2pm-to-2pm windows; annualised Sharpe 1.14 (annualised from the per-meeting Sharpe with 8 meetings a year; footnote 12); pre-FOMC windows earned 3.89%/yr vs 0.88%/yr on all other days, about 80% of excess returns. Trimmed (top/bottom 1% removed) mean 44.5 bp. 14:00-16:00 on announcement day: about zero. Close-to-close announcement day: 33 bp, Sharpe 0.84. Close-to-14:00: Sharpe 1.43. Close two days before to 14:00: 54 bp, Sharpe about 1. Gross of costs. Authors' claim, unverified.
Out-of-sample / later evidence: NY Fed Liberty Street post (Nov 2018, https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence.html ): Apr 2011 - Jun 2018, about 40 bp from the open of the day before to about lunchtime on announcement day for press-conference meetings, no drift for meetings without one. Kurov, Wolfe & Gilbert (2021, Finance Research Letters 40, abstract only, https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html ): through Dec 2019 the drift essentially disappeared after 2015, with and without press conferences.
How it could be measured on SPY 1-minute data 2016-2023: FOMC scheduled dates 2016-2023 (~64 meetings; exclude unscheduled 2020 actions); long SPY from 13:55 on day t-1 (or the t-1 open, per the 2018 post) to 13:55 on announcement day (statements at 14:00 in this period); compare with all other same-length windows; expect weak results per Kurov et al.
Notes: All meetings have press conferences from 2019. For 0DTE use, this is a directional bias for the morning of FOMC day, not an intraday trigger.
```

---

## P7. Boyarchenko, Larsen & Whelan - The overnight drift (ES)

```
Layer: 4
Method name: Overnight drift: long E-mini S&P 500 from 02:00 to 03:00 ET (OD) or 01:30 to 03:30 (OD+)
Source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", Federal Reserve Bank of New York Staff Report 917, Feb 2020, revised Aug 2022 (published Rev. Financial Studies 36(9), 2023). https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf . Introduction, Section V eq. (10)-(11), Table IX.
Access: full text
What it claims to identify or do: E-mini returns are concentrated around the European open (02:00-03:00 ET), which the authors link to dealers unwinding end-of-day inventory.
Exact rule:
  1. Every trading day, buy the front ES contract at 02:00 ET and sell at 03:00 ET (OD); or 01:30 to 03:30 (OD+).
  2. Returns from mid quotes (gross) or buying at the ask and selling at the bid (net).
Timeframes / market / period tested: ES futures, 1998-2020 for the return pattern; strategies 2004.1-2020.12 (overnight spread at one tick from 2004).
Inputs needed: ES quotes/trades overnight.
Parameters the authors leave open: window edges (01:30-03:30 tested as wider).
Reported result: 02:00-03:00 averages 3.7%/yr (1.48 bp/day), positive in 20 of 23 years since 1998, significant in 17; OD Sharpe 1.1 gross, -0.5 after bid-ask; OD+ Sharpe 1.3 gross, 0.3 net (2004-2020). Authors' claim, unverified.
Out-of-sample / later evidence: same authors, Liberty Street post 1 Jul 2026 ( https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/ ): the 02:00-03:00 window has averaged close to zero in 2021-2025 (1,245 trading days); they attribute it mainly to lower dispersion of closing order imbalances (SD of closing relative signed volume from 6.5% to 2.9%).
How it could be measured on SPY 1-minute data 2016-2023: not measurable with regular-hours SPY bars; needs ES (or SPY extended-hours) bars for 01:30-03:30 ET.
Notes: Data we lack: overnight ES. Net of spread it does not pay unconditionally.
```

```
Layer: 4
Method name: Buy-the-dip overnight: hold ES 01:30-03:30 only after negative closing order flow
Source: same paper, Section V (p. 27-28), Table IX; RSV definition eq. (6), Section on order imbalance.
Access: full text
What it claims to identify or do: Overnight reversal is strong after the US session closes with net selling, and weak after net buying.
Exact rule:
  1. Relative signed volume RSV = signed volume / total volume, in [-1, 1]; trades signed as buys when at the ask, sells at the bid. RSV_close is measured over 15:15-16:15 ET (ES close at 16:15 in their sample).
  2. If RSV_close of the previous session < 0, buy ES at 01:30 ET and sell at 03:30 ET; otherwise no trade.
Timeframes / market / period tested: ES, 2004.1-2020.12.
Inputs needed: ES trades with aggressor side (or quotes to sign), overnight ES prices.
Parameters the authors leave open: RSV threshold (zero used); window.
Reported result: holds on about 50% of days; Sharpe 1.8 gross vs 1.3 for unconditional OD+; Sharpe 1.1 after bid-ask costs. Larger returns also after high end-of-day VIX (double sorts). Authors' claim, unverified.
Out-of-sample / later evidence: 2026 Liberty Street post: in 2021-2025 the spread between large-negative and other closing-imbalance days is "much narrower" than in 2007-2020.
How it could be measured on SPY 1-minute data 2016-2023: not directly; RSV could be approximated by a tick rule on SPY 1-minute bars 15:15-16:00 (rough proxy, our assumption), but the trade window needs overnight ES data.
Notes: Data we lack: aggressor-side volume and overnight bars.
```

---

## P8. Baltussen, Terstegge & Whelan - The derivative payoff bias (3rd-Friday price spike)

```
Layer: 4
Method name: Third-Friday reversal: long into the open, short from the open to the close (or noon) on monthly expiry Fridays
Source: Baltussen, Terstegge & Whelan, "The Derivative Payoff Bias", working paper, version Jan 2024 (AFA conference copy: https://afajof.org/management/viewp.php?n=98196 ). Introduction; Section C (Tables II-III); Section D "Trading Strategy and Transaction Costs" (Table V, Figure 4).
Access: full text
What it claims to identify or do: Before the a.m. settlement (SOQ) of monthly S&P 500 derivatives on the 3rd Friday, prices drift up overnight and then revert after the open, roughly by noon.
Exact rule:
  1. Dates: 3rd Friday of each month (monthly a.m. expiry); quarterly expiries (Mar/Jun/Sep/Dec) analysed separately.
  2. Buy ES at the regular-session close on the 3rd Thursday; at the 09:30 open on the 3rd Friday, sell and go short; cover at the 3rd Friday close.
  3. Returns from 5-minute VWAP prices; costs by buying at the ask and selling at the bid.
Timeframes / market / period tested: SPX, SOQ and ES futures, 1992 - Dec 2021 (SOQ data from Jan 1992; split at Feb 2003); effect present from 2003, absent before.
Inputs needed: expiry calendar; Thursday close, Friday 09:30 and Friday close (and noon) prices.
Parameters the authors leave open: exit time (reversal is complete by about 12:00; strategy exits at the close); quarterly vs monthly weighting.
Reported result: SOQ exceeds Thursday close by 18.5 bp on 3rd Fridays (t > 4.5), about zero on other days (2003-2021). Futures: overnight +14 bp, fully reversed by 12:00. Quarterly expiries: overnight +27 bp, intraday -37 bp; off-quarterly: +14 bp overnight, -6 bp intraday; the 3rd-Friday overnight return differs from all-day overnight returns with t 3.9 (quarterly) and 3.3 (off-quarterly) (Table III). Reversal strategy: mean 27 bp per trade at mid, 24 bp after spread (t 3.9 to 3.5); positive in 16 of 19 years; Sharpe 1.3 gross, 0.8 net (12 trades a year); negative years 2008, 2013, 2016. No significant profit on other days. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found; authors report high Sharpe ratios in 2019-2021 within their sample.
How it could be measured on SPY 1-minute data 2016-2023: both legs fit regular-hours SPY data: overnight leg = Thursday 16:00 close to Friday 09:30 open; intraday leg = short at the Friday 09:30/09:31 bar, cover at 12:00 or 16:00. Compare 3rd Fridays (monthly vs quarterly) with all other Fridays.
Notes: SPY's own opening print is not the SOQ; the SOQ uses each constituent's first trade, which can come after 09:30. Since 2016 most SPX volume is in p.m.-settled weeklies and 0DTE, which may change the effect.
```

---

## P9. Heston, Korajczyk & Sadka - Half-hour periodicity

```
Layer: 4
Method name: Same-half-hour continuation at daily lags (13, 26, 39 ... half-hours)
Source: Heston, Korajczyk & Sadka, "Intraday Patterns in the Cross-section of Stock Returns", Journal of Finance 65(4), 2010, pp. 1369-1407. arXiv preprint 1005.3535 (May 2010): https://arxiv.org/pdf/1005.3535.pdf . Sections I-II (portfolio sorts by lag k).
Access: full text
What it claims to identify or do: A stock's return in a given half-hour today predicts its return in the same half-hour on following days, for up to 40 trading days, while adjacent half-hours reverse.
Exact rule:
  1. Split the session into 13 half-hour intervals.
  2. Each interval, sort stocks into equal-weighted deciles by their return in the same interval k half-hours ago, k = 13, 26, 39, 52, 65 (1 to 5 days).
  3. Long the top decile, short the bottom decile for that half-hour.
  4. Also tested: rank on the average return over the same half-hour in the previous days (non-daily lags as a control).
Timeframes / market / period tested: NYSE stocks (TAQ), main sample Jan 2001 - Dec 2005; earlier sub-periods 1993-2000.
Inputs needed: half-hour returns per stock.
Parameters the authors leave open: lag depth (effect significant up to 40 days, 520 half-hours).
Reported result: winners minus losers earn 3.01 bp in the same half-hour on the next day; negative relation at lags under one day (bid-ask bounce and temporary imbalance). Gross. Authors' claim, unverified.
Out-of-sample / later evidence: P5 Table 4 finds that at the market level (equity index futures) yesterday's last-half-hour return has a NEGATIVE significant coefficient for today's last half-hour, i.e. the stock-level periodicity does not aggregate to the index. P11 and P10 build on this paper.
How it could be measured on SPY 1-minute data 2016-2023: time-series version for SPY alone: for each half-hour h, go long/short h today by the sign of SPY's return in h yesterday (or the mean over the last 5/20 days); expect weak or negative results per P5.
Notes: Cross-sectional stock effect; the SPY translation is ours and is contradicted for the last half-hour by P5.
```

---

## P10. Baltussen, Da & Soebhag - End-of-day reversal (stocks)

```
Layer: 4
Method name: Stock-level end-of-day reversal: buy intraday losers, sell intraday winners for the last 30 minutes
Source: Baltussen, Da & Soebhag, "End-of-Day Reversal", working paper, Sep 2026 version, https://academicweb.nd.edu/~zda/EOD.pdf . Introduction; Table 2.
Access: full text
What it claims to identify or do: In the cross-section, stocks that fell from yesterday's close to one hour before today's close rebound in the last half hour, and vice versa; this is separate from market-level intraday momentum.
Exact rule:
  1. ROD3 = return from the previous close to 60 minutes before today's close (overnight + first half-hour + middle of day); the second-to-last half hour is skipped.
  2. At 15:30, sort stocks into quintiles (or deciles) by ROD3. Long the lowest quintile, short the highest, from 15:30 to 16:00.
  3. Value- or equal-weighted.
Timeframes / market / period tested: US common stocks (share codes 10/11), Jan 1993 - Dec 2024.
Inputs needed: per-stock prices at prior close, 15:00, 15:30, 16:00.
Parameters the authors leave open: weighting; price filter.
Reported result: long-short 3.55 to 6.15 bp per day (8.9% to 15.4% a year) depending on weighting and filter; value-weighted quintile spread 3.55 bp (3.43 bp after a filter, t 10.63); equal-weighted 5.81 bp (t 17.75). Gross of costs; authors say it may not be exploitable for many investors after costs. Present in almost every 5-year window. The last-half-hour pressure reverts the next day. Authors' claim, unverified.
Out-of-sample / later evidence: none independent found.
How it could be measured on SPY 1-minute data 2016-2023: not with SPY alone. With SPY constituents' minute data, it could serve as a component-dispersion check; for SPY the relevant rule is P5's market-level momentum.
Notes: Opposite sign to P5 at the index level; both can hold because one is cross-sectional and one is market-wide.
```

---

## P11. Lou, Polk & Skouras - Tug of war (overnight vs intraday)

```
Layer: 4
Method name: Overnight vs intraday split of the market return (context, not a trigger)
Source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", Journal of Financial Economics 134, 2019, pp. 192-213. Author copy: https://personal.lse.ac.uk/polk/research/TugOfWar.pdf . Section 2 (definition of open price), Section 4.2.1, Table 2.
Access: full text
What it claims to identify or do: Splits returns into close-to-open and open-to-close parts; strategy profits (momentum, reversal and others) sit almost wholly in one part, with offsetting signs, while the market premium splits roughly in proportion to time.
Exact rule:
  1. Open price = VWAP over 09:30-10:00 (observations with fewer than 1,000 shares in that half-hour dropped).
  2. Overnight return = prior close to that open price; intraday return = open price to close.
  3. Market-level fact: hold the value-weighted market only overnight vs only intraday.
Timeframes / market / period tested: US stocks (CRSP/TAQ), 1993-2013; also international markets.
Inputs needed: daily close, 09:30-10:00 VWAP.
Parameters the authors leave open: open-price definition (they check robustness to the midquote).
Reported result: value-weighted CRSP market: average intraday excess return 0.38% per month, overnight 0.55% per month (Table 2). The authors warn that earlier claims of an all-overnight premium relied on narrow proxies such as a Dow-30 ETF. Authors' claim, unverified.
Out-of-sample / later evidence: P7 finds that much of the overnight futures return comes at 02:00-03:00 ET (through 2020) and that this window went flat in 2021-2025.
How it could be measured on SPY 1-minute data 2016-2023: compute SPY close to 09:30-10:00 VWAP and VWAP to close each day; use their sign and size as context variables for the open (e.g. large overnight gains as a condition for P1 or P4 entries).
Notes: Not an intraday setup by itself; included because it defines a robust "open price" and the overnight/intraday split used by P4, P5 and P8.
```
