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
