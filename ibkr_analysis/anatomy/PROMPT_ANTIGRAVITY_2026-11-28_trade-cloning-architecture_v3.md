# Antigravity brief, TASK 2 (v3): clone the owner's full-screen desk decisions, then optimise the exit on real option quotes

Written 28 Nov 2026 by Claude for the owner. **This replaces v1 and v2.**

The owner approved this order: run the clone first, then, in this same task, optimise the exit to whatever fits best.

## What Claude checked from your Task 1 review

`CLAUDE_CHECK_2026-11-28_ag-kt-review_v1.md` confirms three of your findings:

- The step-7 exit "skill" came from glued round trips and the pre-entry minute.
- The step-6 setting was 99.5% buys.
- **Full-screen calls are the copyable ones:** m069-m119 alone gives 62.7% three-class leave-one-out against a 45.1% baseline. The early calls (m000-m068) are not learnable.

So this task trains on full-screen moments only.

## Rules carried over from v2 (unchanged)

- **Research only.** No orders, no broker connection, no paid data, no installs. Do not touch train2, cron, the paper bots or the VPS.
- **Files.** New files only, prefixed `ag_clone_`, in `D:\0dte\ibkr_analysis\anatomy`.
- **Language.** Plain words; the owner reads on a phone.
- **Excluded data.** Do NOT open his IBKR / moomoo records (`spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`). Do not open:
  - `trading_strategy_v1.txt`
  - `STRATEGY_V3_SPX_2026-11-27.md`
  - `paper_bots\spx_v3_bots.py`
  - The blind-test key, except to re-score.
- **Clock and Python.**
  - Clock: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`. Times are AEST.
  - Python: `py -3.14 -I -X utf8`, with numpy / pandas / pyarrow / matplotlib only.
- **No look-ahead.** Finished candles end before the decision minute. The forming 4h / D candle uses only minutes before it. A fill happens at the first quote stamped after the decision.
- **Suspicious results.** If a result looks too good, assume a bug and check 5 moments by hand.

## Labels (full screen only)

- **Main set:** Replay Desk m069-m119 (51 moments).
  - Fields `dir` (buy / hold / sell) and `horizon` (5 / 15 / 30 / 60), from `replay_desk_answers\data\users\me\`.
  - Dates and times: `paper_bots\replay_desk_key_v1.json`.
- **Extra set:** Teach-back round 1, t000-t029 (30 moments).
  - Field `own` (buy / hold / sell). It has no holding time.
  - He chose it after seeing Claude's call (23 / 30 agreed), so report results both with and without it.
  - Dates and times: `paper_bots\teachback_key_v1_LOCAL_ONLY.json`.
- **Not used for training:** m000-m068 (no 4h / D on screen). You may report how the clone does on them, as a check only.

## Market data at each moment

As in v2:

- **Desk moments:** `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`.
- **Teach-back moments:** moomoo 1m through `spy_clean_wicks_v1.clean`.
- **Builders to reuse:** `owner_copy_model_v1.py`, `candle_shape_copy_v1.py`, `copy_model_v2_rules.py`.
- **Option quotes:**
  - `owner_calls_options\extract_quotes_v1.parquet` (desk moments);
  - `owner_calls_options\extract_quotes_tb_v1.parquet` (teach-back moments).
  - Both cover minutes t-1 .. t+62 for the near-the-money strikes.
  - Method: `price_owner_calls_v1.py`. Some desk moments have no same-day option and are left out of pricing only.

## PART 1: the clone (decision + holding time)

- Build what your proposal suggested: a two-stage model (Trade / Hold, then Buy / Sell), plus a holding-time model (5 / 15 / 30 / 60).
- Inputs: the summary inputs, plus at most a small set of candle-shape inputs, plus his 5 clarified rules.
- Compare at least two families, nearest-neighbour included.

**Evaluation:** leave-one-out over the 51 desk moments (teach-back used as training only in one run). Report:
- the exact decision;
- the exact decision + holding time;
- Buy vs Sell;
- the holding-time bucket;
- kappa.

Each score comes with a bootstrap 90% interval. Baselines:
- his most common decision;
- random in his mix;
- the v1 copy refitted on the same 51 moments.

**Pass:**
- exact decision ≥ 65%, AND
- exact decision + holding time ≥ 2× random-in-his-mix, AND
- holding-time bucket better than always-60.

## PART 2: optimise the exit, on real option quotes, after Part 1

The owner's words: "optimise run exit based on what fits." Find the exit that fits his full-screen trades best on real prices, then check it honestly.

**Trades:**
- (a) His own Buy / Sell calls on m069-m119 that have quotes.
- (b) The clone's leave-one-out Buy / Sell calls on the same moments.

Each trade buys the ATM same-day option at the ask at t+1.

**Exit families to search.** Keep it small: at most about 30 settings in all, listed in the pre-registration before any result.
1. Fixed time: 5 / 15 / 30 / 60 min.
2. Take-profit / stop on the option bid, e.g. take +20 / +40 / +80%, stop −20 / −35 / −50%, with a 60-min cap.
3. Trailing: after the bid reaches +X%, sell on a give-back of Y% of the gain; 60-min cap.
4. His clarified rule: stay past 30 min only if price breaks the session high (low) before entry, or if 1m / 5m are stretched in the trade's direction while the daily is low in its band; otherwise out at 30.
   - Claude's version of this rule gave −3.4% vs his own holds +2.2% on all 74 calls. Re-test it on the full-screen subset.
5. The clone's predicted holding time from Part 1.
6. One rule of your own choice, justified before the result.

**Fitting must be honest.** Choose the exit by nested leave-one-out:
- for each held-out trade, pick the best setting on the other trades;
- apply it to the held-out trade;
- score the stitched result.

Report the in-sample best only beside that, marked "in-sample, optimistic".

**Compare against:**
- his own chosen holds on the same trades;
- fixed 60;
- random direction under the chosen exit (10,000 runs).

**Pass (lead for forward paper only):**
- the nested-out-of-sample mean beats his own holds AND fixed 60, AND
- it is above 95% of the random runs, AND
- it is > 0 after the symmetric trim (drop the 2 best and the 2 worst).

**State the sample-size limit plainly.** Only about 35-40 priced trades exist here; your own power maths says 140-200 are needed to judge a +10% edge. Any pass is a hypothesis for the 80-moment SPX desk or forward paper, not a result.

## What to hand back

1. `ag_clone_design_v3.md`: one page, the architecture and why.
2. `ag_clone_prereg_v3.md`, written before results. It must cover Part 1 and Part 2, including the full list of exit settings.
3. `ag_clone_results_v3.md`, at most 2 pages:
   - the Part 1 scores table;
   - what the clone learned, in plain words;
   - the Part 2 exit table (nested out-of-sample and in-sample best);
   - the chosen exit in one sentence;
   - what could not be checked.
4. Scripts, prefixed `ag_clone_`.

## What I (Claude) would have done

1. **Part 1, holding time first.** On full-screen moments, ask what separates his 60-min moments from his 5-min ones. Check his clarification 5 (short frames stretched in the trade's direction, daily with room) directly as one input.
2. **Part 2, start from fixed 60 and his own holds as the two bars to beat.**
   - I expect wide take-profit / stop settings (e.g. +80% / −50%) to come close to fixed 60. Tight ones lost on every test so far: the +8% / −11% rule gave −4% a trade.
   - So search mostly on the wide side.
   - With about 35-40 trades, the nested result will be noisy. Do not crown a winner on a 2-point difference.
3. **The real use of Part 2** is to give the 80-moment SPX desk (`PREREG_2026-11-27_spx-replay-desk-50_v1.md`, amended) one pre-chosen exit rule to test on fresh moments. Write the chosen rule so it can be pasted into a pre-registration as is.
4. **Stop and ask the owner** before:
   - anything needing his time;
   - paid data;
   - touching his real-trade records.
