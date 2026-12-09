# CHECKLIST: every distinct trading factor in the 9 Dec research reports, with its test status (v1, 9 Dec 2026)

One list of every distinct market-state factor named in the four research reports of 9 Dec, merged where two names mean the same
idea, each marked with what data it needs and whether it has been tested. Built from the files only. Nothing was run.

## Sources (read as data)

- **DR**: `RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md`, factors F1-F72.
- **MERGED**: `dr_trend_factors_v1/MERGED_v1.md`, factors M01-M98 (five models merged).
- **R**: `RESEARCH_2026-12-09_trend-continuation-tests-1m-5m-15m-1h_v1.md`, 12 reads (three per timeframe), named by their codes.
- **SE**: `RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md`. It is about option execution. Only two market-state
  items in it: SE1, a cross-day opening-window momentum (09:35-10:00 return repeats the next day, Da et al., stock options), folded
  into the periodicity factor; SE2, option-implied move building up into the 14:00 FOMC statement, folded into the FOMC factors.
  Its ORB post is ignored (already tested). Everything else in it is about cost, strike, expiry and exits, not market state.
- Test status from: the 9 Dec PREREG files named below (their RESULT sections), `CYCLE_LOG_0dte_v1.md` 9 Dec lines,
  `INDEX_2026-12-09_trend-and-direction-tests_v1.md` (tests before 9 Dec) and `AUDIT_2026-12-09_methodology_v1.md`.
- Short names for 9 Dec tests: rb1-rb6 = research batches 1-6; fs1 = factor search 30m/1h by gamma (factors F01-F25); gmt = gamma-gate
  money test; g25 = gamma read 2024-25; wht = who trades at the turn; wbp = who buys puts at the turn; fat = fear at the turn;
  xfa = excess fear; dxn = DIX two-session call; orb = ORB post method; btr / btk = better trend read (60 min / to close).

## How to read a line

`name` - definition at a bar close - **Types** (1 up continues, 2 up pulls back then resumes, 3 up stalls, 4 up reverses; 5 down
continues, 6 bounce fails, 7 support holds, 8 down reverses up; 9 range holds, 10 breaks up, 11 breaks down) - **Data** label -
**Status** - source ids.

Data labels:
- **FREE-NOW**: computable from data held for 2016 on (SPY 1m 2016-2025 and its ~800 inputs, daily DIX/GEX, prior-day VIX, VIX9D,
  5-minute SPY/QQQ/IWM option volume and premium split at ask vs bid 2016-2025, same-day SPY option 1m quotes on 1,204 expiry days
  2016-2023, ES 1m, public calendars).
- **FREE-FROM-2018-11**: needs the moomoo 1m bars (TLT, HYG, GLD, QQQ, IWM, DIA, sector ETFs, VXX/UVXY, mega caps), Nov 2018 on.
- **PAID**: needs data not held (dealer positions, trade-side ticks, order book, MOC/opening imbalance, NYSE TICK / up-down
  volume, short-sale flow, intraday open interest, news) or data not in the held list (dollar, copper, VVIX, SKEW index, overseas
  indices).
- Rule used: where the source itself names a free proxy that keeps the idea (for example option volume at the ask vs at the bid for
  "buyer-initiated" flow, or bulk-volume classification for VPIN), the label is FREE and the line says "proxy". Where the only proxy
  is poor, the label stays PAID and the proxy is named in the line.

Status words:
- **TESTED-ALONE**: tested as its own read, at least once (file and result word given).
- **PARTLY**: a close variant was tested (named); the factor as defined was not.
- **IN-SCREEN-ONLY**: only ever an input inside a many-factor screen or model (fs1 id, or the earlier screen named).
- **NOT-TESTED**: no test found in the files read.
- **(old bar)**: judged on 9 Dec under the yardstick the audit found flawed: hit rate instead of money, five gates at once, up calls
  given no credit, little power. Per the audit, 37 of the 52 rb1-rb6 cells are real near-coin results; 12 are "not resolved"
  (named in the lines below); 3 have a lower bound above 50% (rb2 next hour and 4 hours, LETF-ROD next hour). fs1 could not pass in 5
  of its 12 cells and had little power in the other 7. wht / wbp (and fat / xfa, same words) used a PASS line that could not be
  reached: their SAME means "could not tell". btr / btk models memorised the train years: their FAIL says the fit was bad.

## Counts

**111 distinct factors** (from 72 DR + 98 MERGED + 12 R + 2 SE names after merging).

| Status | FREE-NOW | FREE-FROM-2018-11 | PAID | All |
|---|---|---|---|---|
| TESTED-ALONE | 39 | 3 | 2 | 44 |
| PARTLY | 24 | 7 | 5 | 36 |
| IN-SCREEN-ONLY | 4 | 0 | 0 | 4 |
| NOT-TESTED | 11 | 0 | 16 | 27 |
| All | 78 | 10 | 23 | 111 |

Free factors not yet tested as defined (PARTLY + IN-SCREEN-ONLY + NOT-TESTED, free labels): **46** (31 PARTLY, 4 IN-SCREEN-ONLY,
11 NOT-TESTED). They are the input list in the last section.

---

## 1. TESTED-ALONE (44)

### Dealer gamma, flows and calendar of flows
- **T01 Low dealer gamma + move past the expected-volatility band (GTBR)** - yesterday's GEX / 20-day dollar volume at or below its 126-day median AND |move since yesterday's close| >= 0.75 x sqrt(f) x min(VIX, 1.15 x RV20)/sqrt(252); call the side of the move - Types 1, 5, 10, 11 - FREE-NOW - TESTED-ALONE: rb2 FAIL on the 2017 floor only (old bar; audit: a direction lead on both halves, 55.8% on 1,921 calls); g25 2024-25 PASS (p 0.023) but up calls only (down 48%), mean move about 0; gmt money FAIL (audit: not resolved, about -3% ATM / -1% ITM1 a trade); 5-minute form rb4 #1 FAIL (old bar); forward record running - DR F28; R 1H-GEX-GTBR, R 5M-GEX-5M-LOOP; MERGED M37 + M94.
- **T02 Dealer gamma regime alone** - yesterday's GEX vs its trailing median (or sign) - Types low: 1, 5, 10, 11; high: 9, 3, 7 - FREE-NOW - TESTED-ALONE: ten years of daily GEX for direction 0.504 / 0.507 / 0.503 FAIL (26 Nov, `gex-10yr-daily`); last-30-min by gamma (L5-G) AUC 0.53-0.55 not pass; gamma regime for late-day momentum NOT CONFIRMED; GEX follow/fade switch (cycle 13) no; fs1 base rates: with high gamma down moves continue only 46% (seen, not tested; forward rule B records it) - DR F1; MERGED M37; R 15M-GEX-VOL-EXP (gate).
- **T03 Rest-of-day return predicts the last half hour (market intraday momentum)** - sign of (15:30 close / previous close - 1), outcome to 15:55 - Types 1, 5 - FREE-NOW - TESTED-ALONE: rb3 #2 FAIL (old bar; audit: not resolved, 318 calls); playbook I1 / I2 FAIL (24 Nov); last-half-hour momentum in shares CLOSED (8 Dec); late-session momentum at 15:30 FAIL (21 Nov); Z5 options lose. Gao's first-half-hour-only predictor never tested on its own - DR F2; MERGED M84.
- **T04 Leveraged-ETF rebalancing / afternoon move agreeing with overnight + first half hour** - at 13:30 / 14:30 / 15:30, |move since yesterday's close| >= k and the same sign as yesterday's close -> 10:00 - Types 1, 5 - FREE-NOW (SPY-return proxy; LETF AUM not held) - TESTED-ALONE: rb3 #1 FAIL next hour 53.7% vs 51.0% (old bar; audit: lower bound above 50%, 54.1% on 1,746 calls both halves, a lead; to 15:55 not resolved) - DR F3; MERGED M36; R 1H-LETF-ROD.
- **T05 Pre-FOMC drift** - long from the prior close to 13:55 on FOMC statement days - Types 1 - FREE-NOW (public Fed calendar; held file from Dec 2018) - TESTED-ALONE: playbook I3 (24 Nov) FAIL, positive in both periods (+0.18% / +0.12% a meeting) but too few trades; SE2 (option-implied move builds into 14:00) not a direction test - MERGED M90; SE2.
- **T06 Macro-release reaction: drift or retrace** - first 5-15 minute move after 08:30 / 10:00 / 14:00 releases, and whether it holds or retraces - Types 1, 5 / 4, 8 - FREE-NOW (public calendar) - TESTED-ALONE: release-day follow with an option -3.9% a trade (6 Dec); Fed afternoon follow -17.7% (6 Dec); FOMC 14:00 fade 16 days, too few (rb4, old bar; audit: not resolved); busy-hour buy on event days too few. Tested in options only, not in SPY points - MERGED M89; DR F6 / F47 (scheduled part).
- **T07 Turn of the month / month-end cash cycle** - T-8..T-4 -> down; T-3..T+3 -> up - Types 1, 10 / 11, 5 - FREE-NOW - TESTED-ALONE: rb6 #3 FAIL (old bar; audit: to 15:55 not resolved; month-end flag defect around the 2021 gap); fs1 F17 / F18; month timing as a conditioner in TA-by-time (26 Nov) - DR F64; MERGED M91.
- **T08 Month-end 60/40 rebalancing** - SPY month-to-date minus TLT month-to-date on the last days of the month, sign -> fade - Types 4, 11 (or 10) - FREE-FROM-2018-11 (TLT) - TESTED-ALONE: gap-rejection-and-month-end E (8 Dec) wrong way round (stocks ahead kept rising). "Overlapping closing clocks" not tested - DR F71; MERGED M92.
- **T09 Day of week (Monday morning weakness; Friday)** - Monday 09:31 call down; weekday dummies - Types 5 / 1 - FREE-NOW - TESTED-ALONE: rb3 #7 FAIL (old bar; audit: Monday 30 min not resolved); fs1 F16; Fridays held as a TA conditioner (26 Nov), as rule R2 weak in money - DR F33 (F64 Friday part); MERGED M93.

### Momentum, reversal and path shape
- **T10 Volatility noise-band break (+ VWAP, steady path)** - close beyond max/min(open, previous close) x (1 +/- 14-day same-slot mean |move from open|), plus VWAP side - Types 1, 5 (break) / 6 (bounce capped under band and VWAP) - FREE-NOW - TESTED-ALONE: rb1 15M-NB-PATH FAIL (old bar; audit: a coin at 15 min; coverage 7.5%); playbook H1 noise band FAIL (24 Nov); Noise Area + VWAP momentum FAIL (21 Nov); meta-labelling on noise-area breakouts AUC 0.536 (7 Dec). The capped-bounce form (F35) not tested - DR F4, F35; R 15M-NB-PATH; MERGED M94 (note).
- **T11 Path smoothness / move concentration (frog-in-the-pan)** - share of the last N bars' |returns| from the 1-3 largest bars; share of same-sign bars - Types smooth: 1, 5; jumpy: 3, 4, 7, 8 - FREE-NOW - TESTED-ALONE: rb1 5M-META-STEADY FAIL (old bar; audit: zero in money at 5 min); also condition C of 15M-NB-PATH; fs1 F12 (largest 1m return / usual) - DR F5; MERGED M05; R 5M-META-STEADY.
- **T12 Extension z-score / drift burst -> reversal (incl. long run of bars + climax)** - 30-min log return / sqrt(sum of 20-day same-minute median squared 1m returns), |z| >= 2.576 with volume >= 1.5x usual -> fade - Types 3, 4 / 7, 8 - FREE-NOW - TESTED-ALONE: rb4 #3 FAIL (old bar); drift-burst B NO PASS (3 Dec); plain fade of a strong 15-min move +13c t 1.7, not passing (2 Dec); overstretched daily trend went the wrong way (3 Dec); fs1 F01. Microchannel (10+ bars with no lower low, then a climax bar) not tested - DR F19, F23, F46; MERGED M06.
- **T13 Intraday price jump: continuation vs reversal, by news** - 5-min return / 20-day same-slot median |return|, |z| >= 4 -> fade (or follow) - Types news: 1, 5; no news: 4, 8 - FREE-NOW (unscheduled-news split PAID) - TESTED-ALONE: rb4 #2 jump fade FAIL (old bar; no news split); 15-min jump reversal J NO PASS (3 Dec, jumps continued 2022-24); jumps with no scheduled event continued 2022-24 (observation; forward recorder JC) - DR F6, F21, F47.
- **T14 High abnormal volume x return -> reversal (Campbell-Grossman-Wang)** - 30-min bar log volume vs same-slot 20-day mean in sd units >= 1.5 with a large bar -> fade - Types 4, 8 - FREE-NOW - TESTED-ALONE: rb4 #4 FAIL (old bar); high-volume down day bounces next day V NO PASS (3 Dec); wide candle on high volume continues FAIL on 2016-21 check (21 Nov) - DR F22.
- **T15 Return autocorrelation regime** - lag-1 autocorrelation of the previous day's 5-min returns; follow if > +0.10, fade if < -0.10 - Types 1, 5 / 9 - FREE-NOW - TESTED-ALONE: rb6 #4 FAIL (old bar); fs1 F20 (passed the screen in the one REAL cell); autocorrelation switch on the dip-buy lowers the edge (24 Nov). Intraday variance ratio and Hurst not tested - DR F57; MERGED M96.
- **T16 1-minute two-bar run (open half hour or high realised volatility)** - two same-sign 1m bodies, no range or volume spike, close near the extreme, 09:32-10:00 or high-RV minutes - Types 1, 5 - FREE-NOW - TESTED-ALONE: rb3 #3 FAIL, next minute 46.1% (old bar; 2017 has 7.6% flat minutes counted wrong) - R 1M-OPEN-RUN.
- **T17 Same-time-of-day periodicity** - sign of yesterday's return in the slot about to start - Types 1, 5 - FREE-NOW - TESTED-ALONE: rb6 #1 FAIL (old bar); "yesterday's same hour" as an hourly vote 0 PASS (8 Dec); fs1 F21. The 09:35-10:00 opening slot (SE1) was not in rb6 (decisions from 10:00) - DR F13; MERGED M85; SE1.
- **T18 Overnight vs intraday tug-of-war** - EWMA (lambda 1/121) of overnight log returns incl. today's gap; top fifth -> down, bottom fifth -> up - Types 3, 4 / 7, 8 - FREE-NOW - TESTED-ALONE: rb6 #2 FAIL (old bar; audit: not resolved, no 2017 call); fs1 F09; overnight jump continuation fails 2024-25 (26 Nov) - DR F25 (EWMA part); MERGED M86.

### Opening, ranges and levels
- **T19 Opening gap: size, fade, fill, open drive** - gap = open / previous close - 1 in ATR or sigma units; small gap fade; gap holds / rejects by 10:00 - Types 1, 5 / 4, 8, 9 - FREE-NOW - TESTED-ALONE: rb3 #5 small gap fade FAIL (old bar; audit: next hour not resolved); gap rejection at 10:00 0 PASS (8 Dec); Chan follow gaps about zero; opening drive v4-B t 0.6 (5 Dec); cycle 12 opening drive 0 of 96; 1% higher open keeps rising, near miss (Z8); fs1 F08 - DR F25 (gap part); MERGED M63.
- **T20 Initial balance (first hour): C-period break, width, retest** - 10:30-11:00 close beyond the 09:30-10:30 high/low; IB width / ATR14 - Types 10, 11, 1, 5 (break); 9 (wide IB); 2, 6 (retest) - FREE-NOW - TESTED-ALONE: rb3 #4 FAIL 49.4% vs 53.8% (old bar; audit: next hour not resolved); narrow-IB subset worse; fs1 F03 / F04. Retest forms (F11, F36) and "wide IB -> range" (F54) not tested on their own - DR F11, F36, F54, F60, F67; MERGED M64.
- **T21 Opening-range breakout (5-30 min range; RVOL-filtered)** - first close beyond the opening range, optionally with first-5-min RVOL > 1 and a same-colour first bar - Types 10, 11 - FREE-NOW - TESTED-ALONE: orb post method TIGHT FAIL -0.17R, WIDE not resolved (9 Dec, judged in money); ORB as written 0 of 16, resting stop 0 of 16, fractal trail 0 of 8 (8-9 Dec); Crabel contraction ORB positive in all periods, t < 2 (26 Nov); rb3 #8 15M-GEX-VOL-EXP FAIL (old bar; audit: 60 min not resolved). The exact RVOL > 100% 5-min form not tested - DR F62; R 15M-GEX-VOL-EXP.
- **T22 Prior-day value area / 80% rule** - open outside yesterday's 70% volume band, then two 30-min closes inside -> traverse - Types 4, 8 / 9 - FREE-NOW - TESTED-ALONE: rb5 #4 FAIL 42.7% (old bar; audit: 1.9 se, over-read as "opposite"). "Open inside a wide value area -> range" (F56) not tested - DR F27, F52, F56; MERGED M65.
- **T23 Prior-day high / low / close: acceptance vs rejection** - closes beyond yesterday's high/low (acceptance) or back inside within n bars (rejection) - Types 10, 11, 1, 5 / 9, 4, 8 - FREE-NOW - TESTED-ALONE: specialist book round 1 (26 Nov): "break of yesterday's high / low continues" inside luck; Turtle Soup and others 0 pass (round 2); rb5 #2 (reclaim form) FAIL - MERGED M59.
- **T24 Failed breakout / stop-run sweep and reclaim** - bar trades beyond a reference low/high (prior day, overnight, 20-bar) and closes back inside within 1-3 bars -> go the other way - Types 7, 8 / 4 - FREE-NOW (overnight level from ES 1m) - TESTED-ALONE: rb5 #2 FAIL, 0.9% coverage (old bar); sweep-reclaim re-entry -4.0 bp (5 Dec); failed-breakout veto went the opposite way (3 Dec) - DR F43; MERGED M60.
- **T25 Round numbers** - distance to the nearest whole / 5-dollar SPY level; approach from below or above - Types 3, 4, 7, 9 / 10, 11 after a break - FREE-NOW - TESTED-ALONE: rb5 #3 FAIL (old bar); round-number touch and reject near miss FAIL (4 Dec); first cross of a big round strike 0 of 18 (9 Dec) - DR F18, F44; MERGED M67.
- **T26 Level touch count (third test)** - number of touches of a level without a break; 3rd+ -> break - Types 10, 11, 1, 5 - FREE-NOW - TESTED-ALONE: third test of a floor / ceiling +0.05 bp on 11,402 trades (5 Dec); "two or three rejections at a level" wrong in both periods (8 Dec) - MERGED M68.
- **T27 Session VWAP side / pullback hold / reclaim** - pullback to [VWAP, VWAP + 0.3 x ATR15] that closes on the trend side; first close back through VWAP - Types 2, 1 / 4 - FREE-NOW - TESTED-ALONE: rb5 #1 morning VWAP hold FAIL (old bar); VWAP trend rule FAIL (21 Nov); VWAP in the open half hour FAIL (27 Nov); put split below VWAP SAME (9 Dec). VWAP-slope agreement not tested alone - DR F10 (F35 VWAP part); MERGED M57.
- **T28 Wick rejection at an extreme, with location and volume** - upper-wick share > 0.5 on a bar making a new extreme or touching a level, volume > 1.5x usual - Types 3, 4 / 7, 8; 2, 6 - FREE-NOW - TESTED-ALONE: multi-timeframe wick map 9 of 9 NO PASS (3 Dec); hammer / shooting star at the range edge with volume -2.1c (2 Dec); Nison at a level with volume FAIL; candle-wick card votes 0 of 16 (9 Dec) - MERGED M12.
- **T29 Breakout-bar volume vs the same-minute baseline** - breakout bar volume / 20-day same-minute median - Types 10, 11, 1, 5 vs 9, 3, 7 - FREE-NOW - TESTED-ALONE: wide candle on high volume continues FAIL on the 2016-21 check; 5-min push on above-normal volume held in SPY points, FAIL as options (6 Dec); rb3 #8 volume-confirmed OR break FAIL (old bar) - MERGED M20.
- **T30 IBS / close location in the bar or day** - (close - low) / (high - low) of the bar or the day so far - Types high: 4; low: 8; pullback-bar CLV > 0: 2 - FREE-NOW - TESTED-ALONE: rb3 #6 daily IBS extremes FAIL, -6.2 points (old bar); fs1 F05 / F06. The pullback-bar form (M13) not tested - DR F26, F50; MERGED M13.

### Volatility and regime
- **T31 Volatility level as a conditioner** - prior-day VIX, or RV20 percentile, interacted with other reads - Types disputed (high: 1, 5, 10, 11 or 3, 4, 7, 8) - FREE-NOW - TESTED-ALONE: prior-day VIX split on the hourly call DOES NOT HOLD (7 Dec); VIX gate on the follow-through trade does not help; high-vol gate G3 hurt on unseen years (26 Nov); prior-day VIX ranks the SIZE of later moves (holds); fs1 F15 - MERGED M94.
- **T32 Volatility term structure** - VIX9D / VIX (prior day); VIX / VIX3M - Types backwardation: 5, 6, 11; contango: 2, 9 - FREE-NOW (VIX9D, VIX; VIX3M not in the held list) - TESTED-ALONE: VIX / VIX3M switch as an hourly vote 0 PASS (8 Dec); VIX-curve scoreboard NOT FOUND (6 Dec); stress gauges on the dip-buy, none useful (24 Nov); fs1 F14 - DR F31; MERGED M44.
- **T33 200-day trend regime** - prior close above / below its 200-day average - Types 2 above / 6 below - FREE-NOW - TESTED-ALONE: overnight hold only above the 200-day PASS (G3, 24 Nov); trend-day playbook below the 200-day FAIL; put below the 200-day SAME (9 Dec); strong 5m-1h price below the 200-day EMA keeps going to the close (lean, 26 Nov) - MERGED M97.

### Option market
- **T34 Skew level and change** - put minus call IV near the money on same-day quotes, level and 15-30 min change - Types 5, 6 (steepening) / 7, 8 - FREE-NOW (1,204 expiry days 2016-2023) - TESTED-ALONE: option-implied direction, skew 0.534 / 0.532 NO PASS (26 Nov); SPX option-quote signals AUC 0.49 / 0.51 after the leak fix (27 Nov) - DR F24; MERGED M43.
- **T35 IV surprise (fear beyond what the move explains)** - straddle-implied size change minus the fitted change for that SPY move (line from 200 earlier rows) - Types 4-8 - FREE-NOW (expiry days) - TESTED-ALONE: xfa SAME (old words: could not tell); fat (fear rising) SAME - MERGED M48.
- **T36 Signed option premium flow** - ((call at ask - call at bid) - (put at ask - put at bid)) / total premium, last 30-60 min - Types 1, 5, 10, 11 aligned; 4, 8 against - FREE-NOW (5-minute file; the 1-minute form of R 1M-OPT-PRESSURE is not possible with it) - TESTED-ALONE: option order flow adds +0.015 to +0.02 AUC to direction into the close, not the next hour (C2f, Stage 3; partly held); option buying at push extremes NO PASS (3 Dec); option-flow scoreboard 0 of 3,506 (6 Dec); fs1 F22 / F23 (F23 QQQ flow passed the screen in the one REAL cell) - MERGED M40; R 1M-OPT-PRESSURE.
- **T37 Buyer-initiated put share** - put volume at the ask / (at the ask + at the bid), last 15-60 min - Types 4, 8 (or contrarian 8, 1) - FREE-NOW (proxy: no opening flag; the exact opening-buy form is PAID) - TESTED-ALONE: wbp SAME +1.3 points (old words: could not tell); fs1 F24 - DR F49; MERGED M41.
- **T38 Unsigned put / call volume** - put volume / (put + call) near the money, vs its usual - Types 8 (spike), 1 (low at the open) - FREE-NOW (flow file) - TESTED-ALONE: wht SAME +2.5 points, US$34.63 paid (old words: could not tell); put-buying pressure on dip days no use (26 Nov) - MERGED M42.
- **T39 Dark-pool index (DIX)** - yesterday's DIX rank in its last 250 values - Types 1 - FREE-NOW - TESTED-ALONE: open-to-close long step 1 LEAN, step 2 HOLDS by the letter (9 Dec); next-day 2 LEAN; same-day calls FAIL (dxo); two-session call FAIL (dxn); regime label on held signals SAME twice; dip-day gauge flips (26 Nov). Closed as an option entry - MERGED M52.

### Order flow and cross-market
- **T40 VPIN (bulk-volume flow toxicity)** - |buy - sell| / volume in equal-volume buckets, buy share = Phi(change / sd) - Types 3, 4, 7, 8, 9 (volatility) - FREE-NOW (proxy, standard bulk classification) - TESTED-ALONE: picked by the 8 Dec wide screen, then FAIL on 2017-18 as a vote (pool 1 step 2) - MERGED M30.
- **T41 QQQ / IWM vs SPY divergence** - SPY higher high while QQQ / IWM lower high; z of the 30-min return spread - Types 3, 4, 7, 8 / 1, 2, 5, 6 - FREE-FROM-2018-11 - TESTED-ALONE: hourly outside votes 1 LEAN in 36 (7 Dec); votes from other markets in busy hours 0 of 18 (8 Dec); QQQ as the put carrier no gain; QQQ-relative input FAIL (21 Nov) - DR F38 (QQQ part); MERGED M72.
- **T42 Mega-cap / chip leadership** - big-7 (and SMH) last-hour return vs SPY - Types 4, 8 / 1 - FREE-FROM-2018-11 - TESTED-ALONE: big-7 newly outrunning SPY LEAN (7 Dec); big tech not lagging as a sorter of buys p 0.023, 2025 reversed (8 Dec); big-tech put lead withdrawn; SMH busy-hour buy lowered by stress checks - DR F38 (top-11 part); MERGED M82.
- **T43 Overseas markets agree with the gap** - Nikkei / ASX / Hang Seng overnight sign vs today's gap - Types 1, 5 at the open - PAID (overseas closes not in the held list) - TESTED-ALONE: next-session direction AUC 0.502; Nikkei 0.507, ASX 0.506, HSI 0.494 FAIL (26 Nov) - MERGED M81.
- **T44 Order-book / order-flow imbalance (OFI, depth)** - best bid / ask size changes; depth imbalance top 1-10 levels - Types 1, 5, 10, 11 at seconds - PAID - TESTED-ALONE: order-book size imbalance AUC 0.575 at 1 s, 0.511 at 60 s, no horizon passes (26 Nov) - DR F12, F61; MERGED M25, M26.

## 2. PARTLY (36)

### Pullbacks and bar structure (free)
- **P01 Pullback depth** - (swing high - pullback low) / ATR(14), or / prior leg length - Types shallow: 2, 6; deep: 3, 4, 7, 8 - FREE-NOW - PARTLY: "pullback in an uptrend" as an hourly vote (owner rules, pool 2, 8 Dec) wrong in both periods; depth itself never tested - MERGED M01.
- **P02 Pullback speed, duration, shape** - |mean pullback bar return| / |mean leg bar return|; pullback bars / leg bars - Types slow: 2, 6; V-shaped: 4, 8; long: 3, 7 - FREE-NOW - PARTLY: speed of the fall into a put signal SAME (9 Dec, down-turns, not pullbacks) - MERGED M02.
- **P03 Pullback volume vs impulse volume (PBVR)** - mean pullback-bar volume / mean impulse-bar volume, same-slot normalised - Types < 0.7: 2, 6; > 1.3: 4, 8 - FREE-NOW - PARTLY: low-volume retest -7.4c t -0.8 (book claims, 2 Dec); volume of the fall into a put signal SAME (9 Dec); volume patterns by trend context at luck level (26 Nov) - DR F9, F37 (volume part); MERGED M17.
- **P04 Anchored VWAP from the session extreme** - (close - VWAP anchored at today's low so far) / ATR (mirror from the high) - Types hold: 2, 6; loss: 3, 7 then 4, 8 - FREE-NOW - PARTLY: anchored-VWAP cross (Shannon) passed as an identifier, FAILED as a setup (21-26 Nov); never anchored at the session extreme - DR F9, F37 (AVWAP part); MERGED M56.
- **P05 Bar overlap / choppiness** - mean over k bars of max(0, min(H, H-1) - max(L, L-1)) / ATR - Types high: 3, 7, 9; low: 1, 5 - FREE-NOW - PARTLY: path efficiency e in the G4 gate (the 54% read; btr / btk FAIL, models memorised); ADX / ATR regime labels NO PASS (3 Dec) - MERGED M04.
- **P06 Acceleration / deceleration of new extremes** - time between successive new session highs; ROC(ROC(close, 5), 5) - Types accelerating: 1, 5; slowing: 3, 7 - FREE-NOW - PARTLY: "deceleration" vote inside reversal scorecard R1, high scores continued more, NO PASS (3 Dec) - MERGED M07.
- **P07 One-timeframing** - consecutive 30-min bars each holding the prior bar's low (up) or high (down) - Types unbroken: 1, 5; first break: 3, 7 - FREE-NOW - PARTLY: Dalton stand-aside gate built on it, no better than random (21 Nov); "lower lows stopped" +2.2c t 0.79 (2 Dec) - MERGED M08.
- **P08 Range compression before expansion (NR4 / NR7 / inside bar / narrow prior day)** - bar range / same-slot 20-day median range at its k-bar minimum; prior-day range / 20-day mean - Types 10, 11 (size, not side) - FREE-NOW - PARTLY: Crabel contraction ORB positive in all periods, t < 2; ORB after a quiet day held 2016-19 only; Tharp compression filter adds nothing; NR4 / NR7 / inside bar setups in the A100 search, 0 finalists (22 Nov) - DR F63; MERGED M10, M14.
- **P09 Volume trend across successive pushes** - slope of normalised volume over the last 3 pushes to a new extreme - Types growing: 1, 5; shrinking: 3, 4, 7, 8 - FREE-NOW - PARTLY: volume-pattern explorer at luck level (26 Nov); 5M-META-STEADY volume band (rb1) - MERGED M18.
- **P10 Volume climax at the extreme, closing against the move** - bar volume > 3x 20-bar mean at the leg's extreme, close against the trend - Types 4, 8 - FREE-NOW - PARTLY: CGW high-volume reversal rb4 #4 FAIL; climax bars excluded in rb1; volume-burst V NO PASS - MERGED M19.
- **P11 Relative volume (RVOL)** - cumulative volume since 09:30 / 20-day median at the same minute - Types high: 1, 5; low: 3, 7, 9 - FREE-NOW - PARTLY: plain busy-hour rules earn nothing (every busy hour -1.7c, 8 Dec); fs1 F10 / F11 - DR F16 (volume part), F62 (RVOL part); MERGED M21.
- **P12 Absorption at a level (high volume, little progress)** - volume > 2x 20-bar median and |bar return| < 0.25 ATR near a level - Types 7, 8 / 3, 4; 2 - FREE-NOW (volume form; delta form PAID) - PARTLY: 5-min absorption wicks NO PASS (wick map, 3 Dec); no-supply bar -0.8c; quiet wide bar (the opposite case) t -1.85 - DR F17, F41; MERGED M22.
- **P13 Distance from session VWAP (z / bands)** - (close - VWAP) / same-minute 20-day sd of that gap - Types |z| > 2: 3, 7 or 4, 8 - FREE-NOW - PARTLY: Bollinger (20, 2) in the open half hour FAIL on 2024-25 (27 Nov); fs1 F07 - MERGED M58.
- **P14 Break and retest of a broken level** - after a swing level breaks by >= 0.5 ATR, retest within 0.25 ATR that closes back on the broken side - Types 6 / 2 - FREE-NOW - PARTLY: "break and hold" (owner reads batch C) NOT SHOWN; re-entry breakout PX (4 Dec) - MERGED M61.
- **P15 Overnight (ES) high / low acceptance** - acceptance or rejection of the overnight high / low in the regular session - Types 10, 11, 1, 5 / 4, 8 - FREE-NOW (ES 1m) - PARTLY: pre-open ES hour direction AUC 0.514-0.525 NO PASS (26 Nov); the orb post's overnight step was left out - MERGED M62.
- **P16 ADR exhaustion** - (high - low so far) / 10-day mean daily range - Types > 1: 3, 7 - FREE-NOW - PARTLY: ROOM split (little of a usual fall used) on the put SAME (9 Dec); fs1 F02 - MERGED M11.

### Time, volatility and option-market (free)
- **P17 Time-of-day windows** - clock bucket (lunch 11:30-13:30 vs first / last 90 min) as an interaction - Types midday: 3, 7, 9; edges: 10, 11, 1, 5 - FREE-NOW - PARTLY: TA split by clock, held cells AUC 0.53-0.56 (26 Nov); lean map 0 of 221 (cycle 21); fs1 F19 (passed the screen in the one REAL cell) - DR F16; MERGED M87.
- **P18 Power hour / late dips bought** - after 15:00 with an established trend; depth of a dip after 15:00 - Types 1, 5; 7 - FREE-NOW - PARTLY: late-session momentum at 15:30 FAIL (21 Nov); RSI-down sell in the last hour too few (8 Dec); the late-dip-bought form not tested - MERGED M88.
- **P19 Intraday volatility expansion / HAR forecast** - RV last 30 min / RV prior 30 min; HAR forecast of today's RV - Types expansion: 3, 9; rising forecast: more trend days (size) - FREE-NOW - PARTLY: in-day volatility switch not reproduced (6 Dec); volatility-surprise momentum FAIL (21 Nov); fs1 F25 - MERGED M95.
- **P20 Variance risk premium** - (prior VIX / 100)^2 / 252 minus trailing 5-day realised variance from 1m returns - Types high: 9; low / negative: 10, 11 - FREE-NOW - PARTLY: cheap / dear option measure NOT SUPPORTED (7 Dec); move vs option price AUC 0.547 / 0.528 (5 Dec) - MERGED M45.
- **P21 Option-expiry calendar** - OpEx day, OpEx week Wed-Fri, Monday after - Types OpEx week: 9; Monday after: 1, 5, 10, 11 - FREE-NOW - PARTLY: OpEx week as a conditioner in TA-by-time (26 Nov); expiry-week dips bounced 0.8 points less, near miss (26 Nov); OpEx-week rules H2 / H3 written 22 Nov, no result in the file - MERGED M51.
- **P22 15-minute inventory reversal window** - 15-min fall beyond -2 sd of the same-slot 20-day distribution, then 1-3 calmer minutes (range narrowing; spread form PAID) - Types 7, 8 - FREE-NOW (range proxy) - PARTLY: plain fade of a strong 15-min move +13c t 1.7, not passing (2 Dec); capitulation scoreboard 0 passes (6 Dec); buy stress then bounce, best t 1.96 (cycle 24) - DR F45.
- **P23 Late-day selling -> next-day rebound** - 15:30-16:00 return x volume vs usual (signed ES volume PAID) - Types 8 (next morning) - FREE-NOW (proxy) - PARTLY: strong late-day run reverses over 2 days C7 NO PASS (3 Dec); late sell-off filter went the wrong way (3 Dec) - DR F51.
- **P24 Straddle demand shock** - 30-min change of ATM straddle per sqrt(time left), with net option buying in the same window - Types 9 (calm after) - FREE-NOW (expiry days; flow file) - PARTLY: fat, straddle change into a down-turn, SAME (old words) - DR F59.

### Cross-market (moomoo, from Nov 2018)
- **P25 VIX-futures proxy (VXX) divergence at price extremes** - SPY new low while VXX makes a lower high than at the prior low - Types 8, 2 / 4 - FREE-FROM-2018-11 - PARTLY: fat / xfa, option fear at the turn, SAME (old words) - MERGED M46.
- **P26 VXX spike size and lead over SPY** - z of VXX k-minute return; lagged VXX return vs SPY next bar (VIX1D, VX futures PAID) - Types 4, 7, 8, 11 - FREE-FROM-2018-11 - PARTLY: VIXY as an input to the flow model FAIL (21 Nov); fat SAME - DR F72; MERGED M47.
- **P27 Bonds: stock-bond correlation regime and TLT moves** - rolling 24-bar SPY-TLT 5-min return correlation; TLT 30-min return z - Types 5, 6 (risk-off), 7 (divergence) - FREE-FROM-2018-11 - PARTLY: TLT busy-hour buy -4.1c; bonds as outside votes flip sign (8 Dec); cross-asset scoreboard 0 of 3,543 (6 Dec); TLT input FAIL (21 Nov). The correlation regime not tested - DR F29; MERGED M77.
- **P28 Credit (HYG)** - HYG / SPY ratio change over 30-60 min - Types 4 - FREE-FROM-2018-11 - PARTLY: credit in the cross-asset scoreboard 0 passes; HYG input FAIL - MERGED M79.
- **P29 Sector breadth** - share of sector ETFs (and QQQ, IWM, DIA) with a 30-min return of SPY's sign, or above their VWAP - Types broad: 1, 2, 10; narrow: 3, 4 - FREE-FROM-2018-11 - PARTLY: XLK / XLE / XLF busy-hour buys flip by period (8 Dec); single-market votes 0 of 18 (8 Dec) - MERGED M73.
- **P30 Sector / high-turnover lead-lag** - lagged 15-min returns of high-turnover sector ETFs (jumps removed) predicting SPY's next 15 min - Types 1, 5 - FREE-FROM-2018-11 - PARTLY: sector ETFs only tested as carriers and votes; the lag lead not tested - R 15M-SECTOR-DIFF.
- **P31 Cross-asset synchronised push** - count of QQQ, DIA, IWM, -TLT (proxies for NQ, YM, RTY, ZN) moving with SPY over 60 min, vol-adjusted - Types 1, 5 - FREE-FROM-2018-11 (ES 1m free from 2016) - PARTLY: each market tested alone as a vote, 0 qualifiers (8 Dec); the agreement count not tested - R 1H-CROSS-PART.

### Paid
- **P32 Distance to the gamma flip** - |spot - zero-GEX level| / ATR - Types near: 3, 4, 9; far into negative: 1, 5, 10, 11 - PAID - PARTLY: intraday GEX from one year of quotes, textbook hedging rule the wrong way (26 Nov); multi-year strike-level GEX plan only - DR F68; MERGED M38.
- **P33 Tail-risk skew (SKEW index)** - high SKEW with a rally -> top - Types 4 - PAID (not in the held list) - PARTLY: SKEW as a dip-buy gauge, none useful (24 Nov); SKEW input FAIL (21 Nov) - MERGED M55.
- **P34 VVIX** - VVIX percentile - Types 4, 8 - PAID (not held; free daily from Cboe) - PARTLY: dip-buy stress gauge, none useful; input FAIL - MERGED M83.
- **P35 Advance-decline / up-down volume share** - NYSE ADD divergence; down-volume share >= 80% - Types 4, 8 / 1, 2, 5, 6; 6 - PAID - PARTLY: breadth as a gauge on daily dip-signal days, none useful (26 Nov) - DR F38 (volume-share part); MERGED M75.
- **P36 Aggressor signed-volume imbalance (incl. ISO sweeps, 2-day morning decline)** - (buy - sell initiated volume) / total over 10-30 min - Types aligned: 1, 5, 10, 11; against: 4, 8 - PAID (tick-rule proxy on 1m bars is weak) - PARTLY: order-flow board reading +0.0007% t 0.6 (cycle 18); learned model with 1-second order flow +0.12 bp not shown (6 Dec) - DR F7, F48; MERGED M23; R 1M-ES-SIGNED-FLOW.

## 3. IN-SCREEN-ONLY (4)

- **S01 Up / down asymmetry (signed semivariance)** - (RS+ - RS-) / (RS+ + RS-) of 5-min returns over the last 60 min; negative share during a bounce - Types 5, 6 / 9 - FREE-NOW - IN-SCREEN-ONLY: fs1 F13 (passed the screen in the 30m UP LOW cell, +10.8 points; that cell's scorecard missed on the judged years; old bar, low power) - DR F30, F39; MERGED M98.
- **S02 Volume-profile nodes (HVN, LVN, point of control)** - density percentile of today's volume-at-price at the current price; distance to the prior-day POC - Types HVN: 3, 7, 9; LVN: 1, 5, 10, 11; POC hold: 2, 6 - FREE-NOW - IN-SCREEN-ONLY: POC distance was an input to the lean direction model (AUC 0.514, 26 Nov) - MERGED M66.
- **S03 Amihud illiquidity** - mean |return| / dollar volume - Types regime - FREE-NOW - IN-SCREEN-ONLY: in the A100 feature set and the 8 Dec hourly wide screen (0 PASS) - MERGED M32.
- **S04 Spread estimate (Corwin-Schultz)** - two-bar high-low spread estimate, z vs the same time - Types 3, 4, 7, 8, 9 - FREE-NOW (proxy) - IN-SCREEN-ONLY: in the A100 feature set and the 8 Dec wide screen - MERGED M33.

## 4. NOT-TESTED (27)

### Free (11)
- **N01 Two-legged pullback (High-2 / Low-2)** - second break of the prior bar's high after two overlapping counter-legs that hold the leg start - Types 2, 6 (4, 8 if leg 2 much longer) - FREE-NOW - DR F14, F40; MERGED M03.
- **N02 Measured-move completion** - |leg 2 - leg 1| / leg 1 < 10% - Types 3, 7 - FREE-NOW - MERGED M09.
- **N03 Fair value gap** - bar t-2 high below bar t low (up); return into the gap and hold - Types 2, 6 - FREE-NOW - MERGED M15.
- **N04 Floor pivots** - (H + L + C) / 3 of yesterday, R1 / S1 - Types 2, 6, 3, 7 - FREE-NOW (the source rates it weak) - MERGED M16.
- **N05 Kyle's lambda** - rolling slope of return on bulk-classified signed volume - Types 1, 2, 5, 6 - FREE-NOW (proxy) - MERGED M31.
- **N06 Range-midpoint control** - k closes on one side of the range midpoint - Types 10, 11 - FREE-NOW - MERGED M69.
- **N07 Prior-week high / low** - two 15-min closes beyond last week's high / low - Types 1, 10, 11 - FREE-NOW - MERGED M70.
- **N08 ES lead over SPY / futures-cash basis** - lagged ES return vs SPY; ES minus fair value from SPY, z - Types 1, 2, 4, 5, 8, 10, 11 (seconds to 5 min) - FREE-NOW (ES 1m; NQ not held, QQQ from 2018-11) - R 5M-ES-NQ-LEAD; MERGED M71.
- **N09 Pre-announcement compression** - FOMC / CPI / jobs day, 3 h to 30 min before the release, RV and volume below the same-time usual - Types 9 (10, 11 less likely before) - FREE-NOW - DR F58; SE2.
- **N10 Pre-release drift** - ES return over [t - 30 min, t - 5 s] before a scheduled release (signed flow part PAID) - Types 10, 1 / 11, 5 - FREE-NOW (ES 1m) - DR F66.
- **N11 Structured-product (collar) roll dates** - quarterly roll calendar - Types 3, 9 (disputed) - FREE-NOW (calendar) - MERGED M53.

### Paid (16)
- **N12 0DTE gamma / 0DTE volume share / afternoon gamma cliff** - GEX of same-day expiries; positive -> pin - Types 9, 3, 7 / 1, 5, 10, 11 - PAID (free proxy: a same-day-expiry-exists dummy, 2016 - May 2022, from the 1,204 expiry days) - DR F15, F53; MERGED M39.
- **N13 Strike open-interest pinning, walls, max pain** - distance to the largest nearby OI strike in ATR; call / put wall - Types 3, 7, 9 / 10, 11 - PAID - DR F15, F42; MERGED M50.
- **N14 Charm and vanna dealer flows** - side x OI x charm (or vanna x IV change) - Types 1, 5, 9 - PAID - DR F32, F55; MERGED M49.
- **N15 Net dealer delta from open interest** - sum side x OI x delta - Types 1, 5, 9 - PAID - MERGED M54.
- **N16 Closing-auction (MOC) imbalance** - published 15:50 imbalance, z - Types 1, 5 into the bell - PAID - DR F8; MERGED M35.
- **N17 Opening-auction imbalance** - opening imbalance / expected volume - Types 1, 5, 10, 11 - PAID - MERGED M34.
- **N18 Cumulative-delta divergence** - new price high with a lower cumulative delta high - Types 4, 8; 3, 7 - PAID - MERGED M24.
- **N19 Trade-size share (medium "stealth" trades)** - share of volume in medium sizes; net medium sells - Types 1, 5 / 8 - PAID - DR F34; MERGED M27.
- **N20 Trade-sign autocorrelation** - autocorrelation of trade signs, lags 1-50 - Types 1, 5 - PAID - MERGED M28.
- **N21 Retail imbalance (odd-lot / off-exchange retail buys)** - retail buy share vs its 20-day mean - Types 10, 1 (or contrarian 4, 8) - PAID - DR F65; MERGED M29.
- **N22 NYSE TICK extremes and divergence** - TICK >= +1000 spikes; lower TICK high at a price high - Types disputed 1, 5 / 3, 4, 8 - PAID - DR F20; MERGED M74.
- **N23 TRIN** - (adv / dec issues) / (adv / dec volume) extremes - Types 3, 4, 7, 8 - PAID - MERGED M76.
- **N24 Dollar (DXY)** - 15-min dollar move while SPY falls - Types 4, 5, 6 - PAID (not held) - MERGED M78.
- **N25 Copper / gold ratio** - ratio rising = risk on - Types 1, 5 / 4, 8 - PAID (copper not held; GLD free) - MERGED M80.
- **N26 Opening short-sale flow** - short volume share at the open vs 20-day mean - Types 11, 5 - PAID - DR F69.
- **N27 Trade count up, trade size down** - de-seasonalised trade count z > +2 with average size z < -1.5 and a break down - Types 11 - PAID - DR F70.

---

## 5. Input list for the next full screen: the 46 free factors not yet tested as defined

Each is a number read at a bar close from data at or before it. "ATR" = 20-bar ATR of the same bar length unless stated; "usual" =
median of the same quantity at the same clock slot over the 20 earlier days. Grouped by the bar length(s) where it makes sense; a
factor is listed once, under its main length. FREE-NOW unless marked (2018-11).

### All bar lengths (conditioners, read at any bar)
1. P17 minutes since 09:30, and clock bucket (09:30-11:00 / 11:00-13:30 / 13:30-15:00 / 15:00-16:00).
2. P11 cumulative volume since 09:30 / usual cumulative volume at the same minute (RVOL).

### 1 and 5 minutes
3. P04 (close - VWAP anchored at the session low so far) / ATR, and the mirror from the session high.
4. P03 mean normalised volume of the current pullback's bars / mean normalised volume of the impulse bars before it (also 15, 60).
5. P10 bar volume / 20-bar mean volume when the bar sets a new session extreme, times (1 - close location in the move's direction).
6. P12 (bar volume / 20-bar median volume) / (|bar return| / ATR), within 0.25 ATR of a level (prior-day high / low, session high / low, VWAP).
7. P15 (close - overnight ES high, mapped to SPY by the 09:30 basis) / ATR and the same for the low; count of closes beyond (to 11:00).
8. P22 15-minute return / its usual sd at that slot; with the range of the last 3 one-minute bars / usual range (calm after a drop).
9. P26 (2018-11) VXX return over the last 5 bars / its usual sd; and VXX's last-bar return as a lead for SPY's next bar.
10. S04 Corwin-Schultz spread from the last two bars' highs and lows / usual.
11. N05 30-bar rolling slope of SPY 1m return on bulk-classified signed volume (buy share = Phi(return / sd)), z vs 20 days.
12. N08 ES return over the last 1-5 minutes minus SPY's; (ES - SPY x 09:30 ratio) as a z vs 20 days.
13. N10 ES return from 30 minutes to 1 minute before a scheduled 08:30 / 10:00 / 14:00 release (event rows only).
14. N01 flag and bars-since for a second break of the prior bar's high after two overlapping counter-legs above the leg start (mirror for downtrends; also 15).

### 5 and 15 minutes
15. P01 (swing high - pullback low so far) / ATR, and / length of the prior leg (also 60).
16. P02 |mean bar return of the pullback| / |mean bar return of the prior leg|; pullback bars / leg bars (also 60).
17. P05 mean over the last 6 bars of max(0, min(H, H-1) - max(L, L-1)) / ATR (also 1, 60).
18. P06 bars since the latest new session high / bars between the two before it; ROC5 minus ROC5 five bars earlier.
19. P09 slope of normalised volume across the last 3 pushes to a new session extreme.
20. P13 (close - session VWAP) / usual sd of that gap at the same minute (also 30, 60).
21. P14 after a swing level broken by >= 0.5 ATR: distance of the bar's extreme to the level / ATR, and a close-back-beyond flag (also 60).
22. P25 (2018-11) at a new SPY session extreme: (VXX now - VXX at the previous SPY extreme) / VXX ATR.
23. S01 (RS+ - RS-) / (RS+ + RS-) of 5-min returns over the last 60 minutes, signed with the day's move (also 30).
24. N03 unfilled gap between bar t-2's high and bar t's low (mirror), distance of the close to it / ATR, and a touched flag.
25. N04 (close - yesterday's (H + L + C) / 3) / ATR; distance to R1 and S1 / ATR (also 60).

### 15 and 30 minutes
26. P07 number of consecutive 30-min bars holding the prior bar's low (up) or high (down), signed.
27. P16 (day high - day low so far) / 10-day mean daily range; and (close - open) / the same.
28. P18 after 15:00: (close - session low) / day range, and (high since 15:00 - close) / ATR (late dip).
29. P24 change over the last 30 minutes of ATM straddle / (level x sqrt(minutes left)), z vs usual, with net option premium at ask minus bid over the same 30 minutes (expiry days).
30. P29 (2018-11) share of {XLE, XLF, XLK, SMH, QQQ, IWM, DIA} whose 30-min return has SPY's sign; share above their own VWAP.
31. P30 (2018-11) last 15-min return of each sector ETF minus beta x SPY's, beta-weighted sum, as a lead for SPY's next 15 minutes.
32. S02 percentile of today's volume-at-price density (10-cent bins) at the current price; (close - prior-day POC) / ATR (also 60).
33. N06 number of consecutive closes on one side of the session range's midpoint.

### 30 and 60 minutes
34. P08 bar range / usual range; NR4 and NR7 flags (range is the 4- / 7-bar minimum); prior-day range / 20-day mean range (also daily).
35. P19 realised variance of the last 30 minutes / of the 30 before (sum of squared 1m log returns).
36. P27 (2018-11) correlation of SPY and TLT 5-min returns over the last 24 bars; TLT 30-min return / its usual sd.
37. P28 (2018-11) 60-min change of HYG / SPY, z vs 20 days.
38. P31 (2018-11) count of {QQQ, DIA, IWM, -TLT} whose 60-min return / own 20-day sd has SPY's sign and size > 1 (ES 1m can stand in from 2016).
39. S03 mean |1m return| / dollar volume over the last 30 minutes, z vs 20 days.
40. N02 |length of the current leg - length of the previous leg| / previous leg.
41. N07 (close - last week's high) / ATR and (close - last week's low) / ATR; count of 15-min closes beyond.
42. N09 on FOMC / CPI / jobs days: minutes to the release; RV and volume since 09:30 / their usual at that time.

### Daily (day-level state, known before or at the open, or read at 15:55)
43. P19 HAR forecast of today's realised variance (daily, weekly, monthly RV), read before the open.
44. P20 (prior VIX / 100)^2 / 252 minus the trailing 5-day realised variance from 1m returns.
45. P21 OpEx-day, OpEx-week (Wed-Fri), Monday-after and quarterly-OpEx dummies.
46. P23 SPY 15:30-15:55 return x (15:30-15:55 volume / usual), read at 15:55 for the next morning and 1DTE.
47. N11 collar-roll dummy (last business day of the quarter) and the following 2 days.

(46 factors; P19 appears twice, once as an intraday ratio and once as the daily HAR forecast, so the list has 47 lines.)

Not in the list, free proxies of PAID factors that could go in a later screen: same-day-expiry-exists dummy 2016 - May 2022 for N12;
tick-rule signed volume on 1m bars for P36 (weak).
