# Strategy, 6 Dec 2026: trade your edge, cut your leaks (owner: "i need strategy to help" -> "well try it")

Built from the owner's own fills (IBKR + moomoo, about 2,400 trades; `REPORT_2026-11-30_owner-strengths-weaknesses_v1.md`, `claude_failed_call_reentry_v1.py`),
not from a model: every model and rule tested 1-6 Dec lost to the cost of same-day options, while his entries showed a real first-minutes edge.
Patterns in his record, not financial advice.

## Rules (Trade Guard v2, https://claude.ai/artifact/MZueawmAFgRV1gnpqnHUAE)
1. One size every trade; never bigger after a win (upsizing after a win -$18.7k); same or smaller after a loss (+$12k).
2. Take the first 5 minutes and get out; out by 10 (entry's 5-minute move beats random 87%; 0-2 min holds +$14k; 15-30 min holds lost).
3. Best windows: the first trade of the day (+$18k); calls 10-11 am (+$15k). No pre-market (-$11.8k).
4. Puts with the move: SPY already in the bottom third of the day's range (+$8.5k); never to call the top.
5. A quick re-entry after a failed call is fine (+$12.2k, 58% won); after 2 failed calls in a row, no 3rd call (-$3.0k).
6. 3 trades a day, then stop (2nd / 3rd trades and 8+ trade days leaked).
7. Once a month when it fires: F1 (overnight dip call) at about 10% of the account (separate session; 50%+ stakes ruin it).

## How it is checked (forward, nothing judged on the fills it came from)
- Each closed trade tapped in Trade Guard is stored with its rule breaks (reason), minutes held, win, trade number and entry minute.
- The weekly habit check (Saturdays) compares rule-following trades with rule breaks once there are at least 30 of each kind; report the dollars and win rate,
  with the caveat that the rules were found on the same person's past fills (in-sample), so only new trades count.
- Owner has little capital: paper or tiny size first; the rules cap size, they do not license bigger bets.
