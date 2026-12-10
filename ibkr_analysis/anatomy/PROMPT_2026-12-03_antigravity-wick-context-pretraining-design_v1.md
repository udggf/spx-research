# Antigravity: design question - how should the tree learn candle-wick context (with RSI and continuation) by pretraining?

Owner asked for this on 3 Dec 2026 (night). Design advice only: do not fit, run or change anything. Do the audit in `PROMPT_2026-12-03_antigravity-audit-evening-tests_v1.md` first if you have not.

## What the owner sees (and the frozen N6 model misses)
Read the worst trades on `n6_moments_v1.html` (worst 3 and worst 6 especially) and `n6_out` / `n6_open_inputs_train2_v1.py` output:
- N6's score is dominated by 5-minute RSI and band position. Its candle inputs (`n6_inputs_lib.py` C1-C8: rolling 5-minute body, last 3 one-minute bodies, a tails mix) carry little weight (5-minute body about a fifth of RSI; tails under a tenth), and it has no input for a SEQUENCE of candles.
- Worst 6 (9 Apr 2025, call 13:36): after four big green bodies, one long upper wick with a tiny body at and above the upper band = the run is exhausted. What followed was a STALL (an hour sideways), not a reversal; an option buyer loses to time.
- Worst 3 (15 Jun 2022, Fed day, put 14:36): several down candles in a row with long LOWER wicks at and below the lower band = selling absorbed. What followed was a violent snap-back (press conference).
- Owner: candles, especially wick size, are an inseparable part of momentum; RSI matters, but less than the model thinks. The wick meaning depends on where it sits (band, RSI zone, trend side, after how big a run) and on the candles around it.

## Planned next (owner agreed in principle; not yet run)
A descriptive "wick map" (no fitting): band-edge push moments on allowed SPY days, grouped by wick against / with the push, wick and body size, sequence (one big wick vs repeated wicks in the last 4 candles, shrinking bodies), RSI zone, daily / 4-hour side, news day or not; outcomes continue / stall / reverse over 5 / 15 / 30 minutes, with example charts.

## The question: how do we feed this context into the tree so it LEARNS it, ideally by pretraining?
Claude's current view, for you to challenge:
1. No hand labelling of charts. The owner's reads become explicit inputs computed by code (per candle, last 3-6 candles on 1m and 5m: upper / lower wick and body as shares of range, size against normal, close location; sequence inputs such as "rejection then follow-through", "repeated wicks against the push", "bodies shrinking while wicks grow").
2. Pretraining target = the path after the moment, labelled by code: continue / STALL / reverse (stall as its own class, because for an option buyer a stall is a loss), on many symbols (`~/mm/in/moomoo/1m/`: SPY, QQQ, IWM, DIA, sector ETFs, large stocks; allowed days only, 2018 - 19 Nov 2025 minus 2021) so wick meaning is learned from far more pushes than SPY alone gives.
3. Structure: the candle block reads first; RSI, band position and trend enter only as modifiers of what the candles say (no free-standing RSI vote), so RSI cannot swamp the candles.
4. Then fine-tune / gate on SPY with the money outcome, as in N6.
Alternatives considered: a learned sequence encoder (small 1D conv or transformer over the last 10-30 candles) pretrained self-supervised or on the 3-class target, its few outputs fed into the tree; or distilling the owner's rules into a network (rejected before as circular).

Please answer, under two pages, plain words:
1. Explicit wick features vs a learned candle encoder vs both: which, and why, given about 7 allowed years of 1-minute data and 20 symbols?
2. What pretraining target and labels (3-class continue / stall / reverse? barrier sizes? horizons?) and how to keep labels free of look-ahead and of the overlap leakage between neighbouring moments.
3. How to force candles-first with RSI as a modifier without hard-coding the answer (the owner wants the model to learn the context, not be told).
4. How to judge it honestly: every allowed past year has been used by earlier designs (N1-N6); 2021 and 20 Nov 2025 - 2 Dec 2026 are reserved and not to be read now. What screen on past data is still informative, and what must be left to forward days?
5. Anything in the existing N6 code that can be reused, and the main traps you see.

Write `AG_DESIGN_2026-12-03_wick-context-pretraining_v1.md` in `~/mm/ag_work/n6_docs/`.
