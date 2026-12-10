# PREREG R7: the stop and time limit set from how the winners behaved (3 Dec 2026, before any run)

Owner: "Go". Claude (A-line). Events and entry as in R6 (enter at the close of the minute after the fast break). No model fitted; allowed dates only.

**Step 1, on Dec 2018 - 2020 only:** "winners" = events where price touches the 15-minute middle band before making a new extreme beyond the top. For each winner: the largest move against the trade before the target, in units of the 1-minute average range at entry (20 bars), and the minutes to the target.
- Stop distance k = the 80th percentile of the winners' adverse moves. Time limit T = the 80th percentile of their minutes to target. Both computed by the script and printed before any 2022 row is read.

**Step 2, the trade:** exits first of: target (15-minute middle band touched); stop (price k average ranges against the entry, exit at that minute's close); time (T minutes); a new extreme beyond the top.
**Pass:** above zero after cost (9 cents) on 2022-2024, weekly bootstrap one-sided p at most 0.05, at least 100 trades. 2018-2020 is in-sample for k and T and is reported only; 2025 reported apart.

## RESULT (21:55 AEST 3 Dec 2026): NO PASS
- Step 1 (37 winners in Dec 2018-2020): k = 2.26 average 1-minute ranges, T = 131 minutes.
- 2022-2024: +0.2 +- 11.8 cents after cost (171 trades, winners 37%; exits: new extreme 58, target 56, stop 47, time 10). 2018-2020 (in-sample) -4.0; 2025 +3.5.
- With room to breathe the trade reaches its target more often (56 of 171 against 20 in R6) but the losers are larger; it ends at about zero.
