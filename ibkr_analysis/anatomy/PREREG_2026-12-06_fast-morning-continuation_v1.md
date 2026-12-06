# PREREG 6 Dec 2026: fast-morning continuation - buy the same-day ATM option in the direction of an already-fast morning (written before any result)

Owner, 6 Dec 2026: "right do it now lets experiment". Why this test: the quiet-morning study found same-day options dearer than the move that follows in every state
except FAST mornings (realised / price 0.81, the nearest to fair), and the only direction edge found in all the work is continuation (the push, v2). This combines them.

## Data and periods
OPRA `cbbo-1m` same-day SPY books (book at the END of each minute = ts_recv), SPY 1-minute bars, as `qms_train2_v2.py` (reviewed): half days, 15-minute book rule,
movement state with its 20 reference sessions within 40 calendar days, no 2021. Build 2016 - 22 Dec 2020; check 10 Jan 2022 - 29 Dec 2023.
## Trade (fixed now)
- At T = 11:00 or 12:30, on FAST mornings (movement from the 09:31 close to T at least 1.5x its median at T over the previous 20 sessions).
- Direction = the sign of SPY's move from the 09:31 close to T: up -> buy the call, down -> the put (going with the move).
- Strike: the one of that right with a valid book at T nearest SPY's close at T; bought at the ask of the book stamped T+1.
- Exits: H30 (sell at the bid 30 minutes after entry), H60 (60 minutes), CLOSE (the session's last book). Missing bid = $0; no book within 15 minutes = dropped and
  counted ($0 bound reported). Commission $0.65 a contract a side (out only on a sale above 0).
- Control, reported only: the same rule on NORMAL mornings.
## Choice and read (fixed now)
6 cells (2 times x 3 exits). On BUILD the cell with the highest return per dollar among cells with at least 30 days is chosen. PASS: on CHECK (read once) return per
dollar above 0 with a day-clustered 95% bound above 0. FAIL otherwise. Expectation written now: modest; module 2 found holding to the close the worst for the push,
and the quiet-morning study's best fast-morning cell leaned on 2022's falling market.
## Checks
Independent review before the result is read; look-ahead tests as in `qms_train2_v2.py` (state rebuilt from randomised later prices; entry book stamped T+1).

## Amendment 1 (6 Dec 2026, after the independent review: no look-ahead, no code error; a first run's output is unread)
The 2022-2023 check is PARTLY SEEN: the quiet-morning study read the 11:00 put on fast mornings there (+41%, 2022 +80%, 2023 -25%); this test's down-morning puts are
those trades. So: results are reported by side and by year x side; a PASS also needs the unseen part (calls on up mornings, chosen cell, check) above 0; any pass is a
lead for forward paper only. Added: the NORMAL-morning control on check for the chosen cell, a fake-strike look-ahead test, exits on late books, a $0-bound sign flag,
and a hash of the reused qms code.

## RESULT (6 Dec 2026, after Amendment 1; train2 `qms/fmc_result_v1.json`): FAIL by the rule, narrowly - the strongest same-day lead so far
- 5,151 rows on 895 days, 1 dropped; look-ahead tests 0 (state, spot, direction; fake strikes).
- Build 2016-2020, FAST mornings (return per dollar): 11:00 H30 +2.1% (96 days; 95% -7.8 to +12.1), H60 -5.9%, CLOSE -21.8%; 12:30 H30 -5.0%, H60 -8.7%, CLOSE -11.1%.
  NORMAL mornings, same cells: -4.9%, -0.1%, -11.3%, -7.2%, -8.4%, -18.8%.
- Chosen 11:00 H30. Check 2022-2023 (partly seen for the puts): +11.1% (34 days; 95% -1.7 to +24.7); 2022 +8.9%, 2023 +15.0%; calls (unseen part) +19.3% (15 days,
  73% winners; 95% -0.6 to +38.3); puts +4.4%; year x side: 2022 puts +11.8, calls +5.0; 2023 puts -10.4, calls +41.0. NORMAL control on check -1.6%.
- By the rule: FAIL (bound -1.7%). Positive in both periods and above normal mornings in both; 34 check days. Next (named now): the same rule unchanged on 2024 - 19 Nov
  2025 with option TRADE bars (buy at the minute's high, sell at the minute's low), a period this rule has not seen.
