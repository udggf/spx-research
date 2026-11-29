# PREREG 2026-11-28: bot v3.1 = frozen v3 + a wait gate written from the owner's own words (v1)

Filed 2026-11-28 23:26 AEST (Python zoneinfo clock), before any code was run. Owner set a goal of agreement 0.45 and said "pause on new
rounds of moments" (no self-consistency check, no new desk round). s045-s079 remain unanswered and unread; v3.1 is frozen now and scored on
them only if he answers them, beside the other three frozen bots.

## The bot
Side and Hold come from the frozen bot v3 (`FROZEN_2026-11-28_bot-v3.json`, unchanged). If v3 says Buy or Sell, the gate turns it into Hold
when ANY of these is true (thresholds taken from his words, fixed now, not tuned):
1. **No solid confirming candle (clar. 11):** neither the last 1m nor the last 5m candle is solid in the trade's direction (`solid1` / `solid5`).
2. **His level in the way (clar. 10):** Buy with an unbroken major high within 1.0 15m-ATR above (`res_d < 1`, `res_broken = 0`); Sell with
   an unbroken major low within 1.0 ATR below (`sup_d < 1`, `sup_broken = 0`).
3. **Chasing a stretch (clar. 8):** Buy with the 1m or 5m band position >= +1.0; Sell with either <= -1.0.
4. **Against the short frames (clar. 11):** Buy while 1m + 5m both point down (`short_dir = -2`); Sell while both point up (`short_dir = +2`).

## Report before freezing (descriptive only; nothing changed after it)
On the 96 answered full-screen moments, applied to v3's leave-one-out calls: kappa (all / unedited 90), calls mix, how many of his holds and
of his trades the gate turns into Hold, and which gate rule fires most. Target set by the owner: kappa 0.45. On 35 fresh moments a measured
kappa has a range of about +-0.15, so a score near 0.45 there would still need more fresh moments to confirm.

## REPORT and FREEZE (2026-11-28 ~23:30 AEST; `bot_v3_1_wait_gate_v1.py` -> `.out`; `FROZEN_2026-11-28_bot-v3-1.json`)
v3 (frozen): kappa +0.286 (unedited +0.317), calls [47, 18, 31]. **v3.1: kappa +0.048, calls [2, 91, 3]: the gate turned 93% of his trades
into Holds.** Reasons fired on v3's 78 Buy / Sell calls: no solid candle 47, against the short frames 30, level in the way 14, chasing 14.
Reading: his written rules, taken literally, are much stricter than what he actually does. On most of his trades there was NO solid
1m / 5m candle in his direction, and on many he traded against the 1m + 5m direction (anticipating the turn). As hard gates they fail;
as soft weights they are already inside v3. Frozen as registered (it will be scored if he answers s045-s079), but it is not a candidate.
