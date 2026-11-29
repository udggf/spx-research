# Antigravity brief, TASK 4: independently recheck Claude's Nison candle-pattern work of 28 Nov 2026

Written 28 Nov 2026 ~23:25 AEST by Claude for the owner. His words: "I don't trust you, get Antigravity to do it, let it recheck what you did."
Your job is to find out whether Claude's conclusions are right. Look hard for bugs, leaks and wrong choices. Report plainly where Claude was
wrong.

## Rules (as in Tasks 2-3)
- **Research only.** No orders, no broker connection, no paid data, no installs. Do not touch train2, cron, the paper bots or the VPS.
- **Files.** New files only, prefixed `ag_nison_`, in `D:\0dte\ibkr_analysis\anatomy`. Plain words; the owner reads on a phone.
- **Do not open:**
  - his real-trade records (`spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`);
  - `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`;
  - the blind-test key.
  - `candle_shape_copy_v1.py`'s "examples" section reads a real-trade file: reuse only the part above `# ---- examples`, or build your own
    loader.
- **Never read or show** the owner's SPX desk answers s045-s079 (still unanswered). Never change the frozen bots or their scorers.
- **Clock and Python.**
  - Clock: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`.
  - Python: `py -3.14 -I -X utf8`, numpy / pandas / pyarrow / matplotlib only.
- **Independence.** Pre-register first (`ag_nison_prereg_v1.md`, with the clock time). Write your own code from the rules below. Open
  Claude's code and result files only AFTER your own results file is written, then compare line by line.
- **Option pricing:** a NaN bid = $0.

## What Claude did and concluded (the three pre-registrations hold the full rules)

**1. Study on his answered moments** (`nison_study_pdf_v1.py`, PDF `WHAT_THE_BOT_LEARNED_2026-11-28.pdf`, `nison_study_v1_signals.csv`)
- Method:
  - the japanese-candlestick skill's `candle_metrics.py` (path in `chart_reader_bot_v1.py`), unmodified;
  - the last 40 FINISHED candles of 1m, 5m, 15m, 1h, 4h and D;
  - a signal counts if it ends in the last 3 candles and its prior-trend context is met.
- Claim:
  - about 4,700 signals over 522 moments;
  - he followed the pattern's direction 48% (elsewhere) / 53% (at his levels);
  - SPY followed over the next 60 min 49% / 48%;
  - the base rate at his moments was 57.9% up.

**2. Two standouts on fresh days** (`PREREG_2026-11-28_nison-standouts-confirm_v1.md`, `nison_standouts_confirm_v1.py`, `.out`)
- Data: 600 random days 2016-2026 (his dates excluded), every 30 min from 10:00 to 15:00.
- Results:
  - piercing pattern up 52.0% (870) against a base of 53.2%;
  - bullish harami 53.9% (1,513).
  - Both FAIL.

**3. Screen of all patterns** (`PREREG_2026-11-28_nison-pattern-screen_v1.md` with Amendment 1, `nison_pattern_screen_v1.py`, `.out`, `_find.csv`)
- Data: 957 days, 2022-01-03 .. 2026-11-25, his dates excluded, split half FIND / half CONFIRM.
- Cells: pattern x direction x timeframe x {anywhere, at his level} x {15, 60 min}.
- FIND result: 398 cells with >= 40 signals; 0 survive a Benjamini-Hochberg 10% cut. Nothing confirmed.
- Conclusion: single Nison patterns are closed as SPY signals.
- "His level":
  - major lows / highs = yesterday's low / high, plus 15m swing points of 8 days with a tail >= 40% or tested twice;
  - "at level" = within 1 15m-ATR;
  - code: `levels()` in `bot_v3_owner_reads_v1.py`.

## What to check (each one: confirmed / wrong / unclear, with evidence)
1. **The detector is used correctly.**
   - Only finished candles: no forming 4h / D or 1h candle.
   - `bar_index` relative to the 40-candle window; context flag read correctly.
   - The windows are not part of the bullish / bearish tests (Claude kept them in the screen, but not in the study). Does it matter?
   - Spot-check 5 detected patterns per family on real charts by hand.
2. **No look-ahead.**
   - The decision minute t uses only candles before t.
   - The 15 / 60-minute outcome starts at the last close before t.
   - The level code uses nothing after t.
3. **Baselines.** Is "follow-rate minus the same half's base rate" the right comparison? Try at least one alternative:
   - a time-of-day matched base;
   - or a regression with a day trend control.
   Does any conclusion change?
4. **Statistics.**
   - Is the false-discovery cut computed correctly (Claude's step-up code)?
   - Is the binomial test against the base fair, given that 11 points a day are not independent?
   - Re-do it with a day-clustered test. Would a fair version find candidates Claude missed?
5. **Power.** With about 400 FIND days, how big an effect could the screen detect? State plainly whether "nothing passed" means "nothing
   there" or "too small to see".
6. **Coverage.** Patterns or settings Claude did not test that Nison stresses:
   - confirmation on the NEXT candle;
   - location at the owner's levels on 1h / 4h;
   - longer horizons such as to the close.
   Test at most 3 of your choice, pre-registered, on the same split.
7. **The owner's own use.** On his answered calls (Replay m069-m119 + SPX s000-s044 + the 470 set): when a pattern at his level agrees with his
   call, does his call do better (SPY move; options where priced: `owner_calls_options\extract_quotes_v2.parquet` /
   `extract_quotes_spxdesk_v1.parquet`)? That is the "use it alongside my strategy" question.

## What to hand back
1. `ag_nison_prereg_v1.md` (before results).
2. `ag_nison_recheck_v1.md`, at most 2 pages, plain words:
   - the table of checks 1-7 (confirmed / wrong / unclear);
   - every bug found in Claude's code;
   - your own screen result;
   - the "alongside his strategy" answer;
   - a one-line verdict: "Claude's conclusion stands" or "Claude was wrong because ...".
3. Scripts, prefixed `ag_nison_`.

## What I (Claude) would have done
I am the one being checked, so take this only as a list of my weak spots, not as advice:
1. **My baseline is the same-half base rate,** not time-of-day matched. If SPY tends to rise at certain times of day, some cells could be
   biased.
2. **My binomial p-values treat the 11 points a day as independent.** They are not, so my p-values are too small. That makes "nothing
   passed" more likely right, but check it.
3. **I counted any pattern ending in the last 3 candles,** so stale patterns count the same as fresh ones. Nison wants confirmation on the
   next candle for several of them.
4. **Stop and ask the owner** before:
   - anything needing his time;
   - paid data;
   - touching his real-trade records.
