# PREREG: DIA busy-hour buy at 1 point, forward paper record (v1)

Written 8 Dec 2026 12:22 AEST (02:22 UTC). Owner, 8 Dec: "Continue the other dia path". Paper only, shares only; no order is ever placed. Not part of Model V1.

## Why
On past data with SPY's points and nothing refitted, the card at 1 point in DIA's busy hours earned +82c a trade after cost (278 trades, score 2.96, both periods positive), with about 26 trade days a year that SPY's part 4 does not trade (`PREREG_2026-12-08_busy-hour-buy-other-funds_v1.md`). That was a beside-reading among 12, so it is judged on new days only.

## Rule (to be frozen in `dia_frozen_v1.json` before the first stored session)
- Decision times 10:35, 11:35, 12:35, 13:35, 14:35 ET on DIA's own 1-minute bars.
- Votes, vote cuts and points: the frozen SPY hourly card, `hc_frozen_v1.json`, read through the same code (`hc_fwd_record_train2_v1.card`), on DIA's decision rows.
- Busy hour: DIA's last-60-minute movement above DIA's own cut per slot, the 2/3 quantile on 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023 (the values the other-funds run printed: 10:35 0.00417, 11:35 0.00322, 12:35 0.00276, 13:35 0.00253, 14:35 0.00265; recomputed to full precision by the freeze step, no returns involved).
- MAIN: buy at net >= 1 point in a busy hour. BESIDE: net >= 2 points.
- Entry at the close of minute t+1, exit at the close of minute t+61, in cents per $680 of DIA, 9c cost. Counts from the New York session of 8 Dec 2026.

## Data chain (new files only; the SPY chain is not touched)
- DIA 1-minute bars: moomoo history to 25 Nov 2026, then Yahoo (same public endpoint and cleaning as SPY), stored in `dia_fwd/`.
- Volume factors for Yahoo DIA: measured once on days both sources have (a small read-only moomoo pull of DIA for 27 Nov - 7 Dec 2026 made on 8 Dec, used ONLY for this measurement, never for scoring).
- Decision rows: the unchanged A16 feature code run on DIA (`fwd_DIA.npz`), as the SPY forward prep does.

## Checks before the record starts
1. Feed check: Yahoo DIA against moomoo DIA on the common days (close, bar alignment, volume factors).
2. Card parity on an open period (Oct - Dec 2023): the recorder's own path against a direct computation from `ag_a16_DIA.npz` with the same frozen points. Must match exactly.
3. An independent review of the new code (the author does not audit their own code); its findings fixed or answered before the cron line goes in.

## Reading (fixed now)
- First look at 15 main trades (counts and the plain mean only). Verdict at 45 main trades: HOLDS if after-cost mean > 0 and day-unit score >= 1.5; otherwise FAILS. Also reported at the verdict: trades on days SPY's part 4 did not trade.
- A stored session is never rescored. No change to the rule before the verdict.

## Files
`dia_fetch_bars_train2_v1.py`, `dia_feed_check_train2_v1.py`, `dia_forward_prep_train2_v1.py`, `dia_fwd_record_train2_v1.py`, `dia_frozen_v1.json`, folder `dia_fwd/`.

---

## AMENDMENT 1 (8 Dec 2026 12:55 AEST / 02:55 UTC, after the independent review `fable_out/review_dia_forward_1208b_01.md`; written BEFORE the new checks are run and before anything is frozen)

The review found no look-ahead and no arithmetic error in the new files, and said: do not freeze yet. Its findings and what is done about each:

**M1 start date.** The freeze writes its own time into the frozen file. The record counts from the first New York session that opens after the freeze (the freeze day itself only if the freeze is before 09:30 New York time); `record` refuses any earlier session.

**M2 the frozen rule against the tested rule.** Disclosed: the +82c result used SPY's leave-one-period-out points; the forward rule uses the frozen card's points (`hc_frozen_v1.json`, fitted on all SPY periods). On new days no SPY point has seen the outcome, so the frozen points are the right ones forward, but they are not the same numbers. Check `match`:
- the recorder's own path (`HC.card`, `HB.flag`, 1 point, 9c) with the leave-one-period-out points and the test's vote cuts must reproduce the filed DIA rows of `xf_trades_v1.csv` row for row: 278 trades, +82.1c, score 2.96. PASS only if the row sets are identical and every net, move and rv60 agrees.
- the five busy cuts of the freeze step must round to 0.00417, 0.00322, 0.00276, 0.00253, 0.00265 (asserted in the freeze).
- reported beside it, not a claim: what the frozen points give on the same days (fitted on SPY data of those dates).

**M3 the two missing tests.**
- `feed`: 27 Nov - 7 Dec 2026 through prep, card and flag from both feeds (moomoo bars in place of the Yahoo store). No outcomes printed. PASS rule, set now: no slot row's busy flag differs and no row's 1-point or 2-point decision differs. Net and rv60 differences are reported; bars more than 10c apart are listed with their neighbours to say which feed is off.
- `hindsight`: for (7 Dec, 12:35), (2 Dec, 10:35) and (30 Nov, 14:35): later days dropped, every bar after that minute flattened in the prep input AND in the bars the card reads, and the VIX file cut to end at the prior session. PASS rule: the row at that day and minute is identical (every vote, net to 1e-9, rv60 to 1e-12, busy).

**S1 looks pinned.** The daily summary shows counts only, always. The first look is written once, at 15 main trades (count and plain mean), to a read-only file. The interim reading is computed once on the first 45 main trades in day-and-time order and written read-only. "Days SPY's part 4 did not trade" = days with no 2-point trade in `hb_fwd/hb_trades.csv`.

**S2 the verdict size.** The reviewer is right that 45 trades cannot decide: with the past score an honest edge would clear a 1.5 bar only about 4 times in 10. Changed now, before the record starts: 45 trades is an INTERIM reading (AHEAD / BEHIND the bar, no decision). The FINAL verdict is at 175 main trades or on 31 Dec 2029, whichever comes first: HOLDS if after-cost mean > 0 and day-unit score >= 1.5, else FAILS. Computed once on the first 175 trades and written read-only.

**S3 lost days.** A day refused for the VIX file exits with its own code and message. A day is stored only if every session the SPY store has since DIA's last stored day is also in the DIA delivery (no hole); a hole stops the run with a message. A half day is stored only with a last bar at 13:00-13:02. The DIA job runs 45 minutes after the SPY job (22:58 / 23:58 UTC against 22:12 / 23:12), and the VIX-date gate covers a late SPY job; the SPY cron line is not edited.

**S4 price history.** The moomoo DIA bars are unadjusted (pulled with no adjustment, 26 Nov 2026), the same series the research used. The Aug-Nov 2026 moomoo DIA files are checksummed in the frozen file.

**Notes taken.** Docstring corrected; the one missing row (3 Dec 13:45, not a decision slot) is noted; a daily sha256 of the three record files is appended to a log outside the folder; DIA's cost is SPY's 9c and cannot be tested here; a HOLDS for DIA and for SPY's part 4 are not two confirmations; re-freeze rule: if a checksummed file must change, the record stops, a new frozen file with a new name starts a new record, and the old rows are kept.

## Amendment 1 checks: results (8 Dec 2026, 13:03 AEST, before the freeze)

Code: `dia_checks_train2_v1.py` (match | feed | hindsight), `dia_fwd_record_train2_v1.py` (rewritten for M1, S1, S2, S4 and the notes), `dia_fetch_bars_train2_v1.py`,
`dia_forward_prep_train2_v1.py`, `dia_daily_train2_v1.sh` (S3). Nothing below reads an outcome of a forward session.

- **match (M2): PASS.** The recorder's path with the test's leave-one-period-out points and vote cuts gives the filed rows exactly: 278 of 278, none extra, none missing,
  largest difference in net 0, in the move 0c, in rv60 0. +82.1c, score 2.96 (check 158 trades +86.3c, build 120 trades +76.5c). The busy cuts round to the plan's values (asserted at the freeze).
- **What the frozen points give on the same days (disclosed, not a claim; the points were fitted on SPY data of these dates):** 437 trades, +57.0c, score 2.93
  (check 160 trades +92.2c; build 277 trades +36.7c). So the frozen card fires about 1.6 times as often as the tested one (about 75 trades a year against about 48), and the extra
  trades sit in 2022-2023 at a lower average. The forward record is a test of the frozen card; the honest expectation for it is nearer the build-period +37c than the +82c.
- **hindsight (M3): PASS, 3 of 3.** (7 Dec, 12:35), (2 Dec, 10:35), (30 Nov, 14:35): with later days dropped, later bars flattened in the prep input and in the card bars,
  and the VIX file cut at the prior session, every vote, the net, rv60 and the busy flag are identical (2 to 3 non-zero votes on each row, so the test is not empty).
- **feed (M3): PASS by the written rule, with two things recorded.** 33 decision rows, 27 Nov - 7 Dec: no busy flag differs (3 busy rows), no 1-point and no 2-point decision
  differs; rv60 differs by 0.0006% at the median and 0.6% at most.
  (a) The script's own flag printed False because it also asked for equal row counts: the moomoo pull carries after-hours bars past the 13:00 close of the half day 27 Nov
  (179 bars, 50,012 shares), which made two rows (13:35, 14:35) that are not session rows. The recorder's feed has the half-day rule; the moomoo history used for the test is
  cut by the same card code. Not a feed disagreement.
  (b) Two of the 33 rows have ONE vote that reads differently by feed, both in quiet hours so no decision changed: 2 Dec 13:35 (hourly candle turn: Yahoo down, moomoo none;
  net +1.9 against +2.6) and 4 Dec 13:35 (1-hour RSI turns low: Yahoo none, moomoo down; net -1.0 against -4.3). Votes that sit on a cut can flip on a cent of difference.
  Had those hours been busy, the first would have changed the 2-point (beside) decision and neither the 1-point (main) one. The forward record is therefore a record of the
  card as read from the Yahoo feed; a vote differing on about 1 row in 16 is the known feed noise and is the same for the SPY records.
  Bars more than 10c apart on the close: 2 of 2,534 (27 Nov 13:01, a closing print Yahoo has with no volume; 4 Dec 16:00, 17c).
- **parity (plumbing), rerun with the rewritten recorder: PASS**, 315 of 315 rows Oct-Dec 2023, 8 trades each side.

All three checks asked for by the review pass by the rules written in Amendment 1. The rule is frozen next; the first counted session is the first New York session that
opens after the freeze time stored in `dia_frozen_v1.json`.

## FROZEN (8 Dec 2026, 13:03 AEST = 03:03:12 UTC)

`dia_frozen_v1.json`, sha256 `4db2f13e4380f09840114971712f69d61461bf54fef2d975a481a454abb6b153` (read-only on train2). First counted session: New York 8 Dec 2026
(it opens 11.5 hours after the freeze). Daily job: a NEW cron line on train2, `58 22,23 * * 1-5 dia_daily_train2_v1.sh` (no existing line touched). A dry run and one run of
the daily job after the freeze stored nothing (no session yet), as they should. Still to add beside the record, in its own file: a jobs-day flag.
