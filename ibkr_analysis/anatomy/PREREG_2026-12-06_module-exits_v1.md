# PREREG 6 Dec 2026: module test 2, exits on the push signals, real same-day bid / ask (written before any result is computed)

Owner, 6 Dec: three modules (entry / hold / exit), "all approved start it up". Module 1 (`PREREG_2026-12-06_module-entry-wait-x-hold_v1.md`) FAILED but showed
the loss is smallest when the move has time to grow (60-minute hold) and largest on short holds. This test asks whether an exit that lets winners run and cuts
clear losers does better. Same table (`qpath_v2.parquet`), same quote rules as module 1 Amendments 2-3, same signals and periods (build 2016-2020, check 2022-2023).

## Fixed parts
Entry at w = 1 (v2's own entry, not module 1's choice) at the fresh ask; exit at the bid of the decided minute (uncrossed book up to 15 minutes old; no bid = $0;
no book = dropped and counted; $0 bound reported); fee $1.40 a contract. Every exit decision uses only data up to that minute; the sale is at the NEXT minute's bid
(the decision is made at a minute's close, the order fills a minute later). Cap: the session's last book.
## Exit rules (9 cells to choose from)
- C: hold to the close (the session's last book).
- S10-60, S10-C, S20-60, S20-C (stall): at minute N after entry (N = 10 or 20), sell if the option bid is below the entry ask; otherwise hold to 60 minutes after
  entry or to the close.
- T-60, T-C (trail): once the bid reaches 1.5 x the entry ask, sell when it falls below entry + half of (peak bid - entry); otherwise hold to 60 minutes or the close.
- B-60, B-C (the owner's band take-profit): while the option is in profit (bid above the entry ask), sell when SPY's 1-minute close reaches its 1-minute Bollinger
  band (20, 2) on the trade's side; otherwise hold to 60 minutes or the close. The band uses SPY closes up to that minute (from the day's bars).
- References, not chosen: v2's own exit; a fixed 60-minute hold.
## Choice and read (fixed now)
- The cell with the highest return on premium on the BUILD period is chosen.
- PASS: on the CHECK period (2022-2023, read once) the chosen cell's return on premium is above 0 with a 95% bound above 0, above 0 in 2022 and in 2023, and above
  v2's own exit on the same signals. Then it is the exit module for the blend.
- FAIL otherwise. Expectation written now: the hold-to-close and trailing cells should lose least on build (module 1's pattern); a pass on the check years is not
  expected to be clear (module 1's chosen cell had a 95% range of -5.6% to +16.8% there).
## Checks
Independent code review before the run; unrounded figures decide.

## Amendment 1 (6 Dec 2026, after the independent code review: no look-ahead, no off-by-one; before any run)
1. "Above v2's own exit on the same signals" is computed on the signals traded under both the chosen rule and v2's exit (both rates on that shared set, with the
   day-clustered bound of the difference reported).
2. Decision minutes skipped for a missing or crossed book are counted (trades with any skipped decision minute).
3. Per-year figures use that year's own rows only.
4. Exits on a book older than 3 minutes are counted; cells whose exit-gap share is over 1% are flagged (module 1's Amendments 2-3 reports).

## RESULT (6 Dec 2026, after Amendment 1; train2 `qpath/mod2_result.json`): FAIL
- Build 2016-2020 (627 push signals; no data-gap flags): every rule negative. C -9.43%; S10-60 -3.25%; S10-C -5.71%; S20-60 -1.93%; S20-C -8.91%; T-60 -2.67%;
  T-C -10.13%; B-60 -1.34% (winners 56%, median hold 24 min); B-C -4.27%. References: v2's exit -1.68%, fixed 60 min -1.55%.
- Chosen B-60 (the owner's band take-profit while in profit, else 60 minutes). Check 2022-2023 (read once): +0.98% (95% -4.1 to +6.6), 2022 +4.98%, 2023 -4.08%;
  below v2's own exit on the same 496 signals (+2.34%; difference 95% -5.1 to +2.5). v2's own signals 2022-2023: B-60 -2.86%, v2's exit -1.18%, fixed 60 min -0.54%.
- Reading: the band take-profit raises the win rate but not the money; holding to the close loses most (afternoon decay); no exit turns the push positive at real
  bid / ask. Modules 1 and 2 together: the best entry / hold / exit combinations sit near -1% on the build years and inside the noise on the check years.
