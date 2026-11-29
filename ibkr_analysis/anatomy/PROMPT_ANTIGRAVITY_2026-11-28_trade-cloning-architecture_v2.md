# Antigravity brief, TASK 2 (v2): a clone that replicates the owner's exact desk decisions from his behaviour alone

Written 28 Nov 2026 by Claude for the owner. **This replaces v1; ignore `..._trade-cloning-architecture_v1.md`.**
The owner's correction: "Not for IBKR, just the 120 I did and 30." Do not use his IBKR or moomoo trade records at all.

## Order of work

1. **Finish TASK 1 first:** the peer review in `PROMPT_ANTIGRAVITY_2026-11-28_knowledge-transfer-review_v1.md` plus its ADDENDUM.
2. **Then this task.**
   - Research only: no orders, no broker connection, no paid data, no installs.
   - Do not touch train2, cron, the paper bots or the VPS.
   - New files only, prefixed `ag_clone_`, in `D:\0dte\ibkr_analysis\anatomy`.
   - Plain words; the owner reads on a phone.

## The request

"Copy everything and replicate the exact trades I would, without providing it context." That means:

- The model learns only from what he DID on the desks, plus the market data at each moment. His written notes are not inputs.
- He spends zero minutes on this.
- "Exact trade" on a desk moment means **the same decision as his: Buy / Hold / Sell AND the same holding time** (5 / 15 / 30 / 60 min).

## His decisions: the only labels

| Source | Count | What it has | Mix |
|---|---|---|---|
| Replay Desk, `replay_desk_answers\data\users\me\m000..m119.json` | 120 | `dir` (buy / hold / sell) and `horizon` (5 / 15 / 30 / 60) | buy-60 37, hold 22, sell-5 22, buy-5 14, sell-60 9, sell-15 7, buy-30 5, buy-15 3, sell-30 1 |
| Teach-back round 1, `teachback_answers\data\users\me\t000..t029.json` | 30 | `own` (buy / hold / sell); no holding time | hold 12, sell 10, buy 8 |

- Real dates and decision minutes are in `D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json` and `teachback_key_v1_LOCAL_ONLY.json`. They are local only.
- **Teach-back `own` caveat:** he chose it AFTER seeing Claude's call, and agreed with it 23 times out of 30. Flag it as weaker; report results with and without it.
- **Desk-era caveat:** the 4h and D charts were added at m069. Use that as an input or a split.
- His notes in those files are NOT model inputs. You may read them only to understand what to engineer, and must say where you did.

## Market data at each moment

What he saw: 1m, 5m, 15m, 1h finished candles; 4h and D showing today's candle so far. Bollinger 20/2, RSI 6, NEW0, MACD were on screen.

- **Desk moments:** `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet` (regular hours, repaired highs / lows).
- **Teach-back moments:** moomoo 1m `D:\0dte\market_data\moomoo\1m\SPY\*.parquet`, read through `anatomy\spy_clean_wicks_v1.clean`.
  - The moomoo time_key is the bar END.
- **Ready-made builders and inputs to reuse:**
  - `owner_copy_model_v1.py` (64 inputs);
  - `candle_shape_copy_v1.py` (720 shape inputs; it failed);
  - `copy_model_v2_rules.py` (his 5 clarified rules as 10 inputs).
- **Option quotes for pricing:**
  - `anatomy\owner_calls_options\extract_quotes_v1.parquet` (desk moments; same-day SPY to 2023, SPXW from 2024);
  - `extract_quotes_tb_v1.parquet` (teach-back moments, SPXW). Each has minutes t-1 .. t+62.
  - Pricing method: `price_owner_calls_v1.py`. ATM call / put, ask at t+1, bid at t+1+hold.
  - 24 desk moments have no same-day option and are left out of pricing only.

## What to build

A clone with two linked parts, each fed only data known at the decision. Propose the details.

1. **Decision:** Buy / Hold / Sell.
2. **Holding time** for Buy / Sell: 5 / 15 / 30 / 60.
   - The holding time is where his money was: 60-min calls +11% a trade on options, 5-min calls −8%. Treat it as a first-class target, not an afterthought.

Compare at least two model families (numpy / pandas only):

- a small decision tree or gradient-boosted stumps;
- regularised logistic;
- nearest-neighbour on standardised inputs ("which past moments look like this one, and what did he do?"). With 150 labels this may beat fitted models.

You may engineer new inputs from what was on his screen. Justify each one; do not add hundreds.

## Evaluation (pre-register before any result, with the clock time)

- **Leave-one-out**, or 10 folds grouped by date, over the 120 desk moments. Teach-back is training-only in one run and included in the other.
- **Baselines:**
  - "his most common decision" (buy-60);
  - the v1 copy model (Buy / Hold / Sell 53-56%; Buy vs Sell 70% on desk-only);
  - a random draw from his decision mix.
- **Scores:**
  - exact match on Buy / Hold / Sell;
  - exact match on decision + holding time (the "exact trade" rate);
  - Buy vs Sell agreement where both trade;
  - holding-time bucket match on his trades;
  - Cohen's kappa against chance.
- **Money**, second: priced on the option quotes, compared with his own decisions on the same moments and with random decisions in his mix. 10,000 runs.

**Pass:** exact-trade rate (decision + holding time) at least **2×** the random-in-his-mix rate, AND Buy / Hold / Sell exact match **≥ 65%**, AND holding-time bucket match better than always-60. Report every number even if nothing passes.

## Rules of work

- Read the clock with Python: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`. Times in AEST.
- Use `py -3.14 -I -X utf8` with numpy / pandas / pyarrow / matplotlib only.
- Do not open:
  - `trading_strategy_v1.txt`
  - `STRATEGY_V3_SPX_2026-11-27.md`
  - `paper_bots\spx_v3_bots.py`
  - his IBKR / moomoo records (`spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`)
- The blind-test answer key `agent_blind_trade_MAPPING_do_not_share.json` is for re-scoring Task 1 only.
- No look-ahead. A finished candle ends before the decision minute. The forming 4h / D candle uses only minutes before it.
- If a result looks too good, assume a bug and check 5 moments by hand.

## What to hand back

1. `ag_clone_design_v2.md`: one page; the architecture and why.
2. `ag_clone_prereg_v2.md` (written before results) and `ag_clone_results_v2.md` (at most 2 pages):
   - the scores table;
   - what the clone learned, in plain words (top inputs for Hold vs trade, Buy vs Sell, 60 vs 5 min);
   - the moments it gets wrong, grouped by type;
   - what could not be checked.
3. Scripts, prefixed `ag_clone_`.

## What I (Claude) would have done

1. **Model the holding time first.** His buy-60 vs sell-5 split is the strongest pattern in his labels (37 and 22 of 120), and the money followed it.
   - Ask what separates his 60-minute moments from his 5-minute ones.
   - My guess: the higher-timeframe picture (the 4h / D charts at m069+) and whether the short frames were stretched while the daily had room. That is his own clarification 5.
2. **Try nearest-neighbour early.** With 150 labels, "find the 5 most similar past moments he decided on" is often the most honest clone. It also shows him why: "this looks like m087 and m099, where you sold for 5 min".
3. **Hold vs trade is the weakest part so far** (22 holds). His clarifications define it:
   - every timeframe overstretched means hold;
   - oversold and still breaking down means wait.
   Encode those two as inputs and check whether they separate his holds.
4. **Be honest about the size.** 120 + 30 labels cannot support a large model. Report confidence intervals (bootstrap by moment) on every score, and do not claim a pass on a 3-point gain.
5. **Stop and ask the owner** before:
   - anything that needs his time;
   - paid data;
   - opening his real-trade records. They are excluded by his instruction.
