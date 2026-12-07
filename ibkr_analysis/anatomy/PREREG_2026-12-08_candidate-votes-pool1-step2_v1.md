# PREREG: pool 1 (wide-screen survivors) on 2017-18 (written 8 Dec 2026 ~08:50 AEST, before any 2017-18 number for these inputs)

Plan: `PLAN_2026-12-08_candidate-votes-two-step_v1.md`. Owner's word for the kept-back years: 8 Dec 2026 ("I gave u approval", "Go").

## Candidates (fixed from `hws_result_v1.json`: same sign in both screening periods, score 2.5 or more in size, one per family)
1. `L3b_DJ_N_15m_age` turns LOW: a 15-minute doji just printed -> next hour UP (3.48)
2. `L2_sw4h_up2_d_bp` turns HIGH: far above the 4-hour swing level -> DOWN (-2.97)
3. `AFML_vpin_proxy_1m` is HIGH: one-sided volume -> DOWN (-2.76)
4. `L3b_SL_B_1m_age` turns LOW: 1-minute pattern SL_B just printed -> UP (2.67)
5. `L3c_NR7_1h_age` turns HIGH: long since a narrow hourly bar -> DOWN (-2.64)
6. `L3c_WS7_1h_age` is HIGH: long since a wide hourly bar -> UP (2.60)
7. `L3_dalton_tpo_imb_30m` turns HIGH: 30-minute profile imbalance -> UP (2.54)
8. `L1_stage_15m` turns HIGH: 15-minute trend stage -> UP (2.51)
9. `L4s_GRIMES_FT2_top_15m_age` is LOW: failed-test top just printed on 15m -> DOWN (-2.51)
10. `L1_pivage_15m` turns LOW: a fresh 15-minute pivot -> DOWN (-2.50)

## Rule
States exactly as the wide screen made them: HIGH / LOW against the per-slot third cuts taken from the screening rows (2019-20 and
2022-23 together; recomputed here from those rows only, never from 2017-18); "turns" = in the state now and not at the previous hourly
decision of the same day. Table row = minute t-1. Outcome: close t+1 to close t+61, cents per $680, minus the 2017-18 mean for that slot.
Parity first: the table's close at t-1 against the bar close at t on 2017-18 (reported; stop under 95%).

## Bars (per candidate, on 2017-18)
PASS: mean in the stated direction, signed day-unit score >= 2.0, at least 30 cases. LEAN: >= 1.5. FAIL: anything else.
Expected false passes by luck among 10: about 0.2.

## What follows
A PASS / LEAN is listed as a candidate vote for card v2 (not added to the frozen card). Then pool 2 (the owner's rules), own prereg.
