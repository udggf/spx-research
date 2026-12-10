# PREREG: who BUYS puts at the turn (buyer-started share of put volume), free 5-minute option flow (v1)

Written 9 Dec 2026 ~22:15 AEST, before any of these numbers is computed. Owner, 9 Dec: "All approved ... Test one by one". Follows
`PREREG_2026-12-09_who-trades-at-the-turn_v1.md` (put share of volume: SAME, +2.5 points; its stated next step: split put volume into
buyer-started vs seller-started). That split is free on train2: `lockbox_build/flow_spy_qqq_iwm_2016_2025.parquet` has SPY option volume
per 5-minute bar at the ask (buyer started) and at the bid (seller started). US$0.

## Rows and reading (as `wht`, only the measure changes)
Down-turns from `lbl_labels_v1.csv` (kind downturn, labels C / R / F; 2016-2023 without 2021, the holdout guard on every load including
the flow file). Y = the hour ends lower (label C or R). For a turn at card minute t: SPY flow bars starting at t-15 ... t-5 (covering the
15 minutes up to t). **BUYPUT** = put volume at the ask / (put volume at the ask + at the bid); no reading under 30 contracts.
HEAVY = BUYPUT above the median of the 200 latest earlier turns' readings (strictly earlier days).
Words copied from `wht`: **PASS**: HEAVY ends lower 58%+ pooled, beats the rest by 5+ points in every span (2017-18 incl. 2016,
2019-20, 2022-23), z >= 2.5. **LEAN**: +5 points pooled, z >= 1.5, ahead in 2 of 3 spans. **WORSE**: z <= -1.5 (put buying at the turn =
the fall gets bought, as Chordia et al. find for index puts weekly). **SAME** otherwise. Day-clustered z (`fat.side`).
Shown: C-type / R-type, years, and NETPUT = BUYPUT minus the same share for calls.

## Expectation, written first
SAME or WORSE. The deep research cites customer net index-put buying predicting UP moves; at a 15-minute window the sign is open.

## What follows
PASS / LEAN / WORSE: a money test on the put (or the call, if WORSE), rules first. SAME: buyer-side flow joins the next factor search
as one input; the moomoo forward record (buy / sell side per trade) keeps building.

## Files
`wbp_train2_v1.py` (one run; refuses if `wbp_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~22:25 AEST, one run, `wbp_result_v1.json`): SAME; who starts the put trade does not tell whether the fall holds
3,883 turns, 3,873 with a reading, 3,673 read (after the 200-turn reference). Median buyer-started put share 64.9%.
- BUYPUT heavy: ended the hour lower 48.1% (1,860) vs 46.8% (1,813), +1.3 points, z 0.77. Spans -1.3 / +3.7 / +1.5. SAME.
- Fresh turns (R-type) +3.8 (z 1.81); falls already under way (C-type) -4.1 (z -1.46): opposite signs, together nothing.
- NETPUT (shown): +1.4 points, z 0.82, the same split by type.
**Mechanism.** Neither the amount of put trading (`wht`, +2.5) nor who started it (+1.3) separates the turns that keep falling from the
ones that do not, at the 15-minute window before the turn. The faint lean on fresh turns and the opposite lean on falls already under
way cancel; with the `wht` result this closes option flow at the turn as a stand-alone read (it was also a factor in the 30m / 1h search,
F22-F24, and did not pass there).
**Next.** Session report and handover; the dealer-gamma state remains the only input with a lean in both halves.
