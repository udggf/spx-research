# Hourly card, step 4: votes from outside SPY's own chart (written 7 Dec 2026 ~23:10 AEST = 13:10 UTC, before any number)

Owner, 7 Dec 2026: "APPROVED" (the four steps for the hourly card), then "Do that whej i sleep" (step 4: a bigger edge per trade).
The frozen forward paper record (`PREREG_2026-12-07_hourly-card-forward-paper_v1.md`) is NOT touched by this test, whatever it shows.

## Why
The hourly card's nine votes all read SPY's own bars. The earlier hourly screen of 58 SPY-chart measures found nothing new (197 tried, 0 pass). The
open idea is information SPY's chart does not hold: which part of the market led over the last hour (growth, small caps, the biggest stocks, chips),
credit and bonds, and whether volatility moved more or less than SPY's move explains.

## Data
- Decision rows, outcomes and the frozen card: exactly as addition 7 (`svs8_train2_v1.load`): decisions 10:35, 11:35, 12:35, 13:35, 14:35 NY, in at
  the close of minute t+1, out at the close of t+61, in cents per $680 of SPY; "excess" = that move minus the period's average for the same slot.
- Periods: build 10 Jan 2022 - 19 Nov 2025, check 2 Jan 2019 - 22 Dec 2020. 2017-18 is NOT in this test: no minute bars of the other symbols exist
  before Nov 2018. Calendar 2021 and everything from 20 Nov 2025 stay closed (`holdout_2021.refuse` on every bar read).
- Other symbols: moomoo 1-minute bars on train2 (`~/mm/in/moomoo/1m/<symbol>`), only the days that have decision rows. A price "at t" is the close
  of the bar ending at t; a missing minute takes the last close within 5 minutes, otherwise the row has no value for that measure.

## The nine measures (all known at the decision minute t)
1. QQQ minus SPY, last hour: QQQ(t)/QQQ(t-60) - SPY(t)/SPY(t-60).
2. IWM minus SPY, last hour.
3. QQQ minus SPY, since the open (the 09:30 open).
4. IWM minus SPY, since the open.
5. The seven biggest stocks (AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA: mean) minus SPY, last hour.
6. SMH (chips) minus SPY, last hour.
7. HYG (credit), last hour.
8. TLT (long bonds), last hour.
9. UVXY surprise, last hour: UVXY's last-hour move minus b x SPY's last-hour move, b = the straight-line slope on the build period (a fitted
   number, said here; VXX is not used because its file has a gap in early 2019).

## Step 1: the screen (same rule as the hourly screen of addition 7)
Each measure in two states (HIGH = above the upper-third cut, LOW = below the lower-third cut; cuts from the build period) and two forms ("is" =
in the state now; "turns" = in the state now and not at the previous hourly decision of the same day): 36 tries. A try needs 40 rows in each period.
Score = pooled mean excess over its noise with the day as the unit (`svs8_train2_v1.score`).
- **PASS:** same sign in both periods and score 3.3 or more in size. **LEAN:** same sign and 2.5 or more (a lead only, nothing is built on it).
- With 36 tries, about 0.04 false PASS and about 0.4 false LEAN are expected by chance.

## Step 2: the card with the new votes (only if step 1 has a PASS)
Each PASS becomes a vote, up if its score is positive and down if negative, weight = its score rounded to 0.1 (as the nine votes were weighted).
Card v2 = the frozen card's net points plus the new votes. Read at the 3-point bar (and shown at 4), build and check, shares, 9 cents cost.
- **BIGGER EDGE:** in both periods the mean after cost per trade is at least 2 cents higher than the frozen card's and the money a year is not lower.
- Otherwise **VOTE PASSES, CARD NOT BETTER**. No PASS in step 1: **NO NEW VOTE**.
The weights are chosen on the same days the card is read on (fitted, as the nine votes were); new days are the judge.

## Beside the verdict (description only)
The frozen card's own 3-point trades split by each measure's thirds (count and mean after cost, each period), so a failure can be explained by where
the trades won and lost, and every one of the 36 tries is stored with its mean and count per period.

## Parity
The script must reproduce the filed card of addition 7 at the 3-point bar (trade counts of `svs8_result_v1.json`, build and check) before it reads
anything new; otherwise it stops.

## One run
`hov_train2_v1.py` on train2, result `hov_result_v1.json` (read-only, the script refuses to run twice). Nothing is retuned after the result.

## Expected (written before the run)
Any PASS 12%; BIGGER EDGE 6%. One-hour lead-lag between the big index funds is the most watched relation in the market, so the likely result is
nothing; the test is cheap and closes the family cleanly either way.

## Goal case and what follows
- The hourly call paid about +1.4% a trade on past data (about $300 a contract a year): too thin to matter alone. A vote from outside the chart that
  raises the mean per trade is the only way this card becomes worth sizing; it cannot reach $50k alone.
- A PASS with BIGGER EDGE: card v2 is priced as a real SPY call on the filed quotes (the addition 8 method) in its own addition, and runs forward
  beside the frozen record only on the owner's word.
- No PASS: the next test is the option market's own hour (the change of the same-day at-the-money implied move over the last hour, from the SPY
  same-day quotes on file), rule written first.

## RESULT (7 Dec 2026 ~23:15 AEST, one run, `hov_result_v1.json`): NO NEW VOTE

Parity held (3-point trades 301 build / 186 check, as filed). Every measure had a value on 100% of rows. 36 tries, **0 PASS, 1 LEAN**.
- The one LEAN: the seven biggest stocks newly outrunning SPY over the last hour ("turns HIGH"): SPY's next hour +18.7 / +26.6 cents above average
  (784 / 374 rows), score +2.78, under the 3.3 bar. Its relatives point the same way but weaker: "is HIGH" +2.09 (+11.7 / +8.1), "is LOW" -1.69
  (-9.0 / -8.2). About 0.4 LEAN was expected by chance from 36 tries, so this is a lead, not a vote.
- Next strongest, none at the bar: QQQ newly lagging SPY -2.39 (-14.0 / -18.9); credit (HYG) up over the last hour +2.21 (+11.4 / +8.4).
- Nothing at all: small caps (IWM) either way, chips (SMH), long bonds (TLT), the volatility surprise (UVXY): scores under 1.6, most with
  opposite signs in the two periods.

**Why (mechanism).** The one-hour lead of one index fund over another is not carried into SPY's next hour: QQQ ahead of SPY is worth +9.8 / +5.3
cents, IWM ahead is slightly negative, and the two periods often disagree in sign. What repeats is narrower: leadership by the handful of biggest
stocks (and credit not falling) goes with a better next hour, by 10-25 cents against a typical one-hour move of several times that, so it is a tilt,
too small to be a vote at this sample. The frozen card's own 3-point trades show the same tilt (description, thin): biggest stocks leading +20.3
(107 trades) / +34.2 (64) after cost against lagging +2.4 (55) / -5.9 (41); HYG up +33.0 (128) in the build period but +12.7 (69) against +15.9
(38) in the check period, so not repeated.

**What it means for the card.** No vote is added; the frozen forward record is unchanged. The biggest-stocks lead stays written here as a lead: it
cannot be checked on older open years (no minute bars of those stocks before Nov 2018), so only new days could confirm it.

**Next (as written above):** the option market's own hour, rule written first.
