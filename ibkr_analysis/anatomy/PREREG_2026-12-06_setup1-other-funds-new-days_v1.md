# PREREG 6 Dec 2026: setup 1 on QQQ, DIA, IWM: how many NEW trade days, and do they bounce? (free, data already held)

Owner, 6 Dec 2026: "do option 1 but i am thinking they will be linked because S&P 500 is a weighted average of those anyway". Written before the split is computed.

## What
- Setup 1 (S5 + C7, frozen) on each of QQQ, DIA and IWM daily (moomoo qfq), 2018 - 19 Nov 2025 minus the reserved gap, same eligibility as the scoreboard.
- A fund's signal day is NEW when it is not a Trading Model V1 day: not an SPY setup-1 day and not an F1 (dip-buy v2.0 SPY) day, the same date or the day before / after.
- Outcome: that fund's own bounce, +0.5 ATR before -0.5 ATR within 2 sessions.
- Reported per fund: signal days, share that are NEW, new days a year, bounce rate on NEW days against the fund's base rate, by year; and the same for the union of
  the three (one entry per date).
- These years were part of the scoreboard check (setup 1 looked good there across funds), so this is a description of overlap and new-day quality, not a test.

## Reading (fixed now)
- Worth an options test for a fund only if its NEW days are at least 2 a year AND their bounce rate is at least 55% and at least 5 points above that fund's base.
- If the NEW days are mostly SPY days in disguise (under 2 a year) or near a coin flip: the other funds add nothing to Model V1; say so.

## RESULT (6 Dec 2026; train2 `rss/setup1_newdays_v1.json`): mostly linked, as the owner expected; DIA alone passes the bar, narrowly
- QQQ: 31 setup-1 days 2018-2025, only 4 new (0.6 a year), 75% bounce on those 4. IWM: 38 days, 7 new (1.0 a year), 57%. Neither reaches 2 new days a year.
- DIA: 47 days, 15 new (2.1 a year), 66.7% bounce against a 49% base (2018 1/2, 2019 3/3, 2020 1/2, 2023 1/3, 2024 4/5). Passes the bar (>= 2 a year, >= 55%, >= base + 5).
- All three together: 23 new dates, 3.3 a year, 67% bounce. Small samples; these years were part of the scoreboard check.
- Next, only with the owner's yes: price DIA's new days as DIA options (a small paid quote pull, as the F1 session's QQQ / DIA pull).
