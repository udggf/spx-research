# PREREG 6 Dec 2026: Fed decision afternoons: buy one same-day option in the direction of the first move after the 14:00 statement

Owner, 6 Dec 2026: "We'll finish these tests" (the Fed-afternoon test was named as the next single-option shock test); overnight grant. Written before any number.
Same quote handling as the release-day test (`rdf_train2_v1.py`, reviewed), moved to 14:00.

## Rule
- Day X = a scheduled FOMC decision day (14:00 ET statement; `~/mm/gex/cal/macro_2021_2026.json` kind FOMC). Level = SPX by put-call parity (median of the 5
  closest strikes, options expiring X) at 13:59 and at 14:10. Up -> call, down -> put; the same-day ATM option (strike nearest the 14:10 level) bought at the
  first valid ask of 14:11-14:13; sold at the bid of the first row 14:41-14:44 (PRIMARY, 30 minutes); 15:30 information. $2.60 a contract round trip; missing bid = $0.
- Control: the same trade at the same times on every other session. SPXW quotes 2 May 2022 - 19 Nov 2025; half days out.

## Reading (fixed now)
- PASS: FOMC mean > 0, without the best 3 > 0, Welch t >= 1 against the control, at least 15 trades. A pass is frozen as written and recorded forward.
- Expected, written first: about 28 decisions; the first move after the statement is often reversed during the press conference (14:30): negative to flat.
  PASS about one in eight.

## Amendment 1 (review, before any number)
- The FOMC set is asserted: 29 scheduled decisions from 4 May 2022 to 29 Oct 2025, printed; decision days without a quote file listed; missing exit rows counted
  and also shown booked at -100%. The 13:59 book (stamp 839) is before the 14:00 statement under the cbbo-1m convention used by every earlier script.

## RESULT (6 Dec 2026, after Amendment 1; `ffa_result_v1.json` on train2): FAIL
- 29 decisions (none missing). Following the 13:59 -> 14:10 move with a same-day ATM option, 14:11 ask -> 14:41 bid: -17.7% a trade (t -1.79, 28% winners, without
  the best 3 -31.8%) against -2.1% at the same times on other days (Welch -1.54). Held to 15:30: +5.2% (median -56.7%, without the best 3 -29.8%).
  By year: 2022 -41.2% (6), 2023 +3.9% (8), 2024 +1.8% (8), 2025 (7) negative.
- Reading: the first move after the statement tends to reverse within 30 minutes (as the press-conference reversal pattern suggests). Following it is closed.
  Information only, not a test: fading it would be the mirror; with 29 days and the result chosen after seeing this, it is not run tonight.
