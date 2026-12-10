# PREREG: money test of the 1H-GEX-GTBR call with real same-day option quotes, open years (v1)

Written 9 Dec 2026 ~20:45 AEST, before any of these numbers is computed. Owner, 9 Dec: "All approved keep on trying those remaining
list items on queue ... Test one by one". Follows `PREREG_2026-12-09_research-batch2-1h-gex-gtbr_v1.md` (direction +4.1 points over
always-up on both halves, FAIL only on the 2017 floor). US$0: quotes already on train2 (`~/mm/in/opra_0dte`, Databento OPRA
cbbo-1m, same-day-expiry SPY options, 16 strikes a day, 1,204 expiry days 2016-2023), filtered by `holdout_2021.keep`.

## Trades
Signals: exactly the `rb2` rule (low gamma A and the move past 0.75 x sqrt(f) x sigma_hyb at 10:30 ... 15:30), only on days that
have a same-day expiry file. Up call: buy the same-day CALL; down call: buy the same-day PUT.
Strike: **ATM** (main) = the listed strike nearest the SPY close at the decision; **ITM1** (shown) = calls: the highest strike at or
below close - 1; puts: the lowest strike at or above close + 1.
Entry: the ASK of the cbbo-1m row stamped at the decision minute (row time = the end of that minute); if missing, the latest row
within the 3 minutes before. Exit: the BID 60 minutes later (15:55 at the latest), same fallback. No row, ask <= 0, or bid missing at
exit = no trade, counted. P&L = exit bid / entry ask - 1 (per trade, % of premium; no commission on top).
Baseline on the same bars: always buy the CALL (same strike rule, same fills).

## Split and reading
Train 2016, 2018, 2020, 2023 (shown only); **judged 2017, 2019, 2022**.
**PASS** (ATM): judged mean P&L above 0 with a day-clustered t of 2.0+; above 0 in each judged year with 20+ trades; judged mean
above the always-call baseline on the same bars. **LEAN**: mean above 0 and above the baseline, t 1.0+. **FAIL** otherwise.
Also: median, share of winners, by side (calls / puts), by hour, ITM1 the same way, train numbers.

## Expectation, written first
FAIL. +4 points of direction over an hour is a small edge (about 1-2 SPY cents a trade on average); a same-day ATM option's spread is
often 1-3 cents on 30-100 cents of premium and it loses time value fastest in the afternoon. Most likely: mean -3% to -8% of premium.

## What follows
PASS or LEAN: one read on 2024-25 needs a 2024-25 quote set; check what is on disk, any paid pull needs the owner's yes to a figure.
FAIL: the reason (spread vs decay vs direction) by hour; the next queue item.

## Files
`gmt_train2_v1.py` (one run; refuses if `gmt_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~21:00 AEST, one run, `gmt_result_v1.json`): FAIL; the direction edge is real but smaller than the option's hourly cost
1,170 signals fell on same-day-expiry days; every one priced (no missing strike / entry / exit).
- ATM judged: 444 trades (109 days), mean -5.7% of premium a trade (t -2.16), median -11.2%, 41% winners. Always-call on the same bars
  -6.7%. Years 2017 -16.0% (48), 2019 -4.8% (153), 2022 -4.2% (243). Train +1.2% (726; always-call -5.6%). Median ask $0.94.
- ITM1 (shown): judged -2.0% (t -1.09), 46% winners, always-call -3.6%; train +0.4% (always-call -4.7%). Median ask $1.96.
- By decision hour (ATM, judged): 10:30 -5.1%, 11:30 +11.1%, 12:30 +1.1%, 13:30 -5.5%, 14:30 -15.3%, 15:30 -18.3%.
- Calls -5.2%, puts -6.2%: both sides lose.
**Mechanism.** Choosing the side by the gamma rule is worth about +1 to +7 points of premium over buying a call blindly (judged / train),
which is the +4-point direction edge showing up in money. But an at-the-money same-day option bought at the ask and sold at the bid an
hour later costs about 6-7% of premium on average (spread plus an hour of decay, the always-call line), and the afternoon hours cost far
more as the option nears expiry. The edge does not cover the cost; it comes closest before 13:00 and with in-the-money strikes (less
time value to lose).
**Next.** The queue goes on (1H-LETF-ROD). A form with less decay (next-day expiry, or an in-the-money strike held only in the morning
hours) is a separate test with rules first; the morning-only cut was seen here, so it cannot be judged on these years.
