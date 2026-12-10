# Answer to the independent review of 8 Dec 2026 (`fable_out/review_rsi_puts_1208_01.md`), written 15:15 AEST

The reviewer read `rdp_train2_v1.py` (busy-hour RSI-down puts) and `ob_fwd_options_train2_v1.py` (forward option book). Cost of the review US$1.88 (US$82.50 of the US$199 cap).

## Item 1: the put test. Label changed.
**New label (the reviewer's, accepted in full): seen-data candidate. PASS by the letter of a bar that was easy to meet. The SPY leg alone is a weak LEAN. No held-out evidence.**
- Accepted: the pass leans on the SPX leg, mostly 2025 (52% of the summed result), and on 2022; two regime cells carry about 89%; without the single +340% put the pooled score is about 1.9, under the 2.0 bar.
- Accepted: the bar was not blind. The share move on these hours had been seen in all four periods before the bar was written, and 204 of the 246 SPY puts had been priced that morning by the same function.
  The 42 SPY puts that were new lost about 9.9% each. My line "never priced +5.4% (131)" was 89 SPX puts at +12.65% hiding that losing group. That line is withdrawn.
- Accepted: "only 2017-18 is kept back" was wrong once its share result had been read. "The RSI vote carries it by itself" was too strong. "One bad year in seven" should have said two years carry it.
- The other-funds check filed the same hour agrees: `PREREG_2026-12-08_rsi-down-vote-other-funds_v1.md` found no support in hours SPY did not signal.
- Findings 3 (exit quotes not validity-checked), 4 (SPY K+2 and SPX 0.5% are not the same put), 5 (2017-18 priced on the favourable two-thirds of hours) and the three requested checks
  are run as written in `PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md` (rules first, description, new files).
- Findings 7 (what the bundle could not show: the feature builder behind the 1-hour RSI, bar labels per source, quote stamp meaning, the years behind the busy cut, the commission constant): owed. They go to the reviewer in the next bundle with the check results; until then the alignment check in the new file is the only evidence.
- Process (finding 9): the prereg was committed in 77aea79 before the run and the result in 6df8229. The 200-day and VIX inputs do include 2021 daily rows, used only as regime labels for other years.

What stands: the code does what the prereg says and the reviewer found no pricing bug that makes the result. It is a candidate for the forward reading on the fixed rule (R1 / R3, shares, already set up) and nothing more.
Forward put quotes are not approved and are not asked for on this evidence.

## Item 2: the forward option book wrapper. Fixed before any forward trade exists (0 hours listed, 0 priced).
1. `look` against the prereg: the change to 1 point as part 4 is `ADDENDUM_2026-12-08_part4-bar-1-point_v1.md` (owner: "If you deem its best i agree"), which was not in the bundle; that is my omission.
   The run summary did still count part 4 as the 2-point hours: fixed (keys `part4_spy_1_point`, `spy_2_points`).
2. Cap: set to US$0.10 for the book's life, the amount I asked for. The owner's reply was "Yes 10 dollar approved"; the lower figure is inside either reading. Spent so far US$0.00057 (two parity checks).
   The comment on the cron line still says US$1.00; the line itself is not edited, the code is what binds.
3. Figures in the summary: the reviewed `save` is wrapped, so figure keys are removed before the file is written. The per-trade CSV stays readable; the blinding there is by convention, as the reviewer says.
4. Flags are rebuilt from the two records on every run; only the listed entry price is frozen.
5. `look`: a missing exit counts at zero; one row per hour; a group is read only up to its first hour still waiting for quotes, so the first 15 / 45 cannot change later.
6. No change needed.
7. Hours with no SPY bar are counted in the summary (`no_spy_bar_waiting`). `hours()`, `read()` and the summary filter are exercised on made-up rows by `ob_fwd_selftest_train2_v1.py`: PASS.
   The self-test caught one bug in my own fix (first run with an empty list) before any real row. Parity check after the changes: true. Owed to the reviewer: the writer of the Yahoo minute file and the two recorders, to confirm what the minute stamps mean.

The wrapper was edited in place because the cron line names it and no trade had been listed; the earlier text is in git (a426cf2, e89dec4).
