# PREREG: forward-only reads of two N6 slices and 15-minute jump continuation (3 Dec 2026, before any forward day of these rules)

Owner: "go" (3 Dec 2026, evening). Claude (A-line). Nothing in the frozen N6 model, its inputs or its entry rule changes. New days only (3 Dec 2026 session on); no past data is read for a result. Free data only (moomoo history to 25 Nov 2026, then the nightly Yahoo store the A17 job already fetches).

**S1, N6 volatile days only.** The counted N6 forward paper trades (`n6_fwd/n6_forward_trades.csv`, rule of plan sections 15 / 18) whose `u` (volatility against normal, the column the ledger already writes) is 1.3 or more.
**S2, N6 11:00 - 13:00 only.** The same trades entered at 11:00 - 12:59 New York time.
Both slices are subsets of the forward book, after the same 9-cent cost. Read when a slice has 20 or more counted trades; pass = mean after cost > 0 AND day-clustered t >= 2. Until then nothing is called.

**JC, 15-minute jump continuation.** Exactly the J definitions of `PREREG_2026-12-03_volume-burst-jump-reversals_v1.md` (15-minute SPY bars, z against the median |return| of the same slot over the previous 20 full sessions / 0.6745, |z| >= 4, bars ending 09:45 - 15:00; the 10:00-10:15 bar and FOMC decision days' 14:00-14:30 bars are scheduled and left out). Outcome: SPY return over the next 60 minutes IN the jump's direction. Each forward day is computed once from the bars stored that night and never again; early-close days are skipped. Read at 60 forward jumps or more; pass = mean > 0 with one-sided weekly sign-flip p <= 0.05 (10,000, seed 20261203). A pass earns only a money test on real 0DTE quotes, written before it runs. Code parity: the recorder must reproduce the stored J rows for 10 Jan 2022 - 2024 exactly before it runs forward.

**Expectation and goal case, written first (owner's forward-booking rule).** S1 / S2: weak expectation; they are slices of a book whose gate did NOT pass, chosen on seen data, and trade rarely (S1 was 19% of gate trades), so even a pass reaches the goal only as part of a larger book. JC: the 2022-2024 continuation (+0.08% an hour, 250 jumps) was seen after the run and the 2018-2020 block went the other way; I expect a small or no continuation. If real, +0.08% is about 54 cents of SPY, roughly 25 cents on an at-the-money same-day option against 2-5 cents of cost, so a pass could pay; at about 100 jumps a year it is a single leg, not the whole goal.

## Set up (3 Dec 2026 evening AEST, before the 3 Dec US session)
- JC parity PASS: the recorder reproduces the 250 stored 2022-2024 J rows exactly. Dry forward run: no forward day yet, nothing stored.
- Nightly: `n6_fwd_daily_train2_v1.sh` (already in cron, 22:40 / 23:40 UTC Mon-Fri) now also runs `n6_fwd_slices_train2_v1.py` after the N6 score and `jump_fwd_train2_v1.py forward`. Outputs: `n6_fwd/slices_summary.json`, `jump_fwd/jumps.csv`, `jump_fwd/days.csv`, `jump_fwd/summary.json`. The N6 model, inputs, entry rule and ledger are unchanged.

## Audit fixes (3 Dec 2026 night, before any forward day; `AG_AUDIT_2026-12-03_evening-tests_v1.md` priority 1)
- JC scale: `min_periods` 20 -> 15, so one missing Yahoo bar does not blank a slot for 20 sessions. Parity re-run: PASS 250 / 250.
- Nightly script: a slice-reader failure now logs "SLICES FAILED (ledger fine)" instead of "SCORE FAILED". N6 scoring path unchanged.
- Noted by the audit: parity covers the moomoo path only; the Yahoo branch shares the end-minute convention (`ag_a17_fetch_bars_train2_v1.py` adds one minute). JC's group mixes unscheduled news in (see the V / B / J correction), so JC measures "jumps outside scheduled windows", as defined.
