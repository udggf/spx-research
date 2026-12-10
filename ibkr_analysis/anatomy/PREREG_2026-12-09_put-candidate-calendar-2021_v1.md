# PREREG: the busy-hour RSI-down put on calendar 2021, plain and below the 200-day average

Written 9 Dec 2026, about 09:20 AEST, **before any number of 2021 exists for this rule**. Paper only; single puts; no order is ever placed.

## The owner's word
9 Dec 2026, after the slice result and the next tests were put to him: **"All approved queue them up you have permission to use full year 2021"**.
Earlier the same morning: "All the tested candidate shd pass 25/26 year". This is a read he ordered (`holdout-years-stay-closed`: only on his word).

## What is read
- **Year:** calendar 2021 (4 Jan - 31 Dec), on the days with SPY same-day quote files (`~/mm/in/opra_0dte`: Mondays, Wednesdays, Fridays, 155 files).
  The margins 23 - 31 Dec 2020 and 1 - 7 Jan 2022 are not read. No bar or daily close after 31 Dec 2021 can reach a vote, a label or a price.
- **Rule (plain):** the part 5 candidate of `ADDENDUM_2026-12-08_part5-candidate-rsi-down-put_v1.md`, unchanged: busy hour and the vote
  "N2 RSI 1-hour turns low" down at 10:35 ... 14:35; one SPY same-day put 2 strikes in the money, first valid ask in the next 1-3 minutes, bid
  60 minutes later, US$1.30 both ways, a missing exit at US$0; hours after 13:00 on a half day out (26 Nov 2021).
- **Rule (below the 200-day average):** the same puts on days when the previous session's close is under the mean of the 200 closes ending
  that session (`PREREG_2026-12-09_put-below-200-day-open-2024-25_v1.md`; label from `spy_daily_to2023.csv`, as the 2017-23 run).

## Code (`p5t_train2_v1.py`)
The reviewed path of `p5s_train2_v1.py` (frozen card + busy flag, filed pricing `hbp_train2_v1.day`), imported and not edited, with the
**filed** quote loader and the filed 2021 quote files. One read: start marker, refuses to run twice, needs a passed rehearsal of the same files.
Rehearsal on seen days first: T1 the whole path on 2020 must give the 70 filed rows and their returns exactly; T2 the trend label on 2020
must equal the filed label; T3 2021 has input sessions and quote files (dates and file names only). Independent read before the read.

## Status of 2021 (said before the read)
Calendar 2021 was read once for setup 1 (6 Dec) and once for part 3, the exhaustion close (7 Dec). Neither used the hourly card, the RSI vote
or the busy cut. The frozen card's points and cuts were fitted with 2021 and its margins left out. So 2021 is unread for this rule.
After this read it is **spent for the busy-hour RSI-down put**, plain and gated, and for anything designed from its trade list.

## Reading (fixed now)
Past figure: 335 puts, +5.87% a trade, spread 50.4 (seen days; label candidate, and the kept-back slice of 20 Nov 2025 - 19 Feb 2026 read
CONTRADICTS at -23.65% on 18 puts). About 30 puts are expected on the quote days.
- **Plain put**, mean return of puts with an entry, noise width 50.4 / sqrt(n):
  TOO FEW under 6; IN LINE above zero; AGAINST, INSIDE THE NOISE at or below zero but above the floor; CONTRADICTS at or below the floor
  = +5.87 - 2 x 50.4 / sqrt(n) (about -12.5% at n = 30).
- **Below the 200-day average:** TOO FEW under 10 puts; HOLDS mean above zero; FAILS otherwise.
- Shown beside: above-the-average puts, winners, median, US$ a contract, the same hours in shares, by month and clock time, every trade.

## Expectation, written first
2021 rose almost all year above its 200-day average. So: **plain put at or below zero** (AGAINST or CONTRADICTS) and **below-200-day TOO FEW**.
A plain put that pays in 2021 would go against the trend explanation; that is the outcome that can surprise.

## What follows
- No rule is changed by this read. The candidate keeps recording forward.
- Plain put not above zero on both unseen reads (this and the slice): I report the put as **not passing the owner's bar**, and name the next
  down-side idea in the same report; it does not join Model V1 on the forward book alone.
- Plain put IN LINE: the two unseen reads disagree; said as such, no label raised.
- The gated put: TOO FEW settles nothing; HOLDS / FAILS reported with its count.
