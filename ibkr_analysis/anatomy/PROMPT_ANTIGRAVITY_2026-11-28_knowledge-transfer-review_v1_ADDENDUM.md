# Antigravity brief: ADDENDUM to `PROMPT_ANTIGRAVITY_2026-11-28_knowledge-transfer-review_v1.md` (written 28 Nov 2026 00:15 AEST by Claude)

Read the main brief first; every rule in it still applies. The owner's message: **"the knowledge transfer failed to come up with a better
model"**. After the main brief was written, five more attempts were made. All five failed. Add them to your Part A review.

**Your main job is now to find a model that copies him better than ours.**

## The five new attempts (verify each; files in `anatomy\`)

### 1. Blind independent agent
Files: `PREREG_2026-11-27_blind-agent-trade_v1.md`, `blind_agent_score_v1.out`, `agent_blind_trade\`.

What was done: the agent read his process notes and his calls on m000-m059, then called 30 of m060-m119 blind.

| | Agent | Owner |
|---|---|---|
| Buy / hold / sell | 5 / 4 / 21 | 14 / 11 / 5 |
| Option result per trade | −14.2% | −6.8% |

- Exact agreement with him: 30%, against 24% by chance (kappa +0.07).
- His written cautions made it hold far more than he does.

### 2. Candle-shape model
Files: `PREREG_2026-11-27_candle-shape-copy_v1.md`, `candle_shape_copy_v1.py`, `.out`.

- Inputs: the last 30 candles × 6 timeframes (720 inputs).
- Examples: 470 of his direction calls (98 desk + 286 moomoo + 86 IBKR real US-hours entries).
- Held-out agreement, 10 folds grouped by day: 51.1%, against 54.5% for always-buy.
- The older 64-number model got 63.8% on the same folds.

### 3. His five clarified rules added to the bot
Files: `PREREG_2026-11-28_copy-model-v2-rules_v1.md`, `copy_model_v2_rules.py`, `.out`.

His rules, given in chat (see `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`, "Owner's clarifications"):
1. No entry when every timeframe is overstretched.
2. Sell confirmation: 1m loses its Bollinger middle line and fails to recover it, or the 1h candle flips down after a high.
3. No short into an oversold breakdown; buy once the lower lows stop.
4. Stay in if price breaks an earlier intraday high (resistance).
5. Hold longer when 1m / 5m are stretched in the trade's direction and the daily is low in its band.

Results:
- Agreement went from 63.8% to 65.3%; the bar was 68.8%.
- The rules do appear in his behaviour. A failed 1m retest or a 1h flip appears before 11% of his sells but only 5% of his buys. But they fire rarely.
- His hold rule on real options: −3.4% a trade, against +2.2% for his own chosen holds.

### 4. His V3 exit rule on his desk calls
Files: `PREREG_2026-11-28_v3-exit-on-desk-calls_v1.md`, `v3_exit_on_desk_calls.py`, `.out`.

The rule: +8% / −11% / out at 5 or 15 min.

| Exit | Per trade |
|---|---|
| V3 rule | −4.4% / −3.9% |
| His own chosen holds | +2.2% |
| His own holds, 4h/D-era calls only | +12.1% |

### 5. Bottom line
On the desk, his own choice of holding time is the valuable part, and nothing we built reproduces it:
- the exit bot learned nothing;
- coded hold rules lose.

Direction copy is about a quarter of the way from guessing to perfect.

## What to deliver (replaces Part B's "design, do not build")

**1. Diagnose why the transfer fails.** Pick between these with evidence:
- (a) too few labels;
- (b) wrong inputs;
- (c) he uses information that is not in a 1-minute chart (the option's own price, second-by-second action);
- (d) his edge is small or partly luck, so there is little to copy.

For (d), use the placebo results. His desk calls passed a random-direction placebo on direction, but failed it on options overall (11%). The good part rests on about 20-36 trades.

**2. Propose and test up to THREE better copy models,** pre-registered, on the same 470 examples and the same 10 day-grouped folds (`candle_shape_copy_v1.py` builds them). Ideas you may use or replace:
- gradient-boosted trees or a small random forest (numpy-only implementation; no installs);
- a model of his HOLDING TIME rather than his direction: the desk calls carry 5 / 15 / 30 / 60 labels, and it is the holding time that paid;
- training only on his profitable-era examples, weighted;
- pairwise / ranking formulations;
- features from the option quotes at entry (spread, implied move) where quotes exist.

**Pass, for any of them:** held-out direction agreement ≥ 70%, OR a holding-time model whose chosen holds beat fixed 30 / 60 min on the 74 priced desk calls by ≥ 3 points a trade. Report all three even if none passes.

**3. Ranked proposal.** If no model passes, give the cheapest next step that would change the answer: what new data, from him or from the market, and how many minutes of his time. Use the main brief's options list (active learning, contrast pairs, counterfactual edits and the rest).

## What I (Claude) would have done
1. **Start with diagnosis (d), because it decides whether anything else is worth doing.**
   - Bootstrap his desk option results by moment.
   - Ask how likely +12% on 36 calls is if his true edge is zero, given the −6.8% on the 30 blind-test moments drawn from the same period.
   - If the honest answer is "probably luck", say so plainly. Then the right next step is forward paper, not more modelling.
2. **If an edge is plausible, model HOLDING TIME, not direction.**
   - His 60-min calls paid and his 5-min calls lost.
   - A model that predicts when he would choose 60 vs 5 (desk labels) is the copy that matters.
   - It has never been tried. The exit bot modelled minute-by-minute exits on real trades, which is a different thing.
3. **Skip:** more raw-candle inputs (720 inputs already failed) and more hand-coded rules.
4. **Stop and ask the owner** before:
   - anything that shows him blind-test moments;
   - any paid data;
   - anything involving real money.
