# Forward put book for the busy-hour RSI-down signal: SPY same-day puts, after the fact (written 8 Dec 2026, 21:40 AEST, before any forward hour exists)

Owner, 8 Dec 2026, asked "Forward put quotes, US$5 cap: yes or no?": **"1 yes"**. The approval is US$5. This book's own hard cap is set lower, at
**US$1.00 for its life** (about US$0.0002 a put, about 50 puts a year), US$0.05 a run, US$0.001 a request; raising it needs a new line here.
Paper only: quotes are read after the fact from the second friend's Databento account; no order is ever placed. Single puts, no spreads.

## What is priced
Every forward hour from 8 Dec 2026 where the busy-hour record says busy (`hb_fwd/hb_decisions.csv`) AND the hourly card's stored vote
"N2 RSI 1-hour turns low" is down (`hc_fwd/hc_decisions.csv`), the hour completed, half days after 13:00 out: the rule of `rdp_train2_v1.py`.
ONE SPY same-day put per (day, minute), priced as the filed puts (`hbp_train2_v1.day`): the strike nearest the put-call-parity level at the
decision stamp (ATM) and the strike 2 ABOVE it (in the money, the main figure); bought at the first valid ask in t+1..t+3; sold at the first bid
in t+61..t+64 (zero or less = $0; no quote = left out of the main figure, counted at $0 in the reading); US$1.30 a contract round trip.
The cost check before every request, the ledger written before sending, the lock and the run loop are the reviewed `hc_fwd_options_train2_v1.py`,
imported and not edited. New code (`pb_fwd_options_train2_v1.py`): the put pricing (the reviewed call pricing with "P" and +2), the hour list, the
caps, the folder `pb_fwd/` with its own ledger, and keeping figures out of logs and the summary until a count is reached.
The new code is NOT yet reviewed by anyone but its author: every figure from it carries "unreviewed" until a second reader has checked it.

## Check before the first forward put (mode check, paid, a fraction of a cent)
Three filed SPY puts of Oct-Dec 2023 (`rdp_trades_v1.csv`) priced through this script's own request path: PARITY needs the in-the-money return,
the at-the-money return and the entry ask to match the filed values.

## Readings (fixed now; nothing is read early)
Figures only by mode `look`, only for a group at its count, with a missing exit counted at $0:
- **RSI-down busy puts (main):** first look at 15 priced puts, verdict at 45: HOLDS if the mean is above zero and the day-unit score is 1.0 or more; else FAILS.
- **Hours with no card up vote (card v3 SELL):** description at 30, no verdict.
Past figure this checks: 335 puts at about +6% a trade, 6 of 7 years, a seen-data candidate. Expectation written first: positive but small; at about
50 puts a year the verdict is roughly a year away, and the reviews' power figure (about 800 puts to establish) stands. Nothing joins Model V1 from this book.

---

## INSTALLED (8 Dec 2026, 21:42 AEST)
- Ledger created at $0. Check: PARITY true on three filed 2023 puts (in-the-money return, at-the-money return and entry ask all exact; `pb_check_v1.json`). Spent US$0.0003 of the US$1.00 cap.
- Dry run: no stored forward hours yet (the first session is recorded after tonight's close).
- Schedule: one new cron line on train2 (45 12,14 UTC daily), appended; no existing line changed. Figures stay out of logs and the summary until 15 priced puts.
- Label until a second reader has checked `pb_fwd_options_train2_v1.py`: unreviewed code.

## INDEPENDENT READ (8 Dec 2026, 22:32 AEST; a separate reader with no part in writing the code; read only, nothing run)
**No blocking finding.** Confirmed correct: every paid request passes the free cost check, the per-request limit, the caps and the
ledger-before-send; the cap changes take effect; `check` uses the same ledger and lock; the calls ledger is never touched; the put pricing
matches `hbp_train2_v1.day` line for line (level, strike 2 above, entry, exit, commission, missing exit); the hour list uses only decision-time
and t+1 values and never changes a listed row; the first-15 / first-45 sets are fixed once written; no figure reaches a log or the summary early.
**Fixed after the read (tested on made-up rows: no qualifying hour, a new hour, a re-run):**
1. The hour list crashed while no hour qualified yet (an empty Python list used as a row mask). Now a boolean array, as in the calls book.
2. The hour list was written outside any lock. Now under its own lock file, one copy at a time.
**Left as they are, noted:** only whole-dollar strikes are requested (the 2023 parity passed; matters only if half-dollar same-day strikes
appear near the money); a bad t+1 bar far from the true level stores the hour as "no strike" without a retry (as the calls book); a session
recorded late can still change which puts are the first 15 until the first look writes its key file (ordered by day and time, never by result).
Label from now on: "independent read 8 Dec 2026, two fixes applied after it". Still owed before the verdict counts: the first stored put
hand-checked against its quotes.
