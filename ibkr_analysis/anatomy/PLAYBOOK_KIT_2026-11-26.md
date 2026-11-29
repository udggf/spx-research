# SPY / SPX Playbook & Toolkit (as of 26 Nov 2026)
One page listing everything we have: what makes money, what is on paper trial, what each input is worth, the data, the test methods, the book
setups waiting to be tested, and what is closed. Research, not advice. Nothing trades for real.

---

## 1. Playbooks with a real track record
| Playbook | Rule (short) | Evidence | Where it runs |
|---|---|---|---|
| **Dip-buy calls v2.0** (one strategy, three triggers, one position at a time; checked in order A, B, C at each close) | **A fear:** 2-day RSI sum < 35 and VIX >= 30 -> call 1.05 x close, >= 30 days, sold after 5 days, 15% of account. **B deep:** v1.2 dip + close below the lower Bollinger band (or a -1.5 sd day), VIX < 30 -> call 1.02 x, >= 7 days, sold at the first close above the 5-day average (max 10 days), 10%. **C ordinary:** other v1.2 dips, VIX < 30 -> ATM call, same exit, 5%. (v1.2 = RSI sum < 35, above the 200-day average, < 2 of EMA 20/60/120/250 broken, no EMA20/60 rejection in 6 days) | Backtests 2014-25 on real quotes: A 74% winners +47% a trade; B 62% +45% (a few big trades). Playbook B base passed both unseen periods (2024-25 lockbox, Nov 2025-Jul 2026). v1.2 confirmed on 6 foreign / old samples (4 of 6). | Paper: train2 `~/fwdV` (v2.0, from 20 Nov), `~/fwdF` (fear), `~/fwdD` (older books), real closing quotes `~/fwdQ`. First v2.0 trade sold 30 Nov close. Reviews at >= 8 trades per trigger. |
| Playbook E (late-day fade held overnight) | | Failed the unseen holdout (-0.10% a trade) | closed |

## 2. On paper trial (forward records; no AI, no orders)
| Item | Rule (short) | History | Recorder / reading |
|---|---|---|---|
| **GRAND BOOK** (11 sleeves: DIP, R1-R4, LITE, CR1, TK2, GR2, GR3, NIGHT; equal risk) | each sleeve keeps its own rule; book = average of risk-scaled sleeves | Sharpe 0.93 / 1.01 / 2.02 (2016-19 / 2020-23 / 2024-25; biased up); sleeves nearly uncorrelated | `~/fwdTT/grand/grand_forward.csv`, read after 60 days (PREREG_2026-11-26_grand-book_v1.md) |
| **Z6 fear-dip same-day call** | the morning after a fear dip, same-day call | 17 trades, weak; lead only | train2 `~/fwdQ` (z6), real quotes |
| **R1** VIX 20-25 | at 12:00, 15m RSI(14) > 60 long / < 40 short, to 15:55 | 56% right, ~0 bp | `~/fwdTT`, read after 30 trades |
| **R2** Friday trend | Fri 11:00-14:00, 15m EMA 8/20/60/120/250 all stacked -> follow 60 min | 57% right, +2 bp | `~/fwdTT`, read after 60 trades |
| **R3** stress-day trend | below 200-day EMA or VIX >= 20: 5m EMAs stacked at 12:00 -> follow to 15:55 | 55% right, -3.5 bp (big reversals) | `~/fwdTT`, read after 40 trades |
| **R4** pre-open hour | ES moved >= 10 bp 08:29-09:29 -> follow it 09:31-15:55 | +4.3 bp a day (best plain rule) | `~/fwdTT`, read after 60 trades |
| **LITE model** (frozen) | 20 free inputs -> up-probability for 15 / 60 min / close, every 5 min | 2024-25 0.517 / 0.520 / 0.519 | `~/fwdTT/combo_forward.csv`, read after 60 days |
| **GEX recorder** (moomoo, live) | dealer gamma, flip level, call wall for SPY, SPX, MAG7 + VIX term structure, every 5 min | 1 yr SPY: GEX level -> 60 min 0.549; negative GEX -> moves x1.4-1.5 | laptop `D:\0dte\gex_live` (owner starts the .bat); owned by the SPX session |
| GEX multi-year test | SPY GEX Sep 2022-Oct 2026 + SPX Apr 2023-Oct 2026 (friend's Databento, cap US$110) | pending | SPX session |

## 3. Inputs: what each is worth for direction (unseen-data AUC; 0.50 = coin flip; owner's bar 0.60)
| Input | Worth | Use |
|---|---|---|
| Distance from yesterday's high / low / close; breaks of yesterday's high / low continue | strongest single input; theme of the specialist search | lean / LITE model |
| VIX rank (higher -> less up), 2-day RSI sum, gap | steady small | lean / LITE |
| Fear-contrarian: session put/call, puts dear vs calls (option skew), VIX rank | 0.53-0.54 steady | input, not a rule |
| Pre-open hour (ES 08:29-09:29) | 0.51-0.55 steady | R4, LITE |
| TA at the right time / state (VIX 20-25, Friday, below 200 / 50-day): trend carries | 0.53-0.58, beat luck twice | R1-R3 |
| Dealer gamma (GEX) | direction: 1-yr strike-level 0.54, 10-yr daily 0.50; **size of moves: strong (x1.4-4)** | move-size / volatility filter |
| Order book (best bid / ask sizes) | 0.575 for 1 second only | not tradeable |
| Candles, volume sequences, 664 pattern states, Crabel states, option IV changes, implied price, overnight sessions other than pre-open, Asia | ~0.50 / luck | closed |

## 4. Data we hold
| Data | Span | Where |
|---|---|---|
| SPY 1-minute (RTH) build with layers L1-L4 | 2016-01 .. 2025-10 | train2 `~/mm/in/lockbox_build` |
| SPY 1-minute extended hours, MAG7, QQQ/IWM/DIA, TLT/HYG/GLD, sectors, VXX/UVXY (moomoo) | 2018-11 .. 2026-11 | `D:\0dte\market_data\moomoo` (downloading) |
| ES futures 1-minute, 24-hour session | 2016-05 .. 2025-11 | train2 `~/mm/in/es` |
| SPY whole option chain quotes 1-minute + SPY 1-second quotes | Nov 2025 .. Oct 2026 | train2 `~/mm/in/owner_spy_chain_...` |
| SPY option trade bars 1-minute (whole chain) | Sep 2022 .. Dec 2025 | `D:\0dte\market_data\hf_spy_options_*` (+ train2 copy) |
| SPY same-day option quotes (ATM) | 2016-2023 | train2 `~/mm/in/opra_0dte` |
| SPY option open interest (<= 7 days, +-5%) | Nov 2025 .. Oct 2026 | train2 `~/mm/gex/oi` |
| SPY option order flow 5-minute (SPY/QQQ/IWM) | 2016-2025 | train2 lockbox build |
| VIX, VIX9D, VIX1D, VIX3M, VIX6M, VVIX, SKEW daily; VIX 1-min Nov 2026 | 1990+ | `D:\0dte\market_data\vix_yahoo` |
| SqueezeMetrics DIX / GEX daily (SPX) | 2011 .. Jan 2026 | `hf_gemini\batch4` |
| Live: moomoo quotes (delayed), Yahoo bars | forward | recorders |
Missing: NYSE TICK / TRIN / breadth, Level 2, SPX option history before Apr 2023 (paid), Fisher / Kaufman books.

## 5. Test methods (the kit)
- **Plan first:** every test is filed (PREREG file, clock-read time) before results; amendments say what was seen.
- **Find -> confirm -> read:** pick on 2016-19, confirm on 2020-23, read once on 2024-25; 2024-25 has had 6 model looks, so new combinations
  are judged on forward days.
- **Luck check (placebo):** move each signal to a random other day of the same period, 20-50 times; a family only counts if it beats the 95th draw.
- **Owner's bars:** direction model AUC >= 0.60 with interval > 0.50; option tests judged on money (top fifth before costs).
- **Costs:** 1 bp a round trip for SPY shares / ES; options far more (same-day ATM premium ~0.9% of spot).
- **Runners:** `lean_direction_holdout_v1.py` (any input list), `ta_by_time_v1.py` / `ta_by_state_v1.py` (indicator x condition),
  `pattern_atlas_v1.py`, `specialist_book_v1.py` (time x hold x trigger x condition, with book test), `combo_lib_v1.py` (live inputs).
- **Guards:** no look-ahead (end-stamped bars, completed bars only; watch negative array indices before 10:30); paid data only with the
  owner's yes, capped ledger, key never printed; read-only broker connections.

## 6. Book setups extracted and tested (`book_extracts\`)
- **Street Smarts (Raschke & Connors):** Turtle Soup, Turtle Soup Plus One, 80-20, Momentum Pinball, 2-period ROC flip, the Anti, Holy Grail,
  ADX Gapper, Whiplash, 3-day unfilled gap, ID/NR4, HV ratio + inside/NR4, Smart Money Index, Morning News reversal, Big Picture news;
  (TICK / TRIN / breadth setups need data we lack).
- **Trader's Toolkit (AI synthesis):** VWAP trend, VWAP reclaim 10:00-11:30, first-5-minute-candle ORB, volatility-scaled gap fade.
- **Crabel (full book):** stretch ORB, early entry, move-off-the-open continuation, contraction (NR4/NR7/ID/doji/2-3-bar NR) breakouts with
  1-5 day exits, expansion fades, gap rules, close-to-open 4-day patterns, upthrust / spring. Book numbers are S&P 1982-88 with direction
  picked after the fact.
- **Grimes (EPUB, complete):** nine trade templates, Keltner 2.25 ATR, MACD 3/10/16 rules; no index statistics tables in this edition.
- **Round 2 result (26 Nov):** 0 of 28 book setups pass after 1 bp costs (PREREG_2026-11-26_specialist-book-r2-books_v1.md); weak positives: Crabel contraction ORB, VWAP reclaim, daily mean reversion.
- **Round 3 result (26 Nov, Antigravity extract `SETUPS_EXTRACT_2026-11-26.md`):** 116 setups coded. Fisher ACD 0 of 28, Larry Williams 0 of 31,
  Carter + Trading Sardines 0 of 25 pass after 1 bp. Overnight papers 7 of 32 pass = 3 findings: the plain overnight drift (already NIGHT),
  **pre-FOMC drift** (long ES 13:45 the day before a Fed meeting -> 13:45 meeting day: +7 / +35 / +18 bp a meeting, ~8 a year; new candidate)
  and jump continuation (fails 2024-25). Book of the 7 fails 2024-25 (PREREG_2026-11-26_specialist-book-r3_v1.md).

## 7. Next
1. Specialist rounds 1-2: DONE 26 Nov. Round 1 (6,155 generic specialists): luck-level. Round 2 (28 book setups): 0 pass. Round 3 (Antigravity
   extract): DONE 26 Nov: no book setup passes; pre-FOMC drift is the one new candidate.
2. Night session: DONE 26 Nov (PREREG_2026-11-26_night-session-book_v1.md): no specialist book survives 2024-25; the plain overnight drift is real (+2-4 bp a night gross, all periods) but needs futures / shares, not options.
3. **Toolkit v2 + final out-of-sample replay: DONE 27 Nov, FAIL** (PREREG_2026-11-26_toolkit-prune_v1.md). Pruning cut nothing (sleeves hedge each
   other); the allocation study picked equal weight of 12 sleeves (11 + FOMC); on the unseen year 3 Nov 2025 - 25 Nov 2026 with US$5,000 it ended
   $5,011 (+0.2%, Sharpe 0.13, max drawdown -1.5%); v1 $5,026. Only long-side drift sleeves made money (NIGHT, DIP, GR3); intraday direction
   sleeves lost. Earlier plan text: **Prune the toolkit** (owner 26 Nov): cut drawdown without losing money, chosen on 2016-23, then ONE final out-of-sample test on
   unseen SPY minutes 3 Nov 2025 - 25 Nov 2026 (Antigravity builds the data: `PROMPT_ANTIGRAVITY_2026-11-27_final-oos-data_v1.md`).
4. Forward readings: v2.0 triggers at >= 8 trades; R1-R4 and LITE after 30-60 days; GEX after the multi-year test.

## 8. Closed (do not re-test without new information)
Option selling / credit spreads / condors (owner: direction only); Greek-based contract pickers; one-model direction at 0.60; trend-break exits
and plain stops on R1-R3; candles / volume patterns / pattern atlas / patterns-in-context; next-session direction from Asia; noise-band
intraday momentum (H1); late-day fade E; option-price regime filters; holding-SPY overlays (owner: options only).
