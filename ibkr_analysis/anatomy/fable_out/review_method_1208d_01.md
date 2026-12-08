I read every file and ran nothing. Line quotes are from the attached files.

**In short.** I found no timing leak in the code sent. The method is not yet audit-grade for four reasons:
- The dropout count cannot fail.
- The truncation check is empty for six of the nine votes.
- The guard is an honour system.
- A 45-trade verdict cannot establish an effect.

The limit now is selection and sample size, not timing.

## ITEM 1: the forward feature chain

**1. Note: no builder column uses a bar after t.**

| Card input | Where it stops |
|---|---|
| ctx 4 | `d_sum19[d_i]` is `rolling(19).sum().shift(1)`, plus `px` |
| ctx 5, 6 | four `boll_forming(shifted sums, px)` |
| ctx 12, 38 | `h1_rsi14[i1h - 1]`, `h1_n0_mid[i1h - 1]`; both recursions run forward only |
| ctx 37 | finished hour `i1h - 1`, forming-hour open `f1_o`, shifted `h1_atr` |
| X1m 5, 6 | trailing 20- and 100-bar mean and sd at bar t |

The other 62 columns are the same. Pivots read `m15_l[k + 1]` but are used only up to `i15 - 3`; `count_failed_pushes` reads `cs_w[j + 1]` only up to t; VIX is `shift(1)`.

**2. Note: the wrapper, fetcher and recorder add no later bar.**
- The wrapper's replacements change paths, the end date, bar sources and the day list only.
- The fetcher stores a session after its close and never overwrites it; `clean_volume` uses the 20 bars before.
- The recorder takes cuts and weights from the frozen file; `newvotes` marks a run by its start row, so it uses earlier rows only.
- A stored decision is built from bars as Yahoo serves them after the close. Whether a live feed showed the same bar at t is untested.

**3. Should fix: later data decides which rows and trades exist, though not their values.**
- The builder guards are `loc_k + 2 >= L_d`, `n >= 180` and `L_d < 120`.
- The recorder drops a trade with a missing entry or exit bar.
- The recorder's `early` flag comes from the whole day's volume, so an afternoon feed fault would silently drop that day's last three slots.
- The fetcher already has the calendar (`EARLY_CLOSE`). Use it in both.

**4. Should fix: the frozen-future check is valid but narrow.**
It fairly tests one thing: does an input at t change when later prices and volumes change. It does not cover:
- **Card slots.** It has 12 rows and none is at a card slot.
- **The 15-minute family.** Ten of the 12 minutes are multiples of 15, the last minute of a 15-minute bucket. A "finished bar" leak cannot show there; only 935 and 940 can catch one.
- **The Yahoo path.** All three days are on or before 25 Nov, so the bars were moomoo.
- **Bar-count guards.** Later bars are flattened, not removed.
- **VIX.** The VIX file is not frozen (clean by reading).
- **The vote layer.** Votes, net and the busy flag are outside it.
- **A planted leak.** It has never been shown to catch one.
- **Kept-back days.** Its three days are kept-back days (inputs only).

**5. Should fix: no end-to-end proof exists for a stored forward row.**
- The builder was tested on November moomoo days, the votes on 2023 with stored features.
- Each night, for each slot of the new session: run the prep under `A17_FREEZE`, run `card()` on that file with bars cut at t, and compare net and nine votes with the stored row.
- This costs about five minutes of compute a day.

**6. Should fix: the frozen record does not pin everything that runs.**
- `svs4` imports `sfz_train2_v1` and `svs_train2_v1`; neither is in `DEPS`.
- No bar file is hashed. "moomoo frozen at 25 Nov" is a date filter, so a re-downloaded file changes the look-back with no alarm.
- There is still no hash log on stored rows.

**7. Should fix: gaps.** A session can be stored while an earlier one is missing. Its inputs are then built over a hole and never rescored. Refuse to store day d unless every calendar session before it is in the store.

**8. Blocker for signing (cannot determine): pinned files not sent.**
- `s3_scorecard_train2_v1.py`, `sft_train2_v1.py` and `a17_fwd/yahoo_vol_scale.json` are pinned in `hc_frozen_v1.json` but absent.
- `svs_train2_v1.py` and `sfz_train2_v1.py` run but are neither pinned nor sent.
- My round-3 reading of the vote code carries no hash, so nothing ties it to `ddcff33f…`. I need the five files and a script-printed md5 of each.
- I also need `block_mult`. A true heavy minute above it is cut to the median, which may not match the training bars (touches G3 only).

**9. Note: `fwd_SPY.npz` holds decisions and outcomes for 2 Nov – 2 Dec 2026.**
- These are kept-back days, including the four sessions the plan says stay unread.
- The wrapper never calls the guard.
- I need the A17 recorder and the date range of its stored rows.

**Verdict: NO LEAK FOUND**, in the attached code, for the value of every input and vote. The vote layer rests on round 3 (finding 8). For rows actually stored it is unproven until finding 5 runs on real Yahoo sessions.

## ITEM 2: today's mechanical tests

**1. Blocker for this test: the dropout count cannot fail.**
- `svs8.load` keeps only rows with `np.isfinite(rem)`; the script then counts `~np.isfinite(D.rem)`, which is always zero.
- Its own file shows the miss: early has 2,506 rows on 502 days, and 5 × 502 = 2,510. Four rows are gone and the file says none.
- Fix: build the grid (calendar sessions × five slots) and class every cell as used, no decision row, no entry bar, no exit bar, or after early close.

**2. Should fix: half-days sit in the past tests as full days.**
- Build is 970 days, which by my count is every session from 10 Jan 2022 to 19 Nov 2025, seven 13:00 closes included.
- 4,850 = 970 × 5, and in S3 69,840 = 970 × 72. 2019-20 is the same (499 × 5).
- So the moomoo files hold bars after 13:00 on those days, and about 33 hourly rows were entered or exited on them.
- The forward recorder drops such trades. The effect is small, but past and forward differ.
- I need the bar count and volume after 13:00 on 24 Nov 2023, and how many of the 441 vote hours and 335 puts sit on such rows.

**3. Should fix: the truncation check proves less than the note says.**
- It is valid for F3, G2, G3 and rv60, on 105 rows of one quarter.
- It is empty for N1–N4, F1 and F4. Their inputs are stored columns, both runs read the same file, and the day's later decision rows are still passed in.
- "Each of the 9 votes" should read "the three bar-built votes".
- Stronger: cut the decision rows at s too; report non-zero counts per vote and side (at least 30); sample every period and bar source.

**4. Should fix: the identity check.**
- No script or output is in the bundle.
- As described it covers 46 context columns. It does not cover X1m 5, 6 (F4's inputs) or `dec_gk`.
- It ties file to file, not to the attached script, and says nothing about the 2017-18 file.
- "Covers the features the tests used" is too strong.
- Stronger: freeze-rebuild 60 allowed (day, slot) pairs per period with the attached script and diff all 70 inputs against the stored test files. `A17_FREEZE` already takes any date.

**5. Should fix: no test has a planted-fault control.** Finding 1 is what that costs.

**6. Note: is the note honest?** It is honest in what it lists: the selection, the failed 2017-18 check, the 2 Dec read, and the input-only touch of kept-back rows. It over-reads in three places:
- "each of the 9 votes" (finding 3);
- "covers the features the tests used" (finding 4);
- "established effect would need" a reading reaching 45 trades (see protocol step 31).

Its selection list also omits the hourly weights and the 3-point bar, which round 3 called the largest item.

## ITEM 3: the guard and the kept-back year

**1. Should fix: `refuse` is not the reverse of `keep`.** The three margins and every day after 2 Dec 2026 pass `refuse`. Make it stop on `~keep`.

**2. Should fix: date type.** A datetime array passes `refuse` silently. Assert every value is between 19900101 and 20991231.

**3. Should fix: one switch opens everything.** `HOLDOUT_READ=1` opens both years for every script in that shell. It is tied to no plan and is not logged.

**4. Blocker for "audited": the guard is opt-in.**
- The outcomes sit in the clear in `ag_a12_dataset.npz`, the A16 file and `fwd_SPY.npz`.
- The wrapper, the no-hindsight check and the identity check touched kept-back rows without the guard.
- Nothing pins the guard file itself.
- It is a tripwire against accidents, not a control.

**5. Note: the year's true state.**
- It was read once for five votes: FAIL.
- Dec 2025 – Apr 2026 sat inside the A11–A16 data, and the old models' results on it are known.
- May – Oct was read for four books and the plain fade.
- "Unread by code for N1–N4 and the busy gate" is right. "Untouched" is not.

**6. Still good for:**
- One read of one frozen rule built on the unread parts: the RSI-down sell, the other turn votes, the busy gate.
- It mainly works as a test that can refute. It holds about 60 busy RSI-down trades (243 in 970 days).
- My noise estimate is about 300c a trade. Your 72c at score 4.04 on 438 hours implies about 370c; replace mine with the measured figure.
- At 300c, a t of 2 needs about 80c after cost.
- A real 50c edge would pass one time in four and fail outright one time in ten. No edge would fail six times in ten.

**7. No longer good for:**
- Any buy-side card of F1, F3, F4, G2, G3: card v1 / v2 / v3 BUY, R2, part 4. The S3 plan says "spent for any scorecard of these votes", and hourly and busy forms are subsets of the read moments.
- R3 as separate evidence. It is about 90% R1 and its veto uses the read votes.
- Establishing anything alone, or any second read.

## ITEM 4: the protocol I would sign

The only labels are: idea, candidate, confirmed once, established.

**A. Custody**
1. **Manifest.** Keep sha256 of every data file read, every project module imported (from `sys.modules`), and package versions. A result file without the manifest hash is void.
2. **Chain log.** Write one line per run and per stored session: time, manifest hash, output hash, hash of the previous line. The head hash goes daily to a place the author cannot rewrite (the owner's mailbox).
3. **Kept-back rows.** Cut inputs and outcomes out of every file a design script can open. Put them in an archive whose key only the owner holds. A read means the owner supplies the key against a named plan hash.
4. **Calendar.** Every script uses one calendar file. Every test prints the grid, and used + no row + no entry bar + no exit bar + after early close must add up.
5. **Accepted periods.** A period enters tests only if its bars passed their written check. 2017-18 is out until repaired.

**B. Timing (before any outcome is joined)**
6. **Reading.** The reviewer tables each input, its line, and the last bar it uses.
7. **End-to-end freeze.** Drop later days and flatten later bars; rebuild inputs with the production script; cut bars and decision rows at t for the votes. Compare every input, vote, net and gate flag.
8. **Sample.** Use a seeded draw of at least 60 (day, slot) pairs per period and per bar source. Include every slot at least 10 times and every early-close day. Draw more until each vote has 30 non-zero rows per side.
9. **Controls.** Plant three leaks: an input reads close t+1; an hourly input reads the finished bar that holds t; a vote reads the next decision row. A test that misses one does not count.
10. **Tie.** Rebuild the full feature file from the manifest. It must equal the stored file on every array.
11. **Pass.** Pass means zero differences. Entry is the close of t+1, and the t+2 figure is always shown beside it.

**C. Selection**
12. **Plan.** Before the run, hash in the chain: the hypothesis, the exact rule, the periods, one primary figure (mean after cost, t with the day as unit), and the number of settings the run will score.
13. **Cuts and weights.** These are round numbers stated in advance, or quantiles of a design block. They are scored on a block no choice touched. No weights fitted on the scored block.
14. **Bars.** Bars come from this protocol, never per test, and never move after a number is seen. A changed setting is a new try.
15. **Seen data.** Checks on seen data can lower a label, never raise it. No "ADDS", "STURDY" or "SURVIVES".

**D. Counting tries**
16. **Ledger.** Every scored setting is a try. N is the running total for SPY-like intraday work since the project began. Back-fill it from the result files; where unknown, use 1,000.
17. **Candidate bar.** |t| must reach the 5% two-sided level divided by N: 2.8 (N = 10), 3.5 (100), 3.8 (300), 4.1 (1,000). A rule scored once on a block none of its choices touched uses N = the rules ever scored on that block.
18. **Candidate extras.** The same sign in every accepted period, above zero after cost without the 5 best days, and no month above 30% of the sum.
19. **Quoting.** Every past figure is quoted with N, the periods its choices used, and its label.

**E. Options**
20. **Contract rule.** Fix it first. Buy at ask, sell at bid. A quote is valid if ask > 0 and bid ≤ ask. An invalid exit is zero.
21. **Parity.** A re-implementation must match the filed returns to 1e-6.
22. **Stamps.** Compare the implied level with the bar close at t-1, t and t+1. t must give the smallest gap, per source.
23. **Always shown.** Entry one minute later; commission at the filed rate and at double; coverage with the share move of each group.
24. **Primary figure.** Use dollars per $100 of underlying. Fail if 5 trades carry over 20% of the sum, or if delayed entry is at or below zero on either instrument.
25. **Label cap.** No option label above candidate without quotes recorded forward.

**F. Review**
26. **Bundle.** The reviewer gets the manifest and every pinned or imported file. A missing file means no verdict.
27. **Tests.** The reviewer names the tests and the seed. Only the reviewer closes a finding. The author writes no labels.
28. **Second reviewer.** Freezing a forward rule and any kept-back read need a second reviewer of another kind (a person or another model family).

**G. Forward record**
29. **Freeze.** Before the first session, freeze the rule, cost, calendar, one primary reading, count n*, the verdict lines and all hashes. A reading counts only sessions after its own freeze line.
30. **Outcomes.** The recorder stores decisions only. Outcomes are computed once, by the verdict script, at n*. No earlier looks.
31. **Count.** n* = (3.3 × noise ÷ past net edge)². If that is more than 24 months of trades, the reading is "not testable as designed".
32. **Trade list.** The first n* by day and minute, hashed when reached. A missing bar uses the next bar within 3 minutes, else the trade is void and listed.
33. **Verdict.** PASS is t ≥ 2.5 and above zero without the 2 best days. FAIL is mean after cost ≤ 0. Otherwise UNCLEAR. At most 3 primary readings; nested ones share one.
34. **Checks.** Run step 7 nightly on every new row and a weekly replay of all stored sessions. A difference stops the recorder.

**H. Established, and opening the year**
35. **Confirmed once.** PASS on one untouched block under A–G.
36. **Established.** All of:
    - two untouched blocks, each above zero after cost on at least 40 trades and 30 days;
    - pooled t ≥ 3.0, and above zero without the 3 best days;
    - pooled mean at least one third of the past figure;
    - both reviewers sign.
37. **Openable.** All of:
    - steps 6–11 pass on every period and source;
    - nightly checks clean for 20 sessions;
    - the rule is confirmed once forward (the owner's words);
    - its parts are not on the spent list;
    - the year's expected trades give a standard error at most the past edge ÷ 2.5;
    - a hashed read plan exists;
    - the owner supplies the key.

## Grading today's work

| Part | Grade | Why |
|---|---|---|
| A1 manifest | partly | md5 of 9 files; imports and data unpinned |
| A2 chain | not met | no hash log on hc / hb |
| A3 custody | not met | outcomes in the clear; env switch |
| A4 grid | not met | dropout count void; half-days in tests |
| A5 accepted periods | not met | 2017-18 used after failing |
| B reading | met | for the attached code |
| B mechanical | partly | 12 + 105 rows; no controls; no rebuild tie |
| C | partly | plans filed minutes before runs; bars set under known numbers; weights fitted on scored data |
| D | not met | counts per screen, no running N; bars of 1.5–3.3 unadjusted |
| E | partly | parity, exit quotes, delayed entry, stamps, coverage done; bars set after; no forward quotes |
| F | partly | findings accepted and several fixed; pinned files missing every round; nothing run for the reviewer |
| G | partly | frozen rule, key lists, written-once verdicts; outcomes stored then scrubbed; 15 / 45 not from power |
| H | partly | year not read and the 2 Dec read disclosed promptly; "established" as worded in the note is not met |

On G: at 45 trades and 300c noise, a real 50c edge reads FAILS two times in three. No edge reads HOLDS about one time in twenty, per reading, and there are about eight readings.

On H: by step 31, R1 passes within 24 months only if its real net edge is near 90c a trade. The owner should know that step 37 then keeps the year shut for years.

**The three changes that matter most**
1. **Re-freeze the card recorder before its first session is stored.** No rows exist, so it costs nothing now. Include the calendar early close, no outcome columns, all imports and bar files hashed, the chain log, and the nightly check.
2. **Take the kept-back rows out of the working files** and give the owner the key. Fix `refuse`.
3. **Start the ledger and the power rule.** Name one primary reading and use the three-way verdict at n*.

**Needed next**
- The five files of finding 1.8, with md5s.
- The identity-check script and its output.
- The A17 recorder and its stored date range.
- The list of what was read on May – Oct 2026.
- The half-day bar counts (Item 2, finding 2).
- The measured noise per trade of the 441 vote hours.
- The back-filled N.