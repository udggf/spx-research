# DRAFT (not final, not in force): section to append to PREREG_2026-12-09_forward-gamma-gate-record_v3.md: signal S6

Written 10 Dec 2026 (Brisbane) by Claude as a draft for the owner, after the sc6 RESULT
(`PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md`) and before any S6 value exists. Nothing was run for this draft: no refit, no live
value, no forward outcome read. Items marked [owner] need the owner's decision before this section can be made final; items marked
[fill] are the drafter's choices, open to change until the section is final. Once final, nothing here changes after the first live day.

## Why
sc6 (60 minutes, judged 2017 / 2019 / 2022): A 60m gap 2.26 bp [-0.02, 4.53], B 60m 3.34 bp [0.16, 6.53], both NOT RESOLVED, both above
the luck check's 95th percentile; the gap came from the long side (+1.53 bp, se 0.71, form A; +1.92 bp, se 1.11, form B, against
always-up on the same rows). The judged years cannot decide it. The forward record can, in money, on days nobody has seen.

## Signal S6 (judged) and S6B (shown, not judged)
- **S6 = sc6 form A, live inputs only ("A-live"), 60 minutes, long side only.** S6B = the same for form B ("B-live").
- **IDs left out, in history and live alike** (their live inputs are paid, not recorded, or not the same measurement; table below):
  P15, N08, N10 (ES futures), T34, T35, C37 (same-day option quotes minute by minute), T36, T37, T38 (option flow file), P24 (a quotes,
  b flow). **Numbers left out inside kept IDs:** T24b (overnight ES level); T06 on 08:30 releases (read on ES); T06 keeps the 10:00
  and 14:00 releases (read on SPY). The refit is done on these reduced definitions, so the fitted cuts never meet a number live
  cannot produce.
- **A-live: 106 IDs** (116 less 10). **B-live: 117 IDs** (127 less 10). T28 and T29 cannot vote (sc6 review), so voting IDs are at
  most 104 and 115.
- **Refit, sc6's steps unchanged except the years:** SPY rows 2016-2020, 2022, 2023 (form A; never 2021, 2024, 2025, nothing from
  20 Nov 2025 on); form B rows 2019, 2020, 2022, 2023 (moomoo bars from 20 Nov 2018; 2018 left out as in sc6). Outcome R60 =
  close(T + 60) / close(T) - 1. Cuts at the train 20th / 80th percentiles; sign s = sign of the pooled top-minus-bottom gap;
  **used** if the year gaps have sign s in **at least 6 of 7 years** (form A) [fill: sc6's "3 of 4" read as "all but one" and as
  "at least 75%", both give 6 of 7; 5 of 7 is the alternative whose chance pass rate is closer to sc6's (0.23 vs 0.31); owner to
  pick before the refit] and **3 of 4** (form B), a year counting only with 5+ rows a side; vote, ID vote, score as sc6 steps 3-5.
  **Long** when score >= its train 80th percentile and > 0. No short side.
- **Freeze:** the fitted object (every column's cut points, sign, used flag, ID map, the long threshold, the excluded list), the
  build code, the factor code and the live feeder are written to `FROZEN_<date>_S6_v1.json` and hashed (sha256 of the json and md5
  of each script), and the hashes are written into this file **before the first live day**. A hash change after that ends S6's
  record (a new signal would need a new section).

## Live inputs and sources (all free; read-only moomoo OpenD at 127.0.0.1:11111 on train2, never restarted by Claude)
| input | IDs (A-live / B-live) | live source | by 09:35 / at T |
|---|---|---|---|
| SPY 1-minute bars | most intraday IDs (P, S, N, T10-T30, T40, C25-C51) | moomoo 1m K-lines (time_key = bar end) | yes, at T + a few seconds |
| SPY daily bars | T18, T19a, T31b, T33, C09, C13-C22, ATR14d (T20, C25, C30), T01 band | moomoo daily (unadjusted) | yes |
| VIX, VIX3M, VIX9D daily | T01, T04, C51a (band), T31a, T32, C01-C05, C08, C09, C15, P20 | Cboe public history files | yes (prior close) |
| SqueezeMetrics DIX.csv (DIX, GEX) | T39; T01, T02, C51b | owner's dated download, as v3 [owner: by hand or a fetch script] | yes if downloaded |
| RSI2_sum at the prior close | C16, C21 | recoded from SPY daily closes (lockbox L4 formula) | yes, after a parity check |
| calendars | T05, T06 (10:00 / 14:00), N09, C23, T07, C11, P21, N11, T09 | macro_2021_2026.json (FOMC / CPI / NFP to Nov 2027); JOLTS and new-home-sales 2026-27 written by hand from BLS / Census; NYSE days from rules | yes, frozen before day 1 |
| earnings filings of the 7 largest names | C61 | SEC EDGAR acceptance times [owner: fetch or hand list] | yes |
| moomoo 1m: QQQ IWM DIA XLE XLF XLK SMH TLT HYG VXX, AAPL AMZN GOOGL META MSFT NVDA TSLA | B only: P25-P31, T08, T41, T42, C55 | moomoo 1m K-lines | yes |
| Treasury 10/20/30-year auction days | B only: C55 | TreasuryDirect schedule | yes |

**Warm-up [owner]:** the feeder needs about 300 earlier sessions of these inputs for its windows (252-session ranks, 200-day average,
126-session gamma median, the T18 EWMA, the P19d HAR fit, which needs 272 sessions). Those sessions are inside the period from
20 Nov 2025 on. The feeder reads them as inputs only: no return over them is computed, logged or shown, and no one looks at them.
This needs the owner's yes; without it S6 cannot start until a year of live inputs exists. [fill] P19d's HAR line is fitted on the
feeder's own history, at least 272 sessions, as the historical build fitted it on its own (expanding) history.

## Decisions
- Every 5-minute close from 09:35 to 14:55 New York (65 a day), from the last 1-minute bar ending at or before T. Half days are not
  decision days (as sc6). Every decision row is logged in full: inputs read, every column, every vote, the score, the long flag.
- **No decision** at T (logged, not traded) if: the SPY bar ending at T is not in hand within 60 seconds; the day's daily inputs are
  not from the previous session; or the row's count of finite columns is below the 1st percentile of that slot in the frozen
  historical table [fill]. Missing single numbers vote 0, as sc6.

## Option form (judged), as v3
- **The next expiry after today (1 trading day out); the call whose delta at entry is nearest 0.70.** Entry at the ASK at the
  snapshot at T, exit at the BID of the same contract at the snapshot at T + 60 minutes; P&L = (exit bid - entry ask - 0.013) / entry
  ask. One S6 position at a time: no entry while one is open.
- **Priced from `rec/optsnap2`**, which snapshots at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 and 15:55. So the S6 entries that can
  be priced are the decisions at **10:30, 11:30, 12:30, 13:30 and 14:30** (exits 11:30 .. 15:30); these 5 of the 65 decisions are
  the judged entries. The other 60 decisions are logged and scored in SPY points only (shown below).
  [owner] Alternative, to be chosen before day 1 or never: a new read-only recorder (own file, own folder, same columns as optsnap2,
  1-3 day expiries, 8 strikes a side) snapping at every 5-minute close 09:35-15:55. If it runs from day 1, every S6 decision is a
  judged entry (one position at a time) and the reading comes about 3 times sooner. optsnap2 itself is not changed either way.
- A snapshot is used only if its `recv_ny` is at or after T. No entry if the contract's ask is missing, zero or below its bid. A
  missing exit bid is taken from the next snapshot; if none is left that day the trade counts as -100% and is flagged.
- **Baseline:** the same call form entered at every judged entry time on the same days (v3's always-call, on S6's entry times).

## Reading
- **At 400 S6 trades, again at 800.** Primary: mean P&L per trade after commission. **PASS:** above 0 with a one-sided day-clustered
  p <= 0.05 / 4 (S6 counted as a fourth rule of the record; A, U, B keep 0.05 / 3 as written) and above its baseline. **FAIL:** the
  whole 95% range below +2% a trade. **NOT RESOLVED** otherwise. Before a reading only counts are looked at.
- The scorer (`fgr_score_s6_v1.py`) is written, committed and rehearsed on made-up data before its first reading: a planted edge must
  PASS, a coin must not.
- **Shown, not judged:** S6B on the same form; the SPY-points line at every decision (mean R60 on S6 long rows minus all rows,
  day-clustered, against sc6's +1.53 bp); the live long share against the 20% the threshold implies; no-decision count and the
  share of missing numbers per row; the patient-fill line (45% of the spread each way); the 2- and 3-day expiries; by entry time.

## Expectation, written first
NOT RESOLVED, or FAIL. sc6's long-side lift (+1.5 to +1.9 bp of SPY in 60 minutes) is about 0.1 dollar on a 0.70-delta call, near
2% of its price, about the size of one spread plus an hour's decay. Planning figure, not a measurement: with about 30% spread of
P&L a trade, 400 trades give a standard error near 1.5%, so a PASS needs a true mean above about +3.4% a trade. At the 5 judged
slots S6 fires about once a day: 400 trades take about a year and a half (about half a year with the 5-minute recorder).

## Before the first live day (each written into this file with its result)
1. Owner: the [owner] items above (warm-up reads, 6 or 5 of 7, DIX download, the 5-minute recorder or not). Independent review: GO.
2. Refit and freeze (US$0, train2), hashes written here.
3. **Parity checks, inputs only, no outcome computed** (open years only): (a) **live path**: the feeder, fed day by day and slot by
   slot with today's bars cut at T and the live warm-up length, reproduces the frozen table's columns and long flags (target:
   identical long flag on 99% of rows [fill]); (b) **feed**: the build on moomoo SPY bars against the build on the lockbox bars,
   2019-2020 and 2022-2023 (target: same long flag on 95% of rows [fill]; columns below 0.9 correlation listed by name; volume is
   the known suspect: moomoo leaves out the opening auction and block prints); (c) RSI2_sum recoded against L4 (identical).
   A miss is fixed and the check redone before the freeze; if (b) cannot be met, S6 is refitted on moomoo-fed bars (form B years).
4. The feeder runs read-only on at least 3 sessions with nothing scored, and its log is checked for latency (all 65 rows inside 60 s).

## Bug clause (as sc6)
A defect found after day 1 is written here as an erratum with its effect; S6 is not refitted; rows it touched are shown both ways.
