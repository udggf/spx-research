# Antigravity brief, TASK 2: a trade-cloning model that replicates the owner's exact trades from his behaviour alone

Written 28 Nov 2026 00:15 AEST by Claude for the owner.

## Order of work

1. **First finish TASK 1**, the peer review you are already doing: `PROMPT_ANTIGRAVITY_2026-11-28_knowledge-transfer-review_v1.md` plus its ADDENDUM. Hand that back before starting this one.
2. **Then this task.** Research only. No orders, no broker connection, no paid data, no installs. Do not touch train2 jobs, cron, paper bots or the VPS. New files only, prefixed `ag_clone_`, in `D:\0dte\ibkr_analysis\anatomy`. Plain words; the owner reads on a phone.

## The owner's request (his words, shortened)

"Come up with a better knowledge transfer architecture to copy everything and replicate the exact trades I would, without providing it context."

**Without context** means the model learns from what he DID (his trades and his desk clicks) plus market data only. He writes no notes and gives no explanations, and the design must need **zero minutes of his time**.

**Exact trades** means, for any trading day, the model says:

- **when** he would open a trade (to the minute);
- **which side** (call or put);
- **which contract**: same-day or 1-day, and how far from the money;
- **how big**: number of contracts, relative;
- **when** he would close it.

## Why the last attempts failed

Task 1 covers this in detail. Short version:

- We copied his **direction at moments we chose**. The desk moments were random or rule-picked, so we never modelled **when he chooses to act at all**.
- His exits were modelled from 1-minute chart summaries that do not contain what he watches live: the option's own price and spread, the second-by-second tape, P&L since entry.
- About 470 direction labels. Agreement reached 65%. Every option P&L copy failed.

Those were the wrong targets. A trade clone has to learn the whole decision sequence from his real logs: stay flat or act, then side, contract and size, then hold or exit.

## Data you may use

All of it stays on the laptop except the market data already on train2.

### His behaviour (LOCAL ONLY: never copy or upload anywhere)

- IBKR SPX option fills, Oct 2025 - Nov 2026: `D:\0dte\ibkr_analysis\spx_trades_all.csv`, 536 rows.
  - Columns: opened_brisbane, ny, session, contract, dte, side, qty, px_in, px_out, held, pnl.
  - Grouped into 441 positions in `anatomy\owner_ibkr_positions_v1.csv`.
- moomoo deals, 2024 - Jun 2026: `D:\0dte\ibkr_analysis\moomoo_records\moomoo_deals_v2.csv`, 2,404 deals.
  - Columns: code, qty, price, trd_side, create_time (New York time).
  - About 643 positions; the SPX / SPY option ones are built in `moomoo_records\moomoo_fade_check_v1.py`.
- Already-built positions with SPY context: `anatomy\owner_real_trades_decompose_v1.csv`.
  - 562 positions over 161 days, 2024-08 .. 2026-11.
  - Split: IBKR US hours 86, IBKR pre-market 188, moomoo US hours 288.
  - Most IBKR SPX trading is in the overnight / pre-market session. Overnight SPY bars do not exist (moomoo extended hours run 04:00-20:00 ET). Say what you do about that.
- Desk clicks: `anatomy\replay_desk_answers\` (120), `anatomy\teachback_answers\` (30). Use as extra labels only, flagged as a different source: a desk is not live trading.

### Market data

- **SPY 1-minute bars**, extended hours, 2018-11 .. 2026-11: `D:\0dte\market_data\moomoo\1m\SPY\*.parquet`.
  - time_key = bar END.
  - Always pass the bars through `anatomy\spy_clean_wicks_v1.clean`.
- **Clean regular-hours file 2016 .. Jan 2026**: `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`.
- **SPX / SPXW option quotes**: one-minute bid / ask, expiries within 7 days, strikes within ±5%, 2023-04-03 .. 2026-10-29. On train2: `~/mm/gex/friend_spx/<date>.cbbo.parquet` (README there).
  - To use them **without sending any trade detail to train2**, cut a per-day band (all minutes, at-the-money ± a few strikes, 0-2 DTE) for EVERY day in the range on train2, then copy that to the laptop. Never send his dates, times or contracts.
- **SPY same-day option quotes** 2016-2023: train2 `~/mm/in/opra_0dte/<date>.parquet`.
- **The owner's own SPY full chain**, 1-minute, Nov 2025 - Oct 2026: `D:\0dte\databento\` (see its folders).
- **QQQ / IWM / VIX family / sector ETFs**, 1-minute: `D:\0dte\market_data\moomoo\1m\`. VIX daily: `D:\0dte\market_data\vix_yahoo\`.

## The architecture to design and test

Propose your own; it must cover these parts. Every input at time T may use only data up to T.

1. **Act / don't-act model ("when he trades").** A minute-by-minute event model over every minute of every day he was active in that account.
   - Positives: his entry minutes. Negatives: all other minutes.
   - Account for availability: he only trades when he is at the screen. One option is to model days, or sessions, on which he made at least one trade. Explain your choice.
2. **Side model:** call or put, given that he acts.
3. **Contract and size model:** DTE (0 / 1 / 2+), moneyness relative to the price, quantity bucket.
4. **Exit model:** minute by minute after entry, including inputs from the option itself:
   - option mid / bid vs his entry price (his P&L so far);
   - the spread;
   - time held;
   - plus market inputs.
   - Test also a model that predicts his holding-time bucket at entry.
5. **Inputs to consider** (justify each; add your own):
   - multi-timeframe candles and indicators: Bollinger 20/2, RSI 6, NEW0 = SMA(RSV21, 5, 1) and its 8 / 55 versions, his "overstretched on every timeframe" state;
   - opening gap; time of day;
   - distance to the prior-day high / low / close and to the session high / low;
   - QQQ and VIX moves;
   - option implied move and spread;
   - his own recent P&L and number of trades today (people change behaviour after a loss);
   - day of week.
6. **Model families:** your choice. Small data argues for gradient-boosted trees, regularised logistic or a small sequence model; numpy / pandas only, nothing installed. Compare at least two families.

## Evaluation (pre-register before any result, with the clock time)

Split **by time**:

- **moomoo 2024-08 .. 2025-06:** build.
- **moomoo 2025-07 .. 2026-06 and IBKR 2025-10 .. 2026-11:** test. One account the model never saw counts as the strongest test.

Report each of these against simple baselines: "his usual time of day", "always call", "random with his trade rate".

- **Entry timing:** of his real entries in the test period, the share the model flags within ±5 and ±15 minutes (recall). Of the model's flags, the share that are his entries (precision). Report at a threshold that matches his trade count.
- **Side:** % matching his side on his entries.
- **Contract / size:** % matching his DTE bucket and his moneyness bucket.
- **Exit:** median absolute error in minutes vs his exit; % within ±5 min.
- **"Exact trade" score:** % of his test trades where the model's trade has the same side, an entry within ±5 min and an exit within ±10 min.
- **Money (second, after the copy):**
  - P&L of the model's own trades on real SPXW quotes (ask in / bid out) in the test period;
  - his real P&L in the same period;
  - random trades at his trade rate.

**Pass for the architecture:** side match ≥ 70% on test, AND entry recall within ±15 min at least 2× the random-with-his-rate baseline, AND an exit model whose hold buckets beat "his median hold for everything". Report every number even if nothing passes.

## Rules of work

- Read the clock with Python: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`. Times are AEST.
- Python: `py -3.14 -I -X utf8`. numpy / pandas / pyarrow / matplotlib only.
- Do not open:
  - `trading_strategy_v1.txt`
  - `STRATEGY_V3_SPX_2026-11-27.md`
  - `paper_bots\spx_v3_bots.py`
  - the blind-test answer key `agent_blind_trade_MAPPING_do_not_share.json`
- No look-ahead. Fills at the next quote after a decision. moomoo time_key = bar END. OPRA cbbo rows = the quote at the stamp.
- If a result looks too good, assume a bug and check 5 trades by hand.

## What to hand back

1. `ag_clone_design_v1.md`: the architecture in one page, with a diagram in text and the reason for each part.
2. `ag_clone_prereg_v1.md` (written before results) and `ag_clone_results_v1.md` (at most 2 pages):
   - the scores table above;
   - what the model learned, in plain words: the top inputs for "when he trades" and "when he exits";
   - what could not be checked.
3. Scripts, prefixed `ag_clone_`.

## What I (Claude) would have done

1. **Start with "when he trades", not "which way".**
   - It has never been modelled, and it is probably the most learnable part: people are creatures of habit about time of day, gaps, and moves of a certain size.
   - It is also needed before anything can replicate "exact trades".
2. **Get the option-price inputs in early.** I expect his exits to depend on the option's own P&L (take a quick profit, sit on a loser) more than on the chart. Our chart-only exit model learned nothing.
   - Cut the SPXW band per day on train2 for ALL days, never his dates, and bring it to the laptop.
   - moomoo deals carry fill prices, so his P&L path can be rebuilt from the quotes.
3. **Keep the account split honest:** build on moomoo, test on IBKR. His behaviour and results changed between the accounts (moomoo +$17k, IBKR −$16k, IBKR mostly pre-market and overnight). If the clone only works within one account, say so.
4. **Expect a sobering money result.** Even a perfect clone reproduces his roughly break-even overall record. The value of a clone is to then find which of his trades to keep, and that only works once the copy itself is good. Report copy quality and money separately.
5. **Stop and ask the owner** before:
   - anything that needs his time;
   - any paid data;
   - any step that would send his trade details off the laptop.
