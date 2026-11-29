# Antigravity brief: ADDENDUM to TASK 3 (`PROMPT_ANTIGRAVITY_2026-11-28_bot-rerun-plans_v1.md`)

Written 28 Nov 2026 ~21:40 AEST by Claude for the owner ("prompt to Antigravity on all those fixes"). Every rule of the main brief still
applies (research only, `ag_bot_` files, no real-trade records, no installs, numpy / pandas only, pre-register, never show him s045-s079).
Two more Claude tests ran after the main brief, and the owner added two clarifications. Fold all of it into your plan bot.

## 1. New owner clarifications (8 and 9 in `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`)
- **8. Never enter into a stretch; hold through it.** No new call when 1m / 5m are already at or above the upper band; no new put at or below
  the lower band. Wait for a pullback. If already in, a stretch in the trade's favour is a reason to stay; exit only on a reversal on
  ANOTHER timeframe.
- **9. The 4h / D side comes from the candle SHAPE, not band position.** He reads today's forming 4h / D candle:
  - a small body with a long lower tail, or opened lower and now pushing up = bullish;
  - a long upper tail, or opened higher and now pushing down = bearish.
- **His 8 must-haves** (picked by him from a list):
  1. 4h / D side (now: candle shape + band);
  2. 1m / 5m Bollinger middle line (held / reclaimed vs lost and not recovered);
  3. a confirming candle (last 1m / 5m);
  4. earlier high / low broken or holding;
  5. not chasing a stretch;
  6. 1h candle flip from a high / low;
  7. gap / open (how today opened and what price did since);
  8. clear trend or wait.

## 2. Claude's two further tests (all FAIL; read them, do not repeat them)

**Chart reader**
- Files: `PREREG_2026-11-28_chart-reader-bot_v1.md`, `chart_reader_bot_v1.py`, `.out`, `chart_reader_bot_v1_inputs96.csv`.
- What it added: 156 inputs over 120-150 candles a timeframe:
  - Nison patterns from the candlestick skill's `candle_metrics.py`;
  - earlier levels, swings, trend, band history, gaps, volume.
- Candles were first audited against the desk screen: identical to $0.005 on all 80 SPX moments.
- Results:
  - 470-set agreement 63.8% -> 62.1%;
  - 96 full-screen kappa 0.249 -> 0.148.
- Too many inputs for about 100 labels.
- The strongest buy / sell separators are still the last 1m candle's colour and its band position. Patterns, levels and volume are not in
  the top 10.

**Must-haves**
- Files: `PREREG_2026-11-28_must-haves-bot_v1.md`, `must_haves_bot_v1.py`, `.out`, `must_haves_bot_v1_96.csv`.
- What it used: 16 inputs, with "4h / D side" coded as band position.
- Results:
  - kappa 0.206;
  - the bot bought 74 of 96;
  - the no-chase gate blocked calls he did make (only 9 of his 72 clicks chased a stretch).
- His buys sit LOWER in the 4h / D bands than his sells: band position sets the side by mean reversion as often as by trend.

**Descriptive check of clarification 9 (not a test)**
- Today's forming daily candle against his calls on the 96 full-screen moments:
  - long lower tail: 9 buy / 1 hold / 2 sell;
  - long upper tail: 1 buy / 2 hold / 4 sell.
- On the 470 set:
  - "opened lower, now green": 40 buy / 25 sell;
  - "opened higher, now red": 40 buy / 57 sell.
- Only about 1 moment in 4 has a clear shape.

## 3. What to change in your Task 3 work
1. **4h / D side = candle shape.** Encode the forming 4h and D candle:
   - body / range, upper tail / range, lower tail / range;
   - open vs yesterday's close (gap) and close vs open (pushing up or down).
   - Keep band position only as a second input.
   - Do the same for 1h if you can justify it from his notes.
2. **No-chase as a plan branch, not a hard gate.** "Stretched in the trade's direction" means "wait for a pullback, then enter on a
   confirming 1m candle". It does not mean "never trade".
3. **Exit branch** = clarifications 5 + 8: hold while it works, including through a stretch. Exit on a reversal on another timeframe:
   - the 1h candle flips;
   - the 5m loses its middle line and fails to recover it;
   - or 2-3 one-minute rejections at a level.
   - Claude's coded exit used the 1m middle line alone and got out too early (median 18 min; +2.5% against his own +10.0%). Do not repeat that.
4. **Keep the input count small** (20 or fewer), built from the 8 must-haves. Nearest-neighbour on those inputs is the first family to try.
5. **Freeze before the fresh test.** The 96 moments have now been used by four Claude tests on 28 Nov. Tune only by nested leave-one-out
   inside them. Then write the frozen plan bot (inputs, model, gate, entry and exit branches) into `ag_bot_prereg_v1.md` BEFORE he answers
   s045-s079. Those 35 moments are the only clean test left.
6. Pass bars on s045-s079 (the owner may still be answering them):
   - kappa against his clicks >= +0.338;
   - plan-part agreement reported per part.
   - Money on real SPXW quotes, against his own calls and random direction. You cut the quotes from
     `owner_calls_options\extract_quotes_spxdesk_v1.parquet`, which already covers all 80 SPX desk moments to 16:00.

## What I (Claude) would have done
1. **Start from the shape table.** The daily long-tail rows are the cleanest pattern in his calls so far. Test whether "D / 4h shape" plus
   "last 1m / 5m candle colour" alone, as nearest-neighbour on those few inputs, beats v1 + rules (0.249) under nested leave-one-out on the 96.
2. **If it does not,** report it, still freeze the simplest version, and let s045-s079 decide. Do not keep tuning on the 96.
3. **Report plainly how many of the 35 fresh moments** have a clear 4h / D shape, since the shape only covers about 1 in 4.
4. **Stop and ask the owner** before:
   - anything needing his time;
   - paid data;
   - touching his real-trade records.
