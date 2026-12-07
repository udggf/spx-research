# PREREG 7 Dec 2026: the card's up signal. Is the same-day call cheap or dear at entry, and does an in-the-money call carry it?

Owner, 7 Dec 2026: "we'll do those but do not open the years up ... never test on the 2021 unless we're 100% certain." Written and committed before any
number. Free. Own files only; no Model V1 part and no reviewed script is edited. **No reserved year is a step of this plan or of what follows it.**

Why: the frozen follow-through trade's UP side has the same direction edge on both open periods (the call beats the put at the same strike by 45
points on SPY 2019-20 and 43 on SPX 2022-25; +77 / +80 SPY cents a trade). The at-the-money same-day call made +20.1% on SPX 2022-25 and -5.4% on SPY
2019-20; inside 2022-25 it went +30 / +41 / +8 / +1 by year. What moves is the pair (call + put): -25.7% on up days in 2019-20; -3 / +2 / +23 / -16 by
year on SPX. So the lead's open question is the price of the option against the move that follows, and whether that can be known at entry.

**Seen-data label:** the ATM outcomes of every trade here are already known. This is a design step on seen days. Its judge is the forward tally
(free, new days). It is not a pass / fail of the lead.

## What is run (`sfi_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** card UP only (calls), FROZEN, from the two reviewed runs: SPX quote days May 2022 - 19 Nov 2025 (203 trades) and SPY same-day quote days
  2019 - 22 Dec 2020 (71 trades). Same strike, entry (first valid ask in stamps t0+1..t0+3), exit (15:55-15:58 bid) and costs as those runs. Self-check:
  the ATM call figures of `sfo_trades_v1.csv` / `sfc_trades_v1.csv` are reproduced trade by trade (asserted).
- **Measure, known at the decision minute t0 (nothing later is used):**
  - implied move = (call mid + put mid at the ATM strike at stamp t0) / level, in %: what the market charges for the move from now to the close.
  - usual move = the mean absolute SPY move from minute t0 to 15:55 over the previous 20 sessions, in % (SPY 1-minute bars; days before the trade day
    only). Fewer than 15 of the 20 sessions available: the trade has no measure and is counted.
  - **Q = implied move / usual move.** Under 1 = the pair costs less than the usual move (cheap); over 1 = dear.
- **Split, fixed now:** three groups by Q with cut points 1.00 and 1.25 (CHEAP under 1.00; MIDDLE 1.00-1.25; DEAR over 1.25), the same in both periods.
  Also shown: thirds of Q within each period (so each group has trades whatever the level of Q), and the rank correlation of Q with the call's result.
- **ITM arm:** a call about 0.65% in the money on the same trades. SPY: the strike 2 below the ATM strike (always inside these range-limited files:
  the ATM strike is never below the day's floor(low), and the files reach floor(low) - 2). SPX: the listed strike nearest level x 0.9935 with a valid
  quote at t0. Same entry and exit stamps and costs. No other arm.
- Shown for each cell: n, mean % of price paid, t, winners %, median; the PAIR and the put on the same trades; the result in SPY cents; by year.
- No "without the best N" figure.

## Reading, fixed now
- **Cheap / dear measure is SUPPORTED** if, in BOTH periods, the lowest third of Q has a higher mean call result than the highest third AND the rank
  correlation of Q with the call's result is negative. It is **USABLE** if also the fixed CHEAP + MIDDLE group (Q under 1.25) has mean > 0 in both
  periods with at least 20 trades in each. Otherwise NOT SUPPORTED.
- **ITM call:** per period HOLDS (mean > 0, t >= 1.5) / SAME SIGN (mean > 0) / DOES NOT HOLD (mean <= 0). "CARRIES IT" = mean > 0 in both periods.
- Power, said first: 71 trades in 2019-20 means about 24 a third; a third's mean has a standard error near 30 points. The measure can only be
  supported or not; it cannot be proved here.

## Expected, written first
- Q: mostly over 1 in 2019-20 (median about 1.3-1.5), nearer 1 in 2022-23, higher again in 2025. Share of trades under 1.25: about 25% in 2019-20, 55%
  in 2022-25.
- Lowest third beats highest third: 2022-25 yes (2 in 3), 2019-20 yes (55%). Both, with negative rank correlation in both: about 35%. USABLE: about 20%.
  The 20-day usual move is a noisy yardstick, and the day's own move is mostly unpredictable; the era difference may be all it can see.
- ITM call: SPX about +10% to +13% (the 0.5% arm made +12.6%, t 2.2): HOLDS 60%. SPY 2019-20 about 0% to +8%: the share gain is about 34 cents
  of SPY a trade against a time value of 15-25 cents and a spread of about 5: SAME SIGN 50%, DOES NOT HOLD 40%, HOLDS 10%. CARRIES IT: about 55%.

## What follows (no reserved year anywhere)
- SUPPORTED / USABLE or CARRIES IT: the form (ATM call when not dear; or the ITM call) is written down and goes to a forward tally on new days,
  beside the plain ATM call, in real option prices. If the owner wants an earlier-years check, the votes are rebuilt for 2017-2018 first (plan).
- NOT SUPPORTED and the ITM call fails in 2019-20: the up signal stays a direction edge without an option form that pays in dear markets; the forward
  tally of the plain ATM call still runs (the present market is the one that matters), and the next step on the lead is named in the result.
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfi_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found no fault that changes a conclusion: Q uses only what is known at t0 (the trade day's afternoon cannot reach it); the SPY in-the-money
strike is always inside the range-limited files; the ATM call of the two earlier runs is rebuilt identically; no reserved row can arrive.
Changes before any number:
1. **The implied move is read at the level, not at the strike.** The pair is quoted at the nearest listed strike, up to $0.50 from the level on SPY
   ($1 strikes) and far closer in relative terms on SPX; a pair off the level costs more, which would have tilted Q upward on SPY (3-12%) and made the
   fixed cut points 1.00 / 1.25 unequal between the periods. The pair's price is now converted to its at-the-level value with the normal model
   (price = sigma x g(offset / sigma), g(d) = 2 phi(d) + d (2 Phi(d) - 1); implied move = sigma x g(0)). Q uses this; the uncorrected Q is shown beside it.
2. An in-the-money leg with no exit row is costed at $0 in a second figure (ITM_at0); missing entry and missing exit are counted apart.
3. Counted and shown: frozen UP trades left out because they had no ATM result; "no implied move" and "no usual move" apart. The trade counts of the
   reviewed runs (203 and 71) are asserted.
4. The yearly share of trades under 1.25 uses trades with a measure only.
Said here: the measure needs a two-sided quote (bid above 0) on the call and the put at the ATM strike at t0; the PUT is priced at the call's strike,
so its count can differ from the PAIR's by a few.

## RESULT (7 Dec 2026): the cheap / dear measure is NOT SUPPORTED, and it shows my "options were dear in 2019-20" reading was wrong. The in-the-money call is +10% on SPX and nothing in 2019-20.
Script at the amendment 1 commit (`bfe9a6f`, md5 87ba2ef7...), run once (`sfi_result_v1.json`, md5 57cd3e88..., read-only on train2; `sfi_trades_v1.csv`).
203 SPX and 71 SPY trades, every ATM call rebuilt identically (asserted); every trade has a measure and an in-the-money leg with entry and exit.
Seen days: a design step. % of the price paid.

**Cheap / dear measure Q (implied move / usual move from that minute over the last 20 sessions): NOT SUPPORTED.**
- SPX 2022-25: rank correlation of Q with the call's result +0.01 (not negative). Thirds of Q: low +39.6% (t 2.2), middle -8.1%, high +28.4%: a U,
  not a slope. Fixed groups: under 1.00 +23.5% (107); 1.00-1.25 -12.6% (50); over 1.25 +47.7% (46, t 2.0).
- SPY 2019-20: rank correlation -0.10 (p 0.40). Thirds: low +18.4%, middle -17.4%, high -17.7%. Under 1.00 +6.1% (32); under 1.25 -0.3% (46).
- The lowest third beats the highest in both periods, but the rank correlation is not negative on SPX, so the written rule fails.
- **What the measure did show:** Q is about the same in the two periods (median 0.98 on SPX, 1.06 on SPY; implied move 0.47% against 0.50%, usual
  move 0.47% against 0.45%). So in 2019-20 the market did NOT charge more for the rest of the day, relative to recent days, than in 2022-25. Yet the
  pair lost 22-29% in EVERY Q group in 2019-20 (even the cheapest: -21.9%), and about nothing on SPX. The difference is the move that followed an up
  signal: about as large as usual in 2022-23, about a quarter smaller than usual in 2019-20. Up days then were slow climbs: good for shares (+77 cents,
  56% winners, median +69), bad for an option that needs a large move. **"Options were dear" was the wrong words; "the days after an up signal were
  quiet" is what the data says.** That cannot be read from the option's price at entry.

**In-the-money call (about 0.65% in the money, same trades):**
- SPX 2022-25: **+10.4% a trade (t 2.04), 56% winners, median +15%**, +$360 a contract on a median $3,580. HOLDS. By year +21.8 / +18.8 / -6.1 / +5.0.
- SPY 2019-20: **+1.9% (t 0.28), 51% winners; -$5 a contract.** SAME SIGN by the letter; in substance nothing. 2019 +3.1%, 2020 +0.5%.
- "CARRIES IT" (mean above 0 in both) is true by the written rule and I do not count it as support: +1.9% with a negative dollar mean is zero.
  The share gain there (about 34 cents of SPY a trade) was eaten by the call's time value and spread.

**Against what was written first:** Q "mostly over 1 in 2019-20, median 1.3-1.5": wrong (1.06). Share under 1.25 "25% / 55%": came 65% / 77%. "Both
periods with negative rank correlation, about 35%": did not come. ITM on SPX "+10 to +13%, HOLDS 60%": came +10.4%, HOLDS. ITM on SPY "0 to +8%, SAME
SIGN 50%": came +1.9%, SAME SIGN.

**Where the lead stands, plainly:**
- The up signal has direction on both open periods: the call beats the put by 43-45 points, shares +77 / +80 cents a trade, 56-62% of trades up.
- As an option that needs SIZE (ATM call) it paid in 2022 and 2023 only (+30%, +41%); 2019 -8%, 2020 -2%, 2024 +8%, 2025 +1%.
- No measure known at entry tells the big-move days from the slow ones (this test; ATR / ADX on 3 Dec; the early-out today).

**What follows (no reserved year):**
- **Next test, named now: an instrument that is paid for direction, not size: a call spread** (buy the in-the-money call, sell a call a little above
  the price, same expiry, held to 15:55). It wins when the day closes up even by a little, which is what the up signal delivers 56-62% of the time, and
  the sold call offsets the time value the bought call pays. Both legs are inside the 2019-20 files (the sold strike is never above ceil(high) + 2), so
  no range leak. Both open periods, real quotes on both legs, plan and review first. To say to the owner first: a spread has a sold leg; it is fully
  covered by the bought leg (no margin call, loss limited to the price paid), but it is not "buy one option", and his account must allow spreads.
- The forward tally of the plain ATM call and the ITM call on new days runs beside it (free).
- Model V1 does not change on this file.
