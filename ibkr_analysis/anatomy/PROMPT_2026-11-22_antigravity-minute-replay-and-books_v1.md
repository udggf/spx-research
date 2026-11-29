# Brief for Antigravity: minute-by-minute replay engine, decision journal, and two book extractions (22 Nov 2026)

## 0. Where the project stands (read, do not edit)
Folder: `D:\0dte\ibkr_analysis\anatomy\`. Master log: `SPEC_2026-11-21_trade-anatomy-v1.md` (bottom sections).

**Done and archived:**
- **A100 search v1:** 0 / 57 finalists, ML filter failed.
- **v2 structural sleeves:** 0 / 24.
- **v2 9-layer funnel:** 0 / 6; it had 5 bugs found by the owner's audit.
- **v2.1, fixed playbooks re-tested alone:**
  - Playbook B, Connors dip-buy: `playbook_B_v1_report.txt`, blotters `playbook_B_blotter_unit_v1.csv` and `_account_v1.csv`.
  - Playbook E, late-day fade: `playbook_E_v1_report.txt`, blotters `playbook_E_blotter_unit_v1.csv` and `_account_v1.csv`.
  - The owner checked both by eye.

**Owner decisions now in force (22 Nov):**
1. **The model learns; we prepare information.** No hand-made condition -> strategy mapping. No outcome statistics used to choose
   inputs. The AI model decides at every decision what to do and why, including whether a candle label counts yet or whether to wait.
2. **Minute by minute, not daily.** Inputs = ALL outputs of frozen Layers 1, 2, 3, 4 at every 1-minute bar 09:30-15:59, 2016-2023.
3. **Every decision walks Layers 1 -> 9 in order and is journaled,** so any minute can be checked afterwards.
4. **One engine, two roles:**
   - Claude builds the minute INPUT MATRIX (Layers 1-4 + priors) and you audit it.
   - YOU build the minute REPLAY ENGINE + decision journal + visual replay, and Claude audits it.
5. **Sealed:** the 2024-25 lockbox (`D:\0dte\colab_kit\anatomy_a100\a100_lockbox.zip`) and the 2025-26 Massive holdout (train2
   `~/anatomy_holdout/`). Never open, read or list their contents.
6. **Playbook A (options) is BLOCKED:** our option data is trade prints only (no bid / ask). Do not report option P&L results.

## 1. Task A - minute replay engine (build it; Claude audits)
Build in a NEW folder `D:\0dte\ibkr_analysis\anatomy\antigravity_replay\`. Heavy runs go to the train2 server (owner rule: big
computation and every download there).

### A1. The replay walks one minute at a time, blind to the future
- Inputs:
  - prices: `D:\0dte\market_data\spy_1m_2016_2023_panel.parquet`;
  - the minute input matrix: Claude delivers it as parquet keyed by (date, minute), column groups L1_*, L2_*, L3_*, L4_* and PRIOR_*,
    each column with a "known at" rule. Build against that interface; a column dictionary comes with it.
- At each minute, in this order, the engine reads the inputs and writes one journal row per decision (enter / hold / exit / nothing)
  with a decision id and reason codes:

  | Layer | Content |
  |---|---|
  | L1 | swing structure on 1m / 15m / 1h / 4h / daily |
  | L2 | active levels and distances, touches, first touches |
  | L3 | relative volume, candle / Nison labels, volume sequences, Crabel, momentum, volume flow |
  | L4 | setup events and direction |
  | L5 | candidate entry / stop / target / size |
  | L6 | risk governor: allowed or blocked, and which rule |
  | L7 | order type, fill price, fees |
  | L8 | open position, exit trigger and reason |
  | L9 | the decision itself |

- The DECISION logic is pluggable (the model will supply it). For calibration it must run fixed rules (A3).

### A2. Fills, costs and data traps (all verified on this project, use them exactly)
**Prices:**
- **Market-on-close fills = the OFFICIAL close** from `ext\spy_daily.csv`. The 15:59 1-minute bar's close is NOT the official close: it
  differs by > 2 bp on 5-87 days a year (closing auction).
- **Next-open fills = the 1-minute panel's 09:30 open.** `ext\spy_daily.csv` has 25 days (2016: 10, 2017: 13, 2019: 1, 2023: 1) whose
  'open' is a copy of the previous close. The list is in SPEC "DATA FIX".
- **Half-days (9 in 2016-23) are not in the 1-minute panel.** Positions held across them must be handled (use the daily file's
  open / close on those days).

**Costs and cash flows:**
- Dividends: `D:\0dte\market_data\hf_gemini\batch3\spy_dividends_2015_2023_v1.csv` (real SSGA amounts). A long held at the close
  before an ex-date receives the dividend; a short pays it.
- Commission $0.009 a share round trip. Slippage $0.01 a share for market orders and stops; auction (close / open) legs none. Limits
  fill only on a 1-cent trade-through.
- Short borrow 0.30% a year per CALENDAR night.

**Account and output:**
- Rails (fixed): $100k; size min(1, 10% / 36-day EWMA volatility); total open risk <= 6%; no entry on a day the account is down >= 2%;
  at a >= 15% drawdown new sizes x 0.5 until <= 10%.
- Blotter columns: entry and exit timestamp (YYYY-MM-DD HH:MM), side, prices, shares, fees, dividend, borrow, $ P&L, MAE%, MFE%, exit
  reason, equity after.

### A3. Calibration BEFORE anything new (the engine is trusted only after these pass)
1. Reproduce Playbook B and Playbook E from their v2.1 blotters:
   - identical entry dates;
   - identical close / open fill prices;
   - per-trade P&L within 0.1 bp;
   - the same account equity path within $1.

   Rules: `PREREG_2026-11-22_v2-1-playbook-B_v1.md`, `..._playbook-E_v1.md`. B is in the market about 11% of days, E overnight only.
2. Then add what only a minute replay gives:
   - B with intraday stops at the exact minute touched (stop grid 1 / 2 / 3 ATR as in the B pre-registration);
   - MAE / MFE for both.
3. Look-ahead check: rerun on data cut at 2020-12-31; every entry up to 2020-12-23 must be identical.
4. Print the first 10 trades of each, with a minute-by-minute playback trace (09:30, 09:31, ...) for one winner and one loser.
5. Report the calibration as a table: matched / not matched, with every mismatch listed and explained. Stop there for the owner and
   Claude.

### A4. Visual replay (after calibration)
- An equity curve and drawdown vs SPY buy-and-hold.
- Zoomable 1-minute charts with entry / exit markers.
- Built from the blotter and journal files only.

## 2. Task B - audit Claude's inputs (read-only)
1. `condition_map_daily_v1.csv` + `condition_map_v1_report.txt`. These are daily labels, now only a small part of the inputs. Check
   the 10 sample days against a chart and confirm that no input column uses future data.
2. The minute input matrix when Claude delivers it:
   - check the "known at" rule of every column group;
   - check that higher-timeframe values use only COMPLETED bars (or are flagged as forming);
   - check that pivots appear only after their confirmation bars, and that profiles / medians exclude the current day where the
     frozen definition says so.

   Report findings with file:line. Do not change Claude's files.

## 3. Task C - books (extraction only; same 12-field template as `research\books\BOOKS_INDEX.md`)
Only from copies the owner gives you. No shadow-library downloads.
1. **Thomas Bulkowski, *Encyclopedia of Candlestick Charts*.** Extract its statistics table for every candlestick pattern in the SAME
   machine-readable layout as `research\books2\BOOKS2_BULKOWSKI3_PATTERN_STATS.csv`:
   - pattern; bull / bear market; direction; samples;
   - reversal / continuation rate; overall performance rank; average move; failure rates; frequency rank;
   - the book's exact definitions of each column.

   Add a column mapping each pattern to our Nison codes (`nison_patterns.py`, CODES dict, ~41 codes). Write
   `research\books2\BOOKS2_BULKOWSKI_CANDLES_PATTERN_STATS.csv` + `.md`. Mark everything "author's claim, unverified" and note the
   sample (daily charts of US stocks, the book's period). These become PRIOR_* inputs. The model treats them as priors, not facts
   about SPY minutes.
2. **James Dalton, *Mind Over Markets*, and Al Brooks, *Trading Price Action* (Trends / Trading Ranges / Reversals)**, if the owner
   provides them. Extract every CONDITION definition with exact numbers:
   - day types; balance vs imbalance; value-area rules; opening types;
   - Brooks' trend vs trading-range tests;
   - context -> setup rules.

   Do NOT turn them into a mapping. The model will see them as inputs or labels and learn what to use. Mark invented numbers
   "[Suggestion]".

## 4. Rules (strict)
- **Write only new files:** in your own folder `antigravity_replay\` (Task A) or as new files in `research\books2\` (Task C). Never edit
  a `_v1` file, a frozen layer, Claude's scripts or the SPEC. Check that a file name does not exist before writing.
- **No outcome inference:** do not pick inputs, conditions or strategies by looking at results. The engine records; the model learns.
- **Sealed holdouts stay sealed;** 2024-25 data is never read.
- **The owner's reversal rule is confidential:** call it OWN_rev, never restate its thresholds.
- **Every result states its look-ahead check result,** and the first-10-trades eye check.
- **The owner decides.** Live trading, real money and opening the holdouts are the owner's switches only.

Deliver Task A3's calibration table first, then Task C1's candle stats when you have the book. Claude is building the minute input
matrix in parallel; its column dictionary will be at `anatomy\MINUTE_MATRIX_COLUMNS_v1.md` when ready.
