# PREREG 2026-11-28: copy bot v2 = wait when unsure + no buy lean + sharper levels / stretch (v1)

Filed 2026-11-28 21:48 AEST (Python zoneinfo clock), before any result. Owner: "Go" (to the three fixes in
`DIAG_2026-11-28_why-bot-fails_v1.md`). Laptop only.

## The bot
- **Inputs (33):** the 16 must-haves + 8 forming 4h / D candle-shape numbers (body, upper tail, lower tail, gap; `why_bot_fails_v1.py`) + 9 new:
  - levels (clarification 4, "10:15 high = previous resistance"): distance to the session high / low made more than 30 min before t and to
    yesterday's high / low (15m ATR units); `above_early_hi` / `below_early_lo` (last close beyond them); `rej_hi` / `rej_lo` = number of 1m
    candles in the last 15 whose high (low) came within 0.1 ATR of the highest high (lowest low) of the last 30 and closed back away by
    >= 0.2 ATR ("rejected by 2 or 3 on 1m");
  - stretch (clarifications 5 / 8): `stretch_dir` = (1m + 5m band position) / 2, and `stretch_x_room` = stretch_dir x (-D band position).
- **Side model (fix 2, no buy lean):** logistic, L2 1.0, classes weighted equally, no prior in the intercept. Trained on every Buy / Sell he
  made (the 470 set + SPX desk trades), always leaving out the moment being scored (same date and minute).
- **Wait (fix 1):** the bot says Hold when its buy probability is within m of 0.5. m from {0.05, 0.10, 0.15, 0.20}, chosen inside the 96 by
  nested leave-one-out (inner 5 folds); it is never chosen on the scored moment.

## Tests on the 96 full-screen moments (Replay m069-m119 + SPX s000-s044; labels as clicked)
- **Main (pass all three):**
  1. kappa (Buy / Hold / Sell) >= +0.338 (v1 + rules +0.249, must-haves +0.206);
  2. side agreement on his trades whose note sounds sure (38 calls, the word list of the diagnosis) >= 85% (must-haves 79%);
  3. the bot holds on >= 30% of his holds and on <= 25% of his trades.
- Also reported: side agreement on all his trades; buy share of the bot's calls against his; the 470-set side agreement of the balanced model
  (10 day folds, bar 68.8%); money of its Buy / Sell calls (real quotes, fixed 60, random-direction runs, report only).

## After the result
Whatever the result, this exact bot (inputs, model, the m chosen on all 96) is frozen into `FROZEN_2026-11-28_bot-v2.json` and scored once
on s045-s079 when he answers them; no change after that.

## Limits
These 96 have been used by four earlier tests today; a pass here is weaker than a pass on the 35 fresh moments.

## RESULT (2026-11-28 ~21:55 AEST; `bot_v2_wait_balance_v1.py` -> `.out`; frozen bot `FROZEN_2026-11-28_bot-v2.json`)
- Wait margin chosen 0.05 on all 96 folds (the smallest offered); the bot still waits on 53 of 96: its buy probabilities sit close to 0.5.
- 1. kappa +0.183 (90% +0.06..+0.29). **FAIL** (bar +0.338).
- 2. side agreement on his sure trades 55% (the bot waited on many of them). **FAIL** (bar 85%).
- 3. held on 54% of his holds but also on 56% of his trades. **FAIL** (bar <= 25%).
- Where both traded (32 moments): same side **91%**. Bot buy share 65% vs his 56% (lean reduced, not gone).
- 470 set, balanced side model 59.4% (balancing costs accuracy there; bar 68.8%).
- Money (report only): 38 priced calls, fixed 60 +2.7% a trade, above 86% of random-direction runs.
Reading: when this bot is clear it agrees with his side 9 times in 10, but it is clear on only about a third of moments; the other two
thirds look like 50/50 to it, including many he traded with a sure note. Frozen as registered; scored once on s045-s079.

## CORRECTION - NaN-bid fix (28 Nov ~22:15 AEST, bug found by Antigravity: a missing bid now counts as $0; old outputs kept as *.pre_nanfix.out):
Money: +2.7% (beats 86% of random) -> +0.1% (39 calls, beats 68%). The frozen bot itself is unchanged (pricing does not enter it).
