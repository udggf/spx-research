# PLAN 2026-11-29 08:50 AEST: Bot Check page - the owner corrects the frozen bot instead of doing replays

Owner (28-29 Nov): "instead of me doing replay I look how the bot does it and correct"; v3.1 "fix its wait gate first"; correction page "as described".
- Page: https://claude.ai/artifact/PJXDiunvSVPL9HW7jjd1H8 (source pages/botcheck/, built by pages/make_botcheck.py from the SPX desk page;
  data paper_bots/botcheck_data_v1.py -> botcheck_src/, key paper_bots/botcheck_key_LOCAL_ONLY.json).
- 40 fresh moments (b000-b039) on SPX-quote days 2023-04..2026-10, none used by any desk, teach-back, SPX desk s000-s079 or the 470 set.
- Shown: the FROZEN bot v3's call, confidence, top-3 reasons (its logistic contributions, plain words, up / down not colours) and the v3.1
  wait-gate flags. He taps Agree, or his call + one reason chip (+ optional note). No outcome is ever shown (the page never draws data after t).
- Saved per check: bot call / conf / wait flags, agree, his call, reason, note, seconds, timeframes looked at.

## How the corrections will be used (fixed now, before any check)
1. **Wait gate:** for each v3.1 flag (no solid candle, level in the way, chasing, against short frames), count how often he agrees with a
   Hold when it fires vs when it does not; a flag is kept only if his Holds are at least 15 points more common when it fires, with >= 8 cases.
   Kept flags become soft inputs or a gate; nothing else is tuned.
2. **Caveat (anchoring):** he sees the bot's call first, so agreement here is inflated and is NOT a test score. Bot quality is still judged
   only on blind moments (s045-s079 if he answers them, or forward paper).
3. His corrected calls become extra labels for the next refit (counted separately from blind labels).

- 2026-11-29: owner asked to reset his first three checks (b000-b002) after seeing their outcomes; deleted on his word. Any redo of b000-b002
  is post-reveal: analysis shows results with and without them.
- 2026-11-29: b000-b002 replaced by 3 new unseen moments (paper_bots/botcheck_swap3_v1.py, seed 20261130; key entries marked replaced). All 40 are now unseen.
