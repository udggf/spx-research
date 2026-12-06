# PREREG 6 Dec 2026: fade the FOMC statement move at the 14:30 press conference (research method 2A)

Source: Gemini paste (method 2A, citing Narain & Sangani 2026: post-pandemic press conferences reverse the 14:00-14:29 statement reaction). Overnight grant.
Written before any number. DISCLOSED: tonight's follow test (`PREREG_2026-12-06_fed-afternoon-follow_v1.md`) was seen first: following the 13:59 -> 14:10 move
lost -17.7% at 14:41, which already hints at a reversal; this test is therefore weaker evidence than a fresh one.

## Rule
- FOMC decision days (the 29 scheduled decisions 4 May 2022 - 29 Oct 2025, as asserted in the follow test). Move = SPX parity level at 14:28 against 13:59 (options
  expiring that day). PRIMARY: |move| >= 0.50% (the research's threshold): buy the same-day ATM option AGAINST the move (put after an up move, call after a down),
  strike nearest the 14:29 level, at the first valid ask 14:30-14:32; sell at the bid of the first row 15:15-15:18; 15:30 information. $2.60; missing exit = $0.
- Information: the same fade on every decision day whatever the move size; control = the same trade at the same times on all other sessions.
## Reading (fixed now)
- PASS (freeze + forward paper): primary mean > 0 and without the best 3 > 0 with at least 6 trades; with fewer than 6 qualifying days: NOT JUDGEABLE (reported).
- Expected, written first: few days clear 0.50% (perhaps 6-12); fades positive on average with large swings; judgeable about half the time.

## RESULT (6 Dec 2026; `fpf_result_v1.json` on train2): FAIL (judgeable, 7 days)
- PRIMARY (|13:59 -> 14:28 move| >= 0.50%: 7 days, 2022-06-15 ... 2024-12-18): fade at 14:30 -> 15:15 +16.3% a trade (57% winners, median +45%) but without the best 3
  -38.6% -> FAIL by the rule. 15:30: +30.4% with a median of -60% (two large winners).
- All 29 decision days faded: -11.9% a trade at 15:15 (control at the same clock -12.4%), -11.4% at 15:30. By year: 2022 +9.1, 2023 +2.4, 2024 -66.4, 2025 +16.0.
- Reading: big statement moves sometimes reverse hard in the press conference (a few large wins), but too few and too uneven to hold up without them. Not frozen.
