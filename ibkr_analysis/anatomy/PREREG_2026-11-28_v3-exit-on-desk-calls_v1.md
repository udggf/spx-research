# PREREG 2026-11-28: the owner's V3 exit rule on his own Replay Desk calls, real option quotes (v1)
Filed 2026-11-28 00:10 AEST, before the result. Owner: "Ok". Same 74 priced calls and quotes as PREREG_2026-11-27_owner-calls-real-options_v1.
Rule (E1 / E2 of PREREG_2026-11-27_owner-exit-style_v1): buy the ATM same-day option at the ask at t+1; each later minute, sell at the bid as soon as
the bid is >= +8% or <= -11% of the price paid; otherwise sell at the bid at t+1+5 (E1) or t+1+15 (E2).
Compared with his own chosen holds (+2.2%) and with random Buy / Sell on the same moments under the same rule (10,000 runs).
Pass (lead for forward paper): mean > 0, > his own holds, and above 95% of the random runs.

## RESULT (2026-11-28 00:10 AEST; `v3_exit_on_desk_calls.py` -> `.out`)
E1 (5 min): -4.4% a trade, win 34%, random >= it 94% of runs; 4h/D part -2.2%. E2 (15 min): -3.9%, win 39%, random 86%; 4h/D part -2.3%.
His own holds on the same calls: +2.2% (4h/D part +12.1%). **FAIL**: the quick +8% / -11% rule turns his calls into losers; it cuts the
calls that later paid at 60 min.
