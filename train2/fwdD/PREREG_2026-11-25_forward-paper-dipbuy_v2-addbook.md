> **REINSTATED (owner, 25 Nov 2026, after it was withdrawn on "Not approved"): chose "Undo removal, focus SPY options".** Removed and put back the same morning before any forward session ran; the rules below are unchanged. Forward = entries from the 24 Nov 2026 session.

# Forward paper v2: one more book, SPY / QQQ / DIA with v1.2 (filed 25 Nov 2026 ~00:00 AEST, before its first forward session)

**Auto-accepted** (owner, 25 Nov 2026: "Going forward tonight mark as auto accept recommendation goal keep improving finding better model").

**Why:** after the forward paper (v1) was set up, Part AF confirmed v1.2's rejection skip on unseen data: ^GSPC 1963-93 and five
foreign indices, 4 of 6 higher, pooled mean per trade +33%. Together with Part AA (stocks, p 0.025), this makes the combination of
the 3-ETF book with v1.2 worth recording forward. In the 2016-26 backtest (Part AB, line AB6 with 50% slots) the v1.2 three-ETF
idea had the best Sharpe (0.78) but a weaker 2016-2020.

- **The three v1 books and their review rule are unchanged** (`PREREG_2026-11-25_forward-paper-dipbuy_v1.md`; tracker v1 keeps running).
- **New book:** "SPY/QQQ/DIA v1.2" = the v1 3-ETF book (one account, one position at a time, 100%, lowest 2-day RSI sum first, no same-market re-buy on its exit day) with v1.2 signals instead of v1.1.
- **Tracker:** `train2:~/fwdD/fwd_dipbuy_tracker_v2.py`, a copy of v1 with this book added, writing only to `~/fwdD/out_v2/`. Cron 21:35 / 22:35 / 23:35 UTC on weekdays. Forward = entries from the 24 Nov 2026 session.
- **Review:** at the same time as v1's review. Reading: the v1.2 3-ETF book is preferred over the v1.1 3-ETF book if its total return is higher on the same forward days and its largest drop is no larger. Fewer than 15 trades -> not enough yet.
