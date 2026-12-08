# PLAN: labelled down-turns (continuation / fresh reversal / failed) and a model to tell them apart (v1)

Written 9 Dec 2026 ~10:55 AEST. Owner's idea, 9 Dec: "label ... 2016 till 2023, leave 2024 to 2026 as out of sample ... label them by
continuation of downtrend or reversal into a down move ... supervised ... train on half of 2016 to 2023 and then predict the other half".
His choices (same chat): leave 2021 out; label every down-turn (not only put hours); three labels; he labels a sample by eye and a
written rule copies his labels.

## Why
Today's 16 gates on the put: it pays from trend sell-offs that keep going (2022) and from fresh turns down (+12 to +16% in every
period on 65 puts), and a single gate keeps one kind and drops the other. A model that gives, at the moment of a down-turn, the chance
that it keeps going, separately for the two kinds, is the blend.

## Steps
1. **Moments (rule, written now).** SPY card bars (closes), 5-minute grid 10:00-15:00, years 2016 (Oct-Dec, the first bars on file),
   2017-2020, 2022-2023. A down-turn at t: close t below close t-15 by at least the median |15-minute move| at that clock time over the
   20 previous sessions, AND close t the lowest close of t-30..t, AND no down-turn in the 30 minutes before. 2021 never loaded.
2. **Labelling sheet.** About 80 down-turns drawn at random from those years: chart from the open to t+90 (or the close), t marked.
   The owner picks: CONTINUATION (was already falling, kept falling) / REVERSAL (was flat or rising, turned and kept falling) /
   FAILED (did not keep falling: bought). Hindsight is allowed for the labels; it is never an input.
3. **Label rule.** A written rule with a few numbers (how far it must fall next, over what time; what "already falling" means) set to
   agree with the owner's labels (aim 80%+). Then it labels every down-turn of the labelled years. Agreement is reported per class.
4. **Model.** Inputs known at t only (the chart readings already built: trend states, RSI, bands, wicks, volume, time, VIX, recent
   record). Train on alternate years 2016, 2018, 2020, 2023; judge on 2017, 2019, 2022 (each side has a falling year). Bars written
   before the first fit: the "keeps going" chance must rank real down moves above failed ones by AUC 0.58+ on the judged years, in each
   judged year, for both kinds.
5. **Test.** Only if step 4 passes: frozen model on 2024 - 19 Nov 2025 (seen often before, but never by this model; said so), then on
   the put hours as a gate. The reserved year (from 20 Nov 2025) and 2021 stay closed unless the owner says otherwise.

## Honest limits, said now
Direction models here have scored AUC 0.51-0.53 before (26 Nov lean list, 6 Dec learned order flow, 7 Dec ML v2). This target is
narrower (only the moment after a down-turn, and two kinds kept apart), which is why it is worth one try; the bar is 0.58 because an
option needs about 58-62% to pay.

## Addition (owner, 9 Dec ~11:10 AEST: "do it for every hour that's on the downtrend"; chose "keep the sheet, add hours")
The 80-chart sheet stays as sent. Added after step 4: the model (frozen) also scores EVERY hourly moment in a downtrend, defined now as
the card clock times 10:35, 11:35, 12:35, 13:35, 14:35 where SPY's close at t is below its close at t-60 (a falling hour), same years and
the same train / judge split; labels for these hours come from the same copied rule. Read and judged with the same bar (AUC 0.58 in each
judged year), reported beside the 5-minute down-turns, and these hours are the ones the put can trade.

## Change (owner, 9 Dec ~11:20 AEST: "Cant you label it and i do a quick screen")
Claude labels the 80 by a written rule; the owner screens and changes what he disagrees with; his changes are the agreement check
(aim: he changes 16 or fewer of 80 = 80%+). Rule v1, written before labelling, from the closes only (minutes as card bars):
- D = close t-15 minus close t (the 15-minute drop that made the down-turn).
- Falling before = close t-15 minus close max(571, t-75) is -0.5 x D or lower (the hour before the drop fell at least half as much).
- Kept falling = within t+1..t+60 the lowest close is at least D below close t, AND close t+60 is below close t.
- Label: kept falling and falling before = CONTINUATION; kept falling and not falling before = REVERSAL; otherwise FAILED.

## Rule v2 (owner, 9 Dec ~12:05 AEST: "if the last ending point was higher than starting then it is not failing no? We not selling in
middle"): only the end of the hour counts, as the put is held 60 minutes with no stop. Kept falling = close t+60 below close t.
Falling before (continuation vs reversal) unchanged. Labels v1 withdrawn before the owner screened any.

## Change (owner, 9 Dec ~12:15 AEST: "we dont need that chart you can just compute it"): the hand screen is dropped. Rule v2 is pure arithmetic and labels every down-turn and every falling hour (`lbl_rule_train2_v1.py`). Agreement with the owner is no longer a step.
