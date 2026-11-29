# OPT-B: every part of the dip-buy rule scrutinised and optimised (written 24 Nov 2026, 19:58 AEST, BEFORE any variant is run)

**Owner (19:55 AEST), after asking why the rule uses a 2-day RSI, a 5-day average and a 200-day average, and what "one position at a
time" means:** "optimise those things everything should be scrutinised". Asked in this session; the playbook's own session is told.

**What has already been seen (disclosure):**
- The BOOK values (2-day RSI, two days summing under 35, close above the 200-day average, sell at the first close above the 5-day
  average, one position, no stop) on all four periods below, including 1994-2015 this evening.
- 22 Nov: our layers 1-3, three stops and a model exit on 2016-23 (104 trials); nine Connors book rules on 2016-23.
- NOT seen: any other RSI length, level, trend length or exit on any period; the mechanics below on 1994-2015 or 2024-26.

## 1. Data and periods
- Daily SPY, stitched: Yahoo 1993-01-29 .. 2014-12-31 (downloaded this evening, train2 `~/mm/in/long_hist/`) + the project's daily file
  from 2015-01-02 (`~/fwdB/data/spy_daily.csv`, identical to `ext\spy_daily.csv`) cut at 2026-07-09; dividends Yahoo to 2014, SSGA files
  after; VIX daily from 1990. Runs on train2.
- **Design:** P1 1994-2007 and P2 2008-2015. **Validation:** P3 2016-2023 and P4 2024-01-01 .. 2026-07-09.
- Each period is simulated on its own, starting flat (as every earlier test). A trade still open at a period's end is dropped.
- **Engine check before any result:** the book values must reproduce the 173 trades of 1994-2015 and the 67 + 24 trades of P3 and P4,
  dates and returns.

## 2. Part A - the joint search (2,835 configurations; this is the optimisation)
| Part of the rule | Values tried | Book value |
|---|---|---|
| RSI length | 2, 3, 4 days | 2 |
| Days summed | 1, 2, 3 | 2 |
| Level, as the average RSI a day (the sum must be below level x days) | 5, 10, 15, 17.5, 20, 25, 30 | 17.5 (sum 35) |
| Trend filter: close above the L-day average | none, 100, 150, 200, 250 | 200 |
| Exit | first close above the 3-, 5-, 7- or 10-day average; 2-day RSI above 65; above 75; first close above the previous close; after 3 days; after 5 days | 5-day average |

Fixed in Part A: buy at the signal close, one position at a time, no stop, whole account, $0.009 a share round trip.

- **What is maximised: the edge a year, E.** For each trade, excess = its return after costs minus (days held x SPY's average daily
  total return over the 252 days before entry). E = the sum of the excess of the period's trades / the period's years. It is the
  project's own "excess over drift", summed, so it pays for both a larger edge a trade and more trades, and it does not pay for
  simply being in the market.
- **Score, design only:** S = the smaller of E on P1 and E on P2 (the rule must work in both halves).
- **Plateau:** P = the median of S over the configuration and its one-step neighbours (one step in RSI length, days, level, trend
  length, and between neighbouring average-exits). A lone peak does not win.
- **Eligible:** at least 4 trades a year in P1 and in P2.
- **Chosen:** the eligible configuration with the highest P; ties go to the one fewer steps from the book values.
- **Validation, read once for the chosen configuration (nothing is re-chosen from P3 or P4):** it "improves on the book values" only if
  1. its E is above the book rule's E in P3 AND in P4;
  2. on P3 + P4 together its mean return a trade is above zero with the one-sided 95% bootstrap bound above zero;
  3. on P3 + P4 its worst trade and its largest account drop (whole account each trade) are no worse than 1.5 times the book rule's.
  Otherwise the verdict is **"the book values stay"**.
- **Also reported, for scrutiny only (no choice is made from it):** where the book values rank among the 2,835 on the design score and
  in each period; the ten highest plateau scores with their validation figures; each part varied on its own from the book values, in
  all four periods (trades, winners, mean, excess, E, worst trade).

## 3. Part B - the mechanics, at the book values (descriptive; four periods)
| Code | Change |
|---|---|
| B1 | Buy at the next day's open (+$0.01 a share) instead of the signal close |
| B2-B4 | Stop 3, 2, 1 x ATR(14) below the signal day's low (filled at the stop, or at the open if it gaps through; +$0.01 a share) |
| B5-B6 | Time limit: sell at the close of day 5 / day 10 if still open |
| B7 | Add on later signals: up to 2 buys, half the account each |
| B8 | Add on later signals: up to 3 buys, a third of the account each |
| B9 | Add on later signals at full size each time, up to 3 x the account (borrowing; arithmetic only) |
| B10-B11 | Costs of $0.03 and $0.05 a share round trip |

## 4. Part C - our own layers as extra filters, at the book values (definitions of 22 Nov, unchanged; four periods)
C1 Layer 1 daily trend state UP only; C2 VIX (prior close) below 35; C3-C5 within 0.5 / 1 / 2 ATR of support (Layer 2); C6-C8 relative
volume at least 0.8 / 1.0 / 1.25 (Layer 3). These were seen on 2016-23 on 22 Nov; P1, P2 and P4 are new for them.

## 5. Part D - deciding before the close (2016-01-04 .. 2026-07-09, 1-minute data, laptop)
The three numbers are worked out with the 15:49 bar's close standing in for the day's close; the buy and the sell still fill at the
official close. Reported against the book rule on the same days: trades in common, extra, missing, mean a trade, total.

## 6. Reading of Parts B, C, D (fixed now)
A change is called "better" only if its E is above the book rule's E in all four periods (B, C), or, for D, if the early decision
keeps at least 90% of the trades and at least 80% of the total. "Better" earns a forward-paper line, nothing more. Everything else is
recorded as "no change".

## 7. Count and limits
- Ledger: 2,835 (A) + 11 (B) + 8 (C) + 1 (D) = 2,855 variants of one rule. With this many, a good design score proves nothing by
  itself; P3 and P4 are the test, and they are not untouched (the book rule was confirmed on them), so a pass here is a
  candidate for forward paper, not a confirmed rule.
- Costs before 2001 are understated; Yahoo's opens of the 1990s are unreliable (B1 on P1 is indicative only).
- Whole-account sizing throughout; no borrowing except B9.

## RESULT (24 Nov 2026, 20:03 AEST; run once; `optB_scrutiny_v1.py` on train2 -> `optB_out_v1\optB_run.log`, `optB_result_v1.json`; Part D `optB_partD_1549_v1.py` on the laptop -> `optB_out_v1\optB_partD_run.log`)
**Engine check:** the book values reproduce 67 / 67 and 24 / 24 official trades (dates and returns) and the 173 trades of 1994-2015. Implementation note: the 252-day drift average needs at least 200 days, so the first weeks of 1994 use a shorter window.

**Part A - joint search (2,835 configurations, 1,436 eligible). VERDICT BY THE FIXED RULE: THE BOOK VALUES STAY.**
- Chosen on the design years (highest plateau): 2-day RSI, 3 days summed below 90, NO trend filter, sell at the first close above the 5-day average. E (edge a year, % of the account): P1 +7.48, P2 +7.33, P3 +2.60, P4 +12.11, against the book rule's +3.88, +1.32, +1.55, +5.33. Trades 217 / 109 / 106 / 36 against 117 / 56 / 67 / 24.
- Validation on 2016 - Jul 2026: gate 1 (E above the book's in P3 and P4) PASS; gate 2 (mean +0.505%, bound +0.227%) PASS; gate 3 FAIL: worst trade -10.82% against -4.14% (limit -6.21%), largest account drop 27.5% against 8.3% (limit 12.5%). Total +98.8% against +53.2%.
- All ten highest plateau scores have NO trend filter. With everything else at the book values, dropping the 200-day filter gives E +5.53 / +7.11 / +2.38 / +11.17 (higher in all four periods; trades 174 / 92 / 95 / 29). The filter is protection, not the source of the edge.
- The book values rank 1,123 of 1,436 on the design score (S +1.32, plateau +1.49); in P3 they rank 415, in P4 738.
- Each part on its own: no RSI length, number of days, level, trend length (100 / 150 / 250) or exit beats the book value in all four periods. Closest: sell at the first close above the 7-day average (E +4.64 / +2.71 / +1.65 / +2.76: better in three, worse in P4). Selling earlier (3-day average, first up close) is worse in all four.

**Part B - mechanics at the book values:**
- B1 buy at the next open: worse in all four (E +3.05 / +1.19 / +1.34 / +4.90); it costs 0.05% to 0.13% a trade.
- B2-B4 stops, B5-B6 time limits: none better in all four. The 3 ATR stop cut 2008-15's worst trade from -10.2% to -4.2% and helped that period only.
- B7-B8 adding in halves or thirds: more winners, less edge (less money at work). No change.
- B9 adding at full size up to 3 x the account (borrowing): E +8.60 / +3.96 / +2.80 / +11.08, "better" by the fixed reading because it is larger, with a worst sequence of -29.4% (Jul-Aug 2011). More size, not a better rule.
- B10-B11 costs of $0.03 / $0.05 a share: E falls by 0.1 to 0.4 a year. The rule is not cost-sensitive.

**Part C - our layers as extra filters (22 Nov definitions): none is better in all four periods.**
- C1 Layer 1 state UP: mean a trade +0.68% / +0.60% / +0.65% / +0.69% against the book's +0.68% / +0.38% / +0.38% / +0.77%; trades 68 / 28 / 42 / 13; E +2.13 / +1.59 / +2.50 / +2.55 (better in P2 and P3, worse in P1 and P4). By state: P1 UP +0.67 / shaking +0.64 / down +0.80; P2 +0.55 / +0.19 / +0.31; P3 +0.64 / -0.01 / +0.08; P4 +0.69 / +0.59 / +1.32.
- C2 VIX below 35: no effect. C3-C5 near support (Layer 2): E lower in all four. C6-C8 relative volume (Layer 3): mean a trade unchanged, E about the same or lower.

**Part D - deciding 10 minutes before the close: DOES NOT HOLD by the fixed reading (kept 84% of trades, 72% of the total).**
- 2016-23: 62 trades, +0.311% a trade, total +20.4%, against 67, +0.375%, +27.6%. 2024 - Jul 2026: 24 trades, +0.577%, +14.4%, against 24, +0.769%, +20.1%.
- 76 of the 91 trades have the same entry day. The buy signal differed on 27 days and the sell signal on 106 days. The rule stays positive; the back-test's same-close fill overstates it by about a quarter.

**Ledger:** 2,855 variants of one rule. Nothing replaces the book values. Forward-paper candidates by the fixed readings: B9 only (and it is leverage). Worth a pre-registered follow-up, not done here: the no-trend-filter version with a separate risk control, the 7-day exit, and a later decision time (15:57).

## PART E - Layer 1 as SIZE (added 24 Nov 2026, 20:13 AEST, BEFORE the size figures are computed; owner: "test layer 1 as size and what did layer 1 reject thats bad")
**Disclosure:** this is NOT a blind test. Part C already showed the average trade by Layer 1 state in each period, so the direction of
the result is largely known before the run (the tilt should gain where UP trades beat the others: P2 and P3; lose in P4; about level in
P1). It is arithmetic on trades already seen. Only forward paper can confirm it.

**Sizes, fixed now (the book rule's own trades, nothing else changed):**
| Line | Size when Layer 1 = UP | Size otherwise | Note |
|---|---|---|---|
| Flat | 100% | 100% | the book rule |
| E1 | 130% | 60% | about the same average size as flat (56% of trades are UP); the 30% above the account is borrowed at 6% a year |
| E2 | 100% | 50% | no borrowing; smaller average size |
| Gate | 100% | 0% | Part C's C1, for reference (it also changes which trades are taken) |

**Measures, each period:** edge a year E; **E per 100% of average trade size** (the fair comparison, since a tilt changes how much money
is at work); the account effect of the worst trade; the largest account drop (daily).
**Reading, fixed now:** the size tilt is "better" only if E per 100% of average size is above the flat rule's in all four periods.
"Better" earns a forward-paper line, nothing more.

**Also reported (descriptive):** every trade Layer 1 would reject (state SHAKING or DOWN) that lost money, largest first; how many of
the 20 and 40 worst trades of 1994 - Jul 2026 it rejects; the losers it does NOT reject.

### PART E RESULT (24 Nov 2026, 20:15 AEST; `optB_partE_layer1_size_v1.py` on train2 -> `optB_out_v1\optB_partE_run.log`, `optB_partE_result_v1.json`, `optB_partE_trades_with_state_v1.csv`): NO CHANGE by the fixed reading
- 264 book-rule trades 1994 - Jul 2026; 147 in state UP (56%), 87 SHAKING, 30 DOWN.
- **E per 100% of average size, P1 / P2 / P3 / P4:** flat +3.88 / +1.32 / +1.55 / +5.33; E1 (130 / 60) +3.69 / +1.73 / +2.41 / +4.98; E2 (100 / 50) +3.81 / +1.76 / +2.42 / +5.11. Above flat in P2 and P3 only, as the disclosure expected.
- **Total and largest drop:** flat +119.4% (7.3%) / +22.3% (14.6%) / +27.6% (8.3%) / +20.1% (2.9%); E1 +115.7% (7.8%) / +24.3% (8.8%) / +36.5% (9.8%) / +18.5% (3.8%); E2 +85.7% (6.0%) / +19.2% (7.4%) / +27.9% (7.5%) / +14.6% (2.9%).
- **Worst trade's effect on the account:** flat -3.77 / -10.17 / -4.14 / -0.94%; E1 -4.95 / -6.10 / -4.83 / -0.68%; E2 -3.77 / -5.08 / -3.67 / -0.51%.
- P2's gain for the tilt is one trade (27 Jul - 11 Aug 2011, -10.17%, state SHAKING: at 60% it costs 4.1 points less; E1's whole P2 gain is 2.0 points).
- **What Layer 1 rejects:** 117 trades (44%): 73% winners, mean +0.43%; their losses sum to -46.5 points and their gains to +96.3. Kept (UP) 147: 77% winners, mean +0.64%, losses -37.3. It rejects 6 of the 10 worst trades, 11 of the 20 worst, 19 of the 40 worst, and 10 of the 20 best, 18 of the 40 best. The two worst trades of all (2011 -10.17%, Feb 2020 -4.14%) are both rejected (SHAKING). The large rejected losers are almost all SHAKING, not DOWN (DOWN: 30 trades, mean about +0.66%). Kept losers include Feb 2007 -3.77%, Feb 2018 -3.67%, Jul 2007 -2.65%, Oct 2018 -2.58%.
- By period, rejected trades: P1 49, +0.69% (as good as the kept ones); P2 29, +0.22%; P3 28, 0.00%; P4 11, +0.86% (better than the kept ones).

## PART F - the FULL frozen Layer 1 (added 24 Nov 2026, 20:26 AEST, BEFORE it is run; owner: "do that run full state layer 1")
**Why:** Parts C and E used only rule A of Layer 1 (higher highs + higher lows). The owner froze Layer 1 on 21 Nov as BOTH rules combined
into four states (`swings_v3.py` = `context_lib.layer1`, daily N = 3): rule B = break of structure (UP after a close above the last
known swing high, DOWN after a close below the last known swing low); combined = confirmed UP (B up, A up) / new UP (B up, A not up) /
new DOWN (B down, A not down) / confirmed DOWN (B down, A down). Same adjusted daily highs, lows and closes as rule A in Part C.
**Disclosure:** rule A's split is known (Parts C, E); the four-state split and rule B have not been looked at on these trades.

**Fixed now:**
- Descriptive: the book rule's 264 trades by four-state at entry, each period (trades, winners, mean).
- F1 gate: buy only in confirmed UP. F2 gate: buy only when rule B is up (confirmed UP or new UP). Gates change which signals are taken
  (a skipped signal frees later ones), as Part C.
- F3 size on the book rule's own trades: 100% when rule B is up, 50% otherwise (no borrowing).
- Reading as before: a gate is "better" only if its edge a year E beats the book rule's in all four periods; the size line only if E per
  100% of average size beats flat in all four. Also reported: the states of the 20 worst trades.

### PART F RESULT (24 Nov 2026, 20:27 AEST; `optB_partF_layer1_full_v1.py` on train2 -> `optB_out_v1\optB_partF_run.log`, `optB_partF_result_v1.json`, `optB_partF_trades_with_state4_v1.csv`): NO CHANGE; none of F1, F2, F3 passes
- The four-state code nests rule A exactly (checked). Days 1994 - Jul 2026: confirmed UP 37%, new UP 27%, new DOWN 21%, confirmed DOWN 15%.
- **Book trades by full Layer 1 state, all 264:** confirmed UP 93 (82% winners, +0.68%); new UP 60 (72%, +0.23%); new DOWN 87 (69%, +0.57%); confirmed DOWN 24 (79%, +0.76%). new UP is the weakest state in P2 (-0.39%) and P3 (+0.21%).
- **The two worst trades (Jul 2011 -10.17%, Feb 2020 -4.14%) are "new UP" in the full Layer 1:** rule B was up (the close was above the last swing high), so the FULL frozen Layer 1 would have KEPT them. Only rule A alone (Parts C, E) rejected them.
- Rule B is down on 42% of the trades: the dip often closes below the last swing low, so the break-of-structure rule partly measures the dip itself. It is down on 4 of the 10 worst and 7 of the 10 best trades.
- **Gates, E P1 / P2 / P3 / P4:** book +3.88 / +1.32 / +1.55 / +5.33; F1 confirmed UP only +2.05 / +1.43 / +0.85 / +1.21 (42 / 21 / 24 / 8 trades; winners 90 / 76 / 79 / 63%); F2 rule B up +2.68 / +0.08 / +0.77 / +1.38; rule A UP (C1) +2.13 / +1.59 / +2.50 / +2.55.
- **F3 size (100% rule B up, 50% otherwise), E per 100:** +4.13 / +0.87 / +1.47 / +4.60 against flat +3.88 / +1.32 / +1.55 / +5.33.

## PART G - wider search of every number (added 24 Nov 2026, 20:44 AEST, BEFORE it is run; owner: "Optimisation on the parameters immediately the rsi period of 2 on daily check with other numbers all those needs to be optimised to see how it goes")
**Disclosure:** Part A searched RSI 2-4, levels 5-30, trend 0 / 100-250, nine exits; its result is known (book values stay; the
plateau choice had no trend filter and failed the risk gate). Part G widens every range. Same data, periods, engine, edge measure E,
design score S = min(E on P1, E on P2), plateau (median of S over one-step neighbours), eligibility (at least 4 trades a year in P1 and
P2), tie-break (fewer steps from the book values) and validation gates as Part A.

| Part | Values |
|---|---|
| RSI length (days) | 2, 3, 4, 5, 6, 7, 8, 10, 14 |
| Days summed | 1, 2, 3 |
| Level, average RSI a day | 5, 10, 15, 20, 25, 30, 35, 40, 45 (book 17.5 kept as a reference row, not in the grid) |
| Trend filter | none, close above the 50, 100, 150, 200, 250 or 300-day average |
| Exit | first close above the 3, 5, 7, 10, 15 or 20-day average; 2-day RSI above 65 / 75; first up close; after 3, 5 or 10 days |

9 x 3 x 9 x 7 x 12 = 20,412 configurations.
- **Choice G1:** highest plateau among all eligible. **Choice G2:** highest plateau among eligible configurations WITH a trend filter
  (Part A's choice failed on risk without one). Both are validated once on 2016 - Jul 2026 with Part A's three gates; each gets its
  own verdict.
- **Descriptive, no choice:** for each RSI length, its highest-plateau configuration and its validation figures; a map of RSI length x
  level at the book's other values (2 days summed, 200-day filter, 5-day exit) in all four periods.
- Ledger after G: 2,855 + 20,412 = 23,267 variants of one rule. P3 and P4 are not untouched; a pass is a forward-paper candidate only.

### PART G RESULT (24 Nov 2026, 20:47 AEST; `optB_partG_wide_v1.py` on train2 -> `optB_out_v1\optB_partG_run.log`, `optB_partG_result_v1.json`): THE BOOK VALUES STAY (both choices fail)
- 20,412 configurations, 8,055 eligible.
- **G1 (all):** RSI 5-day below 30 on one day, no trend filter, sell after 10 days. E +8.18 / +7.64 / +1.01 / +4.90 against the book's +3.88 / +1.32 / +1.55 / +5.33. 2016 - Jul 2026: mean +0.749% (bound +0.012%), worst trade -14.95%, largest drop 25.1%. Gates: 1 FAIL, 2 pass, 3 FAIL.
- **G2 (with a trend filter):** RSI 4-day, 3 days summed below 105, 200-day filter, sell when the 2-day RSI is above 75. E +6.12 / +4.99 / +0.45 / +3.52; 2016-26 mean +0.472% (bound -0.230%), worst -24.15%, drop 33.2%. Gates: all three FAIL.
- **Pattern:** versions that score best on 1994-2015 mostly collapse on 2016-23 (e.g. RSI 7 below 35, sell after 5 days: E +9.09 / +11.73 then -3.31; RSI 3 with filter and 10-day exit: +5.33 / +5.01 then -2.20). Every RSI-length's best filtered version has a worst 2016-26 trade of -17% to -24% (the exits that wait longer held through Feb-Mar 2020). The book rule's E in 2016-23 (+1.55) is beaten only by the no-filter RSI 2 / 3 versions, at 2.5 times the worst trade.
- **Map (2 days, 200-day filter, 5-day exit):** RSI 2 is the only length that works at low levels (10-25); longer lengths need levels of 35-45 before they trade, and at 45 they turn negative in 2016-23 (RSI 4-10: -0.6 to -1.6).

## PART H - lowering the drawdown (owner: "Indepednetly verify and lower drawdown")
**Filing note:** this section was drafted at 20:55:13 AEST, before the run (20:55:23), but the shell command that should have appended
it failed on a quoting error, so it is filed after the run, at 20:55 AEST. The text, the lines and the reading below are exactly as
drafted; nothing was changed after seeing results.
Independent verification runs separately (a fresh implementation from the written rule, in `verify_2026-11-24\`).
**Disclosure:** stops of 1-3 ATR, time limits and Layer 1 sizing were tried tonight (Parts B, E, F); their drawdown figures are known.
The lines below are new except H0 and H7 (references).

| Line | Change to the book rule |
|---|---|
| H0 | Book rule (reference) |
| H1 | Sell at the close if the close is 3% or more below the entry price |
| H2 | The same at 5% |
| H3 | Size = min(100%, 15% / SPY's annualised 20-day volatility at entry) |
| H4 | Size by the previous day's VIX: 100% below 20, 50% from 20 to 30, 25% at 30 or above |
| H5 | H3 + H2 |
| H6 | H4 + H2 |
| H7 | Stop 3 x ATR(14) below the signal day's low (Part B's B2, reference) |

**Measures, each period:** largest account drop (daily marking, cash at 0 between trades), worst trade's effect on the account, CAGR,
MAR = CAGR / largest drop, edge a year E, average size.
**Reading, fixed now:** a line LOWERS THE DRAWDOWN if its largest drop is below the book's in at least 3 of 4 periods and above it by
more than 1 point in none. It is WORTH IT if it also has a MAR at least the book's in at least 3 of 4 periods. Worth-it lines are
forward-paper candidates; nothing is confirmed.

### PART H RESULT (20:55 AEST; `optB_partH_drawdown_v1.py` on train2 -> `optB_out_v1\optB_partH_run.log`, `optB_partH_result_v1.json`): NOTHING IS WORTH IT
- Book: largest drop 7.2 / 14.6 / 8.3 / 2.9%; CAGR +5.78 / +2.55 / +3.10 / +7.54%; MAR 0.80 / 0.17 / 0.37 / 2.61.
- H4 VIX size LOWERS the drop (5.4 / 9.8 / 8.3 / 2.0%) but MAR is at least the book's in 1 of 4 (CAGR +4.08 / +1.67 / +2.05 / +5.90%): it lowers risk and profit in proportion. Not worth it by the fixed reading.
- Close stops (H1 3%, H2 5%) RAISE the drop in 1994-2007 and 2016-23 (stopped-out trades would mostly have recovered; e.g. H1 2016-23 drop 12.8%, CAGR +1.12%); they help only 2008-15 (H1 drop 7.3%).
- H3 volatility size barely changes anything (average size 93-98%). H5, H6 combine the stop's harm with smaller size. H7 (3 ATR) lowers only 2008-15.
- The drop comes from a few sharp falls inside a trade (Jul-Aug 2011, Feb 2020); a stop sells near the low of a dip the rule was built to buy, and the rule's exit already sells on the first bounce.

## PART I - many versions aimed at the drawdown (added 24 Nov 2026, 21:01 AEST, BEFORE it is run; owner: "Need many version tested", after Part H)
**Disclosure:** Parts A-H are known (book values stay; no drawdown control was worth it; VIX sizing lowers drop and profit together).
Score here is return per unit of drawdown, not the edge a year.

**Measures (each period, simulated on its own, flat start, open trade at the end dropped):** CAGR of the account (cash at 0 between
trades), largest drop (daily closes, stops marked at their fill), MAR = CAGR / largest drop.
**Score:** S = min(MAR on P1, MAR on P2). **Eligible:** at least 4 trades a year in P1 and P2 AND CAGR at least 60% of the book rule's
in P1 and in P2 (so a version cannot win by hardly trading). **Plateau:** median S of the version and its one-step neighbours (along each
numbered axis; between neighbouring values of the same control type). **Choice:** highest plateau; ties to the fewer steps from the book.

**I-a (20,412):** Part G's grid of entries and exits, scored by S instead of E.
**I-b (6,000):** the book's entry and exit with drawdown controls, every combination of three groups:
- exit control (25): none; close stop 2, 3, 4, 5, 6, 8, 10% below entry; stop 0.5, 1, 1.5, 2, 2.5, 3, 4, 5 x ATR(14) below the signal
  day's low; time limit 3, 4, 5, 6, 7, 8, 10, 12, 15 days;
- size (24): full; VIX size (full below A, f above A; A 15 / 20 / 25 / 30 x f 0.25 / 0.5 / 0.75); volatility target 8 / 10 / 12 / 15 /
  20 / 25%; risk budget (size = R / (2 x ATR14 / price), capped at 100%) R 0.5 / 1 / 1.5 / 2 / 3%;
- entry skip (10): none; skip when the previous VIX is at least 20 / 25 / 30 / 35 / 40; skip when the signal day fell 2 / 3 / 4 / 5% or more.

**Validation, once per choice, on the continuous run 2016-01-01 .. 2026-07-09 (book run is the reference):** the choice "lowers the
drawdown" only if (1) its largest drop is below the book's, (2) its MAR is at least the book's, (3) its CAGR is at least 60% of the
book's. Also reported for each period. Top ten plateaus of each search shown with their validation figures (nothing chosen from them).
Ledger after I: 23,267 + 26,412 = 49,679 variants. With this many, a pass is a forward-paper candidate only.

### PART I RESULT (21:04 AEST; `optB_partI_drawdown_search_v1.py` on train2 -> `optB_out_v1\optB_partI_run.log`, `optB_partI_result_v1.json`): NEITHER CHOICE LOWERS THE DRAWDOWN BY THE FIXED GATES
- Book (same engine, matches Part H): 2016 - Jul 2026 CAGR +4.14%, largest drop 8.3%, MAR 0.50, 91 trades.
- **I-a (20,412, 6,904 eligible):** choice = RSI 8-day, 3 days below 135, above the 150-day average, sell when the 2-day RSI is above 65. Design MAR 0.81 / 0.89; 2016-26 CAGR +1.66%, drop 29.1%, MAR 0.06: fails all three gates. ALL ten top plateaus are slower RSIs (5-10 days) with a 150-day filter; nine of them have 2016-23 drops of 29-37% (they stayed in through Feb-Mar 2020).
- **I-b (6,000, 2,558 eligible):** choice = stop 1 x ATR below the signal day's low, volatility target 20%, skip a signal on a day that fell 2% or more. 2016-26 CAGR +1.97%, drop 5.1%, MAR 0.39: gate 1 pass, gates 2 and 3 FAIL.
- Descriptive, nothing chosen from it: every one of I-b's top ten has the 1-ATR stop; six of them pass all three gates on 2016-26 (e.g. 1-ATR stop + volatility target 20% + skip if the day fell 4%+: CAGR +2.90%, drop 5.1%, MAR 0.57; 1-ATR stop + VIX size full below 25 / 50% above + skip 4%+: +2.70%, 5.2%, 0.52). 192 of 2,558 eligible I-b versions and 160 of 6,904 I-a versions pass all three gates.
- Reading: the drawdown can be cut from about 8% to about 5% (2016-26) and from 14.6% to about 6-7% (2008-15), but only by giving up about a third of the profit; return per unit of drawdown stays about the same. The pre-stated choice did not pass, so the book rule stands; the 1-ATR-stop family is noted for the review, not adopted.

## PART J - stronger long-term trend checks (added 24 Nov 2026, 21:21 AEST, BEFORE it is run; owner: "this strategy is missing the long term trend ... if its a continuous dip it just falls prey to it")
**Disclosure:** the 200-day filter's length (0-300 days) and Layer 1 were tested tonight; the worst trades are known (Jul 2011, Feb 2020,
May 2012, Jan 2022, Mar 2018, all bought while SPY was above its 200-day average). The owner does not want profit cut, so the reading
below is on profit (edge a year), with drawdown reported.
| Line | Change to the book rule |
|---|---|
| J0 | Book rule (reference) |
| J1 | Buy only if the 200-day average is rising (above its value 20 trading days earlier) |
| J2 | Buy only if the 50-day average is above the 200-day average |
| J3 | Buy only if the close is also above the 50-day average |
| J4 | Buy only if SPY's 12-month return (252 trading days) is positive |
| J5 | J1 + J2 |
| J6 | Also sell at the close when the close falls below the 200-day average (trend-break exit) |
| J7 | J2 + J6 |
| J8 | Skip a signal when SPY fell 5% or more over the last 5 trading days ("continuous dip") |
Same data, periods and engine as Part H (adjusted closes for every average and return).
**Reading, fixed now:** a line is BETTER only if its edge a year is above the book's in all four periods AND its worst trade is no
worse than the book's in any period. Reported: trades, edge a year, CAGR, largest drop, worst trade, and what each line does with the
book rule's ten worst trades.

### PART J RESULT (21:22 AEST; `optB_partJ_trend_v1.py` on train2 -> `optB_out_v1\optB_partJ_run.log`, `optB_partJ_result_v1.json`): NO LINE IS BETTER
- Edge a year, P1 / P2 / P3 / P4 (book +3.88 / +1.32 / +1.55 / +5.33): J1 200-day rising +3.82 / +0.65 / +1.70 / +5.33; J2 50 above 200 +3.67 / +1.15 / +0.93 / +4.82; J3 close above the 50-day +2.88 / +1.25 / +2.30 / +2.52 (trades 65 / 33 / 45 / 15); J4 12-month return positive +3.67 / -0.18 / +1.34 / +5.33; J5 +3.67 / +0.65 / +1.20 / +4.82; J6 trend-break exit +2.96 / +1.60 / +0.34 / +5.33 (worst trade -5.7 / -4.3 / -7.7 / -0.9); J7 +2.74 / +1.43 / -0.28 / +4.82; J8 skip after a 5% fall in 5 days +3.54 / +0.98 / +1.55 / +4.39.
- **All ten of the book rule's worst trades were bought in a full long-term uptrend:** SPY 2.4% to 9.7% above its 200-day average, the 50-day above the 200-day, the 200-day rising, 12-month return +5% to +23%. J1, J2, J4, J5, J8 bought all ten.
- Only J3 (close above the 50-day, a medium-term check) skipped seven of the ten, but it also halved the trades and lowered the edge in three of four periods.
- J6 (sell when the close falls below the 200-day): Jul 2011 -3.92% instead of -10.17%, but Feb 2020 -7.73% instead of -4.14% (sold on 27 Feb, before the 2 Mar bounce) and Oct 2018 -5.44% instead of -2.58%.
- Reading: the losses that hurt come from sudden falls that start inside a long-term uptrend; long-term measures only turn after the damage.

## PART K - can crash stress be seen at the moment of the dip-buy? (added 24 Nov 2026, 21:27 AEST, BEFORE it is run; owner: "we then need to identify if there is going to be crashing sentiment what determines it")
**Question:** on the signal day, do market stress gauges separate an ordinary dip from the start of a crash? A gauge is used as a SKIP
(no buy when it shows stress). Thresholds are the standard ones or a trailing one-year 90th percentile; nothing is tuned.
**Data already on the laptop** (`D:\0dte\market_data\hf_gemini`): VIX (from 1990), VIX3M (from Sep 2009), VIX9D (from Jan 2011), VVIX
(2006), SKEW (1990), SqueezeMetrics GEX (May 2011), Cboe total put/call ratio (1995), HYG 1-minute (2016). Values at the signal day's
close (live trading would read them a few minutes earlier; VIX indices are live).
**Windows (where all gauges except HYG exist):** W1 2011-05-02..2015-12-31, W2 2016..2023, W3 2024-01-01..2026-01-14 (gauge data end).
| Gauge | Skip the buy when |
|---|---|
| K1 | VIX term structure inverted: VIX >= VIX3M |
| K2 | Short-term inversion: VIX9D >= VIX |
| K3 | VIX up 30% or more over 5 trading days |
| K4 | Dealers short gamma: GEX < 0 |
| K5 | VVIX above its trailing 252-day 90th percentile |
| K6 | SKEW above its trailing 252-day 90th percentile |
| K7 | Total put/call ratio above its trailing 252-day 90th percentile |
| K8 | HYG (credit) close below its 50-day average (W2, W3 only) |
| K9 | Any of K1, K2, K4 |
**Reading, fixed now:** a gauge is USEFUL only if, in every window where it has data, the trades it would skip lost money on average
AND skipping them raises the edge a year. Reported: trades flagged, flagged and unflagged mean, edge a year with the skip, and whether
each of the worst trades in these windows was flagged. Small samples (about 110 trades, a handful of bad ones): a pass is a
forward-paper candidate only.

### PART K RESULT (21:28 AEST; `optB_partK_stress_v1.py` -> `optB_out_v1\optB_partK_run.log`, `optB_partK_result_v1.json`): NO GAUGE IS USEFUL
- Book in the windows: W1 May 2011-2015 40 trades, mean +0.12%, edge -0.86; W2 67, +0.38%, +1.55; W3 2024 - Jan 2026 19, +0.79%, +5.37.
- K1 VIX >= VIX3M is closest: flagged 4 / 8 / 1 trades with means -1.63% / -0.46% / +2.56%; edge with the skip -0.86 -> +0.81, +1.55 -> +2.27, +5.37 -> +4.20 (fails W3 on its single flagged trade, a winner). It flagged the three worst trades of the windows (Jul 2011 -10.2%, Feb 2020 -4.1%, Feb 2018 -3.7%).
- K2 (VIX9D >= VIX) flags about half of all trades; K3-K8 flag winners as often as losers or more (SKEW and VVIX flags averaged +0.7% to +1.1% in 2016-23). K9 (any of K1, K2, K4) fails W3.
- Reading: stress gauges are mostly coincident; VIX inversion is the one worth watching on forward paper, not a rule.

## PART L - the owner's moving-average and candlestick idea (added 21:28 AEST, BEFORE it is run; owner: "i would say ma and candle stick charts" / "look this one quite clear ma breakout failed on ema 120", on a chart of Feb-Mar 2020)
**Disclosure:** the idea comes from looking at the Feb 2020 trade (known to be the second worst); it is tested on every trade 1994 - Jul 2026.
EMA120 = exponential average of the adjusted close, alpha = 2 / 121. Candles on adjusted open / high / low / close (judged on the close,
as Nison). Known data issue: stale opens (open = previous close) on many days in 1993-1997 and 24 days in 2015-2017 weaken candle tests there.
| Line | Change to the book rule |
|---|---|
| L1 | Buy only if the close is also above the EMA120 |
| L2 | Also sell at the close when the close falls below the EMA120 ("breakout failed on EMA120") |
| L3 | As L2 but only after two closes in a row below the EMA120 |
| L4 | Skip a signal day that opened below the previous day's low and closed red (gap-down "falling window" day) |
| L5 | Skip a signal day that is a bearish engulfing (red body covering the previous day's green body) |
| L6 | Also sell at the close after three red candles in a row, each closing lower ("three black crows") |
| L7 | L2 + L4 |
**Reading, fixed now (profit first, as the owner asked):** BETTER only if the edge a year is above the book's in all four periods AND the
worst trade is no worse in any period. Reported: trades, edge, CAGR, largest drop, worst, how many winners an exit line cut short, and
each line's result on the ten worst trades.

### PART L RESULT (21:29 AEST; `optB_partL_ema_candles_v1.py` -> `optB_out_v1\optB_partL_run.log`, `optB_partL_result_v1.json`)
- Edge a year P1 / P2 / P3 / P4 (book +3.88 / +1.32 / +1.55 / +5.33): L1 +3.29 / +0.79 / +1.34 / +3.94; L2 +2.20 / +0.57 / +0.91 / +4.65; L3 +3.32 / +1.20 / +0.58 / +4.65; L4 +2.89 / +1.38 / +1.28 / +5.45; **L5 +4.43 / +1.35 / +1.76 / +5.46 (BETTER by the fixed reading)**; L6 +1.27 / -0.49 / +0.29 / +2.90; L7 +1.25 / +0.74 / +1.55 / +4.78.
- L2 (sell on a close below EMA120) turned Jul 2011 into -0.98% (from -10.17%) and Feb 2020 into -3.03% (sold 25 Feb at 312.65), but of its 52 extra exits 14 saved money and 38 cost money (23 of them were book winners).
- L4 (skip gap-down red signal days) skipped five of the ten worst (Jul 2011, Feb 2020, May 2012, Feb 2018, Jan 2022), but the 48 book trades on such days averaged +0.53% (36 winners, 12 losers).
- L5 passes on a small change: 27 of 495 signal days are bearish engulfing; it removed 16 book trades (mean about +0.4%) and took 12 later ones instead. Weak evidence after 49,679 + 16 variants tonight, and the engulfing test uses opens that are stale on many 1993-1997 and 2015-2017 days. Forward-paper candidate only.
- Owner, while this ran: "i think you didnt test them right". Definitions to be confirmed with the owner before any re-test.

## PART M - EMAs as moving support and resistance (added 24 Nov 2026, 21:31 AEST, BEFORE it is run; owner: "with ma rules its not about remembering ma levels, its ema levels act as support and resistance")
EMAs as on the owner's moomoo chart: 8, 20, 60, 120, 250 days, exponential (alpha = 2 / (N + 1)) on the adjusted close; daily candles on
adjusted high / low / close; judged on the close. Data 1994 - Jul 2026, periods P1-P4 as before.

**M-a, identification (does an EMA act as support / resistance at all?).**
- Support test on day t: the previous close was above the EMA and today's low reached it (low <= EMA). HELD = today's close >= EMA.
  Then: the next 5 closes all stay above the EMA (support kept), and the 5-day return from today's close.
- Resistance test: the previous close was below the EMA and today's high reached it. REJECTED = today's close <= EMA; then the next 5
  closes all stay below, and the 5-day return.
- Placebo levels: the same tests on non-EMA levels = EMA x (1 + delta), delta = -4, -3, -2, -1.5, -1, +1, +1.5, +2, +3, +4%.
- An EMA "acts as support" (resistance) in a period only if its held (rejected) rate AND its kept rate are above every placebo level's.
  Reported per EMA and period.

**M-b, on the dip-buy (profit first, reading as Parts J-L: BETTER only if the edge a year beats the book's in all four periods and the
worst trade is no worse in any).**
- Descriptive: book trades by what the signal day did at the EMAs: "held at support" (the low reached an EMA that the previous close was
  above and the close stayed above it), "broke support" (the close went below an EMA the previous close was above), or neither; with the
  60 / 120 / 250 EMAs counted separately from the 8 / 20 (a dip usually closes under the short ones).
- M1: skip a signal day whose close broke the 60, 120 or 250 EMA (support broken that day).
- M2: buy only on signal days that HELD at an EMA support (any of 8 / 20 / 60 / 120 / 250).
- M3: support-failure exit: at entry note the nearest EMA (of 20 / 60 / 120 / 250) below the entry close; sell at the close when a later
  close is below that EMA.
- M4: as M3 using only 60 / 120 / 250.
- Also: what each line does with the ten worst trades, and how many winners an exit line cut short.

### PART M RESULT (21:32 AEST; `optB_partM_ema_sr_v1.py` -> `optB_out_v1\optB_partM_run.log`, `optB_partM_result_v1.json`)
- **M-a: no EMA acts as support or resistance better than nearby non-EMA levels in any period.** E.g. EMA120 as support: held on the day 50% / 48% / 37% (P1-P3) against nearby-level medians 49% / 48% / 45%; EMA60: 52% / 45% / 41% / 56% against 48% / 46% / 49% / 49%. On SPY's daily closes the EMAs are not special levels.
- **M-b classes (264 book trades):** broke only the 8 / 20 EMA 51 trades, 84% winners, +0.73%; broke the 60 / 120 / 250 EMA 47 trades, 70%, +0.29% (worst -10.17%; P2 -0.51%, but P1 +0.64%, P4 +1.02%); held at an EMA 68, 74%, +0.49%; no EMA contact 98, 73%, +0.61%.
- M1 (skip if the close broke the 60/120/250): avoided Jul 2011, Feb 2020, May 2012, Jan 2022, Sep 2023; edge +3.15 / +1.67 / +1.31 / +4.76 (above the book only in P2). M2 (only dips that held at an EMA): +1.84 / +1.71 / -0.43 / +1.12. M3, M4 (sell when the nearest EMA support fails): 89 and 66 exits, saving on 15 and 14 and costing on 74 and 52; edge lower in all four periods. No line BETTER.

## PART N - the owner's support-hold and rejection candles at EMAs (added 24 Nov 2026, 21:43 AEST, BEFORE it is run; owner: "ema act as rejection and support, when candles body aint downwards tracing and support holded it may mean it will bounce up but if ema gets rejected usually mean down trend continuation")
Daily candles on adjusted open / high / low / close; EMAs 8, 20, 60, 120, 250 (alpha 2 / (N + 1)); body low = min(open, close), body
high = max(open, close). Periods: R 2020-01-01 .. 2026-11-20 (the owner's window) and E 1994-2019 (older years, as a check).
| Event | Definition (day t) | Owner's expectation |
|---|---|---|
| SH1 support held | previous close above the EMA; the day's low reaches the EMA; the whole body stays at or above the EMA | bounce |
| SH2 support held, bodies stopped falling | SH1 and today's body low is not below yesterday's body low | bounce |
| RJ1 rejection | previous close below the EMA; the day's high reaches the EMA; the whole body stays at or below the EMA | further fall |
| RJ2 rejection, weak close | RJ1 and the close is in the lower half of the day's range | further fall |
**Outcome:** SPY's return from day t's close to the close 1, 3 and 5 days later (adjusted). Compared with (a) the same-side baseline: every
day whose previous close was on the same side of that EMA, and (b) the same event at ten nearby non-EMA levels (EMA x (1 +/- 1, 1.5, 2,
3, 4%)).
**Reading, fixed now:** an event "works as the owner says" for an EMA if, in BOTH periods, its 5-day mean return is on the expected side
of the same-side baseline (above it for SH, below it for RJ) AND on the expected side of the median nearby-level result, with at least
15 events in each period. Also reported: share of events followed by a 5-day gain (SH) or loss (RJ).

### PART N RESULT (21:43 AEST; `optB_partN_hold_reject_v1.py` -> `optB_out_v1\optB_partN_run.log`, `optB_partN_result_v1.json`)
- **Only the EMA60 behaves as the owner says, and it does so for support (SH1), rejection (RJ1) and rejection with a weak close (RJ2) in both periods.** 5-day mean return after the event / same-side days / nearby non-EMA levels:
  - SH1 at EMA60: 2020-now (32 events) +0.32% / +0.28% / +0.31% (barely); 1994-2019 (172) +0.62% / +0.20% / +0.14% (66% up after 5 days).
  - RJ1 at EMA60: 2020-now (22) +0.08% / +0.33% / +0.46%; 1994-2019 (119) -0.25% / +0.23% / +0.25% (49% up).
  - RJ2 at EMA60: 2020-now (15) -0.03% / +0.33% / +0.70%; 1994-2019 (65) -0.05% / +0.23% / +0.30%.
- EMA8, EMA20, EMA120 and EMA250 do not (SH1 at EMA120 is followed by a FALL: -0.66% in 2020-now, -0.19% in 1994-2019). SH2 (bodies stopped falling) has too few events since 2020 at the slow EMAs.
- Caution: 20 EMA-by-event tests; the EMA60 passes three of four, consistently, which is unlikely to be pure chance, but the 2020-now samples are 15-32 events and the 2020-now support effect is tiny. The EMA60 is close to the 50-day average that mattered in Part J (J3) and Part M (dips through the 60/120/250 EMA).

## PARTS O, P, Q - the moving-average rules of the books we have (added 24 Nov 2026, 21:59 AEST, BEFORE they are run; owner: "you do those two + street smart" - Nison and Grimes; Elder goes to Antigravity)
Sources read tonight: Nison ch. 13 extract (`...\japanese-candlestick-agent\references\source_chapters\chapter_13.md`); Grimes,
*The Art and Science of Technical Analysis* (2012) ch. 7 and app. B (owner's EPUB); Raschke & Connors, *Street Smarts* (1995)
ch. 10 "The Holy Grail", pp. 58-62 (owner's PDF, rendered page by page). Daily SPY, adjusted OHLC, 1994-2019 (E) and 2020 - 20 Nov
2026 (R). [op] marks an operational choice where the book gives no number.

**PART O - Nison: a reversal candle at the moving average (ch. 13: confirm the touch with a candle and a close; broken support
turns into resistance; 65-day average for the intermediate trend).** Lines: EMA60 (our Part N finding) and SMA65 (Nison's length).
Candles: `nison_patterns.detect` (chapters 4-8 rules, [op] thresholds as frozen on 21 Nov), with the prior short-term move as the
trend input [op: sign of close(t-1) - close(t-4)]. Bullish = any bullish reversal code of chapters 4, 5, 6, 8; bearish = any bearish
reversal code of those chapters (chapter 7 continuation patterns excluded).
- O-bull: close(t-2) above the line; low on day t or t-1 reached it; close(t) at or above it; a bullish reversal completes on day t.
- O-bear: close(t-2) below the line; high on day t or t-1 reached it; close(t) at or below it; a bearish reversal completes on day t.
- Compared with: the same touch without the candle (plain), same-side days, and the same rule at nearby non-EMA levels (+/-1-4%).
- Reading: works if its 5-day mean return beats all three (above for bull, below for bear) in BOTH periods with >= 10 events each.

**PART P - Holy Grail (Street Smarts ch. 10, pp. 58-62).** ADX(14) with +DI / -DI (Wilder). Long: armed when, on any of the 10 bars
before the touch [op], ADX > 30, ADX rising and +DI > -DI; the touch = previous close above the 20-EMA and today's low reaches it.
Entry: buy stop 1 cent above the previous bar's high, re-placed each bar for up to 3 bars [op]; fill = max(open, stop). Stop: 1 cent
below the lowest low from the touch to the fill ("newly formed swing low"), filled at the stop or the open if it gaps through. Target:
the highest high of the 20 bars before the touch ("most recent swing high") [op 20], filled at the target or the open if it gaps
through. Time limit 20 bars [op]. After a trade, a new arming is needed (rule 6). Rule 5 (re-entry after a stop) not modelled.
Short (the owner's rejection in a downtrend): the mirror (-DI > +DI, rally from below to the 20-EMA, sell stop below the previous low).
Costs: $0.009 a share round trip + $0.01 a share on each stop / target leg.
- Compared with: the same mechanics on every 20-EMA touch without the ADX condition (plain touch).
- Reading: works (per side) if the mean trade is above zero after costs AND above the plain-touch version, in BOTH periods.

**PART Q - Grimes impulse-then-pullback (ch. 7, Fig. 7.8 B).** Modified Keltner: 20-EMA +/- 2.25 x ATR(20) [op: ATR length]. Long:
armed by a close above the upper band within the 10 bars before the touch [op]; then the same touch, entry, stop, target and time
limit as Part P. Short: mirror (close below the lower band, rally to the 20-EMA). Compared with the plain-touch version. Same reading.

### PARTS O, P, Q RESULT (22:00 AEST; `optB_partOPQ_books_v1.py` -> `optB_out_v1\optB_partOPQ_run.log`, `optB_partOPQ_result_v1.json`)
- **O, Nison - bullish reversal candle at the SMA65 (his 65-day average): WORKS in both periods.** 5-day mean after the event: 1994-2019 +0.72% (75 events, 69% up) against plain touch +0.39%, same-side days +0.19%, nearby levels +0.42%; 2020-now +0.73% (21 events, 57% up) against +0.54% / +0.26% / +0.59%.
- O at the EMA60: bull works in 1994-2019 (+0.69%, 91 events) but not since 2020 (+0.36%, 20 events, below plain +0.47% and nearby +0.62%); bear works in 1994-2019 (-0.49%, 58 events, against +0.23% same-side) and has too few events since 2020 (9). Bearish candle at the SMA65: does not work (followed by gains).
- **P, Holy Grail:** long works in 1994-2019 (38 trades, 61% winners, +0.40% a trade after costs, against +0.11% for every 20-EMA touch) and fails since 2020 (13 trades, 31% winners, -0.65%). Short (rejection in a downtrend): -1.05% in 1994-2019 (38 trades, 13% winners); +0.51% on 9 trades since 2020. Does not work.
- **Q, Grimes impulse-then-pullback:** long +0.15% (1994-2019, 62 trades, above plain +0.11%), -0.39% since 2020 (20 trades); short -0.29% in 1994-2019, +0.39% since 2020 (14 trades). Does not work.
- Reading: the pullback-to-the-20-EMA trades held up before 2020 and not since; shorting at EMA rejections loses in the long sample (SPY's upward drift). The one result that holds in both periods is the candle-confirmed support at the 65-day average. Small samples since 2020 and many tests tonight: a forward-paper candidate, not a rule.

## PART R - the 65-day candle support as a call trade (added 24 Nov 2026, 22:03 AEST, BEFORE it is run; owner: "go")
**Signal:** Part O "SMA65 bull" - SPY's previous-but-one close above its 65-day average, the low on day t or t-1 reached it, day t
closes at or above it, and a bullish Nison reversal candle (chapters 4, 5, 6, 8) completes on day t. 2016-01-04 .. 2025-12-23.
**Option data:** `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` (end-of-day SPY option bid / ask / delta,
2014-2025, already on the laptop; the snapshot time is not documented). Data check first: its bid / ask against our OPRA 15:59
quotes for the same contracts on the dip-buy call trades of 2016-2023 (`B_calls_trades_v1.csv`); reported, not used to choose.
**Trade:** buy one SPY call at the end-of-day ASK on day t; sell it at the end-of-day BID 5 trading days later. Strike nearest 0.99 x
the close (about 1% in the money, as in the dip-buy call study); expiry = the first listed expiry at least 21 calendar days after
entry. Secondary arm: strike nearest the close (at the money). Commission $0.70 a contract a side. A trade without a usable quote
(missing, ask < $0.05, bid > ask) is skipped and counted. One position at a time (a signal while holding is ignored).
**Compared with (same option rule, same 5-day hold):** (a) plain touches of the SMA65 without the candle; (b) every day whose close is
above the SMA65 (same-side baseline, non-overlapping: every 5th such day); (c) shares on the signal days.
**Reported:** trades, winners, mean and median return on premium, worst, dollars a contract; 2016-2019 and 2020-2025 separately;
$10,000 path at 10% and 25% of the account in premium a trade (the owner's ceiling is 50%).
**Reading, fixed now:** the call trade PASSES only if its mean return on premium after costs is above zero AND above baselines (a)
and (b) in BOTH 2016-2019 and 2020-2025, with at least 10 trades in each. A pass is a forward-paper candidate (many tests tonight).

### PART R RESULT (22:04 AEST; `optB_partR_calls_v1.py` -> `optB_out_v1\optB_partR_run.log`, `optB_partR_result_v1.json`, trades `optB_partR_trades_itm1_v1.csv` / `_atm_v1.csv`): DOES NOT PASS (too few trades in 2016-2019), direction as expected
- Data check: end-of-day ask minus our OPRA 15:59 ask on 65 dip-buy call entries: median +$0.02 (middle 80% -0.28 .. +0.22), end-of-day spread median $0.06. The end-of-day file is usable.
- 19 signal trades 2016-2025 (one at a time, no overlap): 7 in 2016-2019, 12 in 2020-2025; the fixed reading needed 10 in each.
- ITM1 call (0.99 x close, first expiry >= 21 days, ask in, bid out after 5 days): 2016-2019 +11.3% of premium (57% winners) against plain touch +6.5% and same-side days -0.6%; 2020-2025 +31.1% (75% winners) against +9.7% and +7.1%; all 19: mean +23.8%, median +38.4%, worst -88.5%, +$216 a contract. ATM: +13.5% / +39.3%. Shares on the same days: +0.61% / +1.40% over 5 days.
- $10,000, ITM1, 10% of the account in premium a trade: $15,213 (largest drop at trade ends 12%); 25%: $25,394 (29%). ATM 25%: $30,800 (33%). About two trades a year.
- Reading: beats both comparisons in both periods, but on 7 and 12 trades; by the rule fixed beforehand it does not pass. Forward-paper candidate.

## PART S - exits that read the candles at the EMAs (added 24 Nov 2026, 22:06 AEST, BEFORE it is run; owner, on the 27 Oct 2020 and 4 Feb 2026 charts: "the ema 120 ... was going to get plunged but it holded and 2 more green candles both closed green so why exit then?? there wasnt rejection based on reading candles")
The Part M exit (M4) sold at the first close below the nearest slow EMA under the entry; it did not read candles or the next EMA down.
Same dip-buy entries and normal exit (first close above the 5-day average); EMAs 60 / 120 / 250 on adjusted closes; "support EMA" =
the nearest of them below the entry close. Periods P1-P4 as before (P4 now to 20 Nov 2026) and R 2020 - 20 Nov 2026.
| Line | Extra exit while holding |
|---|---|
| X0 | none (book rule) |
| X1 | first close below the support EMA (= Part M's M4, reference) |
| X2 | two closes in a row below the support EMA, both red candles (bodies tracing down) |
| X3 | on a close below the support EMA: if that day's low reached the next EMA down and the close stayed above it (support held lower), keep holding and that EMA becomes the support EMA; otherwise sell at the close |
| X4 | rejection only: after a close below the support EMA, keep holding; sell when a later candle's high reaches that broken EMA from below and its body closes below it (rejection), or when a close falls below the next EMA down; a close back above the broken EMA cancels the warning |
**Reading, fixed now (profit first):** a line is BETTER only if its edge a year is above the book's in all four periods and its worst
trade is no worse in any. Reported: each line's result on the 27 Oct 2020, 4 Feb 2026, 27 Jul 2011, 24 Feb 2020 and 18 Jan 2022 trades.

### PART S RESULT (22:06 AEST; `optB_partS_candle_exits_v1.py` -> `optB_out_v1\optB_partS_run.log`, `optB_partS_result_v1.json`): NO LINE BETTER IN ALL FOUR PERIODS
- Edge a year P1 / P2 / P3 / P4 (to 20 Nov 2026) and 2020-now: X0 book +3.88 / +1.32 / +1.55 / +6.20, R +4.02 (CAGR +5.99%, drop 8.1%, worst -4.14%); X1 (M4) +1.70 / +1.18 / +0.80 / +4.16, R +2.75; X2 two red closes +3.09 / +1.92 / +0.63 / +4.24, R +3.06; X3 next EMA must hold +1.52 / +1.38 / +0.80 / +4.16, R +2.75; **X4 rejection or second EMA lost +3.67 / +1.18 / +1.14 / +6.29, R +4.13 (CAGR +6.05%, drop 6.2%, worst -3.39%)**.
- X4 keeps both trades the owner pointed at (27 Oct 2020 -0.65%, 4 Feb 2026 +0.64%, as the book rule) and fires only 27 times (saved 5, cost 22); it lets Jul 2011 run to -7.92% (book -10.17%, X1 -0.98%). X3 still sold 27 Oct 2020 because the 28 Oct low did not quite reach the EMA120 (the rule needs a touch).
- Reading: the owner's candle reading (hold through a break, sell only on a rejection at the broken EMA or when a second EMA is lost) is close to profit-neutral: slightly better since 2020 (lower drop), slightly worse in 1994-2023. The mechanical close-through exit is the one that costs money.

## PART T - reading the whole EMA stack with the candles (added 24 Nov 2026, 22:10 AEST, BEFORE it is run; owner: "apply similar strategy always on look of multiple ema conditions, not just one")
EMAs 8 / 20 / 60 / 120 / 250 on adjusted closes, daily candles, judged on the close. For each EMA L on day t:
held(L) = previous close above L, the low reached L, the body stayed at or above L; broke(L) = previous close above L, close below L;
rejected(L) = previous close below L, the high reached L, the body stayed at or below L; count = how many of the five the close is above;
bull stack = EMA20 > EMA60 > EMA120 > EMA250.
| Line | Change to the book rule (normal exit kept in every line) |
|---|---|
| T0 | none |
| T1 | buy only with a bull stack on the signal day |
| T2 | skip a signal day on which the close broke two or more of the 20 / 60 / 120 / 250 EMAs at once |
| T3 | T1 + T2 |
| T4 | exit read across the stack: sell at the close when a rejection candle forms at any of the 20 / 60 / 120 / 250 EMAs that a close has fallen below since entry, or when the count is two or more below the entry day's count; but never on a day that is a support hold at any of the five EMAs |
| T5 | T3 entries + T4 exit |
**Reading, fixed now (profit first):** BETTER only if the edge a year is above the book's in all four periods (P1-P3, P4 to 20 Nov 2026)
and the worst trade is no worse in any. Also reported for 2020-now and for the trades the owner marked.

### PART T RESULT (22:10 AEST; `optB_partT_ema_stack_v1.py` -> `optB_out_v1\optB_partT_run.log`, `optB_partT_result_v1.json`)
- **T2 (skip a dip that broke two or more of the 20 / 60 / 120 / 250 EMAs at once): edge above the book's in three periods and EQUAL in the fourth (it changed no trade in 2024-2026), worst trade no worse anywhere. By the fixed wording ("above in all four") it does not pass, on that tie.** Edge P1 / P2 / P3 / P4: +3.96 / +1.56 / +1.94 / +6.20 against +3.88 / +1.32 / +1.55 / +6.20; worst -3.77 / -9.91 / -3.67 / -0.94 against -3.77 / -10.17 / -4.14 / -0.94. 2020-now: edge +4.47 vs +4.02, CAGR +6.47% vs +5.99%, largest drop 6.2% vs 8.1%, worst -3.19% vs -4.14%. It skipped Jul 2011 (-10.17%), Feb 2020 (-4.14%) and May 2012 (-3.68%), each a dip that closed through the EMA20 and EMA60 on the same day.
- T1 (bull stack only) hurts 2008-2015 (edge -0.55); T3 likewise. T4 (stack-read exit, 34 exits, saved 7, cost 27) and T5 are near the book or below.
- Reading: the one multi-EMA reading that helps is on the ENTRY: a dip that cuts through two EMAs in one day is not a dip to buy. Found after many related tests tonight (Parts M, J, K, L): a forward-paper candidate, the strongest of the evening.

## PART U - Elder's EMA rules (Antigravity's extraction `research\books2\BOOKS2_ELDER_ema_v1.md`, 23 methods; added 24 Nov 2026, 22:13 AEST, BEFORE it is run)
Spot check of the extraction: printed p.163 = PDF 181 rendered and read; the Impulse rule matches (EMA and MACD-Histogram both rising =
green; both falling = red; red forbids buying, green forbids shorting; "a censorship system", not an automatic one).
Tested: its ranks 1-3. Daily SPY adjusted, periods E 1994-2019 and R 2020 - 20 Nov 2026 (and P1-P4 for the dip-buy lines).
- **U1 (E02) hold / rejection at a sloping EMA, N = 22 and 26.** Hold: EMA rising, the low reached it, the body stayed above. Rejection:
  EMA falling, the high reached it, the body stayed below. Same reading as Part N (5-day mean beats same-side days AND nearby non-EMA
  levels, both periods, >= 15 events).
- **U2 (E03) value-zone pullback.** EMA26 rising; the close inside the zone between EMA13 and EMA26. Mirror: EMA26 falling, close inside
  the zone (rally into falling value). Compared with same-trend days above (below) value and with the zone shifted 1-4%. Same reading.
- **U3 (E11) Impulse censorship on the dip-buy.** Impulse = slope of EMA13 and of MACD-Histogram (12, 26, 9), on daily bars and on
  weekly bars built from daily (last completed Friday week). U3a: skip a dip-buy signal when the weekly Impulse is red. U3b: Elder's
  timing: after a dip-buy signal, wait (up to 5 days) for the first day the daily Impulse is no longer red, with the weekly not red,
  and buy that close; normal exit unchanged. U3c: U3a plus Part T's T2 (skip a dip that broke two EMAs at once).
  Reading as Part T: BETTER only if the edge a year beats the book's in all four periods and the worst trade is no worse in any.

### PART U RESULT (22:13 AEST; `optB_partU_elder_v1.py` -> `optB_out_v1\optB_partU_run.log`, `optB_partU_result_v1.json`)
- U1 (E02) hold at a rising EMA22 / EMA26: as Elder says in 1994-2019 (+0.30% / +0.19% 5-day against +0.13%), not since 2020 (+0.12% / -0.25% against +0.26% / +0.24%). Rejection at a falling EMA22 / 26: does not work (followed by gains, +0.69% / +1.08% since 2020).
- U2 (E03) pullback into rising value: 1994-2019 +0.51% (390 events) against +0.10% same-side; since 2020 +0.18% against +0.24%: does not hold. **Rally into FALLING value: WORKS in both periods** (1994-2019 +0.16% against +0.39% same-side and +0.19% nearby; 2020-now -0.00% against +0.47% and +0.65%; 229 and 45 events).
- U3 (E11) Impulse on the dip-buy: skipping when the weekly Impulse is red lowers the edge in three of four periods; Elder's "buy on loss of red" timing cuts trades by about 70% and the edge to +0.3 to +0.9 a year. With T2 (U3c) still below T2 alone. T2 alone remains the best dip-buy filter (above in 3 periods, equal in 2024-26).
- Reading: the same split as Nison / Grimes / Holy Grail - EMA support-hold buys worked before 2020 and not since; rejection-type signals (rally into a falling EMA zone, EMA60 rejection) hold in both. Elder's Impulse filter is a censorship tool that costs the dip-buy profit.

## PART V - the owner's reversal rule and the Bollinger band combined with the dip-buy (added 24 Nov 2026, 22:18 AEST, BEFORE it is run; owner: "what if we combine our reversal rule and bollinger band strategy into those dips any help?")
Owner's reversal rule (confidential, local only; as coded in `layer4_identify_owner_v1.py`): bullish when the 15-minute close is below
its Bollinger band (20, 2), 15-minute RSI(6) < 25, the 5-bar smoothed position in the 21-bar range < 20, and the 1-hour RSI(6) < 25.
Minute data 2016-01-04 .. 2026-07-09 (full days only). Daily lines use the daily data to 20 Nov 2026.
| Line | Change to the dip-buy (normal exit kept) |
|---|---|
| V1a | buy only if the signal day's close is below the DAILY Bollinger lower band (20, 2) |
| V1b | skip the signal if the close is below the daily lower band |
| V2 | timing: after the signal close, do not buy at the close; buy at the close of the first 15-minute bar with the owner's bullish signal on the next 3 trading days (+$0.01 a share); no signal, no trade |
| V3 | confirmation: buy at the close only if the owner's bullish signal fired on any 15-minute bar of the signal day |
| V4 | the owner's rule on DAILY bars (daily close below its band, daily RSI(6) < 25, daily range position < 20) as an extra condition |
| V5 | V3 + Part T's T2 |
**Reading (profit first):** BETTER only if the edge a year beats the book's in every period the line can be measured in (P1-P4 for
V1 / V4, P3-P4 for V2 / V3 / V5) and the worst trade is no worse in any.
**Addendum to Part V (22:19 AEST, before any line is run):** the owner attached `Trading Strategy V1.docx` (confidential, local only).
It confirms the call side: close below the Bollinger lower band (20, 2), RSI(6) < 25, NEW0 showing a bottom "but not always necessary";
it suggests confirming across 15m + 1h + 4h. Added lines: **V4b** = V4 without the NEW0 stand-in (daily close below the band and daily
RSI(6) < 25); **V6** = confirmation on the signal day on three timeframes: at least one 15-minute bar AND one 1-hour bar AND one
4-hour bar of the signal day closed below its own band (20, 2) with RSI(6) < 25; buy at the signal close. Same reading.

### PART V RESULT (22:19 AEST; `optB_partV_reversal_bb_v1.py` (local only, confidential rule) -> `optB_out_v1\optB_partV_run.log`, `optB_partV_result_v1.json`): NO LINE BETTER
- The owner's rule and the band pick BETTER dips but FEWER: mean a trade, P1 / P2 / P3 / P4 - V1a (daily close below the lower band) +0.90 / +0.84 / +0.72 / +1.26% against the book's +0.68 / +0.38 / +0.38 / +0.83%, worst -2.47 / -1.60 / -2.17 / -0.94% against -3.77 / -10.17 / -4.14 / -0.94%; but 37 / 21 / 19 / 11 trades instead of 117 / 56 / 67 / 28, so edge a year +1.73 / +1.70 / +1.18 / +4.17 against +3.88 / +1.32 / +1.55 / +6.20. V4b (band + RSI(6) < 25) the same picture. V4 with the NEW0 stand-in: 7 trades in 32 years.
- V3 (owner's 15m signal on the signal day): 2016-23 39 trades, +0.77% a trade, edge +2.85 against +1.55; 2024-Jul 2026 12 trades, +0.80%, edge +2.89 against +5.33. V2 (buy at the owner's 15m signal in the next 3 days instead of the close) and V6 (15m + 1h + 4h agree) lower the edge.
- NEW0 is a moomoo indicator whose formula we do not have; the coded stand-in (5-bar smoothed position of the close in the 21-bar range < 20) is an approximation. Asked the owner for the formula.

## PART W - NEW0 exactly (owner pasted the moomoo formula; added 22:23 AEST, BEFORE it is run)
RSVn = (close - lowest low n) / (highest high n - lowest low n) x 100; Chinese SMA(X, N, 1) = exponential average with weight 1/N.
Short line = SMA(SMA(RSV8, 3, 1), 3, 1); mid line = SMA(RSV21, 5, 1); long line = SMA(RSV55, 5, 1); bottom (看底) = mid < 20; top (看顶) =
mid > 80; golden pit (黄金坑) = all three < 15. Check: the Part V stand-in "mid" equals this mid line (verified in the run).
Daily bars, dip-buy entries, normal exit, P1-P4; plus the 15-minute golden pit on the signal day (2016-2026).
- W1 buy only with a daily bottom (看底); W2 only with a daily golden pit (黄金坑); W3 daily lower band + RSI(6) < 25 + golden pit;
  W4 a 15-minute golden pit on the signal day. Reading as Part V. Also reported: mean a trade and worst trade, since the owner trades calls.

### PART W RESULT (22:23 AEST; `optB_partW_new0_v1.py` -> `optB_out_v1\optB_partW_run.log`)
- The Part V stand-in equals the formula's mid line exactly (max difference 0), so 看底 had been tested correctly.
- On DAILY bars the dip-buy signal and NEW0 rarely meet: 21 of 501 signal days are a daily bottom (mid < 20), 1 is a golden pit. W1:
  12 trades in 32 years (+0.86% to +1.45% a trade); W2 / W3: 1 trade. Too few to judge.
- W4 (15-minute golden pit on the signal day): 2016-23 24 trades, +0.65% a trade (book +0.38%), worst -2.58%, edge +1.46 vs +1.55;
  2024-Jul 2026 6 trades, +0.47%, edge +0.52 vs +5.33. Better per trade in 2016-23, fewer trades, lower total. Not better.
- Reading: NEW0 is a slow 21-bar stochastic; a 1-3 day dip in an uptrend seldom pushes it under 20 on daily bars. It fits the owner's
  15-minute reversal rule, not the daily dip.

## PART X - three rules from an outside analysis of the 18 Jan 2022 loser (added 24 Nov 2026, 23:2x AEST, BEFORE it is run; owner pasted the analysis, then "No dont worry minute now")
The pasted text proposes: (1) a trend gate (EMA8 > EMA20, or MACD above zero / histogram rising) before a long entry; (2) never buy a red
breakdown bar, wait for a green reversal candle or a KDJ oversold hook-up; (3) a structural stop: a daily close below the EMA120.
**Disclosure:** related ideas already tested tonight: Part J (trend gates), Part S X1 (close-through-one-EMA exit, cost money), Part U
U3a/U3b (Elder Impulse censorship and "buy on loss of red" timing, cost profit). The 18 Jan 2022 trade and the other losers are known.
Base = T2 (book rule, skipping a dip that broke two or more of the 20/60/120/250 EMAs at once); the book rule is shown too. Same engine,
data and periods as Part T (P1-P4 to 20 Nov 2026, R 2020-now). Normal exit (first later close above the 5-day average) in every line.
| Line | Change on top of T2 |
|---|---|
| G1 | buy only if EMA8 > EMA20 on the signal day |
| G2 | buy only if MACD (12,26,9) DIF > 0 on the signal day |
| G3 | buy only if the MACD histogram is higher than the day before |
| W1 | after a signal, buy at the first GREEN candle (close > open) from the signal day to 5 trading days later; none -> no trade |
| W2 | as W1 but the trigger is a daily KDJ (9,3,3) hook: J above the day before and the day before's J below 20 |
| W3 | skip only a red breakdown bar: signal day red, close in the bottom quarter of the day's range, and the close broke at least one of the 20/60/120/250 EMAs |
| S1 | sell at the close the first time a close falls below the EMA120, if the entry close was above it |
| C | G1 + W1 + S1 |
**Reading, fixed now (as Part T, base T2):** BETTER only if the edge a year is above T2's in all four periods and the worst trade is no
worse in any. Also reported: 2020-now CAGR and drop, trades, and each line's result on the ten losers of the losers page. Also checked:
the pasted facts about 18 Jan 2022 (candle, EMA8 vs EMA20, MACD, the 24 Jan intraday low).

### PART X RESULT (23:3x AEST; `optB_partX_outside_rules_v1.py` -> `optB_out_v1\optB_partX_run.log`, `optB_partX_result_v1.json`): NO LINE BETTER THAN T2
- **The pasted facts check out.** On 18 Jan 2022:
  - gap-down red candle closing at 25% of its range;
  - EMA8 below EMA20 since 13 Jan;
  - MACD DIF just below zero (-0.34);
  - the 24 Jan intraday low was -7.83% from the entry.
- **Edge a year, P1 / P2 / P3 / P4** (T2: +3.96 / +1.56 / +1.94 / +6.20):
  - G1 EMA8 > EMA20: +3.19 / -0.03 / +1.81 / +1.64.
  - G2 DIF > 0: +3.33 / -0.11 / +2.31 / +2.88.
  - G3 histogram rising: 1 trade in 33 years (on a 2-day-RSI dip the histogram is almost always falling).
  - W1 green candle: +2.63 / +0.69 / +1.62 / +3.42, worst -5.28% (Feb 2025).
  - W2 KDJ hook: +2.11 / +2.20 / +2.27 / +2.40, with a lower drop (P1 4.8%, P2 11.0%, P3 4.6%, P4 4.7%).
  - W3 skip red breakdown bar: +3.28 / +2.10 / +2.23 / +5.92.
  - S1 EMA120 stop: +3.05 / +1.16 / +1.76 / +6.20, worst -7.26% in P1.
  - C (all three): +2.32 / +0.60 / -0.20 / +0.54.
- **2020-now, CAGR / largest drop** (T2 +6.47% / 6.2%):
  - G1 +4.77% / 3.5%; G2 +5.80% / 5.2%;
  - W1 +4.56% / 7.2%; W2 +4.10% / 4.7%; W3 +6.29% / 6.2%;
  - S1 +6.75% / 5.8%; C +1.85% / 3.5%.
- **Reading:** the gates and waits fix the losers (G1 skips 6 of the 10 page losers; W1 / W2 turn 5-6 of them into gains). They give up more on the many winning dips that look the same at entry, because a dip-buy is by definition a red bar with falling short-term momentum. S1 helps since 2020 but loses before (sells at lows ahead of the bounce, as J6 / X1 did). W2 trades profit for a lower drawdown in every period (the Part H / I trade-off again).

## PART Y - a dip, not a downtrend continuation (added 24 Nov 2026, 23:4x AEST, BEFORE it is run; owner: "dip buying means buy dip not when its continuation downtrend")
A dip = a pullback soon after a fresh high. A continuation = a fall after the market has already failed: an EMA rejection (owner,
Part N: "if ema gets rejected usually mean down trend continuation"), no fresh high for weeks, days spent under the short EMAs.
**Disclosure:** the ideas come from the losers page (several losers had an EMA20 / EMA60 rejection on or just before the buy day); Parts
J, T, X tested long-term and momentum trend gates. Base T2; same engine, data, periods; normal exit in every line.
rejected(L) as Part T (previous close below L, the high reached L, the body stayed at or below L).
| Line | Skip the signal (on top of T2) when |
|---|---|
| Y1 | a rejection at the EMA20 or EMA60 happened on the signal day or any of the 5 trading days before |
| Y2 | the last 50-day closing high is more than 15 trading days old (the dip is not a pullback from a recent high) |
| Y3 | the close was below both the EMA20 and the EMA60 on each of the 3 days before the signal day |
| Y4 | Y1 or Y2 |
| Y5 | Y1 or Y3 |
**Reading, fixed now (as Part X):** BETTER only if the edge a year is above T2's in all four periods and the worst trade is no worse in
any. Also: 2020-now CAGR and drop, trades skipped (winners vs losers), and the ten page losers.

### PART Y RESULT (23:5x AEST; `optB_partY_dip_vs_continuation_v1.py` -> `optB_out_v1\optB_partY_run.log`, `optB_partY_result_v1.json`): NO LINE PASSES; Y1 IS THE CLOSEST
- **Edge a year, P1 / P2 / P3 / P4** (T2: +3.96 / +1.56 / +1.94 / +6.20):
  - **Y1 (skip after an EMA20/60 rejection in the last 6 days): +3.85 / +2.53 / +2.56 / +5.43.**
    - Above T2 in 2008-2023, slightly below in 1994-2007 and 2024-26.
    - Worst trade no worse anywhere: 2008-15 worst -3.75% (T2 -9.91%), drop 6.1% (T2 14.4%).
    - 2020-now: edge +5.13 (T2 +4.47), CAGR +6.66% (+6.47%), drop 6.2% (same).
    - Skipped 58 T2 trades: 38 winners (+36.6%) and 20 losers (-28.2%).
  - Y2 (no 50-day high in 15 days): +2.62 / +3.05 / +2.24 / +3.50; skips 57 winners to drop 22 losers.
  - Y3 (3 days under EMA20 + 60): fires 9 times, slightly below T2.
  - Y4 (Y1 or Y2): +2.73 / +2.39 / +2.15 / +3.60.
  - Y5 (Y1 or Y3): +3.52 / +2.14 / +2.29 / +5.04, 2020-now edge +4.95.
- **The ten page losers on the signal day:**
  - Six showed a continuation sign: a rejection in the 6 days before (20 Sep 2023, 19 Oct 2023, 25 Feb 2020, 18 Sep 2020, 14 Nov 2025) or an old high (27 Oct 2020). Y1 skips five of them.
  - Four looked like a plain dip on the day, with a 50-day high 3-12 days earlier, no rejection and not under the EMAs: 18 Jan 2022, 17 Feb 2023, 15 Apr 2024, 24 Feb 2025. 18 Jan 2022 was the FIRST leg of the 2022 fall; at entry it was a dip by every structure measure.
- **Reading:** the owner's distinction is real in the data. A dip after an EMA rejection is weaker: without them the mean per trade rises in every period (Y1 +0.80 / +0.61 / +0.55 / +0.87% against T2 +0.70 / +0.41 / +0.42 / +0.83%), and the 2008-15 drawdown is cut by more than half. But skipping it also gives up some winners, so it does not beat T2 in every period. A forward-paper candidate beside T2, not a replacement by the fixed reading.

## VERSION NAMES (owner, 24 Nov 2026 ~23:55 AEST: "Dont call weird names just v1.1")
- **v1.0** = the book rule (Part A).
- **v1.1** = v1.0 + skip a dip that closes through two or more of the 20/60/120/250 EMAs the same day (Part T line T2).
- **v1.2** = v1.1 + skip a dip after an EMA20/60 rejection in the last 6 days (Part Y line Y1; forward-paper candidate, not adopted).
Test-line codes stay inside this file only.

## PART Z - downtrend prediction and regime module on v1.1 (added 25 Nov 2026 ~00:0x AEST, BEFORE it is run; owner's specification pasted as "Act as a quantitative developer ...")
**Disclosure:** several pieces were already tested alone tonight, each on top of v1.1, and each cut profit:
- Part X G1: EMA8 > EMA20 gate.
- Part X G2: MACD DIF > 0 gate.
- Part X W1 / W2: wait for a green candle, or for a KDJ hook.
- Part X S1: exit on a close below the EMA120.
- Part H: ATR stops.
Here they are built and tested together as the owner specified.
Code: `regime_module_v1.py` (indicators, warning score, regime flag, entry gate, exits; no backtest code) and
`optB_partZ_regime_ab_v1.py` (A/B). Daily SPY, adjusted OHLC (volume raw), every value at day t uses data up to t's close.
Main execution as every part tonight: signal at the close, trade at that close. Also reported: every line executed at the NEXT day's
open (signals shifted one bar), for baseline and filtered alike.

**Indicators.**
- EMA span N (8/20/60/120/250).
- MACD 12/26/9, with histogram = DIF - DEA.
- ATR(14) and ADX(14) / +DI / -DI: Wilder smoothing (alpha 1/14).
- KDJ (9,3,3) as Part X.
- Volume SMA20.

**Layer 1: warning score, 0-4.** One point each for:
- **(a) Momentum rollover:** EMA8 falling (EMA8[t] < EMA8[t-1]) and EMA8 below EMA20 or within 0.25% above it ("converging").
- **(b) MACD decay:** histogram falling 2 days in a row (h[t] < h[t-1] < h[t-2]), OR a bearish divergence. Divergence = the highest close of the last 5 days is the highest of the last 20, while the highest histogram of the last 5 days is below the highest histogram of days 6-20 back.
- **(c) Distribution bar:** red candle, close below the EMA20 or the EMA60, volume > 1.2 x SMA20(volume).
- **(d) Volatility expansion:** ATR14 > SMA20(ATR14) and close < EMA20.

**Layer 2: downtrend confirmed** if either of:
- the close is above fewer than 3 of the 5 EMAs AND EMA8 < EMA20;
- (DIF < 0 and histogram < 0) OR (ADX14 > 20 and -DI > +DI).

**Layer 3: integration on v1.1** (v1.1 signal: 2-day RSI dip above the 200-day, minus the two-EMA-break skip; normal exit = first later close above the 5-day average, kept).
- **Entry:** after a v1.1 signal, buy the close of the first day, from the signal day to 5 trading days later, on which all of these hold:
  - downtrend not confirmed;
  - warning score < threshold (2);
  - green candle;
  - KDJ hook from oversold (J[t-1] < 20 and J[t] > J[t-1]).

  None in that window -> no trade.
- **Exit:** the first of:
  - the normal exit;
  - a close below the EMA120 (exit at that close);
  - warning score >= 3 (exit at that close);
  - hard stop: the day's low <= entry - 1.5 x ATR14 at entry -> fill at the stop, or at the open if it opened below.

**Lines.**
- A0 = v1.0 (book).
- A1 = v1.1 (baseline).
- Z = full module.
- Z-th3 = entry threshold 3 instead of 2 (sensitivity).
- Parts alone, to show which part does what:
  - Z-gate = entry block only (no wait, no new exits);
  - Z-wait = green + KDJ wait only;
  - Z-exit = the three new exits only.

**Reported per line**, for full history and each period P1-P4 and 2020-now:
- total return, CAGR, largest drop (daily marked), win rate, profit factor;
- Sharpe (daily equity returns, cash days 0, x sqrt 252);
- edge a year, trades.

Also:
- the Jan 2022 trade: each layer's values on 18-28 Jan 2022, and whether Z blocked or exited it;
- false positives: v1.1 winners not taken by Z, with the profit given up, split by period;
- Z-th3 against Z.

**Reading, fixed now (as Parts T-Y):** Z (or Z-th3) is BETTER only if its edge a year is above v1.1's in all four periods and its worst
trade is no worse in any. If adopted it would become v1.3.

### PART Z RESULT (25 Nov ~00:1x AEST; `regime_module_v1.py` + `optB_partZ_regime_ab_v1.py` -> `optB_out_v1\optB_partZ_run.log`, `optB_partZ_result_v1.json`, trade lists `optB_partZ_trades_*_v1.csv`): NOT ADOPTED
- **Full 1994 - 20 Nov 2026, close execution:**

  | | CAGR | max drop | win | PF | Sharpe | trades |
  |---|---|---|---|---|---|---|
  | v1.1 | +4.52% | 14.4% | 75.6% | 2.93 | 0.72 | 266 |
  | module, threshold 2 | +0.78% | 3.9% | 67.0% | 2.67 | 0.56 | 91 |
  | module, threshold 3 | +0.86% | 4.2% | 67.0% | 2.71 | 0.57 | 94 |
  | entry block only | +1.36% | 5.4% | 79.3% | 4.54 | 0.59 | 82 |
  | green + KDJ wait only | +2.32% | 11.0% | 69.6% | 2.53 | 0.55 | 204 |
  | new exits only | +2.49% | 9.4% | 63.5% | 1.62 | 0.62 | 326 |

  Next-open execution gives the same picture (v1.1 +4.20%, module +0.66%).
- **Edge a year below v1.1 in every period for every module line** (module threshold 2: +0.82 / +0.63 / +0.27 / +0.06 against +3.96 / +1.56 / +1.94 / +6.20).
- **Jan 2022:**
  - The module flags the 18 Jan signal as a confirmed downtrend (fewer than 3 EMAs above with EMA8 < EMA20; DIF < 0 with histogram < 0; -DI 35.7 > +DI 21.1) with warning 4/4. The -3.19% trade is BLOCKED, and the module stays blocked to 28 Jan.
  - The warning score was already 2 on 13 Jan and 3 on 14 Jan, three days before the signal.
  - The new exits alone would have taken four stops in Jan 2022 (-1.80, -1.04, -1.97, -2.76%), worse than holding.
- **False positives:**
  - The module blocks 78% of v1.1 signal days (69% at threshold 3).
  - A confirmed downtrend is flagged on 34% of all days since 1994.
  - Threshold 2, per period: drops 60 of 91 winners in 1994-2007 (gave up +68.9% to save +27.6%); 19 of 40 in 2008-15 (+23.0% vs +23.3%, even); 27 of 48 in 2016-23 (+33.0% vs +24.8%); 14 of 22 in 2024-26 (+18.1% vs +2.1%).
  - Threshold 3 against 2: almost the same (one more trade a period); the regime flag does nearly all the blocking.
- **Reading:** the module does what it was built for (Jan 2022 blocked, drawdown cut to a third), but its indicators are true on most ordinary dip days. A 2-day-RSI dip is a short-term downtrend by construction, so the module mostly removes the strategy itself. Not adopted; v1.1 stays.

**TIME CORRECTION (24 Nov 23:37 AEST, clock-read):** the Part Y and Part Z headings give 23:4x-23:5x AEST and "25 Nov ~00:0x-00:1x AEST"; those were estimates, not clock readings, and are late. The clock read 22:33 AEST when the 0DTE test was filed and 23:35 AEST after Part Z, so Parts X, Y and Z were all filed and run on 24 Nov between about 23:00 and 23:35 AEST. Plan-before-run order unchanged.


## PART AA - do v1.1 and v1.2 hold on markets they were not built on? (filed 24 Nov 2026 23:42 AEST, clock-read, BEFORE it is run; owner, going to sleep: "Leave to you to continue enhancing buy the dip strategy ... keep trying dont give up")
**Why:** v1.1's two-EMA-break skip and v1.2's rejection skip were found on SPY 1994-2026 after many tests tonight, so on SPY they
may be fitted. This part runs them unchanged on data none of tonight's work touched. All of it is already on train2; nothing is
downloaded.
- **Index ETFs:** QQQ, IWM, DIA daily 2015-01-02 .. 2026-11-23 with dividends (`~/mm/betf_out/{QQQ,IWM,DIA}_daily.csv`, `_div.csv`).
  - A v1.0 run on these files exists from an earlier session (`B_other_etfs_v1.json`: v1.0 positive on all three in 2024-26).
  - The v1.1 / v1.2 skips were never run on them.
- **Single stocks:** 177 US stocks daily 2015-01-02 .. 2023-12-29 with adjusted close (`~/opt_lab/drivers/univ178_daily_2015_2023.parquet`).
  OHLC are scaled by adjclose / close.

**Rules, exactly as on SPY:**
- v1.0: 2-day RSI sum < 35 and close > SMA200; sell at the first later close > SMA5; one position at a time.
- v1.1: v1.0 minus a day that broke two or more of the 20/60/120/250 EMAs.
- v1.2: v1.1 minus a signal with an EMA20 / EMA60 rejection in [t-5, t].

The EMAs need 250 bars, so trading starts 2016-01-04. Execution at the close; $0.009 a share round trip. Return = adjusted close
to adjusted close minus cost / entry price. Edge a year = (return - days held x the instrument's own trailing 252-day mean daily
return) summed / years.

**Readings, fixed now:**
- **v1.1 is CONFIRMED over v1.0** only if both:
  - (a) its edge a year is higher on at least 2 of the 3 index ETFs over 2016 - 23 Nov 2026;
  - (b) across the 177 stocks, among those where the two versions differ, more stocks have a higher v1.1 edge, with a two-sided sign-test p < 0.05.
- **v1.2 over v1.1:** the same two tests.
- **"Holds" otherwise reported as one of:**
  - "same direction, not significant": majority in (b) but p >= 0.05;
  - "fails": minority in (b), or (a) fails.
- **Also reported:**
  - per ETF: trades, edge a year, CAGR, largest drop, worst trade, for 2016-2020 and 2021 - Nov 2026 separately;
  - for the stocks: median and mean per-stock edge difference, pooled mean return per trade, and share of the stocks' 5% worst trades that each skip removed.
- **No parameter is changed for any market.** If v1.1 or v1.2 fails here, the SPY result is treated as fitted to SPY.


### PART AA RESULT (24 Nov 2026 23:43 AEST, clock-read; `optB_partAA_fresh_markets_v1.py` on train2 -> `optB_out_v1\partAA\`): v1.1 "SAME DIRECTION, NOT SIGNIFICANT"; v1.2 "FAILS" BY THE FIXED READING (BUT IS SIGNIFICANT ON STOCKS)
- **Index ETFs, edge a year 2016 - 23 Nov 2026, v1.0 / v1.1 / v1.2:**

  | ETF | v1.0 | v1.1 | v1.2 |
  |---|---|---|---|
  | QQQ | +1.59 | +1.61 | +1.98 |
  | IWM | -1.76 | -0.61 | -0.67 |
  | DIA | +2.19 | +2.03 | +1.92 |

  - The dip-buy itself fails on IWM (negative edge in both halves, drop 24.6% for v1.0). It works on QQQ (2021-26 +4.2 a year) and DIA.
  - v1.1's skip helps IWM most (drop 24.6% -> 19.7%).
- **177 stocks (172 with enough history), 2016-2023:**
  - **v1.1 vs v1.0:** higher on 70 of 126 that differ (sign p 0.25); pooled mean per trade +0.253% -> +0.251%; removes 16 of the 342 worst-5% trades. Not significant.
  - **v1.2 vs v1.1:**
    - higher on 99 of 168 stocks (sign p 0.025); per-stock edge a year +1.31 mean, +0.39 median;
    - pooled mean per trade +0.251% -> +0.314%, with 22% fewer trades (6,702 -> 5,248);
    - removes 92 of the 336 worst-5% trades (27%).
- **Fixed reading:**
  - v1.1: ETFs 2/3, stocks majority but p 0.25 -> "same direction, not significant".
  - v1.2: ETFs 1/3 -> "fails", although its stock test alone passes (p 0.025).
- **Reading:** the rejection skip (v1.2) is the idea with outside support. On single stocks it raises the average trade and removes losers at a higher rate than its share of trades. On the index ETFs it is mixed (QQQ better, DIA / IWM slightly worse). The two-EMA-break skip (v1.1) has no clear support outside SPY. Neither is "confirmed"; both stay candidates. Nothing is changed.


## PART AB - more profit from the same rule: trading it on several index ETFs from one account (filed 24 Nov 2026 23:43 AEST, clock-read, BEFORE it is run)
**Why:** v1.1 on SPY is in the market only a small part of the time, so its CAGR is low even though each trade has an edge. The
owner does not want profit cut; the cleanest way to more profit is more trades of the same rule, not a new filter.
**Disclosure:** Part AA showed the dip-buy fails on IWM. Lines with and without IWM are both listed, and the "without IWM" lines are
marked as chosen after seeing Part AA.

**Data:** train2 `~/mm/betf_out/{SPY,QQQ,DIA,IWM}_daily.csv` + `_div.csv`, 2015-01-02 .. 2026-11-23, dividend-adjusted as in Part AA.
Trading 2016-01-04 .. 2026-11-23.

**Rule in every market:** v1.1, unchanged (and v1.2 in one line). Buy at the close, sell at the first later close > SMA5 of that
market. $0.009 a share round trip. One account, mark-to-market daily; cash earns nothing.

| Line | Markets | Positions | Size of each new position |
|---|---|---|---|
| AB0 | SPY | 1 | 100% of equity (reference = v1.1 as run so far) |
| AB1 | SPY, QQQ, DIA, IWM | 1 at a time across markets | 100% |
| AB2 | SPY, QQQ, DIA | 1 at a time | 100% (IWM dropped after Part AA) |
| AB3 | SPY, QQQ, DIA, IWM | up to 2 at once, never 2 in the same market | 50% of equity at entry |
| AB4 | SPY, QQQ, DIA | up to 2 at once | 50% |
| AB5 | SPY, QQQ, DIA | up to 3 at once | 33.3% |
| AB6 | SPY, QQQ, DIA | up to 2 at once, v1.2 signals | 50% |

- When more signals fire on one day than there are free slots, the deepest dip (lowest 2-day RSI sum) is taken first.
- With 50% or 33% sizes the account never uses more than 100% of equity (no borrowing).

**Reported per line**, for 2016-2020, 2021 - 23 Nov 2026 and the whole span:
- CAGR, largest drop (daily marked), Sharpe (daily, cash days 0, x sqrt 252), trades, share of days invested;
- SPY buy-and-hold for context.

**Reading, fixed now:** a line BEATS AB0 if its CAGR is higher in BOTH halves AND its largest drop over the whole span is no more
than 1.25 x AB0's. Among the lines that beat AB0, the one with the higher Sharpe over the whole span is preferred. Lines AB2, AB4,
AB5, AB6 carry the Part AA disclosure.


### PART AB RESULT (24 Nov 2026 23:44 AEST, clock-read; `optB_partAB_multi_market_v1.py` on train2 -> `optB_out_v1\partAB\`): AB2 (SPY / QQQ / DIA, ONE AT A TIME) BEATS SPY-ONLY, WITH THE PART AA DISCLOSURE
- **Whole span 2016 - 23 Nov 2026:**

  | Line | CAGR | Drop | Sharpe | Trades | Days invested |
  |---|---|---|---|---|---|
  | AB0 SPY only | +4.61% | 8.3% | 0.74 | 96 | 10.4% |
  | AB1 4 ETFs, 1 at a time | +5.09% | 13.5% | 0.56 | 166 | 21.1% |
  | **AB2 SPY / QQQ / DIA, 1 at a time** | **+5.56%** | **8.9%** | **0.65** | **146** | **18.0%** |
  | AB3 4 ETFs, up to 2 x 50% | +3.86% | 10.9% | 0.53 | 272 | 22.6% |
  | AB4 SPY / QQQ / DIA, up to 2 x 50% | +4.65% | 8.0% | 0.68 | 238 | 18.9% |
  | AB5 SPY / QQQ / DIA, up to 3 x 33% | +4.16% | 7.0% | 0.73 | 288 | 19.2% |
  | AB6 AB4 with v1.2 | +4.79% | 10.0% | 0.78 | 211 | 16.8% |

  SPY buy and hold: +14.28%, drop 33.7%.
- **Halves (2016-2020 / 2021-26), AB2 vs AB0:** +3.14 / +7.67% against +2.58 / +6.38%. AB2 is the only line that beats AB0 by the fixed reading.
- **IWM hurts:** with it the drop is 13.5%.
- **Splitting into 50% / 33% slots** lowers the drop but also the CAGR, because the average trade is held at a smaller size.
- **Reading:**
  - Taking the same rule's signals in two more large-cap index ETFs nearly doubles the time invested and adds about 1 point of CAGR, at a similar drop and a slightly lower Sharpe.
  - The choice of SPY / QQQ / DIA (no IWM) was made after Part AA, so it is a candidate for forward paper, not a confirmed result.
  - Every version is far below holding SPY (+14.3% a year): in the market 10-20% of the time, the dip-buy only pays as extra exposure on top of a holding, or through option leverage. That is the sizing question already open with the owner.


## PART AC - does the bond market tell a losing dip from a winning one? (filed 24 Nov 2026 23:45 AEST, clock-read, BEFORE it is run)
**Why:** no SPY-only measure separated losing from winning dips across 33 years (Track 1 of the Gemini plan, Parts J / K / X / Y / Z).
The idea: a dip that comes with a bond rally (flight to safety) differs from a dip with bonds falling (a rate shock), and from
outside information SPY's own chart does not carry.

**Data:**
- IEF and SPY adjusted closes, train2 `~/opt_lab/drivers/spy_ief_daily_adj.csv`, 2002-07-30 .. 2023-12-29. Already on disk; it was never used in the dip-buy work.
- **Trades:** v1.1's trades of the full 1994-2026 close-execution run (`gemini_trades_v11_close_v1.csv`), those with signal day from 2002-09-01 (warm-up) to 2023-12-29.
- **Halves:** Discovery = signals 2002-09-01 .. 2012-12-31; Validation = 2013-01-01 .. 2023-12-29.

**Features on the signal day t** (IEF closes; SPY from the same file):
1. `ief_ret_1d` = IEF[t] / IEF[t-1] - 1
2. `ief_ret_5d` = IEF[t] / IEF[t-5] - 1
3. `corr20` = correlation of SPY and IEF daily returns over t-19..t
4. `spy_minus_ief_5d` = SPY 5-day return - IEF 5-day return

**Reading, fixed now (the Gemini Track 1 rule):** a feature is CONSISTENT only if all of:
- the sign of (loser median - winner median) is the same in both halves;
- in the losing-side quartile (side and cut-off fixed on Discovery, cut-off reused unchanged on Validation) the loser rate is >= 40% in both halves;
- at least 5 losers are in that tail in each half.

Mann-Whitney p and rank-biserial r are descriptive. Only a CONSISTENT feature may become a skip rule, in a later pre-registered part.


### PART AC RESULT (24 Nov 2026 23:47 AEST, clock-read; `optB_partAC_bonds_v1.py` on train2 -> `optB_out_v1\optB_partAC_run.log`, `optB_partAC_result_v1.json`): NO FEATURE IS CONSISTENT
- **Trades:** Discovery 2002-2012: 77 (19 losers); Validation 2013-2023: 90 (26 losers).
- **Results by feature:**

  | Feature | Discovery losing-side tail | Validation tail | Direction | Verdict |
  |---|---|---|---|---|
  | IEF 5-day return (losers had bonds falling) | 6/20 (30%), r -0.12 | 14/34 (41%), r -0.20 | same in both halves | fails: Discovery tail under 40% |
  | IEF 1-day return | 30% | 34% | — | fails |
  | 20-day SPY / IEF correlation | 25% | 25% | — | fails |
  | SPY minus IEF over 5 days | 25% | 20% | — | fails |
- **Reading:** dips that come with falling bonds (rate-driven sell-offs) lean toward losing, more so since 2013, but not strongly enough in 2002-2012 to pass. Not a rule. Noted for the forward record.


## PART AD - v1.0 / v1.1 / v1.2 as SPY call trades on real option quotes (filed 24 Nov 2026 23:46 AEST, clock-read, BEFORE it is run)
**Why:** the owner trades options. The versions differ only in which dips they skip, but on calls a losing trade can lose most of
its premium, so the comparison can change.

**Data:** end-of-day SPY option quotes, 2014-2025 (`D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet`).
Checked against OPRA 15:59 quotes in Part R: median +$0.02.

**Trade:** each SPY trade of the version, close execution, signal 2016-01-04 .. 2025-12-23, as in Parts T / Y.
- Buy the call at the signal day's ASK: first expiry at least 21 calendar days out, strike nearest 0.99 x close (about 1% in the money); skipped if no strike within $2.
- Sell at the dip-buy exit day's BID (first close above SMA5), same contract.
- $0.70 a contract a side. Return on premium = (bid - ask - 2 x 0.007) / ask.

**Reported per version, 2016-2019, 2020-2025 and all:**
- n, winners, mean / median / worst return on premium, skipped;
- a $10,000 account putting 10% and 25% of equity in premium per trade (path of trade ends).

**Reading, fixed now:**
- v1.1 is BETTER than v1.0 on calls if its mean return on premium is higher in both halves AND its $10,000 path at 25% ends higher.
- v1.2 is BETTER than v1.1 by the same test.


### PART AD RESULT (24 Nov 2026 23:47 AEST, clock-read; `optB_partAD_calls_versions_v1.py` -> `optB_out_v1\optB_partAD_run.log`, `optB_partAD_result_v1.json`, trades `optB_partAD_calls_v1x_v1.csv`): NEITHER PASSES "BOTH HALVES"; v1.2 IS FAR AHEAD SINCE 2020
- **Mean return on premium a trade, 2016-2019 / 2020-2025 (n):**

  | Version | 2016-2019 | 2020-2025 | Winners 2020-2025 |
  |---|---|---|---|
  | v1.0 | +0.70% (33) | +8.07% (50) | — |
  | v1.1 | +0.70% (33, the same trades) | +9.00% (50) | — |
  | v1.2 | +0.02% (27) | **+16.72% (42)** | 78.6% |

  - Worst trade -78.6% to -86.3% of premium in every version.
- **$10,000 at 25% of equity in premium a trade, whole span 2016-2025 (largest drop):**
  - v1.0 $19,992 (44%);
  - v1.1 $22,877 (44%);
  - v1.2 $42,907 (51%).
  - At 10%: $14,457 / $15,188 / $19,265 (drops 18-23%).
- **Fixed reading:**
  - v1.1 vs v1.0 fails on a tie in 2016-19 (v1.1 skipped nothing there).
  - v1.2 vs v1.1 fails because 2016-19 is lower (+0.02% vs +0.70%).
- **Reading:**
  - As calls, the dip-buy barely paid in 2016-2019 (+0.7% of premium a trade) and paid well since 2020.
  - v1.2's rejection skip roughly doubles the options profit since 2020 but slightly weakens 2016-19.
  - At 25% of the account per trade every version has 35-51% drawdowns; 10% keeps them at 15-23%.


## PART AE - which call to buy for the dip (filed 24 Nov 2026 23:47 AEST, clock-read, BEFORE it is run)
**Why:** Part AD's ~1% ITM 21-day call lost up to 86% of premium on a losing dip. The owner trades options, so the choice of
contract is part of the strategy (layer 5). Trades: v1.1 (current version), same data, entry / exit days, costs and skip rule as Part AD.

| Line | Strike (nearest to) | Expiry |
|---|---|---|
| C1 (reference = Part AD) | 0.99 x close | first >= 21 days |
| C2 | 0.97 x close (about 3% ITM) | first >= 21 days |
| C3 | 1.01 x close (about 1% OTM) | first >= 21 days |
| C4 | 0.99 x close | first >= 45 days |
| C5 | 0.97 x close | first >= 45 days |
| C6 | 0.95 x close (about 5% ITM) | first >= 45 days |

Skip if no strike within $2 of the target.

**Reported:** as Part AD, plus the average delta at entry where the data carries it.

**Reading, fixed now:** a line is PREFERRED over C1 if its $10,000 path at 10% of equity per trade ends higher in BOTH halves
(2016-2019 and 2020-2025) AND its whole-span largest drop at 10% is no larger than C1's. If none qualifies, C1 stays.


### PART AE RESULT (24 Nov 2026 23:48 AEST, clock-read; `optB_partAE_which_call_v1.py` -> `optB_out_v1\optB_partAE_run.log`, `optB_partAE_result_v1.json`): C1 STAYS (NO LINE PREFERRED)
- **$10,000 at 10% of equity in premium a trade, 2016-19 / 2020-25 (whole-span drop), with average delta:**

  | Line | Delta | 2016-19 | 2020-25 | Drop | Worst trade |
  |---|---|---|---|---|---|
  | C1 0.99 x, 21d | 0.63 | $10,004 | $15,183 | 18.5% | -86% |
  | C2 0.97 x, 21d | 0.77 | $10,140 | $13,738 | 14.9% | -73% |
  | C3 1.01 x, 21d | 0.40 | $9,764 | $17,981 | 22.1% | -96% |
  | C4 0.99 x, 45d | 0.60 | $9,895 | $13,010 | 13.2% | -71% |
  | C5 0.97 x, 45d | 0.71 | $9,972 | $12,024 | 11.1% | -60% |
  | C6 0.95 x, 45d | 0.78 | $10,043 | $11,945 | 9.1% | -50% |
- **Reading:** this is a risk dial, not a better contract. Deeper ITM and longer expiry cut the drop by half but also the 2020-25 gain, because 10% of equity in premium buys less leverage. No line beats C1 in both halves. Note: equal premium is not equal SPY exposure; a delta-matched comparison would be a separate, pre-registered part.


## OWNER DECISION (25 Nov 2026 ~00:00 AEST): "Yes all accept"
- Paper-trade v1.2 beside v1.1.
- Paper-trade SPY / QQQ / DIA (v1.1, one account, one position at a time).
- Call plan sized at 10% of the account in premium.

Frozen rules, review rule and runs: `PREREG_2026-11-25_forward-paper-dipbuy_v1.md`.
- **Tracker:** `train2:~/fwdD/fwd_dipbuy_tracker_v1.py`, cron 21:25 / 22:25 / 23:25 UTC on weekdays (07:25-09:25 AEST).
- **Forward:** trades entered from the 24 Nov 2026 session.
- **Test run on data to 23 Nov:** reproduces v1.1's 17-23 Nov trade (-1.39%), which v1.2 skipped.


## PART AF - v1.0 / v1.1 / v1.2 on 31 years of pre-SPY S&P history and on five foreign indices (filed 24 Nov 2026 23:54 AEST, clock-read, BEFORE any data is downloaded or seen; auto-accepted, owner 25 Nov: "mark as auto accept recommendation goal keep improving finding better model")
**Why:** the biggest risk is that the v1.1 and v1.2 skips are fitted to SPY 1994-2026. The strongest check is data never seen.

**Download:** one small request per symbol from Yahoo Finance's free chart API (daily OHLCV, the same API the paper trackers use),
on train2 only, into `~/fwdD/hist/` (raw JSON kept), logged.
- `^GSPC` (S&P 500 index): only 1963-01-01 .. 1993-12-31 is scored (SPY covers 1993 on), with a 1962 warm-up.
- `^N225` (Japan), `^FTSE` (UK), `^GDAXI` (Germany), `^HSI` (Hong Kong), `^AXJO` (Australia): whole history to 23 Nov 2026, after a 260-session warm-up.

**Data checks, before any result is read:**
- Days whose open equals the previous close, or whose high equals the low, are counted. The older Yahoo index history often has missing opens / highs.
- A year with more than 20% such days is dropped from that index, because the v1.2 rejection and the EMA tests need real highs and opens. The number of years dropped is reported.

**Rules unchanged** (index level, no dividends; the edge is measured against each index's own drift, so dividends cancel out of the comparison).
Cost 0.002% of price per round trip (about SPY's $0.009 on $450).

**Readings, fixed now.** Samples = ^GSPC 1963-93 + 5 foreign indices = 6.
- **v1.1 CONFIRMED over v1.0** if its edge a year is higher in at least 4 of 6 samples AND the pooled per-trade mean (all 6) is higher.
- **v1.2 over v1.1:** the same test.
- Also reported per sample: trades, edge a year, CAGR, largest drop, worst trade, win rate, and v1.0's own edge (does the dip-buy itself work there).
- If v1.2 is confirmed here, with Part AA's stock result (p 0.025) and Part AD, it becomes the recommended replacement candidate. Adoption still waits for the forward review in `PREREG_2026-11-25_forward-paper-dipbuy_v1.md`.


**PART AF AMENDMENT (24 Nov 2026 23:58 AEST, clock-read; after the data check, BEFORE any strategy result was computed or seen):**
the data check as written ("open = previous close OR high = low") flags 85-100% of most years:
- ^GSPC 1963-1981 and 1996-2005;
- FTSE 2000-2025;
- AXJO most years.

Yahoo index files often record the index open as the previous close; that is an index-construction artifact, not a missing day.
Applying the rule literally would leave almost no ^GSPC 1963-93 data.
- **Amended check:** a year is dropped only if more than 20% of its days have high = low or a close outside the high-low range (missing intraday range). The series starts after the last such year.
- **Result of the amended check:** ^GSPC from 1962 (1960-61 dropped; 1963-93 scored in full), ^N225 from 1989, ^FTSE all years, ^GDAXI from 1994, ^HSI from 1990, ^AXJO from 2001.
- **On days whose open equals the previous close:** v1.2's rejection test (previous close below the EMA, high reached it, body max(open, close) at or below it) reduces to "previous close below, high reached, close at or below". That is the same idea without the open.
- Rules and readings unchanged.


### PART AF RESULT (24 Nov 2026 23:57 AEST, clock-read; `optB_partAF_indices_v1.py` on train2 -> `optB_out_v1\partAF\`): v1.1 AND v1.2 BOTH CONFIRMED ON UNSEEN DATA; THE DIP-BUY ITSELF HAS NO EDGE IN MOST OF THESE MARKETS
- **Edge a year, v1.0 / v1.1 / v1.2:**

  | Sample | v1.0 | v1.1 | v1.2 | v1.2 trades |
  |---|---|---|---|---|
  | ^GSPC 1963-93 | -1.30 | -1.19 | -0.70 | 197 |
  | ^N225 1990-2026 | -0.51 | -0.48 | **+0.36** | 175 |
  | ^FTSE 1985-2026 | +0.37 | +0.44 | +0.19 | 221 |
  | ^GDAXI 1995-2026 | -0.34 | -0.26 | -0.66 | 185 |
  | ^HSI 1991-2026 | -0.75 | -0.65 | **+0.90** (drop 41.3% -> 19.0%, worst -23.5% -> -9.3%) | 205 |
  | ^AXJO 2002-26 | -0.85 | -0.95 | -0.80 | 142 |
- **v1.1 vs v1.0:** higher in 5 of 6; pooled mean per trade +0.162% (1,470 trades) -> +0.168% (1,442). **CONFIRMED** (a small effect).
- **v1.2 vs v1.1:** higher in 4 of 6; pooled mean per trade +0.168% -> +0.223% (1,125 trades, +33%). **CONFIRMED.**
- **Caveat:** v1.0's own edge is negative in 5 of the 6 samples, including the S&P 500 itself in 1963-1993 (-1.30 a year, mean +0.07% a trade). The dip-buy's edge looks specific to US large caps since the 1990s, not a law of markets. The SPY paper record is the only judge going forward.
- **With Part AA (stocks: v1.2 p 0.025) and Part AD (calls since 2020: v1.2 +16.7% vs +9.0% of premium a trade):** v1.2 is now the recommended replacement candidate. Adoption still follows the forward-paper review rule (`PREREG_2026-11-25_forward-paper-dipbuy_v1.md`), which tonight's auto-accept does not override.


## PART AG - trade the dip only when the market is mean-reverting (filed 24 Nov 2026 23:58 AEST, clock-read, BEFORE it is run; auto-accepted, owner 25 Nov)
**Why:** Part AF found v1.0 has no edge on ^GSPC 1963-93 or on most foreign indices, while it works on SPY 1994-2026.
- A dip-buy profits when daily returns tend to reverse (negative lag-1 autocorrelation).
- Index returns had positive autocorrelation in the 1960s-80s and negative later. That is an economic prior, not a fitted number.
- If the market's own recent autocorrelation tells when the dip-buy works, it is a better switch than any chart filter tried tonight.

**Rule (no tuning):**
- AC(t) = correlation of daily close-to-close returns with the previous day's, over the 252 sessions ending t (uses data to t only).
- Trade a version's signal only if AC(t) < 0. Applied to v1.1 and to v1.2: lines v1.1+AC and v1.2+AC.

**Samples:**
- The six Part AF samples (same files, amended data check, same scored spans).
- SPY 1994-2026 (the project file, periods P1-P4) as a check that it does not hurt where the dip-buy works.

**Readings, fixed now:**
- **AC switch CONFIRMED on v1.1** if, against v1.1, both:
  - its edge a year is higher in at least 4 of the 6 Part AF samples;
  - on SPY, its edge a year is not lower in at least 3 of the 4 periods P1-P4.
- The same test on v1.2 against v1.2.
- **Also reported:** share of days with AC < 0 per sample and SPY period; trades; edge; worst trade.


### PART AG RESULT (24 Nov 2026 23:59 AEST, clock-read; `optB_partAG_autocorr_switch_v1.py` on train2 -> `optB_out_v1\partAF\partAG_*`): NOT CONFIRMED; IT EXPLAINS WHERE THE DIP-BUY FAILS BUT COSTS SPY PROFIT
- **The six unseen samples:** the switch raises v1.1's edge in 6 of 6 and v1.2's in 5 of 6. Examples:
  - ^GSPC 1963-93: -1.19 -> -0.09 (AC < 0 on only 11.6% of days);
  - ^GDAXI: -0.26 -> +0.73;
  - ^AXJO: -0.95 -> -0.22.
- **SPY:** AC < 0 on 59-83% of days. The switch lowers the edge in 3 of 4 periods for v1.1 (P1 +3.96 -> +1.47, P4 +6.20 -> +2.80) and in 4 of 4 for v1.2. SPY's dip-buy also wins in positive-autocorrelation stretches.
- **Reading:** a market whose daily returns have not been reverting is a poor dip-buy market. That explains the failures on ^GSPC 1963-93, Japan, Germany, Hong Kong and Australia, and fits IWM. As an on / off switch for SPY it costs profit, so it is not added. Use: check a market's autocorrelation before running the dip-buy on it (a market-selection rule for later).


**OWNER, 25 Nov 2026: "Not approved" -> the 4th paper book (SPY/QQQ/DIA v1.2, auto-accepted) was removed from train2 (cron line, tracker v2, out_v2). The three approved books continue. Owner then: "Focus spt options dip buying" (SPY options dip-buying).**


## PART AH - SPY options dip-buy, maximise profit: contract, version and size (filed 25 Nov 2026 00:03 AEST, clock-read, BEFORE it is run; owner: "Focus spt options dip buying" + maximise)
**Data:** end-of-day SPY option quotes 2014-01-02 .. 2025-12-31 (`spy_oi_by_strike_kaggle.parquet`; checked against OPRA in Part R).
- Trades: v1.1 and v1.2 SPY signals (close execution) with signal day 2014-01-02 .. 2025-12-23.
- **Discovery = signals 2014-2019; Validation = 2020-2025.**

**Grid (fixed now, 40 lines):** version {v1.1, v1.2} x strike nearest {0.97, 0.99, 1.00, 1.01, 1.02} x close x first expiry at least
{7, 14, 21, 45} calendar days out.
- Buy at the signal day's ASK; sell at the BID at the close of the dip-buy exit day (first close > SMA5).
- If the expiry comes before that day, sell at the bid on the expiry day's close.
- Skip if ask < $0.05 or no strike within $2. $0.70 a contract a side.

**Sizing:** each trade puts a fixed share of current equity into premium: 10%, 25%, 50% (the owner's ceiling). No other position.

**Selection, fixed now:**
1. For each version, the CHOSEN contract is the grid cell with the highest Discovery account end at 10% sizing, ignoring cells with fewer than 30 Discovery trades.
2. Validation check for each chosen contract against the reference (v1.1, 0.99 x, 21 days = Part AD / AE C1): it BEATS the reference if its Validation end at 10% is higher AND its Validation largest drop at 10% is no more than 1.25 x the reference's.
3. Also reported: the chosen cell's Validation rank among all 20 cells of its version (does the Discovery choice hold up?), and the full grid for both halves.
4. For the chosen contract(s) and the reference, the account path at 10% / 25% / 50% in each half and over 2014-2025 (end, largest drop, worst trade, winners).

Size is the owner's choice; no size is "chosen" here. Nothing is traded.


### PART AH RESULT (25 Nov 2026 00:05 AEST, clock-read; `optB_partAH_options_max_v1.py` -> `optB_out_v1\optB_partAH_run.log`, `optB_partAH_result_v1.json`): NO CONTRACT WORKS IN BOTH HALVES; THE CHOICE IS A BET ON THE 2020-25 REGIME
- **Discovery 2014-2019:** at 10% sizing every cell ends below $10,000, except deep / long cells near break-even (v1.1 0.97 x 45d $10,132, 0.99 x 45d $10,120, 0.97 x 21d $10,036, 1.00 x 45d $10,037). Short-dated OTM loses heavily: 1.02 x 7d $3,760, drop 72%.
- **Validation 2020-2025:** every cell gains, and more leverage gains more.
  - v1.1: 1.01 x 7d $27,316 (drop 26%).
  - v1.2: 1.01 x 7d $58,524 (drop 19%), 1.00 x 7d $44,833 (19%), 0.99 x 7d $32,532 (19%).
  - v1.2 beats v1.1 in every cell in 2020-25 and loses to it in every cell in 2014-19.
- **Selection rule:** the Discovery choice (0.97 x, 45 days, for both versions) ranks 20th of 20 in Validation ($12,024 / $13,767 against the reference $15,183). It does NOT beat the reference.
- **Sizing (reference v1.1 0.99 x 21d, whole 2014-2025):** 10% -> $14,732 (drop 18.5%); 25% -> $20,484 (44%); 50% -> $16,346 (77%). Half-account sizing ends lower than 25% because of 2014-19.
- **Reading:** the options dip-buy pays only when the bounce is large relative to the option's cost. That happened in 2020-2025 and not in 2014-2019. Maximising leverage is a bet that the 2020-25 regime continues. No contract choice is robust across both halves.


## PART AI - when do calls pay on a dip? VIX at entry (filed 25 Nov 2026 00:05 AEST, clock-read, BEFORE it is run)
**Why:** Part AH shows option dip-buys lost in 2014-19 and won in 2020-25. One explanation: calls pay when the expected bounce is
large relative to the premium; that is more likely when volatility is high. If true in BOTH halves, the options rule can use calls
only then and shares (or nothing) otherwise.

**Trades:** v1.1 and v1.2 trades of Part AH, contracts 0.99 x >= 21 days (reference) and 1.00 x >= 7 days (the strongest leveraged
cell in 2020-25, chosen after seeing Part AH, disclosed).

**VIX:** close on the signal day, from `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` (read-only).

**Split (fixed):** "high VIX" = VIX on the signal day >= its own median over the previous 252 sessions; "low VIX" = below.

**Reported per half (2014-19, 2020-25):** for each group,
- n, mean and median return on premium, winners;
- the $10,000 path at 10%;
- the same trades held as shares (return %).

**Reading, fixed now:** VIX SEPARATES if, in BOTH halves and for both versions, the high-VIX group's mean return on premium is higher
than the low-VIX group's AND positive. Only then would "calls only when VIX is high" become a candidate (a later part tests it as a
full rule).


### PART AI RESULT (25 Nov 2026 00:07 AEST, clock-read; `optB_partAI_vix_calls_v1.py` -> `optB_out_v1\optB_partAI_run.log`, `optB_partAI_result_v1.json`): NOT CONFIRMED; RIGHT DIRECTION IN 7 OF 8
- **High-VIX entries had the higher mean return on premium in 7 of 8 comparisons** (2 versions x 2 contracts x 2 halves); the exception is v1.1 1.00 x 7d in 2020-25 (+16.6% vs +24.2%).
- **Low-VIX dips lost on calls in 2014-19 in all four lines:** -2.0%, -5.3%, -5.0%, -12.8% of premium.
- **Why it fails the fixed reading:** v1.2 0.99 x 21d with high VIX in 2014-19 was -0.87%, not positive.
- **Strongest line,** v1.2 1.00 x 7d:
  - high VIX: +4.7% (2014-19) and +45.0% (2020-25) a trade;
  - low VIX: -12.8% and +33.5%.
- **Reading:** calls on a dip do better when VIX is above its 1-year median, and low-VIX dips were the losing calls of 2014-19. But the effect is not clean enough to be a rule (one negative high-VIX cell, small groups of 14-34 trades). A forward note, not a change.

**OWNER, 25 Nov 2026: "Undo removal, focus SPY options" -> the 4th paper book (SPY/QQQ/DIA v1.2) is reinstated on train2, rules unchanged; work continues on SPY options dip-buying.**


## PART AJ - option exits on the dip-buy calls: take profit / cut loss on the option itself (filed 25 Nov 2026 00:06 AEST, clock-read, BEFORE it is run)
**Why:** Part AH sells the call at the dip-buy exit (first close > SMA5). A call can be up a lot before that, and time decay eats it
while waiting. An exit on the option's own price may keep more.

**Trades and contracts:**
- v1.1 and v1.2 signals 2014-2025, as Part AH.
- Contracts: reference 0.99 x >= 21d, and 1.00 x >= 7d (the leveraged cell picked after seeing Part AH, disclosed).

**Daily check at each close from the day after entry up to the normal exit day** (same end-of-day bids):

| Line | Exit |
|---|---|
| X0 | normal exit only (= Part AH) |
| X1 | also sell when the bid >= 1.25 x the entry ask (+25%) |
| X2 | also sell when the bid >= 1.50 x the entry ask (+50%) |
| X3 | also sell when the bid >= 2.00 x the entry ask (+100%) |
| X4 | also sell when the bid <= 0.50 x the entry ask (-50% stop) |
| X5 | X2 + X4 |

- Sold at that day's bid.
- A day with no quote for the contract is skipped (no exit that day).
- The expiry rule of Part AH is kept.

**Reading, fixed now:** a line BEATS X0 for a version + contract if its $10,000 path at 10% ends higher in BOTH halves (2014-2019
and 2020-2025) and its whole-span largest drop is no larger. Also reported: mean return on premium, winners, worst, average days held.


### PART AJ RESULT (25 Nov 2026 00:09 AEST, clock-read; `optB_partAJ_option_exits_v1.py` -> `optB_out_v1\optB_partAJ_run.log`, `optB_partAJ_result_v1.json`): 1 OF 20 PASSES, BARELY; OPTION EXITS ARE A TRADE-OFF BETWEEN THE HALVES
- **The one pass:** v1.1, 0.99 x >= 21d, +25% take-profit: $10,408 / $15,228 against $9,703 / $15,183, the same 18.5% drop. Six trades exited early. The 2020-25 gain is $45, so this is about one trade, not a pattern. One pass out of 20 is what chance gives.
- **+50% / +100% take-profit:** on the 21-day ITM call they never trigger within the 3-day average hold.
- **On the leveraged 7-day call, take-profit trades 2020-25 profit for 2014-19.** v1.2 1.00 x 7d:
  - +25%: $9,798 / $35,927 against $8,609 / $44,833.
- **The -50% stop hurts everywhere:** it sells at the low before the bounce, like every stop tested on the dip-buy.
- **Reading:** no option exit beats the normal dip-buy exit robustly. The normal exit (first close > SMA5) stays.


## WHY 50% IN CALLS LOST 77% (owner question, 25 Nov 2026; from Part AH's reference trades, v1.1 0.99 x >= 21d, 99 trades 2014-2025)
- **Each losing call loses a large share of its premium:**
  - average loss -36% of premium; 10 trades worse than -50%; worst -86%;
  - average win +26%.
- **The drop ran from 2 Feb 2018 to 23 Sep 2019:** 17 trades, 9 winners, but the losers were -86%, -76%, -64%, -84% and -52% of premium.
  - At 50% of the account a trade, each of those took 26-43% of the account; the wins added 15-20%.
  - Sum of returns in the stretch: -184% of premium, which compounds to -77% of the account.
- **Growth-maximising (Kelly) share of the account a trade:** 32% over 2014-2025, about 1% in 2014-2019 (no edge), 58% in 2020-2025.
  - Above the Kelly share, more size gives less money: 50% ended at $16,346 against $20,484 at 25%.
  - 50% is only right if every future period is like 2020-25.

## PART AK - selling puts and buying call spreads on the dip (filed 25 Nov 2026 00:10 AEST, clock-read, BEFORE it is run; owner: "Go test it all")
**Why:** right after a dip, option prices are high, and they shrink when SPY bounces and as days pass. A call buyer pays that; a put
seller collects it. A call spread cuts the premium paid.

**Trades:** v1.1 and v1.2 signals 2014-2025 (Part AH). Quotes: same end-of-day file, puts and calls. $0.70 a contract a side.

**Short put lines (12):** version x strike nearest {1.00, 0.99, 0.97} x close x first expiry >= {7, 21} days.
- Sell at the signal day's BID; buy back at the ASK at the close of the dip-buy exit day.
- If expiry comes first: buy back at the expiry day's ask, or at intrinsic max(K - SPY close, 0) if there is no quote.
- **P&L basis:** cash-secured notional K x 100 per contract.
- **Account path:** each trade sells puts with notional = L x equity, L in {1, 2, 3} (1 = fully cash-secured; 2-3 = margin leverage). Fractions of a contract allowed; cash earns nothing.
- **Compared with the same trades in SPY shares at 100% of equity.**
- **Candidate** if both:
  - (a) mean P&L positive in both halves (2014-19, 2020-25);
  - (b) at L = 1 its account end beats the shares path of the same version in both halves, with a whole-span largest drop no more than 1.5 x the shares'.

**Call debit spread lines (4):** version x first expiry >= {7, 21} days.
- Buy the call nearest 0.99 x close at the ASK, sell the call nearest 1.02 x close (same expiry) at the BID.
- Exit: long bid - short ask, at the dip-buy exit day's close (expiry rule as above).
- Return on the net debit; sizing 10 / 25 / 50% of equity in debit.
- **Candidate** if at 10% its account end beats the reference long call (v1.1 0.99 x >= 21d at 10%) in both halves with a largest drop no larger.

Reported for every line: n, skipped, mean / median / worst per trade, winners, account paths, largest drops, Kelly share (spreads).


### PART AK RESULT (25 Nov 2026 00:15 AEST, clock-read; `optB_partAK_puts_spreads_v1.py` -> `optB_out_v1\optB_partAK_run.log`, `optB_partAK_result_v1.json`): NO CANDIDATE BY THE FIXED READING; SHORT PUTS ARE THE ONLY STRUCTURE THAT PAID IN BOTH HALVES
- **BUG, found and fixed before reading any result:** the first run's spread return left out the debit (exit value / debit instead of (exit value - debit) / debit). Every spread trade read about +100% too high. Checked by hand on 2014-01-06: true +10.4%, shown +110%. The puts were not affected. Rerun with the fix; only the fixed numbers are used.
- **Call debit spreads (0.99 x / 1.02 x):** like long calls, they lose in 2014-19 and gain in 2020-25.
  - At 10%: v1.1 >= 7d $8,352 / $17,112; v1.2 >= 7d $8,027 / $27,523 (drops 19-31%).
  - Kelly share about 1% in 2014-19. No candidate.
- **Short puts: mean P&L positive in both halves in 11 of 12 lines.** The exception is v1.2 1.00 x 7d in 2014-19 (-0.02% of notional). Winners 76-98%.
  - Best, 1.00 x >= 21d: v1.1 +0.162% / +0.452% of notional a trade; v1.2 +0.119% / +0.536%. Worst trade -2.6% of notional.
  - At L = 1 (cash-secured) they do NOT beat the same trades in SPY shares: v1.1 1.00 x 21d $10,813 / $12,632 against shares $11,283 / $14,068. So by the fixed reading: not a candidate.
- **Seen after the run (not part of the fixed reading; NOT a result):** at L = 3 (margin), v1.1 short 1.00 x 21d puts end $12,546 / $19,966 (drops 12.2% / 7.7%). That is above the reference long call at 10% ($9,703 / $15,183, drops 18.5% / 15.3%) in both halves, and above shares in both halves.
  - All option data (2014-2025) is used, so this cannot be confirmed on unseen data.
  - It needs a margin account, and a crash while holding can lose several times the premium.
- **Reading:** the dip-buy edge is best captured by SELLING volatility (short puts) rather than buying it (calls, spreads). Calls and spreads lost in 2014-19; puts gained in both halves. As a cash-secured position, puts earn less than holding the shares on the same days. Only with margin leverage do they beat both shares and calls.


## PART AL - hold SPY and add the dip-buy on top, 1994-2026 (filed 25 Nov 2026 00:16 AEST, clock-read, BEFORE it is run; owner: "Keep improving all permissions granted")
**Why:** the dip-buy alone is in the market 10-20% of the time and earns far less than holding SPY. On 24 Nov,
`diag_playbook_sizing_overlay_v1.py` showed "SPY always + dip-buy on top" beat holding in 2016-2026 (v1.0 only). Not tested yet:
- the long history with 2000-02 and 2008;
- v1.1 / v1.2;
- the cost of borrowing over 33 years.

**Data / engine:** `optB_out_v1\stitched_daily_now.csv` + dividends (as Parts T-Z), 1994-01-03 .. 2026-11-20. Daily, close to close,
total return. Exposure is set at each close:
- base 1.0 x SPY;
- plus E extra while a dip-buy position of the version is open (from the signal close to the exit close).

$0.0045 a share each time the exposure changes; the account is reset to its exposure at each change. Borrowing on the part above
1.0 x is charged per calendar day at R a year.

| Line | Exposure |
|---|---|
| H | SPY held all the time (1.0 x) |
| O1 / O2 / O3 | 1.0 x + 1.0 extra during v1.0 / v1.1 / v1.2 trades (2.0 x while in a trade) |
| O2h / O3h | 1.0 x + 0.5 extra during v1.1 / v1.2 trades |

Borrowing rate R: 0%, 3%, 6% a year (6% is the reading's figure).

**Reported:** per period P1 1994-2007, P2 2008-2015, P3 2016-2023, P4 2024 - 20 Nov 2026, and the whole span:
- CAGR, largest drop, worst calendar year;
- share of days on borrowed money.

**Reading, fixed now:** an overlay line BEATS holding if, at R = 6%, its CAGR is higher than H's in all four periods AND its
whole-span largest drop is no more than 1.2 x H's. Among those that beat H, the higher whole-span CAGR at 6% is preferred.


### PART AL RESULT (25 Nov 2026 00:17 AEST, clock-read; `optB_partAL_overlay_v1.py` -> `optB_out_v1\optB_partAL_run.log`, `optB_partAL_result_v1.json`): EVERY OVERLAY BEATS HOLDING IN ALL FOUR PERIODS, EVEN AT 6% BORROWING
- **CAGR at 6% borrowing, P1 / P2 / P3 / P4 / all 1994-2026:**

  | Line | P1 | P2 | P3 | P4 | All | Largest drop |
  |---|---|---|---|---|---|---|
  | H (hold SPY) | +10.38 | +6.58 | +13.38 | +15.29 | +10.48% | 55.2% (2008) |
  | O1 (v1.0, +1.0) | +15.52 | +8.20 | +15.65 | +21.18 | +14.09% | 54.9% |
  | O2 (v1.1, +1.0) | +15.61 | +8.44 | +16.11 | +21.18 | +14.30% | 55.1% |
  | **O3 (v1.2, +1.0)** | **+15.43** | **+9.63** | **+16.74** | **+22.74** | **+14.81%** | **55.7%** |
  | O2h (v1.1, +0.5) | +13.03 | +7.57 | +14.79 | +18.25 | +12.43% | 55.1% |
  | O3h (v1.2, +0.5) | +12.92 | +8.12 | +15.08 | +18.98 | +12.66% | 55.1% |

- **Borrowed money:** on 7.5-10% of days.
- **Reading:**
  - By the fixed reading, every overlay beats holding. O3 (v1.2) has the highest whole-span CAGR (+4.3 points a year over holding; about 94x against 27x over 33 years, before tax).
  - The dip-buy only adds exposure above the 200-day average, so it does not deepen crashes. It also does not soften them: the 55% drop of 2008 is the holding's.
  - The extra 1.0 x can be carried by margin or by deep ITM calls (Parts AD / AE).


## PART AM - the same overlay, but the base holding is in SPY only above its 200-day average (filed 25 Nov 2026 00:17 AEST, clock-read, BEFORE it is run)
**Why:** Part AL's overlays keep holding's 55% drop (2008). The classic trend rule (hold only while the close is above the 200-day
average, else cash) is known to avoid most of 2000-02 and 2008 at some cost in return. Whether it helps here is untested.
- **Base exposure B(t)** = 1.0 if the adjusted close > SMA200 at t's close, else 0 (cash, earning nothing). Switches happen at the close.
- **Lines:**
  - T (trend base only);
  - TO2 = T + 1.0 extra during v1.1 trades;
  - TO3 = T + 1.0 extra during v1.2 trades.

  Dip-buy trades exist only above the 200-day, so the extra always sits on a base of 1.0.
- Same engine, costs and borrowing as Part AL; H and O3 repeated for comparison.

**Reading, fixed now (R = 6%):** TO3 is PREFERRED over O3 if its whole-span largest drop is at most 2/3 of O3's AND its whole-span
CAGR is at least O3's minus 1.5 points. Also reported: CAGR per period, worst year, number of trend switches a year.


### PART AM RESULT (25 Nov 2026 00:19 AEST, clock-read; `optB_partAM_trend_overlay_v1.py` -> `optB_out_v1\optB_partAM_run.log`, `optB_partAM_result_v1.json`): TO3 NOT PREFERRED OVER O3 BY THE FIXED READING (2.1 POINTS LESS CAGR), BUT IT BEATS HOLDING IN ALL FOUR PERIODS WITH LESS THAN HALF THE DROP
- **At 6% borrowing, CAGR P1 / P2 / P3 / P4 / all, and the whole-span largest drop:**

  | Line | P1 | P2 | P3 | P4 | All | Largest drop | Worst year |
  |---|---|---|---|---|---|---|---|
  | H (hold) | +10.38 | +6.58 | +13.38 | +15.29 | +10.48% | 55.2% | -36.8% |
  | O3 (hold + v1.2 extra) | +15.43 | +9.63 | +16.74 | +22.74 | +14.81% | 55.7% | -36.8% |
  | T (above 200-day only) | +7.44 | +7.11 | +10.16 | +13.07 | +8.48% | 27.6% | -15.7% |
  | TO2 | +12.63 | +9.24 | +12.91 | +18.91 | +12.37% | 25.7% | -17.5% |
  | **TO3 (trend base + v1.2 extra)** | **+12.40** | **+10.17** | **+13.45** | **+20.37** | **+12.75%** | **24.5%** | **-17.7%** |

  The trend base is in SPY 77% of days and switches 6.4 times a year.
- **Reading:**
  - Two choices, both beating holding SPY in every period:
    - O3, the most profit: +14.8% a year, holding's full crash drops (55%);
    - TO3: +12.75% a year with a 24.5% largest drop.
  - By the fixed reading TO3 is not preferred over O3 (the CAGR cost 2.06 points is above the 1.5 allowed).
  - The choice is the owner's: profit (O3) or drawdown (TO3).

**OWNER NOTE (25 Nov 2026, after Part AM):** "Stop suggesting hold it is simply not achievable with options unless you are saying leap calls."
- The owner trades options only and holds no standing SPY position.
- H, O3, T, TO2 and TO3 stay as recorded results, but they are not strategies for this owner and are not to be proposed again.
- A base position would only be possible through LEAP calls; that is not proposed unless the owner asks.
- From here on, every test is scored on option trades opened at the dip-buy signal and closed by the trade's exit (or earlier), as a share of the account.


## PART AN (filed 25 Nov 2026 07:50 AEST, clock-read, BEFORE any run): dip-buy calls on BIG down days only

**Owner, 25 Nov:** "No no margin i am interested in dip buy calls on big days not random days alao be aware we are trading spx ticket technically"
- No margin: calls bought with cash only, a fixed share of the account in premium a trade (10% / 25% / 50%, the owner's ceiling).
- "Big days" read as: the signal day is a big down day. Four definitions, all known at the signal close, fixed now:
  - **BG1** day return <= -1.0%;
  - **BG2** day return <= -1.5%;
  - **BG3** day return <= -1.5 x the standard deviation of the 20 daily returns before the signal day;
  - **BG4** 3-day drop (close t / close t-3 - 1) <= -3%.
- Each filter is applied to the v1.1 and v1.2 signal masks (a non-big signal day opens nothing; a later big day can).
- Also run, as their own lines:
  - **BD2** = above the 200-day AND BG2, with no RSI condition;
  - **BD3** = above the 200-day AND BG3, with no RSI condition.
- Exit as always: the first close above the 5-day average (or the last close before expiry). One position at a time.
- Contracts as in Part AJ: 1.00 x spot, nearest expiry >= 7 days; and 0.99 x spot, nearest expiry >= 21 days.
- Costs and quotes as in Part AH: buy at the ask, sell at the bid, $0.007 a share each side.
- **SPX:**
  - The owner trades SPX, but the laptop has only SPY option quotes (Kaggle EOD 2014-2025; no SPX / XSP option file found in D:\0dte\market_data).
  - SPY options are the stand-in, and returns are reported as % of premium.
  - Signals stay on SPY's total-return close; the SPX price index gives almost the same days.
  - SPX differences are reported in words: cash-settled, European, about 10x the notional; XSP is the 1/10 mini.

**Reading (fixed now).** In each cell (version x contract), a big-day filter is a CANDIDATE if all of these hold:
- the mean return on premium is above the unfiltered line in BOTH 2014-19 and 2020-25;
- the mean is above 0 in both halves;
- there are at least 10 trades in each half.

A definition is CONFIRMED only if it is a candidate in at least 3 of its 4 cells.

Supporting check on 1994-2026 shares (no option data needed):
- the mean underlying return per trade, big vs not-big signals, in each of P1-P4;
- it supports a definition if big is higher in at least 3 of the 4 periods.

Also reported:
- account end and largest drop at 10 / 25 / 50% of the account a trade;
- the size that grows the account fastest, per half;
- the trades themselves.


### PART AN RESULT (25 Nov 2026 ~08:05 AEST; `optB_partAN_bigday_calls_v1.py` -> `optB_out_v1\optB_partAN_run.log`, `optB_partAN_result_v1.json`, `optB_partAN_trades_v1.csv`): NO BIG-DAY DEFINITION CONFIRMED FOR CALLS (0 of 4 cells for each); ON SHARES, BIG DAYS ARE CLEARLY BETTER (3-4 of 4 periods, 1994-2026)

- **Shares, 1994-2026:** big-day signal trades earn more per trade than the other signals in 3 of 4 periods for every definition, and 4 of 4 for BG4.
  For example, v1.2 BG4: P1 +1.96% vs +0.61%, P2 +1.68% vs +0.35%.
- **Calls, 2014-2025:** no definition passes. The reason differs by definition:
  - **BG2 and BG4** have too few trades: 2-6 a half in 2014-19, with negative means for BG2.
  - **BG1** fails 2014-19 for v1.2 (-5.5%).
  - **BG3 (a big drop for the recent volatility)** is the closest:
    - its mean is positive in BOTH halves in all 4 cells, the only definition where calls never lost in a half: v1.1 1.00x 7d +7.0% / +11.5%; v1.2 1.00x 7d +10.6% / +29.3%;
    - it fails the fixed reading because its 2020-25 mean is BELOW the unfiltered line (v1.2 1.00x 7d +29.3% vs +39.4%).
  - **BD2 / BD3** (big drop above the 200-day with no RSI condition): positive in 2014-19, about 0 in 2020-25. Not better.
- **Mechanism (descriptive, after the run, unfiltered 1.00x 7d trades split by BG3):**
  - Call premium is dearer on big days: 1.14-1.28% of spot vs 0.94-0.97% in 2020-25, and 0.89-0.90% vs 0.83-0.84% in 2014-19.
  - In 2014-19 the bigger bounce more than paid for it: call return +11% / +19% vs -4.5% / -10%.
  - In 2020-25 it did not: v1.2 +31.7% vs +41.2%.
  - These are 8-13 big-day trades a half: too few to settle anything.
- **Reading:** not adopted. BG3 calls being positive in both halves is an after-the-fact observation and stays unconfirmed. It may only be judged on forward trades.


## PART AO (filed 2026-11-25 08:52 AEST, clock-read, BEFORE any SPX quote is downloaded): Parts AH and AN rerun on real SPX option quotes

**Data:**
- Databento OPRA cbbo-1m, pulled by `databento_opra_spx_dipbuy_v1.py` into train2 `~/spxopt/data`: SPXW calls, plus SPX on third Fridays, on the dip-buy days 2014-2025.
- The closing quote of a contract on a day = its last row stamped before 16:00 New York.
- If the full-chain pull (`~/spxopt/chain`) is complete first, it may be used instead. It gives the same 15:59 quote, so the results must be identical.

**What changes from the SPY runs, fixed now:**
- Spot for choosing strikes = the S&P 500 index close (Yahoo ^GSPC, train2 `~/fwdD/hist/GSPC.json`). Signals are unchanged (SPY total-return close).
- Strike = the listed strike nearest to mult x spot, accepted if within 10 index points (SPY used $2).
- Expiry = the nearest SPXW expiry at or beyond the minimum days. AM-settled SPX monthlies are not used.
- Costs: 0.02 index points a contract each side (about $2 a contract), instead of SPY's $0.007 a share.
- Buy at the ask, sell at the bid. The exit rule and the expiry rule are as in Part AH.
- A trade with no quote on its entry or exit day is dropped and counted.

**Runs, with readings unchanged:**
- (1) the Part AH grid: 2 versions x strikes {0.97, 0.99, 1.00, 1.01, 1.02} x minimum days {7, 14, 21, 45}, with Part AH's discovery / validation reading;
- (2) Part AN, big down days, with Part AN's candidate / confirmed reading.

**Comparison reported:**
- for each line, the mean return on premium, SPX vs SPY, per half;
- every verdict that changes between SPY and SPX;
- the share of trades dropped for missing quotes.

If more than 10% of trades are dropped, the run is reported as INCOMPLETE and no verdict is drawn.
- **Clarification (filed before any SPX data, 25 Nov ~09:00 AEST):** dropped trades are counted by reason.
  - The 10% INCOMPLETE rule counts only missing quotes: no SPXW chain on the entry day, no qualifying expiry, or no bid on the exit day.
  - "Nearest strike more than 10 points away" and "expiry before any later trading day" are counted apart, as the SPY runs dropped them too.


## PART AP (filed 2026-11-25 10:30 AEST, clock-read, BEFORE it is run): dip-buy CALLS only when the signal close is below the daily lower Bollinger band
**Owner:** "What about adding bollinger band".

**Reason, written now:** calls need a BIG bounce, bigger than the premium (`PREREG_2026-11-25_what-changed-2020-calls_v1.md`). Part V
found that dips closing below the daily lower band (20, 2) bounce more per trade on SHARES in every period (V1a +0.90 / +0.84 / +0.72
/ +1.26% against the book's +0.68 / +0.38 / +0.38 / +0.83%), but there are fewer of them. For shares that cut the total; for calls the
size per trade is what counts.

**Disclosure:** Part V (shares) and Part AN (big-drop days on calls) are known. BG3 (a big drop for recent volatility) overlaps with
"below the band".

**Test:**
- Filter BB = dividend-adjusted close < 20-day average - 2 standard deviations (population sd, as in Part V), applied to the v1.1 and v1.2 signal masks (a non-band signal opens nothing).
- Contracts: 1.00 x >= 7 d and 0.99 x >= 21 d (as Part AN), plus 0.95 x >= 21 d (the stock-replacement lead).
- SPY EOD option quotes 2014-2025, same costs and exits as Part AN.
- Supporting check on shares 1994-2026: band vs non-band signal trades, by period (as Part AN).

**Reading (fixed, as Part AN):**
- In each cell, the BB line is a CANDIDATE if its mean return on premium is above the unfiltered line's in BOTH halves (2014-19, 2020-25), above 0 in both, with at least 10 trades in each half.
- **CONFIRMED on SPY** if it is a candidate in at least 4 of its 6 cells (2 versions x 3 contracts). SPX follows when its data is in.

### PART AP RESULT (25 Nov 2026 ~10:40 AEST; `optB_partAP_bb_calls_v1.py` -> `optB_out_v1\optB_partAP_run.log`, `optB_partAP_result_v1.json`): NOT CONFIRMED (0 of 6 cells), but band calls are positive in both halves in all 6
- **Shares 1994-2026:** band signals bounce more than the other signals in P2-P4 for v1.1 and in all four periods for v1.2. For example, v1.2 P3 +1.43% (9 trades) vs +0.38% (45).
- **Calls, SPY 2014-2025** (BB vs unfiltered):
  - 2014-19: the band turns every loss into a gain: +8.6% to +11.1% a trade (9-15 trades) vs -2.3% to +1.4%.
  - 2020-25: positive but BELOW the unfiltered line in all 6 cells (+1.3% to +17.8% vs +5.7% to +39.3%).
  - So it fails the fixed reading in every cell, on 2020-25.
- **Drops are smaller** where the band was used in 2014-19 (10% sizing, 0.99 x >= 21 d: 4.8% vs 18.5-23.7%).
- **Reading:**
  - Same picture as Part AN's BG3. The two filters overlap heavily (both pick deep, sharp dips).
  - Selective "big dip" calls were positive in both halves, but gave up much of 2020-25's gain.
  - By the fixed rule, not confirmed. "Positive in both halves" was not the pre-registered test, so it remains an observation that only forward paper can judge.
- **Owner, 25 Nov (after Part AP):** "No" to a paper book for v1.2 calls below the band. No paper book was added; nothing on train2 was changed.


## PART AQ (filed 2026-11-25 10:45 AEST, clock-read, BEFORE it is run): out-of-the-money calls on dips when VIX is high
**Owner:** "Why dont we buy otm 10x ones we know vix is high so expected move is high".

**Signals:** the dip (2-day RSI today + yesterday < 35) with the VIX close >= 30 at the signal close. There is NO 200-day condition. One position at a time, 2014-01-02 .. 2025-12-23 (SPY EOD option quotes).

**Contracts:** strike {1.00, 1.03, 1.05, 1.10} x the signal close; expiry the nearest at or beyond {7, 30} days.

**Exits:**
- X_rule: the first close above the 5-day average, or the last close before expiry.
- X_hold: held to the last close before expiry, so a large move can run.
- Buy at the ask, sell at the bid, $0.007 a share each side.

**Reported:**
- n, the mean net return on premium, winners;
- the number of trades ending at >= 3x, >= 5x and >= 10x, and the best trade;
- the mean without the 2 best trades;
- the account at 5% of equity a trade.

**Reading (fixed):** a cell is WORTH PURSUING only if its mean is > 0 AND it stays > 0 without its 2 best trades, with at least 15 trades. With so few high-VIX dips the sample is small, so the result is descriptive.

### PART AQ RESULT (25 Nov 2026 ~11:05 AEST; `optB_partAQ_otm_highvix_v1.py` -> `optB_out_v1\optB_partAQ_run.log`, `_result_v1.json`, `_trades_v1.csv`): NO 10x TRADE; quick-exit calls on high-VIX dips are WORTH PURSUING (descriptive, small sample)
- 35 dip days with VIX >= 30 in 2014-2025, giving 14-21 trades a cell (one at a time). 15 of 21 fall in 2020 and 2022; only 3 are before 2020.
- **No trade reached 10x in any of the 16 cells.** The best was 9.1x (1.10 x, 1 week, held to expiry, 23-30 Mar 2020). The ATM best was 2.6x.
- **Held to expiry (X_hold), OTM calls lose:** 1.05 x 1 week -45% a trade (10% winners), 1.10 x -62% / -89%. High VIX makes them dear.
- **Sold at the dip-buy exit (X_rule), every cell but 1.10 x 1 week is positive and stays positive without its 2 best trades:**
  - ATM 1 week: 21 trades, 76% winners, +42.0% a trade (+29.9% without the 2 best), 5% sizing $10k -> $15,243 (drop 5.9%). Positive in 2015, 2020, 2021, 2022, 2024 and 2025; 2018 -3.3% (2 trades).
  - 1.05 x 1 week: +66.8% a trade but 48% winners (drop 14.8%).
  - ATM >= 30 d: +22.6% (75% winners, drop 4.3%).
- **2022, a bear market, was positive** (8 trades, +33% a trade ATM): fear-driven dips bounce even below the 200-day average.
- **Disclosure:**
  - Part AI (VIX among v1.x signals) and playbook G2 (VIX-spike bounce on shares, failed its test bound but positive in both periods) were known.
  - 21 trades in 12 years, clustered in two crisis years. This is a candidate for an SPX check and forward paper, not a result.


## PART AR (filed 2026-11-25 10:48 AEST, clock-read, BEFORE it is run): exploring high-VIX dip calls (owner: "Lets explore then")
**AR1, unseen years on SPY (the main check):** 1994-01-03 .. 2013-12-31 has never been looked at for this rule.
- Same signal (2-day RSI sum < 35 and VIX close >= 30, no 200-day condition, one at a time), same exit (first close above the 5-day average).
- Option quotes do not exist before 2014, so calls are ESTIMATED with Black-Scholes (labelled as an estimate):
  - entry: ATM strike = the signal close, 7 calendar days to expiry, volatility = VIX / 100, rate 2%;
  - exit: priced the same way with the days left and the exit day's VIX (at expiry, the intrinsic value);
  - buy at 1.03 x the model price, sell at 0.97 x.
- **Estimator check first:** the same estimate on the 2014-2025 trades is printed beside their real-quote results (Part AQ, ATM 1 week, X_rule). If the estimate's mean is more than 15 points above the real mean, the 1994-2013 estimate is reported as unreliable.
- **Reading AR1 (fixed): the rule HOLDS on unseen years if all of these hold in 1994-2013:**
  1. the mean SPY share return a trade > 0 and at least 60% of trades win;
  2. the estimated ATM call mean > 0;
  3. the estimated ATM call mean stays > 0 without the 2 best trades.

**AR2, threshold sensitivity (descriptive, real quotes 2014-2025, ATM 1 week, X_rule):** VIX >= 20 / 25 / 30 / 35 / 40.
Reported: n, the mean, winners. No verdict: it is only to see whether 30 is a knife edge.

**AR3, status now (no trade, research only):** whether the signal is on at the latest close in the data (train2 tracker data to 24 Nov 2026, VIX to 20 Nov).

### PART AR RESULT (25 Nov 2026 ~11:20 AEST; `optB_partAR_highvix_explore_v1.py` -> `optB_out_v1\optB_partAR_run.log`, `_result_v1.json`, `optB_partAR_1994_2013_trades_v1.csv`)
**AR1, unseen 1994-2013: HOLDS.**
- 53 trades: SPY shares +1.67% a trade, 72% winners.
- Estimated ATM 1-week call +17.0% a trade (60% winners), +9.4% without the 2 best.
- The estimator is conservative: on 2014-2025 it gives +28.7% against +42.0% on real quotes.
- **Losing years (estimate):** 1998, 2002, 2009, 2010.
- **Worst share trades:** 3-13 Oct 2008 -8.2%; 10-24 Jul 2002 -8.0%; 7-24 Sep 2001 -7.4%.

**AR2, threshold (real quotes 2014-2025):**

| VIX at least | Trades | Mean a trade | Winners | Without the 2 best |
|---|---|---|---|---|
| 20 | 76 | +19.6% | 61% | +15.4% |
| 25 | 36 | -2.2% | 47% | -11.3% |
| 30 | 20 | +36.5% | 75% | +23.4% |
| 35 | 11 | +65.4% | 82% | +43.1% |
| 40 | 5 | +46.5% | 80% | -5.3% |

- Not smooth: >= 25 is negative while >= 20 and >= 30 are positive. With one position at a time the trade lists differ between thresholds, and the samples are small.
- Treat 30 as fixed (it was chosen before AQ ran). Do not tune it.

**AR3, status:** the signal was ON at the 20 Nov 2026 close (2-day RSI sum 1.5, VIX 35.89, SPY -3.64% that day).
- In the train2 tracker data, SPY closed at 722.29 on 23 Nov (+4.7% from 689.81), above its 5-day average (718.1), so a hypothetical trade would have exited at the 23 Nov close.
- This is the first forward observation, recorded only; no trade was placed and no paper book exists for this rule.


## PART AS (filed 2026-11-25 10:56 AEST, clock-read, BEFORE it is run): the three-type dip-buy, contract chosen per type
**Owner:** "Optimise those and show me wr expected return occurrence".

**Types** (checked in this order at each close; one position at a time, one account; exit always at the first close above the 5-day average):
- **F, fear dip:** 2-day RSI sum < 35 and VIX close >= 30 (no 200-day condition).
- **D, deep dip:** a v1.2 signal with the close below the lower Bollinger band (20, 2) OR a BG3 big drop (day return <= -1.5 x the prior 20-day sd), and VIX < 30.
- **O, ordinary dip:** any other v1.2 signal (VIX < 30).

**Optimisation:**
- Per type, 15 contracts: strike {0.95, 0.97, 0.99, 1.00, 1.02} x spot, nearest expiry >= {7, 14, 21} days. Buy at the ask, sell at the bid, SPY EOD quotes 2014-2025.
- **Choice rule (fixed now):** the contract with the highest LOWER of its two half-means (2014-19, 2020-25), so it must do well in both periods; ties go to the higher overall mean.
  - Type F has only about 3 trades in 2014-19, so its choice uses the overall mean, with at least 15 trades.
- The choice is made on the same data it is reported on (in-sample). The out-of-sample check is the 1994-2013 Black-Scholes estimate of each chosen contract (volatility = VIX / 100, no skew, buy at 1.03 x, sell at 0.97 x), labelled as an estimate.

**Reported per type:**
- trades a year (1994-2026 on shares; 2014-25 with options) and the average days held;
- shares: win rate and mean return a trade;
- chosen call: win rate, mean and median return on premium, worst trade;
- the growth-maximising share of the account, and the account at 5% / 10% a trade with its largest drop;
- for the combined book: the expected return a year at 5% and 10% sizing.

**Reading:** descriptive (no pass / fail). The chosen contracts are labelled "chosen on 2014-25". A type whose estimated 1994-2013 mean is below 0 is labelled "not supported out of sample".

### PART AS RESULT (25 Nov 2026 ~11:40 AEST; `optB_partAS_three_types_v1.py` -> `optB_out_v1\optB_partAS_run.log`, `optB_partAS_result_v1.json`). In-sample choice; 1994-2013 = Black-Scholes estimate (no skew)

| Type | Shares 1994-2026: trades/yr, held, win, mean | Chosen call (on 2014-25) | Call 2014-25: trades/yr, win, mean (median), worst | 2014-19 / 2020-25 mean | Estimate 1994-2013: mean, win |
|---|---|---|---|---|---|
| F fear | 2.1/yr, 3.3 d, 76%, +1.74% (worst -10.8%) | 1.02 x, >= 7 d | 1.5/yr, 72%, +53.2% (+50.0%), -100% | +98.9% (2) / +47.5% (16) | +13.5%, 55% (+4.7% without 2 best) |
| D deep | 1.8/yr, 3.1 d, 80%, +0.93% | 1.02 x, >= 7 d | 2.2/yr, 62%, +45.1% (+41.4%), -104% | +43.5% / +47.4% | +1.9%, 39% (-9.6% without 2 best) |
| O ordinary | 4.5/yr, 2.8 d, 78%, +0.54% | 0.95 x, >= 21 d | 4.3/yr, 71%, +3.7% (+9.8%), -47% | -4.2% / +10.4% | +1.4%, 66% |

- **Every D contract is positive in both halves** (+7.6% to +43.5% in 2014-19). **Every O contract is negative in 2014-19.** Type O is weak for calls.
- **Combined book 2014-2025 (all three types, one account):**
  - 5% a trade: $10k -> $29,189, +9.4% a year, largest drop 9.3%.
  - 10% a trade: $72,553, +18.0% a year, drop 18.6%.
  - Losing years 2014 / 2018 / 2023 (-1% to -17% at 10%).
- **Caveats:**
  - The contracts were chosen on the years shown (in-sample).
  - The 1994-2013 estimates are weaker, especially for D's out-of-the-money call (39% winners), though Black-Scholes without skew likely overprices out-of-the-money calls.
  - Type F has only 2 trades in 2014-19.


### PART AO RESULT (25 Nov 2026 11:03 AEST, clock-read; `optB_partAO_spx_rerun_v1.py` -> `optB_out_v1\optB_partAO_run.log`, `optB_partAO_result_v1.json`; data `optB_out_v1\spx\spx_close_dipbuy.parquet`, 698 of 700 days, 409,797 closing quotes): INCOMPLETE BY THE FIXED RULE, BECAUSE OF THE >=45-DAY LINES ONLY; EVERY OTHER LINE MATCHES SPY CLOSELY AND GIVES THE SAME PICTURE

**Data:**
- The pull cost about US$1.3, with 36 timed-out days retried.
- 2 days are empty (2017-07-03 and 2021-11-26): early closes at 13:00, outside the 15:50-16:00 window.
- 99.9% of the closing quotes are from the 15:59 minute.

**Why INCOMPLETE:**
- Every >=45-day line misses 12-13 of 84-101 trades (13%), all in 2014-15.
- In those years SPXW listed no expiry 45 or more days out. Only the AM-settled SPX monthlies did, and the plan excludes those.
- All other lines miss 0-2 trades. The Part AN lines miss 0-5 of 135 (at most 3.7%).
- By the rule as filed (run level), no verdict is drawn.
- The Part AH "chosen on discovery" step is the part this breaks:
  - with too few 45-day trades, v1.2's choice moved from 0.97 x >=45d (SPY, which failed) to 0.97 x >=21d ("beats reference" on SPX);
  - that change comes from the missing data, not from SPX, and is NOT a finding.

**Descriptive comparison (not a verdict).** Mean return on premium a trade, SPX vs SPY:

| Line | 2014-19 SPX | 2014-19 SPY | 2020-25 SPX | 2020-25 SPY |
|---|---|---|---|---|
| v1.1 1.00 x >=7d | -0.5% | -0.2% | +18.4% | +19.8% |
| v1.2 1.00 x >=7d | -3.1% | -1.4% | +34.2% | +39.4% |
| v1.2 0.99 x >=21d | -2.3% | -2.3% | +14.3% | +16.7% |
| v1.1 BG3 (big drop for its volatility) 1.00 x >=7d | +10.2% | +7.0% | +13.2% | +11.5% |
| v1.2 BG3 1.00 x >=7d | +14.8% | +10.6% | +26.6% | +29.3% |
| v1.2 BG3 0.99 x >=21d | +8.0% | +6.8% | +11.8% | +13.3% |

- The SPY stand-in was good:
  - every line has the same sign on SPX as on SPY in both halves;
  - SPX is mostly 1-5 points of premium lower in 2020-25, and close in 2014-19.
- Calls still lose in 2014-19 and win in 2020-25, on SPX as on SPY.
- **Big-drop days (Part AN):**
  - On SPX, as on SPY, no definition passes: BG1 is a candidate in 1 of 4 cells, the others in 0 of 4.
  - BG3 is again positive in BOTH halves in all 4 cells, but below the unfiltered line in 2020-25. That observation is unchanged and still unconfirmed.
- To complete the run, file an amendment first that allows the SPX AM monthlies for 45-day expiries before 2016 (they are in this pull on third Fridays and in the full chain). The full-chain pull cannot add SPXW expiries that were never listed.


## PART AP (filed 2026-11-25 11:18 AEST, clock-read, BEFORE any run): decide at 15:55 with the 15:55 price, trade at the 15:55 option quote

**Owner, 25 Nov:** "Yes" (to the 15:55 decision check). This tests how much the backtests gain from deciding on the 16:00 close while trading at the 15:59 quote.

**Data:**
- SPY 1-minute bars `train2:~/opt_lab/market_data/hf_spy_stock_1m.parquet` (2016-01-04 to 2026-01-14).
- SPX option quotes at 15:55 from the Part AO pull (`~/spxopt/data`): the last row stamped at or before 15:55 New York.
- **Window: 2016-2025 only.** There are no SPY minute bars for 2014-15. Halves: 2016-19 and 2020-25.

**Decision at 15:55 on day t, fixed now:**
- Today's SPY close is replaced by the 15:55 price: the close of the bar starting 15:54.
- Today's open = the 09:30 bar's open. Today's high / low = the max / min over the bars from 09:30 to 15:54.
- Adjusted and dividend handling as in the engine.
- Every indicator is recomputed with ONLY day t's values changed: RSI(2) and its 2-day sum, the 200- and 5-day averages, EMA 20/60/120/250 and their breaks, EMA20/60 rejections on day t (days t-5..t-1 are actual), BG3 (day return vs the 20-day volatility before t).
- Check before use: with the actual close put in, this code must reproduce the engine's entry and exit masks exactly. If not, stop.
- Entry: v1.1 / v1.2 (and BG3) masks from these values. Exit: the first later day whose 15:55 price is above its 15:55 5-day average.
- One position at a time.

**Execution:**
- Buy at the 15:55 ask, sell at the 15:55 bid.
- Strike chosen against the index estimated at 15:55: prior SPX close x SPY 15:55 / prior SPY close.
- Same expiry rules, strike tolerance and costs as Part AO; SPXW only.
- Trades on days that are not in the downloaded set are counted. If more than 5% of a line's trades are missing, those days are pulled first (cap US, within the owner's US$30) before any result is read.

**Compared with:** the close version (16:00 signals, 15:59 quotes) recomputed on the same 2016-2025 window. Lines: v1.1 and v1.2 x {1.00 x >=7d, 0.99 x >=21d}, plus v1.1 BG3 and v1.2 BG3 at 1.00 x >=7d.

**Reading (fixed now):**
- "Close timing matters little" if, on every line and in both halves, the 15:55 mean return on premium is within 5 points of the close version's AND has the same sign.
- Otherwise every earlier option conclusion is restated with the 15:55 numbers.
- Also reported:
  - signal agreement: the share of close-version entries that also fire at 15:55, and the extra entries;
  - trade count;
  - account at 10% of equity a trade.


### PART AP RESULT (2026-11-25 11:23 AEST, clock-read; `optB_partAP_1555_v1.py` -> `optB_out_v1\optB_partAP_run.log`, `optB_partAP_result_v1.json`): BY THE FIXED READING "CLOSE TIMING MATTERS LITTLE" = FALSE, BECAUSE 2 OF 12 LINE-HALVES DIFFER; NEITHER DIFFERENCE MAKES THE RESULTS WORSE. DECIDING AT 15:55 DOES NOT WEAKEN THE DIP-BUY CALLS
- **Check:** the 15:55 code, given the actual close, reproduced the engine's entry and exit masks with 0 mismatches over 2016-2025.
- **Missing quotes:**
  - The first run missed up to 8.8% of a line's trades (days not in the Part AO pull). As filed, those 13 days were pulled first: about US$0.02, all 13 saved.
  - After that the most a line misses is 3.6%, below the 5% rule.
  - The remaining misses are days without a SPY 15:55 bar (15 trading days, mostly early closes).
- **Signal agreement:** 15:55 and close agree on 78 of 85 v1.1 entries (7 close-only, 3 at 15:55 only), and on 64 of 70 v1.2 entries (6 / 4).
- **Mean return on premium a trade (n), close version vs 15:55 version:**

  | Line | 2016-19 close | 2016-19 15:55 | 2020-25 close | 2020-25 15:55 |
  |---|---|---|---|---|
  | v1.1 1.00 x >=7d | +2.3% (33) | +1.0% (33) | +18.4% (51) | +19.0% (46) |
  | v1.1 0.99 x >=21d | +0.9% (33) | +0.4% (33) | +6.4% (52) | +5.9% (47) |
  | v1.2 1.00 x >=7d | +6.3% (27) | +5.6% (27) | +34.2% (43) | **+40.2% (39)** |
  | v1.2 0.99 x >=21d | +0.1% (27) | **-0.4% (27)** | +14.3% (43) | +13.8% (41) |
  | v1.1 BG3 1.00 x >=7d | +26.3% (11) | +25.4% (10) | +13.2% (21) | +8.4% (17) |
  | v1.2 BG3 1.00 x >=7d | +39.7% (8) | +38.6% (7) | +26.6% (15) | +27.3% (13) |

- **The two DIFFERS cells:**
  - v1.2 1.00 x 2020-25 is 6 points BETTER at 15:55.
  - v1.2 0.99 x 2016-19 flips from +0.1% to -0.4%: a sign change on a number that is about zero either way.
  - Every other cell is within 5 points with the same sign.
  - v1.1 BG3 2020-25 is lower by 4.8 points, just inside the limit.
- **Restated, as the reading requires:**
  - The earlier option conclusions hold with 15:55 numbers: calls on dip-buy signals about break even in 2016-19 and make money in 2020-25; v1.2 is ahead of v1.1.
  - The close-versus-15:55 gap is not a hidden advantage of the backtests.
  - 2014-15 is not covered: there are no SPY minute bars for those years.


## PART AT (filed 2026-11-25 11:24 AEST, clock-read, BEFORE the SPX data is read): fear-dip calls and stock-replacement calls on real SPX quotes
**Data:** narrow Databento pull (`spx_plan_fear_sr_v1.json`, estimate $0.28, cap $1) into train2 `~/spxopt/data_fsr`, closing quote = the last row before 16:00. Spot = S&P 500 close (^GSPC). SPXW only. Cost 0.02 points a side. Strike = nearest listed to mult x spot within 10 points (20 points at 0.92-0.95 x).

**Lines:**
- **Fear dips (Part AQ signals):** strikes {1.00, 1.02, 1.03, 1.05, 1.10} x, nearest expiry >= 7 days, sold at the dip-buy exit (X_rule).
- **Stock replacement (its own pre-registration):** v1.2 0.95 x >= 21 d (the lead) and the primary v1.2 0.95 x >= 45 d.

**Reading (fixed):**
- **Fear dips:** HOLD on SPX if the ATM line's mean return on premium is > 0 and stays > 0 without its 2 best trades.
- **Stock replacement:** the lead HOLDS if its mean is > 0 in both 2014-19 and 2020-25 and > 0 without each year's 2 best trades (as on SPY).
- Every line is shown beside its SPY figure. Missing-quote drops are counted; more than 10% on a line makes that line INCOMPLETE.


## PART AU (filed 2026-11-25 11:37 AEST, clock-read, BEFORE it is run): smarter exits and rolling short calls
**Owner:** "Optimise the parameter is can sell early and no more ups why wait and sometimes extending to 5 days might better by rolling off to a later call".

**Signals:** v1.2 (one at a time) and fear dips F (2-day RSI sum < 35, VIX >= 30), each on its own.

**Exits (decided and filled at a close; t = days after entry; adjusted close):**
- **X0** (today's rule): the first close above the 5-day average.
- **X1 "sell when the ups stop":** the first close below the previous close, once the position has been in profit at an earlier close; or X0, whichever comes first. Cap 10 days.
- **X2 "let it run":** at X0, keep holding while each close is higher than the one before; sell at the first close not higher. Cap 5 extra days after X0, 10 in all.
- **X3 / X4:** fixed holds of 2 / 5 trading days (references; also candidates).

**Choice (fixed now, on years these exits have never been tried on):**
- Per signal set, pick the exit with the highest ESTIMATED ATM >= 7 day call return on 1994-2013. The estimate is Black-Scholes with VIX / 100, about 9 days at entry, buy at 1.03 x, sell at 0.97 x, as in Part AR.
- **CONFIRMED** if the chosen exit beats X0 on 2014-2025 REAL SPY quotes (ATM >= 7 d) in the mean return a trade, in BOTH halves for v1.2 (Type F has too few trades in 2014-19, so its whole-period mean is used), AND its shares mean on 2014-2026 is no worse than X0's.

**Rolling (real quotes 2016-2025; SPY has had short expiries since 2016):**
- **R0:** ATM >= 7 d, held to the exit.
- **R1:** ATM nearest expiry >= 1 day. If the trade is still open at that expiry, sell at its last close and buy the nearest >= 1 day ATM call at the same close (reinvest the proceeds); repeat until the exit.
- Compared under X0 and under the chosen exit: mean, winners, the account at 10% / 25%.
- **R1 is BETTER** if its mean beats R0's under the same exit for both signal sets.

### PART AU RESULT (25 Nov 2026 ~12:30 AEST; `optB_partAU_exits_roll_v1.py` -> `optB_out_v1\optB_partAU_run.log`, `_result_v1.json`)
**Choice on 1994-2013 (estimate):** X4 (fixed 5 days) for both sets.
- v1.2: X4 +6.8% vs X0 +5.9%.
- F: X4 +25.1% vs X0 +14.7%.
- X1 "sell when the ups stop" was the worst non-fixed exit: v1.2 +0.4%, shares +0.52% vs +0.80%.
- X2's v1.2 estimate is NaN (a missing value in the estimator); it was not chosen.

**Confirmation on 2014-2025 real SPY quotes (ATM >= 7 d): CONFIRMED for both.**
- v1.2 X4: -0.1% (2014-19) / +50.3% (2020-25) vs X0 -1.4% / +39.4%; shares +0.64% vs +0.57%.
- F X4: +41.9% vs +36.6% (shares +2.70% vs +1.56%).
- **The cost:** winners fall (v1.2 65% -> 51%, F 74% -> 65%) and the 10% account drop grows (v1.2 2016-25: 36% vs 29%).
- On real quotes F X1 had the highest mean (+47.0%), but X1 was not chosen on 1994-2013; noted only.

**Rolling to 1-day calls (R1): MUCH WORSE in every case.** The rolls lose to spread and decay.
- v1.2 X0: +20.3% mean but 46% winners; 10% sizing $20.8k (drop 60%) vs R0 $47.3k (29%).
- F X4 R1: -29.4% a trade.
- Use one call with >= 7 days, which covers a 5-day hold without rolling.


## PART AV (filed 2026-11-25 11:39 AEST, clock-read, BEFORE it is run): the owner's reversal rule as the dip-buy EXIT
**Owner:** "Use another strategy to help determine this. Like reversal".

**Reason:** Layer 4 showed the owner's 15-minute bearish signal marks real swing tops (hit 53-59% of the time vs 24% for any bar, 8 of 8 years). Used as an exit, it could sell near the top of the bounce instead of at a fixed rule. The rule is confidential and runs on the laptop only.

**Top signal (15-minute bars, as in `reversal_0dte_quotes_v1.py`):**
- **R_main bear:** close > upper band (20, 2), RSI(6) > 80, NEW0 mid > 80 and 1-hour RSI(6) > 80.
- **R_doc bear:** close > upper band, RSI(6) > 80 and NEW0 mid > 80.

**Exits (daily trades from `stitched_daily_now.csv`; entries 2016-01-04 .. 2023-12-20, the years of the 1-minute panel):**
- **Y1:** sell at the close of the first day after entry with an R_main top signal at any 15-minute bar; if none, sell at day 5 (as X4).
- **Y2:** sell at the EARLIER of X0 (first close above the 5-day average) and an R_main top-signal day; cap 10 days.
- **Y3:** as Y1 with R_doc.
- **References:** X0 and X4 (fixed 5 days).

**Measured:** v1.2 and fear dips F (one at a time):
- ATM >= 7 d call at the close (SPY EOD quotes; the exit is at the signal day's CLOSE, because the quotes are end-of-day);
- SPY shares at the close;
- information only: shares sold at the top-signal bar itself, to show what intraday timing would add.

**Reading (fixed):**
- A Y exit is BETTER if, for v1.2, its call mean beats BOTH X0 and X4 in BOTH 2016-19 and 2020-23, AND its shares mean beats both over 2016-2023.
- Fear dips (about 15 trades) are reported only.
- Three exits tried; small samples. A "better" result here would still need checking on later years (the 2024-26 panels).

### PART AV RESULT (25 Nov 2026 ~12:45 AEST; `optB_partAV_reversal_exit_v1.py` -> `optB_out_v1\optB_partAV_run.log`, `_result_v1.json`): NOT BETTER (0 of 3)
- **v1.2 calls 2016-19 / 2020-23:**

  | Exit | Calls 2016-19 | Calls 2020-23 | Shares 2016-23 |
  |---|---|---|---|
  | X0 | +4.6% | +39.3% | +0.55% |
  | X4 | +13.0% | +41.5% | +0.60% |
  | Y1 | +15.6% | +32.7% | +0.51% |
  | Y2 | +4.6% | +39.3% | +0.55% |
  | Y3 | +9.8% | +22.8% | +0.36% |

- **Y2 is almost identical to X0:** the top signal comes before the 5-day-average exit in only 6% of trades.
- **Y1 exits on a top signal in 33% of trades:** it helps a little in 2016-19 but cuts 2020-23 winners. Selling at the signal bar itself gives +0.47% on shares, so there is no intraday gain either.
- **Y3 (looser top) exits too early,** on 66% of trades. It is the worst.
- **Fear dips (18 trades, info only):** X4 is the best (+38.6% calls, +2.35% shares); Y3 has the most winners (81% in 2020-23).
- **Reading:** the owner's top signal marks 15-minute swing tops, but the dip-buy bounce usually continues past them. A fixed 5-day hold or the 5-day-average exit stays.


## PART AW (filed 2026-11-25 11:42 AEST, clock-read, BEFORE it is run): a dynamic hold set by the layers
**Owner:** "Do a dynamic hold the number of holding days needs to be determined based on layers".

**Layers used** (daily bars, dividend-adjusted, all causal; `context_lib.layer1` with N = 3 as frozen for daily):
- **Layer 1:** the last CONFIRMED swing high before entry (the high the market dipped from), and the daily state (+2 / +1 = the close has broken above the last swing high).
- **Volatility layer:** VIX at entry.

**Dynamic exits:**
- **D1 "back to the prior high":** sell at the first close at or above the last confirmed swing high known at entry; otherwise at day 10.
- **D2:** D1 capped at day 5.
- **D3 "trend resumed, keep going":** hold to X0. If at X0 the daily Layer 1 state is +1 / +2 (the close is above the last swing high), keep holding until the state falls to 0 or below, or day 10; otherwise sell at X0.
- **D4 "days from volatility":** hold N = clip(round(5 x VIX / 20), 2, 10) trading days, fixed at entry (bigger fear, bigger and slower bounce: AU found 5 days beat 3 for fear dips).
- **References:** X0 and X4.

**Calls:** ATM, nearest expiry >= 14 days for EVERY exit (so 10-day holds are not cut by expiry).
- 1994-2013: Black-Scholes estimate, about 16 days at entry, VIX as volatility, 1.03 / 0.97 costs.
- 2014-2025: real SPY quotes.

**Choice and reading (fixed, as Part AU):**
- Per signal set (v1.2, F), choose the exit with the highest 1994-2013 estimated call mean, among D1-D4 and X0 / X4.
- **CONFIRMED** if, on 2014-2025 real quotes, the chosen exit beats X0 AND X4:
  - v1.2: the call mean in both halves, and the shares mean over 2014-2026 is no worse;
  - F: the whole-period call mean and the shares mean.
- If X0 or X4 is chosen, the layers add nothing.

### PART AW RESULT (25 Nov 2026 ~13:05 AEST; `optB_partAW_dynamic_hold_v1.py` -> `optB_out_v1\optB_partAW_run.log`, `_result_v1.json`): NOT CONFIRMED; the fixed 5-day hold stays best
**Chosen on 1994-2013 (estimate):** D4 (days from VIX) for both sets.
- v1.2: D4 +8.9% vs X4 +6.1%; D1 and D3 negative.
- F: D4 +22.2% vs X4 +13.4%.

**Real quotes 2014-2025 (ATM >= 14 d):**
- **v1.2:** D4 -0.2% / +29.7% (52% winners) vs X4 +2.9% / +35.0% (57%) vs X0 -4.1% / +25.9% (68%). D4 does not beat X4. NOT CONFIRMED.
- **F:** D4 +36.8% (60% winners, held 8.8 d, 10% drop 17.6%) vs X4 +37.5% (76%, 5 d, drop 9.2%). NOT CONFIRMED.

**Other layer exits:**
- D1 "back to the prior high" holds 7.6-9.6 days and is worse for calls (v1.2 2014-19 -13.0%), although best on shares. The time decay over the longer hold eats the gain.
- D3 "trend resumed" is worse too.

**Reading:** the layers did not find a better hold length than a fixed 5 days. Longer, target-based holds help shares but cost calls their time value.
- **Owner, 25 Nov ~13:10 AEST:** "we stick with spy for this strategy", so the dip-buy calls are SPY. Same-day / low-capital strategies may use SPX.


## PART AX (filed 2026-11-25 11:46 AEST, clock-read, BEFORE it is run): far out-of-the-money calls with longer expiry on dips
**Owner:** "look into far otm for longer weeks in dip buying because rebounce expected to be huge".

**Disclosure:** Part AQ (fear dips) showed:
- OTM calls HELD TO EXPIRY lose;
- OTM sold at the dip-buy exit with >= 30 d: 1.05 x +42.6%, 1.10 x +39.4% a trade.

**Grid (SPY EOD quotes 2014-2025):**
- Signals: F (fear), D (deep, Part AS), v1.2. One at a time, each set on its own.
- Strike {1.03, 1.05, 1.07, 1.10} x the signal close (nearest within max($2, 0.6% of spot)).
- Nearest expiry >= {14, 30, 45, 60} days.
- Exits X0 (first close above the 5-day average) and X4 (5 trading days).
- Buy at the ask, sell at the bid, $0.007 a side.

**Baseline:** ATM >= 7 d with the same exit.

**Reported per cell:**
- n, mean, median, winners, the best trade multiple, the mean without the 2 best trades;
- 2014-19 / 2020-25 (D, v1.2);
- the account at 10% with its largest drop.
- For the best cell per set (highest mean without the 2 best trades), the 1994-2013 Black-Scholes estimate (VIX as volatility, no skew; labelled; likely unreliable for far strikes).

**Reading (fixed):** a far-OTM cell is BETTER than the baseline only if:
- its mean without the 2 best trades beats the baseline's, AND
- its 10%-sizing largest drop is no more than 1.5 x the baseline's;
- for D and v1.2, also positive in both halves.

### PART AX RESULT (25 Nov 2026 ~13:30 AEST; `optB_partAX_far_otm_v1.py` -> `optB_out_v1\optB_partAX_run.log`, `_result_v1.json`)
**Fear dips (F): far OTM with LONGER expiry is BETTER than ATM 1 week** (many cells pass).
- **Baseline ATM >= 7 d:**
  - exit X0: +36.5% a trade, 75% winners, +23.4% without the 2 best, 10% drop 11.8%;
  - exit X4: +42.1%, 67%, +18.9%, drop 14.6%.
- **1.05 x >= 30 d:**
  - exit X0: +42.2%, 74% winners, +32.1% without the 2 best, drop 9.8%;
  - exit X4: +50.9%, 75%, +32.1%, drop 8.1%, best 3.9x.
- **1.03-1.10 x at 45-60 d** are also better at X4, with drops of 4.6-9.6%.
- Far OTM with SHORT expiry (14 d) is worse: 1.10 x 14 d X4 -24.7%.
- The best single trade in any F cell was 6.8x. No 10x.

**Deep dips (D) and v1.2: far OTM is NOT better in any cell.**
- 1.05 x and beyond lose in 2014-19.
- The bounce of an ordinary or deep dip is too small for far strikes.

**1994-2013 Black-Scholes estimates** for the best cells are about 0 to -3%: F 1.05 x 30 d -1.5% (53% winners). Black-Scholes with VIX as volatility and no skew misprices far strikes, so this is not reliable either way.

**Reading:** far OTM with 30-60 days works ONLY on fear dips (VIX >= 30), where the rebound is big; about 5% OTM, >= 30 d, sold at the bounce or after 5 days.


## PART AY (descriptive, 25 Nov 2026 ~13:50 AEST; no verdict; `optB_partAY_fill_prices_v1.py` -> `optB_out_v1\optB_partAY_run.log`): fill prices for the fear-dip calls
- **5% OTM >= 30 d** (21 trades with quotes on both days):
  - median premium $354 a contract (range $169-$1,065);
  - median spread 2.7% of mid at entry ($0.10 a share) and 1.2% at exit ($0.05); the worst entry spread was 101.8% of mid (one day).
  - Mean a trade by fill:
    - at the mid both sides: +49.5%;
    - half the half-spread: +47.2%;
    - buy at the ask / sell at the bid: +45.1%;
    - 10% above the ask: +31.9%;
    - 20% above the ask: +20.9%.
- **ATM >= 7 d (for comparison):** median $734, spread 0.9% at entry / 2.8% at exit. Mid +45.4%, at the ask / bid +40.7%.
- **Reading:** on SPY the spread costs about 4 points of the per-trade mean (mid vs ask / bid). Overpaying the ask costs far more than the spread. The wide-spread day is the risk to guard against.


## PART BA (filed 2026-11-25 12:19 AEST, clock-read, BEFORE it is run): position size for Dip-buy calls v2.0 (owner: up to 40% a trade)
**Owner:** "40% allowed up to for a trade determine optimised level need a study for this".

**Trades:** v2.0 as one account, one position at a time (STRATEGY_2026-11-25_dip-buy-calls-v2.0.md):
- A: 1.05 x >= 30 d, 5 days;
- B: 1.02 x >= 7 d, normal exit;
- C: 1.00 x >= 7 d, normal exit.

**Returns per trade:**
- 2014-2025: real SPY quotes (ask in, bid out).
- 1994-2013: Black-Scholes ESTIMATE with VIX x the calibrated skew factor clip(0.80 - 2 x (K/S - 1), 0.55, 1.0), buy at 1.03 x, sell at 0.97 x. Labelled.

**Sizes tried:** each trigger's share of the account in premium, f_A, f_B, f_C in {0, 5, 10, ..., 40}%.

**Simulation:**
- 10-year paths built by drawing 10 calendar years with replacement from 1994-2025 (32 years). Each year's trades are kept in their real order.
- 20,000 paths per size set, starting at $5,000.

**Choice (fixed now):** the size set with the highest MEDIAN 10-year end, subject to:
1. the chance of a drop of more than 50% from a peak at some point is <= 10%;
2. the chance of ending the 10 years below $5,000 is <= 20%.

**Also reported:**
- the growth-maximising (Kelly) share per trigger on the pooled trades;
- the same choice using only the 2014-2025 years (real quotes);
- the chosen set's median / 10th / 90th percentile one-year and 10-year results.

The sizes are rounded to the 5% grid. This sets a size; it is not a test of the strategy.

### PART BA RESULT (25 Nov 2026 ~14:40 AEST; `optB_partBA_sizing_v1.py` -> `optB_out_v1\optB_partBA_run.log`, `_result_v1.json`, `_grid_*.csv`)
**Trade returns:**
- 1994-2013 estimate (skew-calibrated): A 52 trades +35.7% (50% winners), B 33 +49.4% (55%), C 86 +15.4% (66%).
- 2014-25 real: A 19 +46.6% (74%), B 26 +45.1% (62%), C 53 +13.8% (64%).
- Growth-maximising share, each trigger alone: A 0.42, B 0.32, C 0.32.

**CHOSEN (fixed rule, all years 1994-2025): A 15% / B 10% / C 5%.**
- $5,000 after one year: 10th pct $4,102, middle $5,660, 90th $9,482.
- After 10 years: 10th $8,677, middle $32,614, 90th $160,289.
- Chance of a >50% drop: 8.0%; of ending below $5,000: 2.7%; typical worst drop 32.9%.

**Real quotes only (2014-25, the years the contracts were chosen on, so optimistic): A 40% / B 15% / C 5%.** Middle 10-year end $146,852; >50% drop 4.1%.

**Reference sets (all years):**

| Size set (A / B / C) | 10-year middle | Chance of a >50% drop |
|---|---|---|
| 10% / 10% / 10% | $32,238 | 10% |
| 20% / 20% / 0% | $42,037 | 48% |
| 25% / 25% / 10% | $94,027 | 76% |
| 40% / 40% / 40% | $174,778 | 100% |
| 40% / 40% / 0% | $64,029 | 98% |

**Reading:** use A 15% / B 10% / C 5% (the pre-registered choice). 40% fits the 2014-25 data for fear trades only; across the older years it almost surely brings a >50% drop.


## PART BB (filed 2026-11-25 12:39 AEST, clock-read, BEFORE it is run): more deep-dip trades
**Owner:** "i only get to trade 2 times a year anyway for the deep dip can we seek to optimise it or increase".

**Variants of trigger B** (VIX < 30 always; call 1.02 x >= 7 d; normal exit; one at a time, each on its own):

| Variant | Definition |
|---|---|
| B0 (current) | v1.2 AND (close < BB(20, 2) OR day fall >= 1.5 x the 20-day sd) |
| B1 looser depth | v1.2 AND (close < BB(20, 1.5) OR day fall >= 1.0 x sd) |
| B2 v1.1 base | v1.1 (no rejection skip) AND the B0 depth |
| B3 book base | v1.0 (no EMA filters) AND the B0 depth |
| B4 looser dip | 2-day RSI sum < 50, above the 200-day, v1.2 EMA filters, AND the B0 depth |
| B5 any trend | B0 without the 200-day condition (the RSI dip + depth + EMA filters, VIX < 30) |

**Measured:**
- SPY real option quotes 2014-2025: trades a year, winners, mean a trade, halves 2014-19 / 2020-25, and the money a year at 10% sizing (mean of log(1 + 0.10 r) summed per year).
- SPY shares 1994-2013 (years before the options): mean and winners.

**Reading (fixed):** a variant is BETTER than B0 only if:
- its money a year at 10% sizing beats B0's in BOTH halves;
- its call mean is > 0 in both halves;
- its 1994-2013 share mean is > 0 with >= 60% winners.

Several variants can pass. The one with the most trades a year among those passing is the recommendation.

### PART BB RESULT (25 Nov 2026 ~14:55 AEST; `optB_partBB_more_deep_v1.py` -> `optB_out_v1\optB_partBB_run.log`): KEEP B0 (no variant better)

| Variant | Trades/yr | Winners | Calls 2014-19 / 2020-25 | Money a year at 10% (2014-19 / 2020-25) | Shares 1994-2013 |
|---|---|---|---|---|---|
| B0 current | 2.8 | 61% | +38.0% / +39.0% | +8.9% / +7.9% | +0.92%, 75% winners |
| B1 looser depth | 4.1 | 55% | +0.6% / +35.8% | -2.1% / +12.1% | |
| B2 v1.1 base | 3.4 | 56% | +26.2% / +21.6% | +7.2% / +4.4% | |
| B3 book base | 3.7 | 57% | +22.5% / +20.5% | +6.7% / +4.0% | |
| B4 RSI2 < 50 | 3.8 | 61% | +13.1% / +38.5% | +3.3% / +10.7% | |
| B5 any trend | 3.8 | 52% | +25.5% / +22.3% | +7.8% / +5.1% | |

- Every looser version adds about 1 trade a year, but each extra trade is weaker. None earns more per year in both halves.
- B1 and B4 do better only in 2020-25.


## PART BC (filed 2026-11-25 12:52 AEST, clock-read, BEFORE it is run): position management for the deep-dip trigger (B)
**Owner:** "Go do research position management is important" (after the 18 Aug, 10 Sep and 30 Sep 2021 losers).

**Base M0:** B0 signal (v1.2 + depth, VIX < 30), call 1.02 x >= 7 d, exit X0 (first close above the 5-day average).

**Variants (each fixed now):**

| Variant | Change from M0 |
|---|---|
| M1 | entry only if the signal day's fall is at least -1.0% (plain size) |
| M2a | contract ATM >= 14 d (more time, keeps more of a small bounce) |
| M2b | contract 0.97 x >= 21 d (in the money) |
| M3 | time stop: sell at the close of day 3 if X0 has not come |
| M4 | SPY target: sell at the first close >= the entry close x 1.01, or X0, whichever is first |
| M5 | M4 + M3 |
| M6 | M1 + M2a + M5 |

**Choice (as Part AU):** the variant with the highest estimated call mean on 1994-2013. The estimate is Black-Scholes with VIX x the calibrated skew factor, buy at 1.03 x, sell at 0.97 x; never tried on these years.

**CONFIRMED** if, on 2014-2025 real SPY quotes, the chosen variant beats M0 in the money a year at 10% sizing (mean of log(1 + 0.10 r) summed per year) in BOTH halves (2014-19, 2020-25).

**Also reported:**
- every variant's real-quote winners, mean, and money a year;
- the same exits (M3, M4 with a +2% target, M5) on the fear trigger A (1.05 x >= 30 d, 5-day base), for information only.

### PART BC RESULT (25 Nov 2026 ~15:25 AEST; `optB_partBC_position_mgmt_v1.py` -> `optB_out_v1\optB_partBC_run.log`, `_result_v1.json`): NOT CONFIRMED; keep M0
- **Chosen on 1994-2013:** M1 (fall >= 1%), est +36.3% vs M0 +34.3%.
- **On real quotes M1 fails 2014-19:** money -1.9% a year vs M0 +8.9%; winners 48%. NOT CONFIRMED.

**Real quotes 2014-2025** (money a year at 10% sizing, 2014-19 / 2020-25):

| Variant | Winners | Mean | Money a year | Note |
|---|---|---|---|---|
| M0 base | 61% | +38.5% | +8.9% / +7.9% | |
| M2a ATM >= 14 d | 69% | +17.4% | +4.9% / +3.6% | more time: more winners, much less money |
| M2b 0.97 x >= 21 d | 73% | +9.6% | +2.6% / +2.5% | in the money: more winners, much less money |
| M3 time stop day 3 | 59% | +36.4% | +9.6% / +6.7% | |
| M4 SPY +1% target | 64% | +31.3% | +8.9% / +5.1% | |
| M5 | 62% | +29.3% | +9.6% / +3.8% | |
| M6 | 62% | +6.7% | -1.2% / +3.0% | |

- No variant beats M0 in both halves. Rules that raise the win rate (target, more time, in the money) cut the money.

**Fear trigger (information only):**

| Exit | Winners (real) | Mean | Money a year (2014-19 / 2020-25) | 1994-2013 estimate |
|---|---|---|---|---|
| 5-day base | 75% | +50.9% | +2.3% / +13.2% | +36.7% |
| SPY +2% target | 85% | +58.6% | +1.8% / +16.7% | +19.7% |

The +2% target looks better on 2014-25 but worse on the older years. Not adopted.


## PART BD (filed 2026-11-25 12:54 AEST, clock-read, BEFORE it is run): combined position management with partial exits (scale out)
**Owner:** "none of those has to be mutually exclusive you know".

The position is split in two equal halves, each managed by its own rule. The trade's return is the average of the halves.

**Deep dip B** (1.02 x >= 7 d):

| Design | Half 1 | Half 2 |
|---|---|---|
| S1 | sold at the first close where the call bid >= 1.5 x the price paid | the base exit X0 |
| S2 | sold at the first close where SPY >= the entry close x 1.01 | X0, capped at day 5 |
| S3 | X0 | held to day 5 (lets one half run) |
| S4 | as S1 | X0, plus a break-even stop: once half 1 is sold, half 2 is sold at the first close where the call bid <= the price paid |

If a half's trigger never comes, it is sold at X0 (or at day 5 where stated, or at the last close before expiry).

**Fear dip A** (1.05 x >= 30 d, base 5 days): the same four designs, with X0 replaced by the 5-day exit and the SPY target at +2%.

**Choice and reading (as Part BC):**
- Per trigger, choose the design with the highest 1994-2013 estimated mean (Black-Scholes with the skew factor).
- **CONFIRMED** if it beats the trigger's base in the money a year at 10% sizing in BOTH halves (2014-19, 2020-25) on real SPY quotes.
- Also reported: winners (a trade with a net gain), the mean, and the share of trades where half 1 was sold early.

### PART BD RESULT (25 Nov 2026 ~15:45 AEST; `optB_partBD_scale_out_v1.py` -> `optB_out_v1\optB_partBD_run.log`, `_result_v1.json`): NOT CONFIRMED by the fixed rule; one design is better in every period (observation)
**Deep dip B:**
- **Chosen on 1994-2013: S3** (half at X0, half held to day 5), est +56.4%. On real quotes it fails 2014-19: money +1.0% a year vs base +8.9%. NOT CONFIRMED.
- **S1 is better than the base in ALL THREE periods** (half sold at the first close with the call >= +50%, half at X0):

  | | Base | S1 |
  |---|---|---|
  | 1994-2013 estimate | +25.5% | +26.4% |
  | Money a year, 2014-19 / 2020-25 | +8.9% / +7.9% | +9.2% / +10.3% |
  | Winners | 61% | 67% |
  | Mean a trade | +38.5% | +42.1% |

  The first half was sold early in 15% of trades. S4 (S1 plus a break-even stop) is almost the same.
  This is an observation: S1 was one of 4 designs and not the pre-registered choice. It would be tested on forward paper, or written down as its own rule.

**Fear dip A:** S3 is the same as the base here (both halves exit on day 5), so the base stays: NOT CONFIRMED.
- S1 on real quotes: +2.9% / +15.3% vs +2.3% / +13.2%, but its 1994-2013 estimate is lower (+28.6% vs +35.5%). Mixed; not adopted.


## TIME CORRECTION 2 (2026-11-25 13:19 AEST, clock-read)
The "RESULT (... ~hh:mm AEST)" times written today for Parts AP to BD were estimates, not clock readings, and ran up to 3 hours ahead of the real time. The same applies to the result lines in `PREREG_2026-11-25_reversal-0dte-quotes_v1.md`, `..._what-changed-2020-calls_v1.md` and `..._stock-replacement-calls_v1.md`.
- The "filed" times of every part WERE read from the clock and are correct.
- **The real finish time of each run is its log file's time:**

  | Run | Real finish (AEST) |
  |---|---|
  | AN | 07:51 |
  | reversal Part 1 | 09:54 |
  | reversal Part 2 | 10:07 |
  | what-changed | 10:11 |
  | stock replacement | 10:24 |
  | AQ | 10:45 |
  | AR | 10:49 |
  | AS | 10:56 |
  | AP | 11:23 (log file time) |
  | AU | 11:38 |
  | AV | 11:39 |
  | AW | 11:43 |
  | AX | 11:47 |
  | AY | 11:52 |
  | AZ | 12:02 |
  | BA | 12:20 |
  | BB | 12:39 |
  | BC | 12:52 |
  | BD | 12:55 |

- No result or reading changes. Every plan was still filed before its run.


## ANTIGRAVITY FULL-GRID SEARCH - checked by Claude (2026-11-25 13:19 AEST)
Antigravity's files (written 13:07-13:14 AEST): `PREREG_2026-11-25_antigravity-dip-grid_v1.md`, `ag_dip_grid_v1.py`, `ag_dip_grid_results_v1.csv`, `AG_REPORT_2026-11-25_dip-grid_v1.md`. Brief: `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-v2-grid-optimisation_v1.md`.

**Result: KEEP v2.0 for all three triggers** (96,480 combinations: A 14,400, B 77,760, C 4,320).

**My checks:**
- From its results table I recounted the same rank correlations between folds (A +0.27, B +0.14, C -0.32) and the same pass counts, except Rule 1-2 for B, where I count 689 against its 702 (a difference in how the top-10% line is drawn; it changes no verdict).
- The baseline rows match our numbers.
- My own engine reproduces its top deep-dip survivor exactly (BB 2.5, 1.03 x >= 21 d, 10-day hold: 25 trades, 64% winners, mean +172.7%, median +20.0%, score +34.19 / +17.29).

**What the grid shows for B:**
- All 162 combinations that pass Rules 1-4 use a 10-day hold with a 2-3% OTM call of 14-30 days.
- Their scores rest on a few very large trades (+1,496%, 2017 / 2019 / 2021). Without each half's 2 best trades, the top survivor scores +10.3 / +3.4 a year, against the baseline's +8.9 / +7.9 with every trade.
- It lost in 2022, 2023 and 2024.
- By the fixed rule (fold rank correlation below 0.2), no winner is named.


## PART BE (filed 2026-11-25 13:21 AEST, clock-read, BEFORE it is run): a separate EXIT MODEL (learned hold / sell decision each close)
**Owner:** "I still think we need almost another agent or strategy to determine when to exit".

**Idea:** entries stay v2.0 (triggers A / B / C with their contracts). A model looks at the open trade at every close and decides SELL NOW or HOLD ONE MORE DAY, by comparing the call's value now with its predicted value if the trade is continued (an optimal-stopping fit by regression, the Longstaff-Schwartz method).

**Trades:** v2.0 entries, one account, in order A > B > C, with entries blocked as under the baseline exits (the same entries as the baseline).

**Latest allowed exit L:** the earliest of day 10, the last close on or before expiry, and the next entry's day.

**Inputs at each close t** (all known at that close):
- days held;
- call value / price paid (bid, net of costs);
- SPY return since entry, and SPY return today;
- close / 5-day average - 1;
- 2-day RSI;
- VIX / VIX at entry - 1;
- strike / spot;
- share of the days to expiry left;
- trigger A and trigger B flags.

**Fit:**
- Ridge regression (lambda = 1 on standardised inputs) of the realised value under the current policy on the inputs, pooled over days.
- Policy iteration, 6 rounds, starting from "sell at L".
- Policy: sell at the first close where value now >= predicted continuation value; otherwise at L.

**Train:** 1994-2013 only, on Black-Scholes ESTIMATED call paths (VIX x the skew factor; buy at 1.03 x, value at 0.97 x).

**Test:** 2014-2025 REAL SPY quotes (ask in, bid out), never used in the fit.
- A day with no bid cannot be sold on.
- A trade with no bid at L uses the last available bid.

**Reading (fixed):**
- **Primary = triggers A + B together.** The exit model is CONFIRMED if its money a year at 10% sizing beats the baseline exits (A: 5 days; B: first close above the 5-day average) in BOTH 2014-19 and 2020-25.
- Also reported: each trigger alone, winners, the mean, the days held, how often it sold before / after the baseline, and the in-sample (1994-2013) figures.
- One model, no re-fitting after the test is seen.

### PART BE RESULT (25 Nov 2026 13:22 AEST, log file time; `optB_partBE_exit_model_v1.py` -> `optB_out_v1\optB_partBE_run.log`, `_result_v1.json`): NOT CONFIRMED
- **Trained** on 171 trades / 1,052 decision days (1994-2013, estimated calls).
- **What the model learned:** hold longer. It sold later than the baseline in 73-87% of trades (days held 3.5 -> 5.4).
- **In sample** it looked much better: A+B mean +36.5% -> +75.7%; money a year 2004-13 +5.4 -> +21.7.
- **On real quotes 2014-2025** (never used in the fit), A+B, 45 trades:

  | | Baseline exit | Exit model |
  |---|---|---|
  | Mean a trade | +45.8% | +50.3% |
  | Winners | 67% | 38% |
  | Money a year at 10%, 2014-19 | +11.50 | +4.69 |
  | Money a year at 10%, 2020-25 | +17.75 | +15.12 |

  Worse in both halves.
- **By trigger:**
  - Deep dips: winners 62% -> 27%.
  - Ordinary dips (C) improved (-10.7 -> -4.6, and +17.7 -> +22.7), but C was not the primary and stays weak.
- **Reading:** a model fitted on about 170 past trades with end-of-day inputs learns the lottery payoff of longer holds in the estimated prices. On real prices that costs winners and money. The simple exits stay.


## PART BF (filed 2026-11-25 15:42 AEST, clock-read, BEFORE it is run): trigger D, a calm dip BELOW the 200-day average (owner chose "SPY: below-200-day playbook")
**Why this situation.** Dip-buy calls v2.0 has triggers for two situations:
- A fear: VIX >= 30, at any trend;
- B / C: above the 200-day average.

That leaves SPY below its 200-day average with VIX < 30 uncovered (most of 2022, late 2018, part of 2025).

**Why this rule, and what it was chosen from (stated honestly).** Playbook F2 (24 Nov) bought B's trigger below the average. On 2016-23 it had 33 trades, 79% winners and +0.53% a trade, and it failed only because of one trade, 9 Mar 2020 (-10.8%, VIX about 50). That day is a trigger-A day now. Trigger D is F2 with those days removed. **The idea therefore comes from F2's 2016-23 result**, so 2016-2025 is SEEN for this rule and only reported. The verdict is read on years F2 never used.

**Rule D (fixed):**
- Signal at the close: the adjusted close is below SMA(200), the 2-day RSI sum is < 35, and the VIX close is < 30.
- One position at a time. Sell at the first close above SMA(5).
- These are the same functions as Parts AN / AR: `G["cum"]`, `above200`, `ex5`, AN's `trades()`.

**Call (fixed):**
- ATM, nearest expiry >= 7 days, bought at the ask, sold at the bid at the rule exit (or the last day on or before expiry). Option commission $0.007 a share each side.
- Before 2014, the price is the Part AR Black-Scholes estimate: ATM, 7 days, volatility = VIX / 100, rate 2%, buy 1.03 x and sell 0.97 x, intrinsic value if expiry comes first. It is labelled an estimate.

**Primary period (unseen for this rule): 1994-01-03 .. 2015-12-31.** It is read once. Trigger D HOLDS only if ALL of:
1. at least 30 trades;
2. SPY shares: mean a trade > 0, with a one-sided 95% bootstrap bound > 0 (10,000 resamples of trades);
3. the share mean is still > 0 without the 2 best trades;
4. the share total is positive in at least two-thirds of the years with 5 or more trades;
5. the estimated ATM call mean is > 0, and still > 0 without the 2 best.

**Estimator check (as in AR).** Estimate vs real SPY quotes on D's 2014-2025 trades. If the estimate is more than 15 points above the real mean, the call part (5) is reported as unreliable and D cannot HOLD on 5.

**Reported, no verdict (seen data):**
- 2016-2025 on real SPY quotes. SPX real quotes: only if D HOLDS. Those need a small Databento pull of D's days, with a free estimate first, inside the remaining approved budget, and D counts as working only if SPX agrees with SPY (owner's both-markets rule).
- Also reported: D with v1.2's EMA skips (descriptive only).

Ledger: +1 rule (this is rule 1 of this part; the 24 Nov playbook ledger had 17 rules plus the v2.0 triggers).

### PART BF RESULT (25 Nov 2026 ~15:44 AEST; `optB_partBF_below200_calm_v1.py` -> `optB_out_v1\optB_partBF_run.log`, `_result_v1.json`, `_1994_2015_trades_v1.csv`, `_2014_2025_trades_v1.csv`): TRIGGER D FAILS
Engine check: F2 rebuilt on 2016-23 = 33 trades, as Playbook F reported.

**Primary, 1994-2015 (unseen for this rule): FAIL on criteria 2 and 5.**
- 71 trades. SPY shares +0.14% a trade (one-sided 95% bound -0.34%), 62% winners, +0.02% without the 2 best.
- Worst trade: 30 Aug - 24 Sep 2001, -10.8% (VIX 25).
- Estimated ATM 1-week call: -18.7% a trade (39% winners). Halves: -16.9% (1994-2004) and -21.5% (2005-2015).

**Real SPY quotes 2014-2025 (seen, reported only):** 32 trades, call -2.0% a trade (44% winners; -13.9% without the 2 best).
- By period: 2014-15 -55.5% (4 trades), 2016-19 +1.0%, 2020-25 +8.2%.
- 2022, the main below-average year, is -1% on 14 trades.
- The estimator is not optimistic here: -7.0% estimated against -2.0% real.

**With v1.2's EMA skips (descriptive):** -1.5% a trade on 21 trades.

**Reading:**
- Below the 200-day average with VIX < 30, the dip bounces too little to pay for a call (premium about 0.9% of spot against a bounce of a few tenths of a percent).
- F2's good 2016-23 look was 2022 alone.
- This agrees with Part AF (the plain dip-buy without the trend filter has no edge outside SPY's recent history).
- SPX was not pulled (the rule failed on SPY first).
- **Do not re-test calm below-average dip calls.**

Ledger: +1 rule (D), not found.


## PART BG (filed 2026-11-25 15:45 AEST, clock-read, BEFORE it is run): PUTS on failed rallies below the 200-day average (same situation as BF, the other side)
**Why.**
- Below the 200-day average, dips bounce too little for calls (BF).
- The owner's chart reading is that a rally into an EMA that is rejected means the downtrend continues.
- F1 (the short mirror of B) looked good on 2016-23 (68% winners, every test year positive) but had too few trades and lost both later trades.
- 1994-2015 is unseen for both rules below. It holds the 2000-02 and 2008 bear markets.

**Two rules (fixed; both are scored, so the bootstrap bound is one-sided 97.5%):**
- **P1 rally fade (F1 as a put).** At the close: adjusted close below SMA(200) AND 2-day RSI sum > 165.
- **P2 EMA rejection (owner's reading).** At the close: adjusted close below SMA(200) AND a rejection of EMA20 or EMA60 today. A rejection is engine `REJ`: the previous close below the EMA, today's high at or above it, and today's open and close at or below it.

**Common to both:**
- One position at a time per rule. Exit at the first close below SMA(5) (B's exit mirrored).
- Put: ATM, nearest expiry >= 7 days, bought at the ask and sold at the bid at the exit (or the last day on or before expiry). $0.007 a share each side.
- Before 2014: Black-Scholes put estimate (ATM, 7 days, volatility = VIX / 100, rate 2%, buy 1.03 x, sell 0.97 x; intrinsic value if expiry comes first).
- Shares figure: the short return -(total return) less $0.009 a share (borrow ignored, descriptive).

**Primary 1994-01-03 .. 2015-12-31. A rule HOLDS only if ALL of:**
1. >= 30 trades;
2. short-share mean > 0 with a one-sided 97.5% bootstrap bound > 0;
3. short-share mean > 0 without the 2 best;
4. a positive short-share total in >= 2/3 of the years with >= 5 trades;
5. estimated put mean > 0, and > 0 without the 2 best;
6. estimator check on the rule's 2014-2025 trades: the estimate is not more than 15 points above real quotes.

**Reported, no verdict:** real SPY put quotes 2014-2025 (2016-26 is seen for P1 through F1).

SPX: only for a rule that HOLDS, with a free estimate first; it counts only if SPX agrees.

Ledger: +2 rules.

### PART BG RESULT (25 Nov 2026 ~15:46 AEST; `optB_partBG_below200_puts_v1.py` -> `optB_out_v1\optB_partBG_run.log`, `_result_v1.json`, trade lists): NEITHER HOLDS AS A PUT; P1's DIRECTION HOLDS
Engine check: F1 rebuilt on 2016-23 = 25 trades, +0.82% before costs (F: +0.81% after costs and borrow).

| Rule, 1994-2015 (unseen) | Trades | Short shares a trade | 97.5% bound | Winners | Without 2 best | Halves 94-04 / 05-15 | Est. ATM 1-week put | Real puts 2014-25 |
|---|---|---|---|---|---|---|---|---|
| P1 rally fade | 73 | **+0.64%** | **+0.12%** | 70% | +0.49% | +0.59% / +0.70% | -9.6% (wo2 -14.5%) | +4.8% (29; wo2 -8.2%; 2016-19 -13.8%, 2020-25 +15.5%) |
| P2 EMA20/60 rejection | 77 | +0.40% | -0.01% | 69% | +0.31% | +0.49% / +0.28% | -2.4% (wo2 -7.2%) | +8.6% (20; wo2 -8.8%) |

- **P1 passes criteria 1-4 and 6. It fails 5:** the edge is in SPY's direction, but a 1-week ATM put costs more than the move it catches.
  The bear years carry it: 2001 +8.3 (17), 2002 +10.7 (10), 2008 +18.7 (13). 10 of 14 years are positive.
- **P2 fails the bound** (-0.01%) and the put.
- Verdict: neither rule HOLDS. P1's short-direction edge is real on unseen years (and on F1's 2016-23); it is not yet a put trade.

Ledger: +2 rules, none found.


## PART BH (filed 2026-11-25 15:46 AEST, clock-read, BEFORE it is run): P1 as a 3-week, 1% in-the-money put (B-calls contract, mirrored)
**Why.** P1's direction held on 1994-2015 but the 1-week ATM put lost to premium. For the call-side dip-buy, the contract that captured the move was 3 weeks, about 1% in the money (PREREG_2026-11-24_B-calls_v1.md, fixed before this). Here it is mirrored for P1: strike = 1.01 x close, nearest expiry >= 21 days, otherwise as BG.

**Stated honestly:** the 1994-2015 years are now SEEN for P1's direction. Only the contract is new, and it is copied from B, not tuned. This is one contract; no grid.

**P1-ITM HOLDS only if ALL of:**
1. the estimated put mean (Black-Scholes, VIX/100, 21 days, 1.03 / 0.97) on 1994-2015 is > 0, and > 0 without the 2 best;
2. both halves (1994-2004, 2005-2015) are > 0;
3. real SPY puts 2014-2025 have a mean > 0;
4. the estimator check holds (the estimate is not more than 15 points above real).

If it HOLDS, check SPX (free estimate first, inside the approved budget). It counts only if SPX agrees.

Ledger: +1 rule.

### PART BH RESULT (25 Nov 2026 ~15:47 AEST; `optB_partBH_p1_itm_put_v1.py` -> `optB_out_v1\optB_partBH_run.log`, `_result_v1.json`): DOES NOT HOLD (narrowly)
- **1994-2015 estimate:** 21-day 1% ITM put +0.7% a trade (59% winners), but **-1.7% without the 2 best**: criterion 1 fails.
  Halves +1.1% / +0.1%.
- **Real SPY puts 2014-2025:** 28 trades, **+8.4% a trade**, 61% winners, +2.7% without the 2 best.
  By period: 2014-15 -5.7% (3 trades), 2016-19 +5.7% (9), 2020-25 +12.6% (16).
- **Estimator:** conservative here (+2.6% estimated vs +8.4% real on the same trades), so the 1994-2015 estimate probably understates the real put result. The fixed rule is read as written: NOT HOLD.

**Reading for the whole below-average search (BF-BH, 4 rules):**
- Below the 200-day average, the move after a rally is real and repeatable in SPY's direction (P1: 73 unseen trades, 70% winners, +0.64%).
- It is about the size of an option's premium. A 1-week ATM put loses. The B-style 3-week ITM put is about break-even on estimated 1994-2015 prices and positive on real 2014-25 quotes.
- Calls on calm dips below the average lose (BF).
- **Status: P1-ITM put = a forward-paper observation at most, not a playbook.** Do not tune its contract (no grid).

Ledger: +1 rule; BF-BH 4 rules, none found.


## PART BI (filed 2026-11-25 23:54 AEST, clock-read, BEFORE it is run): McMillan's "call plus put credit spread" on the fear dips (owner: "Go")
**Source.** McMillan, *Options as a Strategic Investment*, pp. 328-330 and 728-731 (notes: `book_skills\mcmillan-options-strategic-investment\references\part2.md`, `part4.md`).
When a trader is strongly bullish but calls are dear (right after a plunge), he buys the call and sells an out-of-the-money put
credit spread to pay for part of it. His example: stock 100, 2-month call at 10 (59% implied); sell the 90 put, buy the 80 put for
a credit of 3; net cost 7, total risk 17. He says it beats the lone call above 87 at expiry and wants a stop on the whole position.
That is our trigger A (2-day RSI sum < 35 and VIX >= 30). Untested here: Part AK / the diagnostics tested the call and the put
credit spread separately, never together.

**Known before running (disclosed).** On the 19 trigger-A trades (real quotes 2014-2025): own call (1.05 x, >= 30 days, 5 days)
+46.6% a trade, 74% winners; at-the-money put credit spread alone +6.9% on its risk; the 1%-wide call debit spread -4.8%.
17 of the 19 trades are from 2020 on. This is the same data everything about trigger A was chosen on.

**Translation of his example to SPY (fixed now, one choice, not tuned).** His put strikes are 10% and 20% below a stock with 59%
implied volatility and 2 months to run: 0.42 and 0.83 standard deviations. For SPY at about 30% implied and 30-40 days that is
about 4% and 8% below. So:

| Cell | Call | Put credit spread (same expiry as the call) |
|---|---|---|
| **P (primary)** | trigger A's own call: strike nearest 1.05 x SPY, nearest expiry >= 30 days | sell the put nearest 0.96 x SPY, buy the put nearest 0.92 x SPY |
| S1 | at-the-money call (his own choice of call), same expiry | as P |
| S2 | as P | sell 0.95 x, buy 0.90 x (wider) |
| S3 (account-sized) | as P | sell 0.96 x, buy the put $5 below it (collateral at most $500 a unit) |

Baselines on the same days: the lone 1.05 x call (trigger A as it is) and the lone at-the-money call.

**Trades, fills, costs.** The 19 trigger-A trades of `optB_partBE_exit_model_v1.py` (`entries`, `build_real`, unchanged), entry at the
signal close, exit at the close 5 trading days later (the baseline's own exit day, including its fallback). Every leg is crossed:
buy at the ask, sell at the bid, at entry and at exit; $0.007 a share per leg each way (6 legs). The put spread's cost to close is
floored at 0 and capped at its width. Valid quote = bid and ask present, ask > 0, bid >= 0, bid <= ask; a missing leg drops that
cell for that trade (counted). Mid-to-mid is reported beside it as a diagnostic.

**Measures.**
- Capital at risk a unit = call ask + (spread width - credit). For the lone call: the call ask.
- Return on capital at risk; dollars per unit (one call, one spread); win rate; worst trade.
- Money a year at 15% of the account at risk a trade (trigger A's size): sum of ln(1 + 0.15 x r) / 12 x 100.
- Capital a unit in dollars against a $5,000 account (whether one unit fits 15%, or fits at all).

**Reading (fixed now).** 19 trades cannot confirm anything; the best possible outcome is a LEAD for forward paper.
- P is a **LEAD** only if ALL hold: (1) its mean return on capital at risk is above the lone call's, with a one-sided 95% bootstrap
  bound of the PAIRED difference above 0 (10,000 resamples of trades); (2) its money a year at 15% is above the lone call's;
  (3) the paired difference is still above 0 without the 2 trades that favour it most; (4) its worst trade, as a share of
  capital at risk, is no worse than the lone call's worst.
- S1-S3 are reported in full; one of them is a lead only with a 98.75% bound (4 cells).
- Also reported, no verdict: the same four cells on the 26 deep-dip trades (trigger B, VIX < 30: calls are not dear there, so
  McMillan's condition does not hold; shown for contrast).
- Not tested: his stop on the whole position (stops on option prices failed in Part AJ; a stop on SPY would be a new rule).

Ledger: +1 rule (P).

### PART BI RESULT (25 Nov 2026 23:55 AEST, clock-read; `optB_partBI_call_plus_putspread_v1.py` -> `optB_out_v1\optB_partBI_run.log`, `_result_v1.json`, `_trades_v1.csv`): NOT A LEAD
All 19 trigger-A trades were buildable in every cell; no put-spread exit was floored or capped.

| Trigger A, 19 trades | Winners | Return on capital at risk (mean / median) | Worst | $ a unit | Capital a unit (mean / max) | Money a year at 15% |
|---|---|---|---|---|---|---|
| Lone call 1.05 x (trigger A as it is) | 74% | **+46.6%** / +25.3% | -81.1% | +$230 | $447 / $1,077 | **+9.66** |
| Lone call at the money | 79% | +33.5% / +19.9% | -67.1% | +$425 | $1,275 / $2,408 | +7.31 |
| **P: 1.05 x call + puts 0.96 / 0.92** | 79% | **+20.6%** / +14.0% | -65.6% | +$311 | $1,580 / $2,651 | **+4.51** |
| S1: ATM call + puts 0.96 / 0.92 | 84% | +22.3% / +14.8% | -61.7% | +$506 | $2,408 / $3,982 | +4.96 |
| S2: 1.05 x call + puts 0.95 / 0.90 | 84% | +17.7% / +12.2% | -60.8% | +$331 | $1,887 / $3,108 | +3.91 |
| S3: 1.05 x call + puts 0.96 / $5 wide | 74% | +25.8% / +17.3% | -86.1% | +$244 | $840 / $1,475 | +5.50 |

- **Paired, P minus the lone call:** -26.0 points of return on capital at risk (95% bound -43.9), better on 7 of 19, -32.7 without
  its 2 best. Fails rules 1, 2 and 3; passes 4 (worst -65.6% against -81.1%). S1 -11.3 (against the ATM call), S2 -28.9, S3 -20.8:
  no cell is a lead.
- **What McMillan says is true per unit, and that is all.** The put spread alone won 89% of the time (+$80 a unit), so one unit of P
  earned +$311 against +$230 for the call, with more winners. But the unit ties up $1,580 against $447 (credit $293 on a $1,426
  wide spread; net debit $154). Per dollar at risk it earns less than half.
- **The bad day is worse in dollars.** 9 Mar 2020: the call lost $638 a unit; P lost $1,226 (the puts lost $588 on top).
- **It does not fit the account.** One unit of P is 32% of a $5,000 account on average and up to 53%; the $5-wide version (S3) is
  17% on average, 30% at most, and earns about half of what the call earns per dollar at risk.
- Mid-to-mid tells the same story (P +24.3% against +50.9%), so this is not a bid-ask effect.
- **Contrast, trigger B (26 deep dips, VIX < 30), no verdict:** ATM call + the put spread +6.2% on capital at risk against +30.9%
  for the ATM call alone (-24.7 points paired, better on 8 of 26). The 1.05 x cells have only 7 trades there (5% out-of-the-money
  calls with a week to run are nearly worthless) and mean nothing.

**Reading.** Selling the put spread adds a small, frequent gain and a large collateral. On fear dips the money is made by the few
calls that triple; spending the account's risk on put collateral buys fewer of those. Keep trigger A as the lone 1.05 x call.
Do not re-test other put strikes or widths on these 19 trades. Ledger: +1 rule, not found.
