# PREREG 6 Dec 2026: first-touch direction of the full read's entries (screen, 2019-2020), and the scoring of the owner's replay answers

Written before any number below is computed. Owner, 6 Dec: exits vary ("sometimes you hold longer, hold loss for the actual trend appears"),
so direction is judged without any exit rule: after the entry, which comes first, a move of one line in the trade's favour or one line
against it? Fable's design note (6 Dec) also recommended a first-touch, volatility-scaled label.

## Lines (scaled to the day, not fixed)
U = the engine's causal U at the decision minute (running mean of the day's completed 5-minute ranges, previous day's when fewer than 3).
Entry price = open of the minute after the decision. Lines at entry +- k x U, k = 1 (primary); k = 0.5 and 2 shown.
Outcome: +1 if the favourable line is touched first (1-minute highs / lows from the entry minute to the session's last bar), -1 if the
adverse line first, 0 if neither by the close. A minute that touches both lines is resolved with the 1-second closes of that minute (first
second beyond either line; seconds more than 2 cents outside their minute's range are dropped); if still unresolved, 0.

## Part 1: the full read's arm A entries, 2019-2020 (1,200 trades, `fr_out/exit_trades_2019_2020.parquet`)
- Control: for each trade, 20 random minutes from 09:36 to 15:44 on the same day with the same side, same lines (U at that minute), same rule.
- Primary: share of +1 among resolved trades (excluding 0) above 50% with a day-clustered 2.5% bound above 50%, above 50% in 2019 and in
  2020, and above the control's share on the paired per-day difference (bound above 0).
- Shown: k = 0.5 and 2; calls vs puts; mean minutes to the first touch; share unresolved; the share for trades the owner's context checks
  kept (`veto_trades_2019_2020.parquet`) vs vetoed.
- Expected, written first: about 50% for the entries and the control; fail about 4 in 5.

## Part 2: the owner's Replay Fifteen answers (scored when he has answered all 20; shown, too few to judge)
Same rule (k = 1, U from the engine for that day and minute), for his side and for the bot's side on each case; skips listed with the
outcome either side would have had. Reported beside the 15 / 30 / 60-minute moves and the best / worst within 60 minutes.

## Amendment 1 (before the run; Qwen audit FIX FIRST)
Units asserted (1-second closes vs engine ticks); unresolved trades reported by reason (no touch, tie without a seconds file, tie with no second
beyond a line); the veto merge checked one-to-one; too few resolved entries stops the run instead of reading as a fail. No rule changed.

## Result, part 1 (6 Dec 2026 ~13:40 AEST; `fr_ft_v1.py`, `fr_out/ft_2019_2020.json`; Qwen fixes applied): FAIL
Lines at +-1 U (one average 5-minute range): the favourable line came first on 48.4% of 1,196 resolved entries (bound 45.7%; 2019 49.9%,
2020 46.8%); random minutes on the same days and sides 51.3%; paired per day -2.9 points (bound -6.2). Mean 20 minutes to the first touch;
0.3% unresolved (3 ties resolved by seconds). k = 0.5: 47.2% (control 50.8%); k = 2: 48.7% (control 52.9%). Puts 49.9%, calls 46.6%.
Kept by the owner's context checks: 51.7% (290, bound 45.9%) vs vetoed 47.4% (906).
Reading: with no exit rule at all, the full read's entries go the wrong way first slightly more often than random minutes; the owner's
checks lift the kept ones to about a coin flip.
