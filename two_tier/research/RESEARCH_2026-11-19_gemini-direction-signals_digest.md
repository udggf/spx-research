# Gemini report digest: SPY direction signals for single option buying (pasted by the owner, 19 Nov 2026)

Prompt: `PROMPT_2026-11-19_gemini-direction-signals.md`. **Gemini answered the FIRST (0DTE-only, intraday) version of the
prompt**, not the widened 0-5 days-to-expiry / 1-7 day hold version: its table judges every idea for a 0DTE buyer and it
has no multi-day section. The widened prompt still needs to be sent.

Claim status key: Gemini's own label (VERIFIED / REPORTED / UNSURE) is kept, but **nothing here has been checked by us**.
Memory note: Gemini briefings have been unreliable before; several sources are dated Oct-Nov 2026 practitioner posts.
Treat every number as a lead, not a fact, until a source is read.

## Candidates (Gemini's ranking, by out-of-sample evidence)

| # | Signal | Rule (short) | Gemini's claimed evidence | Our status | Our note |
|---|---|---|---|---|---|
| 1 | Third-Friday price spike reversal (Baltussen, Terstegge & Whelan 2023, "The Derivative Payoff Bias") | Monthly expiry Friday, overnight return > 0 -> SPY down 09:35 -> 12:00 (or close) | Thu-Fri overnight +19 bp, Friday intraday -17 bp gross; NQ practitioner test +35 bp net, t 2.46, 55 days | NOT CHECKED. Paper believed to exist | Testable on SPY 1-min from 2016 (~96 days). Low power: 12 days a year. Mechanism is SPX AM settlement; SPY tracks it. |
| 2 | Gamma-weighted opening 0DTE put/call ratio (Maurer & Müller 2026, SSRN 7339718) | 09:30-10:00 put vs call volume weighted by BS gamma; high -> downside | Predicts whether SPX falls, not how far; authors: "a signal about risk, not a source of profit" | NOT CHECKED. Citation unverified | Computable from our 0DTE trade bars (unsigned volume, IV backed out). Weak prior as a direction signal. |
| 3 | "Noise area" breakout + VWAP stop (Zarattini, Aziz & Barbon 2024) | Bands from 14-day mean absolute move-from-open; long above, short below on half-hour checks; VWAP stop | SPY 2007-2024 Sharpe 1.33 (vol-targeted); independent 2020-2026 test FAILED on ES, passed on NQ | NOT CHECKED. Paper believed to exist | Related to the failed ORB / first-half-hour momentum family. Low prior; uses an active stop. |
| 4 | Opening option-to-stock volume score (Bergsma, Fodor, Singal & Tayal 2020, Financial Management) | Signed option vs stock volume 09:30-10:00 -> rest of day | Single stocks only; SPX 0DTE flow looks like hedging (Dim, Eraker & Vilkov 2024) | NOT CHECKED | Needs signed trades; we only have unsigned bars. Skip. |
| 5 | Leveraged-ETF rebalancing at 15:30 (Shum et al. 2016; Zhao 2026) | Big move by 15:30 -> continues to the close | Decayed / null on US indices in later studies | NOT CHECKED | 30-minute window; option decay at 15:30 is the worst. Skip. |
| 6 | 60/40 month- and quarter-end rebalancing (Lu 2026) | Stocks beat bonds month-to-date -> SPY down at month end | Front-run across the last 3-5 days, not one afternoon | NOT CHECKED. Citation unverified | Gemini dismissed it for 0DTE, but it fits the widened 1-5 day holds. TLT 1-min data exists (`market_data/hf_gemini/tlt_stock_1m_pre20251103.parquet`). |

## Event days (Gemini's summary)
- FOMC press conference (14:30): most of the FOMC move happens there; sign unpredictable without parsing the remarks. Not a buy signal.
- NFP: beat or miss does not predict the close direction (69 days, 2020-2026); most of the move is over by 09:35.
- CPI: average CPI-day return about +6 bp, not significant (N 89).
- Expiry "max pain" pinning: found in small, illiquid stocks, not index ETFs.
- Mega-cap earnings -> SPY intraday direction: no evidence found.

## Evidence against intraday direction / single 0DTE buying (Gemini's summary)
- 0DTE mispricings were arbitraged away after daily SPX expiries began in May 2022 (Almeida, Freire & Hizmeri).
- Market makers are net long 0DTE gamma on average, which lowers intraday volatility (Adams, Fontaine & Ornthanalai; Cboe 2025).
- SPX 0DTE flow looks like delta hedging, not informed trading (Dim, Eraker & Vilkov 2024).
- Retail single-leg 0DTE traders lost money on average (Beckmeyer, Branger & Gayda 2023; Cboe disputes the method).
- Gao et al. intraday momentum: negative before costs on ES / NQ / SPY in 2020-2026 replications. **This matches our own
  19 Nov result (D1 / D2 failed).**

## What we take from it
- It agrees with our 0 of 8 direction batch: intraday SPY direction is close to a coin flip after 2020.
- Leads worth a pre-registered layer-1 test: #1 third-Friday reversal (low power), #6 month-end rebalancing (multi-day, fits
  1-5 day options), #2 gamma-weighted put/call ratio (weak prior), #3 noise-area breakout (weak prior).
- The widened 0-5 day prompt should be sent to get the multi-day candidates.
