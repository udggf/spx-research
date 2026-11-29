# DIAG 2026-11-28: why the copy bot does not do as well (owner: "figure why it didn't do as well")
Script `why_bot_fails_v1.py` -> `.out` (diagnosis only; nothing chosen for use). Must-haves bot, 96 full-screen moments / 470 calls.
1. **It never holds and leans to buy.** Of his 24 holds it held 1; of his 32 sells it called 20 buys. Side agreement where he traded 68%.
2. **More calls help only slowly.** Learning curve (470 set): v1 59.7% at 84 calls -> 63.1% at 253 -> 63.8% at 423; must-haves 58.4 -> 62.1%.
   About +1.5 points per doubling: doubling his calls would buy ~1-2 points, not 10. (Earlier claim "the bottleneck is the number of calls"
   is only partly right.)
3. **No hidden combinations to learn at this size.** Nearest-neighbour (58.7-60.0%) and pairwise terms (57.7%) did worse than the straight-line
   model (62.1%).
4. **It misses the calls he himself was unsure about.** Notes with "could also / maybe / might / but / wait / ?": 61% of missed calls vs 30% of
   right ones; bot right 37% when such words appear. Side agreement on his trades: note sure 79% (38) | note unsure 68% (19) | no note 40% (15).
   16 of his 24 holds carry an unsure note. Where he cites the Bollinger middle / band the bot is right 71%, candle shape 69%; earlier high / low
   50%, stretched 53%.
Reading: on his confident calls the bot already matches his side about 4 times in 5. The rest are close calls that he marks as uncertain
himself (and his holds, which are mostly "unclear" calls); a copy cannot get those reliably, and no amount of inputs fixes that. Levels and
stretch reads are the weakest captured parts.
