# Structural diagnostics of the two option strategies on real quotes (no tuning, no new verdict on the rules)

Filed 2026-11-25 18:14 AEST (clock-read), BEFORE any diagnostic is run. Owner's request (a protocol pasted on 25 Nov): before either
strategy is dropped, separate signal edge, hold-duration decay, option-Greek drag (theta / vega) and spread friction.

**What this is.** Measurement only. Both strategies already have their verdicts (reversal rule as a same-day option trade: closed
after 36 cells; Dip-buy calls v2.0: on forward paper). Nothing here re-opens a verdict or picks a setting. Every number of every
pre-listed cell is reported; the best cell of a table is never the reading. Any cell that looks good is on USED years and would need
forward paper.

**Known before running (disclosed).** Test 2: all 18 + 18 cells negative or failing; mid-to-mid also negative in most cells; the
fixed 30-minute exit lost least; puts lost far more than calls. Test 1: 100 trades, 64% winners, +26% a trade; call spreads on the
v1.x signal lost 2014-19 and won 2020-25; three exit-model families on minute quotes all lost to the simple exits; 74% of fear + deep
trades were up 50% or more at some minute before the exit.

## Phase 0 - data and leakage rules (fixed now; a Data Coverage Audit table is printed first)

| Item | Test 2 (same-day reversal) | Test 1 (multi-day dip-buy) |
|---|---|---|
| Signals | the owner's rule exactly as `reversal_0dte_quotes_v1.py` codes it: **R_main** (headline) and **R_doc** (second line, more trades), calls and puts, 15-minute bar closes 09:45-15:15, SPY 1-minute panel 2016-2023 (full sessions only). Confidential: runs on the laptop only | the 100 trades of `optB_partBE_exit_model_v1.py` (`entries`, `build_real`, unchanged), entry and exit days frozen |
| Quotes | Databento OPRA cbbo-1m, SPY options expiring that day, $1 strikes, `rev0_mm\in\opra_0dte`, 1,204 expiry days 2016-2023 | SPY end-of-day bid / ask 2014-2025 (`spy_oi_by_strike_kaggle.parquet`); 1-minute quotes of each trade's own call 2016-2025 (`spy_intraday_calls_v2trades_v1.parquet`) |
| Clock | quote stamps converted UTC -> America/New_York (daylight saving handled by the conversion). A row stamped T is the book at T:00 | end-of-day rows carry a date only. Their quote time is not in the file; it is after 15:59 (measured today: last 15:59 bid vs this file, median absolute difference 3.7%). SPY's 16:00 close is used as the matched underlying. This mismatch is a stated limit of the IV figures |
| Entry fill | decision at the close of the 15-minute bar (stamp e+1); fill at the first valid quote stamped **e+2 or later, within 2 more minutes** (never the decision stamp or earlier). No valid quote: signal dropped and counted | at the entry day's end-of-day ask (the signal uses that day's close; a 15:55 decision was checked earlier and did not change the result) |
| Bad quotes | invalid if bid or ask missing, ask <= 0, bid < 0, or bid > ask. Bid = 0 with ask <= $0.05 = a genuinely worthless contract (kept, sells for 0). Bid = 0 with ask > $0.05 = treated as a glitch (invalid at that minute). All counted | same validity rule on the rows used; counts printed |
| Exit with no quote | first valid quote at the target stamp or up to 2 minutes later; else the last valid quote up to 2 minutes earlier; else the trade is kept and valued at **intrinsic from SPY at that minute** and counted as a fallback (never dropped, never filled from a quote hours old) | the trade's exit day bid; if missing, the last bid on or before it (`sell_value`, as the baseline); counted |
| Staleness | the feed gives one row a minute per contract; the only staleness measurable is a missing row, handled above | not measurable (one row a day) |
| Commission | $0.70 a contract per leg, each time a leg is opened or closed ($0.007 a share), as in every earlier test | the same |

## Phase 1 - how every table is reported (fixed now)

- **Two fill columns.** Crossing (headline): buy at the ask, sell at the bid, every leg separately, commission on every leg.
  Mid-to-mid (diagnostic): (bid + ask) / 2, no commission.
- **Three scales.** % of capital at risk (premium or net debit paid; for the credit spread, width - credit); dollars at $1,000 risk a
  trade (= 10 x the % figure); raw dollars per contract.
- **Per table:** N, win rate, mean, median, profit factor (gains / losses), largest fall of the running total at $1,000 risk a trade,
  and a 95% bootstrap interval of the mean (10,000 resamples of trades).
- **Test 2 correlation:** the same figures with days as the resampling unit (each day's trades averaged), and for the first signal of
  each day only.
- **Year by year:** N, mean, profit factor.
- In Test 2 every signal bar is an entry (no one-at-a-time rule), because each holding time is its own what-if; the day-clustered and
  first-of-day figures carry the inference.

## Phase 2 - Test 2 cells (all fixed now)

1. **Hold curve.** Calls and puts, ATM (strike nearest SPY at the decision). Exit at the bid (and at mid) +5, +10, +15, +30, +60,
   +120 minutes after the fill; hard exits at 15:15 and 15:30; the 15:55 quote; and settlement at intrinsic from SPY's 16:00 close
   (as the protocol asks; note from today's price map: a SPY option still has time value at the bell, so intrinsic UNDERSTATES what a
   holder could sell for; the 15:55 line is the tradable one). A checkpoint later than 15:55 uses the 15:55 exit (count printed).
   A hard exit earlier than the fill is "not applicable" for that trade.
   MFE / MAE on the bid, minute by minute from the fill to 15:55, as % of the ask paid: mean, median, median minutes to the peak,
   and the share of trades that lose at 15:55 but were above cost (after the spread and both commissions) at some earlier minute.
2. **Entry time x moneyness.** Decision at 09:45 (the first bar of the day; the rule has no 09:35 entry) / 10:00-13:30 /
   13:45-15:15; ATM, 1 strike in the money, 1 strike out. Holds +30 minutes and 15:55.
3. **Before / from 14 Nov 2022.** N, median bid-ask spread as % of mid at entry, expectancy (+30 and 15:55).
   Whether 2024-2025 same-day quotes exist here: checked before filing - **they do not** (the same-day set ends 29 Dec 2023; the
   2024-26 files on train2 are small pulls for other playbooks' days). No new data is bought for this.
4. **Debit spreads.** Same entries. ATM long leg; short leg $1, $2, $3 further out (calls up, puts down). Holds +15, +30, +60 and
   15:15. Entry = long ask - short bid; exit = long bid - short ask, floored at 0 (count printed); 4 commissions.
   A missing short strike drops that width for that signal (count printed).

## Phase 3 - Test 1 cells (all fixed now)

1. **IV and P&L attribution**, all 100 and by trigger. Implied volatility by inverting Black-Scholes on the mid (rate 2%, dividend
   yield 1.5%, calendar days / 365, SPY close). Attribution by repricing in a fixed order, as % of the ask paid:
   time = BS(S0, T1, iv0) - mid0; direction = BS(S1, T1, iv0) - BS(S0, T1, iv0); IV change = mid1 - BS(S1, T1, iv0);
   friction = (bid1 - ask0 - 2 commissions) - (mid1 - mid0). The four add up exactly to the trade's net result. The order is a choice
   (time first, then direction, then IV); cross terms fall into the later steps. Exit IV is reported where it can be inverted.
2. **Other vehicles, same entry and exit days, same expiry as each trade's own call** (nearest expiry >= 7 days; >= 30 for fear):
   a) deep in-the-money call: the strike whose Black-Scholes delta (at that expiry's at-the-money IV) is nearest 0.825;
   b) bull call debit spread: long the strike nearest SPY, short the strike nearest 1.01 x SPY (1% wide at every price level);
   c) bull put credit spread: short the put nearest SPY, long the put nearest 0.98 x SPY; return on width - credit.
   The trade's own call is shown beside them. If the expiry comes before the exit day, the position is closed on its last day
   (as the baseline). A missing leg drops that vehicle for that trade (count printed).
3. **Intraday peak**, 85 trades with minute quotes: when the highest bid occurred against the rule's exit (minutes and sessions
   before), the peak against the exit result, and the share of trades whose peak came on an earlier session.

## Phase 4 - checks and the reading

- Assertions: ask >= bid on every used quote, time to expiry >= 0, long-option returns >= -100% less commission.
- 5 sampled trades per test (fixed random seed 25) printed with every input.
- **Bottleneck rule, fixed now** (so the conclusion is not chosen after the fact). For each strategy, on the headline rows:
  1. if the mid-to-mid mean is <= 0, or its day-clustered (Test 2) / trade (Test 1) 95% interval includes 0, at every pre-listed hold:
     **signal edge**;
  2. else if mid-to-mid is clearly positive (interval above 0) and crossing is not: **spread friction**;
  3. else if mid-to-mid is positive at the short holds and falls to <= 0 at the long ones: **hold duration**;
  4. for Test 1, if the direction part is positive and time + IV change take more than half of it: **Greek drag**.
  More than one may apply; the first that applies in this order is named the dominant one, and the others are stated.

Scripts: `diag_rev0dte_v1.py`, `diag_dipbuy_v1.py`; output `optB_out_v1\diag_v1\`. Ledger: 0 new rules (diagnostics only).


## RESULT (25 Nov 2026 18:20 AEST, clock-read; logs `optB_out_v1\diag_v1\diag_rev0dte.log`, `diag_dipbuy.log`, result JSON and trade CSVs beside them)

One correction during the run, before any Test 1 figure was read for Phase 3.3: the minute-quote filter first kept only bid > 0, which
dropped 6 calls that ended worthless. It was changed to the rule filed above (bid 0 kept when ask <= $0.05); 85 of 85 trades are in.

### Data coverage audit
| | Test 2 (same-day) | Test 1 (multi-day) |
|---|---|---|
| Sessions / days | 2,003 full sessions; 1,204 same-day expiry days | 200 entry / exit days |
| Quote rows | 9,334,260; valid 99.96%; crossed 1,350; ask <= 0 2,116; bid 0 worthless 620,663; bid 0 glitch 4; one-sided 154 | 1,476,442; crossed 181; ask <= 0 535; bid 0 with ask > $0.05 4,225 |
| Signals -> trades | R_main 738 bars: 266 (36%) not on an expiry day, 1 no entry quote, **471 traded**. R_doc 3,111: 1,235 (40%) not an expiry day, 3 no quote, **1,873 traded** | 100 of 100 traded; 0 dropped; 2 exits used an earlier bid (the baseline's rule) |
| Fills | every entry at the first stamp after the decision minute (0 late). 20,998 exit look-ups: 20,928 at the stamp, 1 a minute early, 69 at intrinsic; 546 hold checkpoints capped at 15:55 | entry ask and exit bid of the day; exit IV invertible on 89 of 100 |
| Not checkable | staleness inside a minute | the quote time of the end-of-day file |

### Test 2 - headline (R_main, ATM, calls + puts, 471 trades on 231 days)
| Exit | Crossing mean | Day-clustered 95% | Win | PF | Mid-to-mid mean | Day-clustered 95% |
|---|---|---|---|---|---|---|
| +5 min | -5.0% | -6.6 to -3.4 | 36% | 0.46 | +0.3% | -1.1 to +1.8 |
| +10 min | -6.3% | -8.4 to -3.9 | 35% | 0.52 | -1.0% | -3.0 to +1.3 |
| +15 min | -6.7% | -9.1 to -4.1 | 38% | 0.55 | -1.3% | -3.7 to +1.2 |
| +30 min | -9.0% | -13.1 to -4.8 | 35% | 0.56 | -3.6% | -7.8 to +0.6 |
| +60 min | -11.3% | -17.4 to -5.0 | 34% | 0.58 | -5.8% | -11.9 to +0.6 |
| +120 min | -19.3% | -27.4 to -10.7 | 30% | 0.50 | -13.8% | -22.1 to -4.8 |
| 15:15 | -27.4% | -37.4 to -16.4 | 29% | 0.44 | -22.1% | -32.5 to -10.8 |
| 15:30 | -29.5% | -40.1 to -18.0 | 26% | 0.44 | -23.8% | -34.4 to -12.2 |
| 15:55 quote | -35.4% | -47.0 to -23.1 | 24% | 0.42 | -28.7% | -40.3 to -15.7 |
| 16:00 intrinsic | -39.4% | -51.8 to -25.9 | 23% | 0.42 | -37.3% | -49.6 to -23.3 |

- **R_doc (1,873 trades):** crossing -6.2% at +5 min to -24.7% at 15:55; mid-to-mid negative at EVERY hold with the interval below
  zero (-1.0% at +5 min, -1.8 to -0.2; -4.4% at +30; -17.3% at 15:55).
- **First signal of the day only (R_main, 231):** crossing -3.9% (+5 min) to -25.6% (15:55); mid +1.0% (-1.2 to +3.3) at +5 min, <= 0 after.
- **Calls / puts:** calls mid about 0 to +30 min (+0.6%, -0.8%, +0.1%, -0.2%), crossing -3% to -5%; puts worse at every hold
  (crossing -6.4% at +5 min, -50% at 15:55).
- **MFE / MAE (bid, after costs, to 15:55):** median best +46%, median worst -90%, median 54 minutes to the best. 87% of trades were
  above cost at some minute; of the 358 that lost at 15:55, 83% had been above cost and 58% had been up 20%. No fixed hold catches it.
- **Entry time x moneyness (+30 min, crossing / mid):** 09:45 ATM -0.9% / +2.7% (59 trades, mid interval -6.7 to +12.2), 1-ITM
  +0.5% / +3.8% (58, -4.4 to +12.2); 10:00-13:30 ATM -8.3% / -3.0% (336), ITM -5.4%, OTM -15.1%; 13:45-15:15 ATM -18.3% / -11.3% (76).
  No bucket is above zero outside noise; out-of-the-money is the worst in every bucket. R_doc's 09:45 bucket (310): -9.1% / -4.7%.
- **Before / from 14 Nov 2022:** median spread 2.41% -> 1.09% of mid; +30 min crossing -9.3% (363) -> -8.0% (108); mid -3.2% -> -5.1%.
  Tighter spreads did not change the result. No 2024-25 same-day quotes exist here.
- **Years (+30 min crossing):** negative in all 8 (-1.5% in 2022 to -20.3% in 2018); mid positive only in 2017 and 2022.
- **Debit spreads (crossing; single leg on the same trades):** $1 wide -18.6% / -20.3% / -21.2% at +15 / +30 / +60 min (single
  -6.7% / -9.1% / -11.3%); $2 -13.6% / -15.5% / -16.5%; $3 -11.9% / -14.0% / -15.2%. At mid the spreads are about the same as the
  single leg (-0.5% to -4%). The second leg adds cost and removes nothing.

**Test 2 bottleneck (rule 1): SIGNAL EDGE.** With no costs at all the trade is flat at 5 minutes and negative after. Spread and
commission then take about 5 points; holding longer only adds time decay; a spread doubles the crossing cost.

### Test 1 - attribution of the 100 trades' own calls (% of the ask paid; the four parts add to the net)
| Group | N | Net | Direction | Time | IV change | Friction | SPY move | Entry IV -> exit IV |
|---|---|---|---|---|---|---|---|---|
| All | 100 | +26.2% | +83.2 | -41.7 | -10.5 | -4.8 | +0.82% in 3.1 days | 16.6 -> 17.0 (89 trades) |
| A fear | 19 | +46.6% | +89.4 | -25.3 | -14.1 | -3.3 | +2.62% in 5 days | 26.5 -> 26.5 (VIX 37.2 -> 33.7) |
| B deep | 26 | +45.1% | +154.8 | -63.5 | -35.0 | -11.1 | +0.62% in 2.7 days | 13.2 -> 12.8 |
| C ordinary | 55 | +10.1% | +47.2 | -37.0 | +2.3 | -2.4 | +0.30% in 2.7 days | 14.3 -> 15.2 |

- There is no general IV crush: the calls' own IV is about unchanged at the exit. The negative "IV change" of A and B is mostly the
  out-of-the-money call moving toward the money, where IV is lower, plus the calls that ended worthless.
- **Time decay is the big cost: it takes half of what direction earns** (41.7 of 83.2). Friction is small except for B, whose calls
  cost $63 a contract on average, so the spread and commission are 11% of the premium.

### Test 1 - other vehicles, same days and expiry (crossing; all 100)
| Vehicle | Win | Mean on capital at risk | 95% interval | PF | $ per $1,000 at risk | $ a contract (at risk) | Largest fall at $1k a trade | Mid-to-mid |
|---|---|---|---|---|---|---|---|---|
| Own call (v2.0) | 64% | +26.2% | +8.3 to +45.0 | 2.10 | +262 | +87 ($272) | $3,551 | +31.6% |
| Deep in-the-money call (delta 0.83) | 74% | +11.4% | +2.6 to +19.7 | 1.91 | +114 | +210 ($1,295) | $3,339 | +14.0% |
| Bull call debit spread, 1% wide | 66% | +4.5% | -5.9 to +14.7 | 1.24 | +45 | +16 ($183) | $5,258 | +15.0% |
| Bull put credit spread, ATM / -2% | 81% | +4.9% | -2.1 to +11.5 | 1.48 | +49 | +38 ($516) | $3,555 | +9.0% |

- A fear: own +46.6% (11.2 to 87.2); deep ITM +19.6% (6.9 to 33.1), 84% winners, PF 6.5; debit spread -4.8% (mid +20.9%); credit +6.9%.
- B deep: own +45.1% (-4.0 to +99.6); deep ITM +17.1% (-1.3 to 33.3); debit +15.0% (-7.0 to 34.3); credit +8.5%.
- C ordinary: every vehicle's interval includes zero (own +10.1%, ITM +5.8%, debit +2.8%, credit +2.6%).
- Years: 2014 and 2018 are negative in every vehicle; 2022 is about flat; the others are positive for the own call.
- Spreads lose most of their mid edge to four crossings (debit: +15.0% at mid, +4.5% crossed).

### Test 1 - intraday peak against the rule's exit (85 trades with minute quotes)
| Group | N | Peak on an earlier session | Peak same day, 30+ min before | Median minutes before the exit | Exit mean / median | Peak mean / median | Median give-back | Losers that had been above cost |
|---|---|---|---|---|---|---|---|---|
| All | 85 | 47% | 34% | 357 | +30.7% / +27.2% | +83.7% / +69.4% | 35.6 pts | 74% of 31 |
| A + B | 39 | 69% | 15% | 678 | +48.6% / +25.8% | +120.6% / +98.5% | 66.9 pts | 79% of 14 |
| C | 46 | 28% | 50% | 205 | +15.6% / +27.7% | +52.4% / +53.9% | 18.4 pts | 71% of 17 |

The peak is known only afterwards. Three exit-model families already tried to catch it on these quotes and all lost to the simple exits.

**Test 1 bottleneck by the fixed rule.**
- All 100: mid and crossing are both clearly positive (rules 1-2 do not apply); time + IV change take 63% of direction: **GREEK DRAG (time decay)**.
- A fear: none of the four applies (drag 44% of direction; intervals above zero). 19 trades.
- B deep: mid clearly positive, crossing interval includes zero: **SPREAD FRICTION** (11% of the premium), with drag at 64%.
- C ordinary: mid interval includes zero: **SIGNAL EDGE** (the bounce is too small).

No setting was chosen from these tables and no rule changes. Ledger: 0 new rules.
