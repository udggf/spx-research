# PREREG: the put candidate on the first three months of the kept-back year (slice 1)

Written 9 Dec 2026, about 08:45 AEST, **before any number of the slice exists**. Paper only; single puts; no order is ever placed.

## The owner's word
- 9 Dec 2026, told that the part 5 candidate's forward verdict needs about 11 months: **"Use one of the reserve years 3 month first"**.
- Asked which rule and which year, he chose: **the put** (the busy-hour RSI-down put, the part 5 candidate) and **Nov 2025 - Feb 2026**
  (the first three months of the kept-back year).
- Told before he chose: three months hold about 12 signals, enough to catch a broken rule and not enough to prove a +6% edge.

This is a read he ordered, not a step of any plan (`holdout-years-stay-closed`). It opens one slice, as he asked for on 7 Dec ("maybe even
consider only opening one month"). Every later slice is his word again.

## What is read
- **Slice:** sessions from **20 Nov 2025 to 19 Feb 2026**, both ends included. 20 Nov - 1 Dec 2025 is the margin before the reserved year
  (`holdout_2021.py`, `Y2_PURGE_FIRST`); no design, check or fit has used a row of it. Nothing after 19 Feb 2026 is loaded: no bar, no quote.
- **Rule:** the part 5 candidate exactly as fixed in `ADDENDUM_2026-12-08_part5-candidate-rsi-down-put_v1.md`. Nothing is fitted or chosen here.
  - When: 10:35, 11:35, 12:35, 13:35, 14:35 New York.
  - Signal: the hour is busy (frozen cut, `hb_frozen_v1.json`) and the hourly card's vote "N2 RSI 1-hour turns low" is down (`hc_frozen_v1.json`).
    Hours after 13:00 on a half day are out (28 Nov and 24 Dec 2025 fall in the slice).
  - Trade: one SPY same-day put, 2 strikes in the money, bought at the first valid ask in the next 1-3 minutes, sold at the bid 60 minutes later,
    no stop, US$1.30 a contract both ways. A missing exit quote counts as US$0.
- **Quotes:** the owner's own SPY option chain on train2 (`~/mm/in/owner_spy_chain_20251103_20261030`, OPRA cbbo-1m, every strike). Nothing is bought.

## Code (`p5s_train2_v1.py`): filed code only, imported and not edited
- Hours: `hc_fwd_record_train2_v1.card` + `hb_fwd_record_train2_v1.flag` on the moomoo minute bars and the inputs of `ag_a12_dataset.npz`,
  selected as `pb_fwd_options_train2_v1.hours()` selects them.
- Pricing: `hbp_train2_v1.day`, the pricing behind the 335 past puts. Its quote loader is swapped in memory for one that reads the owner's chain
  (the filed loader line for line; only the file and the place of the time stamp differ).
- `read` runs once: it refuses if the result exists, needs `HOLDOUT_READ=1`, and needs a passed rehearsal of the same file (checksum).
- **Rehearsal first, on seen days only** (`rehearse`; every date asserted open; four checks, all must pass):
  - R1: the hours of 1 Apr - 19 Nov 2025 equal the filed rows of `rdp_trades_v1.csv` (same hours, same share move, same busy measure).
  - R2: the Oct - Dec 2023 hours, priced through the filed quote path, give the filed returns exactly.
  - R3: the owner-chain loader prices every open hour of 3 - 19 Nov 2025 that the filed run priced (SPY beside the filed SPX figure).
  - R4: the owner chain's quotes equal an independent pull of 4 Nov 2025 at the same minute, and do **not** match one minute off
    (a check that can fail).
- The script is read by someone other than its author before the read. Any change after a rehearsal means a new rehearsal (checksum).

## What it rests on (seen data; label: candidate)
- 335 past puts (SPY 2017-23, SPX 2024 - 13 Nov 2025): **+5.87% of the price paid a trade**, spread of single trades 50.4 points, 6 of 7 years
  positive. The vote and the busy cut were chosen on those years (tries: the 8 Dec down-side screens, `PREREG_2026-12-08_*`).
- About 50 trades a year, so about **12 in the slice**.

## What this read can and cannot say (fixed now)
With n puts the noise width of the mean is 50.4 / sqrt(n): about **15 points at n = 12**. The past figure is +5.9. So:
- **It cannot confirm the edge.** A true +6% edge gives a negative three-month mean about one time in three.
- It can speak against it. The reading, on the mean return of all puts with an entry (missing exit at US$0):
  - **TOO FEW**: fewer than 6 puts with an entry. No reading.
  - **IN LINE**: mean above zero.
  - **AGAINST, INSIDE THE NOISE**: mean at or below zero, but above the floor.
  - **CONTRADICTS**: mean at or below the floor = +5.87 - 2 x 50.4 / sqrt(n) (about **-23% at n = 12**).
- Trades on one day are not independent; the noise width ignores that, so it is a little too narrow.
- Shown beside it, no verdict: winners, median, US$ a contract, the at-the-money put, the same hours in shares (sold for the hour, 9c cost),
  by month and by clock time, every trade listed.

## Expectation, written first
Positive but small is the central case; a negative mean would not surprise (one in three). The label stays **candidate** whatever the word:
IN LINE is not a confirmation.

## What follows
- **IN LINE or AGAINST, INSIDE THE NOISE:** nothing changes. The forward put book keeps its own verdict rule (45 puts). The candidate stays a
  candidate. Whether a further slice is opened is the owner's word.
- **CONTRADICTS:** reported with where it lost (month, clock time, SPY up or down hours). The candidate keeps recording forward (it costs cents),
  and I say plainly that the kept-back months speak against it. The next down-side test is named in the same report.
- No rule, slot, strike, hold or cut is changed because of this read, in either direction.

## What this spends
- 20 Nov 2025 - 19 Feb 2026 is **spent for the busy-hour RSI-down put** and for anything designed from its list of trades.
- The rest of the kept-back year (20 Feb - 2 Dec 2026) and calendar 2021 are not touched.

## Not a fresh sample in every respect (said before the read)
- The owner chain's own note: the old 0DTE bot was tested on these quotes, and SPY minute prices of Nov 2025 - Jul 2026 were opened on
  24 Nov 2026 for playbooks B and E. Neither used this rule, its vote or its busy cut.
- The kept-back year was read once on 2 Dec 2026 for five other votes (as 5-minute moments) and for the buy-side cards. The RSI-down vote and
  the busy gate were not part of those reads (audit protocol of 8 Dec: "good for ONE refuting read of a frozen rule on the unread parts").
- The inputs of these days have sat in `ag_a12_dataset.npz` since 2 Dec 2026 (inputs only; no script that designs or checks may load them).

## Files
`p5s_train2_v1.py` (modes `rehearse`, `read`); results `p5s_rehearsal_v1.json`, `p5s_result_v1.json` and `p5s_trades_v1.csv` (read-only after the read).

## Amendment 1 (9 Dec 2026, before the read; no number of the slice exists)
Independent read of `p5s_train2_v1.py` (a separate reviewer, read-only): **FIX FIRST**, two blocking findings, both fixed; no leak found.
1. `read` could not start: the frozen `sft_train2_v1.py` refuses to load with `HOLDOUT_READ=1` set. The switch is now taken out of the
   environment before the imports and checked from a variable. Nothing on the read path calls the guard; every other guard stays live.
2. The one-read lock had a gap (the trade list was written before the lock). Now: a start marker is created just before pricing, the read
   refuses if a result, a trade list or the marker exists, and results are built in memory before anything is written.
Also taken up: the word uses the unrounded mean; the rehearsal stores checksums of the pricing, loader, guard and input files and the read
compares them; a fifth rehearsal check (R5) confirms every session of the slice has a chain file in the manifest (dates only).
Own correction: check R4 first compared two parts of the independent pull with the wrong day (they hold next-day quotes). Each part is now
compared with its own day: 100% the same at the same minute, 3-20% one minute off.
Wording: "nothing after 19 Feb 2026 is loaded" means no later bar or input can reach a vote or a price. The February bar file is read whole
and cut at 19 Feb; the input file is loaded and masked to the slice.
**Rehearsal after these changes: all five checks PASS** (R1 31 of 31 hours, R2 14 of 14 returns exact, R3 3 of 3, R4 100%, R5 61 sessions).

## RESULT (9 Dec 2026, 08:45 AEST; the one read; `p5s_result_v1.json`, `p5s_trades_v1.csv`, both read-only)
**CONTRADICTS.** 61 sessions, 18 puts on 8 days, every one with an entry and an exit quote.
- Mean **-23.65% of the price paid** (floor for CONTRADICTS at n = 18: -17.9%). Winners 28%, median -25.6%, best +67%, worst -84%,
  about -US$64 a contract. At-the-money put -31.4%.
- Same hours in shares (sold for the hour, 9c cost): -69c per US$680 share; SPY fell in 39% of the hours (7 of 18).
- By month (puts, mean): Nov 3, +2.7%; Dec 3, -64.4%; Jan 6, -27.7%; Feb 6, -12.4%.
- By clock time: 10:35 1, -8.6%; 11:35 4, -35.2%; 12:35 5, +7.0%; 13:35 5, -32.3%; 14:35 3, -50.0%.

**Where it lost (mechanism).** The option did what it should: when SPY fell in the hour the put made +24.5% (7 hours); when SPY rose it
lost 54.3% (11 hours). The loss is the direction. In these months a busy hour with the hourly RSI turning low was a dip that was bought:
SPY rose after 61% of the signals. The past record says the same thing in its own split, filed before this read (`rdp_result_v1.json`,
regime): above the 200-day average the 122 past puts made about -1.5% (+1.7% calm, -8.9% with VIX above 20); below it with VIX above 20
the 121 puts made +8.7%; 2023, a steady rise, lost 6.9%. The past +5.9% came from falling markets.

**Limits.** 18 puts on 8 days: hours of one day move together (three days hold 9 of the puts), so the noise is wider than the 11.9 points
the floor assumed. With the day as the unit the reading is weaker than the word suggests, but the mean is negative in 3 of 4 months and
the direction count (7 of 18) points the same way.

**What follows (as fixed above).** No rule is changed. The candidate stays a candidate and keeps recording forward; the kept-back months
speak against it as an all-weather rule. The slice 20 Nov 2025 - 19 Feb 2026 is spent for this rule and for anything designed from its
trade list. **Next down-side test, named now:** the same put only on days when SPY closed below its 200-day average the day before
(a label known at the decision; the split above was filed on 8 Dec, before this read). Rules first; first check on the 86 open puts of
2024 - 13 Nov 2025, whose trend was never labelled. No reserved month is part of that test.
