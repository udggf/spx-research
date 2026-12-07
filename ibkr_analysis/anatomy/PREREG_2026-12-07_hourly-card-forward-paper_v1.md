# Hourly card: forward PAPER record (written 7 Dec 2026, AEST evening, before the first counted session)

Owner, 7 Dec 2026: "APPROVED" (to: independent code review, freeze in writing, paper record on new days, then look for a bigger edge per trade).
Paper only. No order is placed. Not financial advice: a rule measured on past data, written down so new days can check it.

## The rule (frozen; file `hc_frozen_v1.json` holds the numbers, script `hc_fwd_record_train2_v1.py`)
- **Instrument and times.** SPY. Five decisions a session at 10:35, 11:35, 12:35, 13:35 and 14:35 New York, each on the bar that ends at that minute.
- **Votes.** The nine votes of card v2, computed by the code that produced the filed results, unchanged (`s3_scorecard_train2_v1.compute` for the
  five old votes, `svs4_train2_v1.newvotes` for the four added ones). The code is the definition. The four added votes use fixed cut-offs (the top
  or bottom third of the 2022-25 decision rows): NEW0 1-hour above 0.9968627691; RSI 1-hour below -0.1197725758; daily Bollinger position below
  -0.0619698055; "a bigger chart stretched low" above 0. An added vote is on from the 5-minute decision at which its state turns on until the
  state stops; a state already on at 09:45 does not vote until it has gone off and on again; a missing 5-minute row ends the hold.
- **Points (one-hour scores of addition 7, one decimal).** Up: NEW0 1-hour turns high 3.3; short stretch to the daily far side 3.0; contraction-day
  breakout 2.6; solid candle through the mid 1.4; hourly candle turn 1.1; heavy-volume candle 0.5. Down: RSI 1-hour turns low 3.3; daily Bollinger
  turns low 1.9; contraction-day breakout 1.8; bigger chart turns stretched low 1.5; hourly candle turn 0.7; the rest 0.
- **Trade.** Net = up points minus down points. Net of 3.0 or more = one up trade: in at the close of the next minute, out at the close 60 minutes
  later. Cost 9 cents per $680 of SPY. Up to five trades a session; holds never overlap. No down trades.
- **Said outright (review finding 1).** The bar sits on rounded points: the short-stretch vote alone (score 2.98, points 3.0) is a trade, and so is
  hourly turn + solid candle + heavy volume (1.1 + 1.4 + 0.5 = 3.0; scores sum to 2.98). That is the rule the filed numbers came from, so it is
  frozen as it is. Each trade's net is stored, so the record can also be read without the trades at exactly 3.0.
- **Early closes.** On a 13:00 close only 10:35 and 11:35 can trade (a decision whose exit would fall after 13:00 is not traded). The recorder
  detects the day from the bars (no bars after 13:05, or only thin after-hours prints).
- **Not traded:** a signal whose entry or exit bar is missing (stored with the reason).

## Data (free)
- Features: the nightly A17 job on train2 (`a17_fwd/fwd_SPY.npz`): the A12 feature code unchanged, on the moomoo history to 25 Nov 2026 and the
  Yahoo minute store after it. Bars for the votes: the same two sources. Bars of Aug - Nov 2026 are read only as price history behind the votes
  (24 sessions for the contraction test, 20-bar averages); no decision, trade or outcome before the start date is computed or stored.
- The recorder stops with a message if any file the rule depends on changes (checksums in `hc_frozen_v1.json`).

## What is recorded
- Counted from the session of **8 Dec 2026** (New York). Nightly on train2 after the A17 job. A stored session is never rescored.
- `hc_fwd/hc_decisions.csv` (every hourly decision: net, each vote, entry, exit), `hc_trades.csv`, `hc_days.csv`, `hc_summary.json`.
- **Headline: shares**, cents per $680 after the 9-cent cost.
- **Option book (NOT started; needs the owner's yes to an amount).** As addition 8: SPY same-day call, strike 2 in the money, first valid ask in
  t+1 .. t+3, bid of the first quote in t+61 .. t+64, $1.30 round trip. Quotes cost about one US cent a year at the recorders' past rates; proposed
  cap US$0.10 for the life of this record, under the existing ledger rules (US$0.05 a run, US$0.01 a request). Until the owner says yes: shares only.
- Beside it, not judged: the 2.5 and 4 point rungs, the net-above-3.0 reading, each entry hour.

## Reading (fixed now)
- First look at 30 trades (about four months): reported, no verdict, no change to the rule.
- Verdict at 90 trades (about a year): **PASS** if the mean after cost is above zero and its score with the day as the unit is 1.5 or more;
  **FAIL** if the mean after cost is zero or less; otherwise UNDECIDED and the record runs to 150 trades. The option book, if started, is reported
  beside it (mean % a trade).
- Any change to votes, points, bar, hold or times is a new version in its own record beside this one; this record is not edited.

## What the past record says, and its limits
- Shares at 3 points, after cost: +14.1 / +9.6 / +9.1 cents a trade (2022-25 / 2019-20 / 2017-18), right 67% / 53% / 62%, 78-94 trades a year.
  Without the trades at exactly 3.0 points: +8.7 / +11.1 / +9.3 cents.
- SPY call: +1.5% / +1.3% / +1.5% a trade (143 / 111 / 78 trades). Without the trades at exactly 3.0: +0.6% / +1.2% / +1.5%. Three best days of each
  period carry most of each period's sum.
- The points and the bar were chosen on the same days they were scored on. Nothing here has been seen on days outside that choice.
- Review notes kept open: the shares rows of addition 7 include after-hours holds on 13:00-close days (small; the call figures exclude those
  days); the contraction-day vote's points would be 2.8 / 1.9 without the 3-7 Jan 2022 look-back bars (the 3-point rung is the same either way);
  the Yahoo feed replaces moomoo for new days (the heavy-volume vote reads volume).
- **Goal case, told plainly:** about $300 a contract a year on past data. This cannot reach $50k from $5k alone. Its use is to add about 39 trading
  days a year on days Trading Model V1 does nothing (95-98% of its trades). The owner approved recording it knowing this.
- **Expected:** mean after cost above zero at 90 trades 55%; PASS 30%; option book above zero 35%.

## Code review
- Hourly scripts and one-hour pricing: independent review 7 Dec 2026, no blocking finding; all 591 filed option trades repriced from the raw
  quotes with the reviewer's own code, differences 0.0; the added votes rebuilt by an independent loop, 0 differing rows.
- Recorder `hc_fwd_record_train2_v1.py`: parity on Oct - Dec 2023 against the filed rows (52 of 52, same net, same move; the 24 Nov 2023 early
  close detected); independent review: see the section added below before the first counted session.

## Option book: owner's word (7 Dec 2026, evening AEST)
"10 cap approved as long as databento from friend 2 has it." So: US$0.10 for the life of this record, on the second friend's Databento account
only (key loader `~/mm/gex/friend2_db_key_v1.py`; the key is never printed). That account's ledger (`~/mm/gex/friend2_spend.json`) shows US$23.99
spent of the about US$120 the owner reported on 27 Nov 2026; the live balance cannot be read through the data API. The book has its own ledger
(`hc_fwd/spend.json`: US$0.10 life, US$0.05 a run, US$0.01 a request, cost checked free and written before each request). It prices the stored
trades after the fact, so every trade from 8 Dec 2026 is covered whenever the pricing script starts; that script gets its own review first.

## Recorder review, freeze and schedule (7 Dec 2026, 22:50 AEST = 12:50 UTC, before the first counted session)
- **Independent review of `hc_fwd_record_train2_v1.py`: no blocking finding.** Confirmed by the reviewer's own runs: bar layout and source
  precedence equal to the reviewed loader and to the A17 prep; all 1,693 forward decision rows line up with a bar; parity extended to Jun 2022 -
  Dec 2023 = 233 of 233 filed rows; the early-close detector flags exactly the seven listed 13:00 closes of 2022-25 and 27 Nov 2026, no false
  flags; no session before 8 Dec 2026 and no unfinished session can be stored.
- **Fixed before the freeze (reviewer's findings):** (1) a Yahoo 13:00 close ends at 13:01, so `complete()` now accepts 13:00-13:02 (24 Dec 2026
  would otherwise have been skipped for good); (2) each file is rewritten whole through a temporary file, the day list last, and a session
  present in the trade or decision file but not in the day list stops the run; (3) the recorder itself, the bar fetch script and the volume scale
  file are now checksummed, and the cut-offs are read from the filed `svs4_result_v1.json`, not recomputed; (4) the dry run scores nothing before
  the start date and writes nothing; (5) bar sessions that were not stored are listed in the summary and the log; the summary carries the
  day-unit score, the trades above 3.0 points, and flags for 30 and 90 trades.
- **Frozen:** `hc_frozen_v1.json`, sha256 `03ab129e49df7d7bebd51a22da1582bb1189f09983134b4cd84b473ef80c2564` (read-only on train2). Parity rerun
  on the frozen numbers: 52 of 52. Dry run on the live inputs: 88 sessions of price history, no session from the start date yet.
- **Scheduled** on train2: `45 22,23 * * 1-5` UTC (after the A17 job at :12 and N6 at :40), log `hc_fwd/cron.log`; the earlier crontab is kept at
  `~/fwdQ/crontab_before_hc.txt`. To stop it: remove that one line.
- Open, by the reviewer: the fetch script's early-close list ends 26 Nov 2027 (extend it before 2028); votes on real Yahoo-fed days are checked
  only for structure until the first sessions are stored; the option pricing script is not written yet (its own review first).

## Option book: script, review, schedule (7 Dec 2026, ~23:05 AEST = 13:05 UTC, before the first counted session)

- **Script** `hc_fwd_options_train2_v1.py` (sha256 `53e5f639db78862bff16ce044542abfa43fdd2ac0188658b5e991705d44fab82`). It prices each stored trade of
  `hc_fwd/hc_trades.csv` after the fact as in addition 8, through the second friend's Databento account only, with its own ledger `hc_fwd/spend.json`:
  US$0.10 for the life of the record, US$0.05 a run, US$0.001 a request (tightened from US$0.01 after the review; a real request costs about
  US$0.0001), every request cost-checked free first, the cost written to the ledger before the request is sent. Never places an order.
- **Independent review** (a third reviewer; the author did not audit their own code). Pricing: the script's own `price()` run offline against all
  267 filed trades of 1 Feb 2022 - 29 Dec 2023, 0 rows differ. No key leak found. Findings, all fixed before scheduling:
  1. two copies at once could both spend against the same total and write duplicate rows -> a file lock in every mode;
  2. a network / account failure counted towards giving a trade up (5 tries, two runs a day, silently) -> a failed day is counted only when money
     was reserved for that trade, once a UTC day, never in a dry run; a given-up trade is logged each run and listed in the summary;
  3. the summary hid what was left out -> it now carries entry misses, exit misses, rows with no strike, given-up trades, pending trades and the
     last error; a failed run exits 1;
  4. a write failure after a paid request was not counted -> inside the counted step;
  5. the strike 2 below could fall outside the requested chain after a sharp minute and be stored as a miss -> two more strikes requested below,
     and if still outside it is a failed day, not a stored miss;
  6. ledger written with flush + fsync; `init` refuses when any option record exists;
  7. rows that are not SPY option symbols are dropped before parsing, as in the reviewed loader;
  8. a failed dataset-range call is caught and recorded.
  Not changed (noted): the entry chain is bought again when only the exit request fails (about US$0.0001 a retry); 13:00-close days are priced
  (addition 8 left half days out; `hc_days.csv` marks them); whole-dollar strikes only are requested.
- **Checks after the fixes:** fake-client test in a temp folder (no network, key or real ledger): dry run sends and writes nothing; run prices 3 of
  3; re-run sends nothing and adds no row; a second copy exits 2 with nothing sent; a failed free step counts nothing; a failed paid step counts
  once a day; a given-up trade is listed and later trades are still priced. Paid parity check through the real request path: the three filed
  Oct 2023 trades match to the last digit (ITM %, ATM %, ask). Ledger total US$0.00054 of US$0.10.
- **Could not be checked before real days:** how the API answers when some requested strikes are not listed; whether SPY lists half-dollar
  same-day strikes near the money now (the script requests whole strikes; a difference would show as `why` rows).
- **Schedule:** train2 cron `35 12,14 * * *` UTC, log `hc_fwd/options_cron.log`; crontab before it `~/fwdQ/crontab_before_hc_options.txt`.
  Outputs `hc_fwd/hc_options.csv`, `hc_fwd/hc_options_summary.json`. A trade is priced once its quotes are published (usually the next day).
