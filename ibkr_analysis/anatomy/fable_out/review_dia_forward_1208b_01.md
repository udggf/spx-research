**Do not freeze yet.** I found no look-ahead and no arithmetic error in the four new files, but three things must be settled first. Separately, the 45-trade verdict is too small to decide anything (S2).

Not in the bundle, so not reviewed: `ag_a16_prep_symbol_train2_v1.py`, the vote code (`svs4`, `sft`, `s3_scorecard`), `xf_train2_v1.py`, and the cron line.

## MUST FIX

**M1. The start date is not tied to the freeze.**
`dia_fwd_record_train2_v1.py`, `spec()`: `forward_from="2026-12-08"`.
- The freeze stores code checksums, so it must come after every fix below.
- Yahoo serves seven sessions back, so a recorder switched on late will still record 8 Dec onward, sessions that traded before the code was final.
- Fix: start at the first New York session that opens after the freeze, write the freeze time into the JSON, and have `record` refuse any session on or before that date.

**M2. Nothing shows the frozen rule is the rule that earned +82c.**
- `spec()`: `days = np.sort(rth.di.unique())` … `np.quantile(np.array(v[s]), 2 / 3)`. The cut is rebuilt from every bar day and never printed before the one-shot freeze. Parity cannot catch a wrong cut, because both sides use `Z["busy_cut"]`.
- Parity: `import xf_train2_v1 as X   # after card(): the vote cut-offs in force are the frozen ones`. The "direct" side depends on state `HC.card` has just set. Parity cannot say which cut-offs were in force when the 278-trade result was produced.
- Fix: assert the five cuts round to the plan's values (0.00417, 0.00322, 0.00276, 0.00253, 0.00265). Then run the recorder's path (`HC.card`, `HB.flag`, D1, 9c) over both screening spans and match the filed trades of the other-funds run row for row: 278 trades, +82c, 2.96.

**M3. The two tests in the SPY generator were left out of the DIA generator.**
`dia_forward_prep_train2_v1.py`: the `raw["m"]` replacement keeps only `raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")].copy()`. The `A17_FREEZE` block and the `A17_PARITY` branch are gone.
- **No-hindsight.** Every row is built after the close, with the whole day on disk and often that day's VIX close too.
  - Flatten bars after minute t in the prep input and in the `rth` frame given to `HC.card`, and end the VIX file at the prior session. Net, rv60 and busy at (d, t) must not change.
  - Build day d with the store ending at d, and again a week later. The rows must be identical.
  - As far as the bundle shows, the SPY test never cut the VIX file or that `rth` frame.
- **Feed parity on what the rule uses.** The feed check has no pass rule, and it printed `close … largest 65.0c` and `low … 87.0c`.
  - Your shift test puts a typical one-minute move near 12c. One 65c bad close inside a 60-minute window lifts rv60 by roughly a quarter in an average hour. That is enough to turn an ordinary hour into a busy one.
  - The cuts come from moomoo bars; the record runs on Yahoo bars.
  - Run 27 Nov – 7 Dec through prep, card and flag from both feeds. Report differences in net and rv60 and any busy flips for the roughly 33 slot rows, with no outcomes. Find the outlier bars and which feed is wrong. Set the pass rule before looking.
  - This also settles whether the volume factors matter (09:31 ratios 0.52–0.70, block rule of 40 copied from SPY, 16:00 bar never checked).

## SHOULD FIX

**S1. The verdict is not pinned.**
`if summ["first_look_due"]: summ["D1"] = dict(after_cost_c=…, right_pct=…, day_unit_score=HB.dayscore(A) if summ["verdict_due"] else None)`
- This is recomputed on all trades at every run. From trade 15 the mean updates daily; the plan says one look, mean only, and `right_pct` is extra.
- After trade 45 the score keeps moving, so the reading day can be chosen.
- Fix: compute the verdict once on the first 45 trades in (d, t) order and write it to a read-only file.
- "Trades on days SPY's part 4 did not trade" has no code and no definition.

**S2. 45 trades cannot carry the verdict.**
- A score of 2.96 on 278 trades gives an expected score of 2.96 × √(45/278) ≈ 1.2 at 45 trades, below the 1.5 bar.
- HOLDS comes out about 4 times in 10 if the edge is fully real, under 2 in 10 if half real, and about 7% of the time with no edge. "Fully real" is generous for the pick of 12.
- FAILS is the likely result whether or not the rule works. Reaching 80% power takes about 175 trades, roughly 2.5 years.
- Either write this into the plan and call 45 an interim reading, or set the final verdict further out now. It cannot be changed later.

**S3. Days can be lost without notice.**
- `dia_fetch_bars`: `vx = pd.read_csv(F.VIX_OUT)`. DIA storage depends on the SPY cron staying alive. A refused day ends in the same `return 3` as "nothing new", and after seven sessions Yahoo no longer serves it.
- Nothing checks that the previous exchange session is in the bars. After a hole, the next day's prior-day inputs are wrong and it is scored anyway. Use the VIX file's dates (or the SPY store's days) as the calendar and refuse to score past a gap.
- `full = lambda d: (n[d] >= 180) if d in F.EARLY_CLOSE else …` has no last-minute test on half-days, while `HC.complete` needs a last bar at 13:00–13:02. DIA delivered 197 of about 210 bars on 27 Nov. Check that day's last minute now, and decide what happens if 24 Dec delivers fewer than 180.
- `F.vix()` writes with a plain `to_csv(VIX_OUT)`. Run the DIA chain strictly after the SPY fetch in one cron line, and show me that line.

**S4. Price history is not locked, and DIA pays monthly.**
- `DEPS` holds no moomoo DIA file, yet the Aug–Nov 2026 bars feed the votes.
- DIA goes ex-dividend every month (next about 18 Dec). If the moomoo bars are dividend-adjusted (I believe that is the API default), the research never saw an ex-date gap in overnight or multi-day inputs. Yahoo will show twelve a year.
- A later moomoo refresh would also shift every pre-25 Nov price against Yahoo.
- Check the adjustment and checksum those files in the frozen JSON.

## NOTES

- **Docstring.** `dia_fetch_bars` says the completeness rule is "imported, not edited". It is retyped in `main()`, along with the VIX gate and the store step.
- **Missing row.** Prep output shows `N_dec=1,764 (SPY … 1,765)`. Find the missing row. A missing bar at a decision minute removes the slot with no trace; a missing bar at t+1 or t+61 drops the trade (`why`). Report both counts at the verdict.
- **Cost.** The 9c is SPY's. DIA's spread is wider, most of all in busy hours, and Yahoo has no quotes. The record cannot test cost.
- **Independence.** DIA and the SPY busy-hour record use the same votes on closely linked funds. Two HOLDS are not two confirmations.
- **Trade rate.** The cut is an absolute level from 2019–20 and 2022–23. In a calm market trades will come far slower than 70 a year, and the plan has no end date.
- **Coupling.** Any later edit to the SPY files, even extending `EARLY_CLOSE`, halts DIA through the checksums. Write the re-freeze and half-written-file repair rules now.
- **Outcome files.** The trade and decision CSVs hold outcomes from day one and are writable. File a daily sha256 of them outside the folder.

## Your questions

1. **Look-ahead.** None in the new code; the feature and vote code is unproven for DIA (M3).
   - rv60 uses closes t−60 to t, forward fill only; entry is t+1 and exit t+61.
   - Volume cleaning looks back only.
   - Cuts, points and factors come from days before the start.
   - Yahoo bars are labelled by end time, and the ±1 minute test (0.05c against 12c) confirms it.
2. **Plan.** Rule, main and beside forms, entry, exit, cost and the counts-only summary match. The start date (M1), the cut (M2), and the first look and verdict (S1) do not.
3. **Data chain.** Source order is right in both prep and recorder, with no overlap. The eight replacements match SPY's apart from the dropped test modes (M3). Full-day completeness is sound. Half-days and the VIX link are S3; volume factors are M3.
4. **Parity.** Half real.
   - It proves the row set (315 = 315), entry and exit, the rv60 window and the glue.
   - It is circular for votes (same npz, same code, same cut state), points and the busy cut. It compares against a fresh run, not filed rows.
   - It does not touch the forward prep, Yahoo bars, the forward VIX file, missing bars or the writing code. The window holds 8 trades.
   - It does not test a Yahoo half-day. 24 Nov 2023 kept all five rows, so moomoo has bars after 13:00 there and Yahoo will not.
5. **Stored sessions.** Rescoring and half-written files are handled properly (day list last, hard stop). A full day cannot be stored incomplete. A half-day can, and days can be skipped for ever (S3).