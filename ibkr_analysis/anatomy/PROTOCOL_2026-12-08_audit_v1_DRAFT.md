# Audit protocol for the 0DTE / 1DTE work (v1, DRAFT until the owner adopts it)

Source: the independent reviewer's fourth-round answer of 8 Dec 2026 (`fable_out/review_method_1208d_01.md`, item 4), copied without change below the line. Filed 16:25 AEST.
Owner, 8 Dec 2026: "I dont mind you spent all 120 left if you need as long as i get good result leak proof auditef methodologies".
Status: the reviewer says it would sign THIS protocol; it graded today's work against it as mostly "partly" or "not met" (table at the end). Nothing in the project is "audited" until the steps are built and passed.
From now, in every file I write: the only labels are idea, candidate, confirmed once, established; no past figure is quoted without its number of tries and its label; checks on seen data can only lower a label.

---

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