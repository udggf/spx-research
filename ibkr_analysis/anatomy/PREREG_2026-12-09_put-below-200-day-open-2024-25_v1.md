# PREREG: the busy-hour RSI-down put only below the 200-day average, first check on the open puts of 2024-25

Written 9 Dec 2026, about 09:00 AEST, before any number. Owner, 9 Dec 2026, on the next tests named after the slice read: "All approved queue them up".
Paper only; single puts. Open days only (2024 - 13 Nov 2025); no reserved day is read (`holdout_2021.keep` asserted).

## Why
The put candidate lost on the kept-back slice (CONTRADICTS, `PREREG_2026-12-09_put-candidate-kept-back-slice1_v1.md`): SPY rose after 11 of 18
signals. The past split, filed on 8 Dec before that read (`rdp_result_v1.json`): above the 200-day average 122 puts at about -1.5%; below it
124 puts at about +8.3%. Label: an idea from a seen-data split. This file checks it on rows where the trend was never labelled.

## Rule (nothing fitted)
- Label, known before the open: the previous session's SPY close divided by the mean of the 200 closes ending that session. BELOW = under 1.
  Closes are the 16:00 bar of the moomoo minute file (the 2017-23 label used `spy_daily_to2023.csv`; same definition, `hbr.prior_flag`).
- Rows: the 86 filed puts of 2024 - 13 Nov 2025 in `rdp_trades_v1.csv` (SPX same-day puts, already priced, never split by trend).
- Figure: mean of `ITM_at0` (% of price paid, missing exit at US$0), BELOW against ABOVE.

## Reading (fixed now)
- TOO FEW: fewer than 10 BELOW puts.
- HOLDS: BELOW mean above zero AND above the ABOVE mean by at least 5 points.
- FAILS: otherwise.
Shown beside: winners, share of hours SPY fell, the days the BELOW puts sit on (clustered days are said).
Expectation: HOLDS, weakly; the BELOW puts will sit in March - May 2025 and on few days.

## What follows
HOLDS: the label moves from idea to candidate; the gated put is written as its own frozen rule and goes to the owner's queue of reads on
calendar 2021 (his word of 9 Dec: "you have permission to use full year 2021") with its own rules file, rehearsal and independent read.
In 2021 SPY was above its 200-day average almost all year, so the gated rule should hardly trade there and the ungated put should not pay:
that is a prediction which can fail. FAILS: the trend label is dropped for the put and the next down-side test is named in the result.
Script `pb2_train2_v1.py`, one run, result `pb2_result_v1.json`.

## RESULT (9 Dec 2026, about 09:05 AEST; one run; `pb2_result_v1.json`)
**HOLDS by the letter, and only just: the label did not separate these puts.** 89 priced rows (the 86 quoted earlier counted puts with an exit).
- BELOW the 200-day average: 16 puts on 8 days (21 Mar - 6 May 2025), **+16.8%**, 50% winners, median +0.4%, SPY fell in 56% of hours.
- ABOVE: 73 puts on 38 days, **+11.7%**, 53% winners, median +6.8%, SPY fell in 56% (2024: 28 at +3.8%; 2025: 45 at +16.7%).
- Difference 5.06 points against a bar of 5, on 16 puts from one seven-week stretch: inside the noise.

**Mechanism, said plainly.** In 2024-25 the put paid above the average as well, so "it only works in falling markets" is not what these
rows show. Put beside 2017-23 (above -1.5%, below +8.3%) and the kept-back slice (-23.7% in a rising market), the trend label is a weak
lean at best. The slice loss is not explained by the trend alone: the same market side paid +16.7% in 2025 before 20 Nov.
Label: the gated put is a **candidate by the letter**, low confidence. It joins the owner's queue of 2021 reads as written above, with the
ungated put read beside it in the same read.
