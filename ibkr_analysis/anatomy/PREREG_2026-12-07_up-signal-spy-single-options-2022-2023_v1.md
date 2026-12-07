# PREREG 7 Dec 2026: the card's up signal as a single SPY same-day call, 2022-2023 (the size a $5,000 account can hold)

Owner, 7 Dec 2026: "go test the spy version no call spread just single options i hought that was what we do". Single bought options only; no spread is
tested or carried forward. Written and committed before any number. Free. Own files only; no Model V1 part and no reviewed script is edited.
**No reserved year is a step of this plan or of what follows it.** The 2021 files in the same folder are never opened.

Why: on SPX quotes the up signal's single calls made +20% (ATM) and +10% (0.65% in the money) a trade over 2022-25, most of it in 2022 and 2023. One
SPX in-the-money call costs about $3,600: too large for a $5,000 account. The same trade in SPY costs a few hundred dollars. SPY options settle in
shares, so the call must be sold before the close. The question: does the SPY version keep what the SPX version shows?

**Seen-data label:** the share outcome of every trade here is seen, and on the days that also have SPX quotes the SPX option outcome is seen. The SPY
option prices are new. This is an instrument check on the two best years, not new evidence for the signal, and it says nothing about 2024-25 (no SPY
same-day quotes on file for those years outside the reserved period).

## What is run (`sfy_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** the FROZEN follow-through trades (`sft_train2_v1.trades()` on its build span, unchanged) dated 10 Jan 2022 - 29 Dec 2023 that have an SPY
  same-day quote file (`~/mm/in/opra_0dte`, 2022: Mon / Wed / Fri then daily; 2023: daily), half days left out. Card UP = calls (the verdict). Card
  DOWN = puts (shown only, kept apart). Self-check: every 2022-2023 card-UP trade of the reviewed SPX run is in the list with the same decision minute.
- **Options, strikes chosen at stamp t0:** ATM = the listed strike of the card's type nearest the put-call parity level with a valid quote at t0;
  in-the-money = the strike 2 inside it (about 0.45% in the money at these prices; the 0.65% of the SPX run would need a strike that is not always
  inside these range-limited files). A trade whose ATM strike is $1 or more from the level is counted and left out (range guard, as in the spread run).
- **Fills, as every earlier run:** buy at the first valid ask in stamps t0+1..t0+3; sell at the bid of the first row in stamps 955..958 (15:55-15:58;
  <= 0 or missing = $0); $1.30 a contract round trip; result in % of the price paid and in dollars a contract. A missing exit row is dropped from the
  main figure and costed at $0 in a second figure; the harsher label is the verdict.
- Shown: n, mean, t, winners %, median, dollars a contract, median price paid, entry spread in %; by year; by entry time; the put at the same strike on
  the same trades (direction); the result in SPY cents; and, on the trades that also have an SPX figure, SPY minus SPX trade by trade (ATM against
  ATM; in-the-money against in-the-money, noting the SPX one is deeper).
- No "without the best N" figure.

## Reading, fixed now (card UP, each of the two calls)
- **HOLDS:** mean > 0 with t >= 1.5. **SAME SIGN:** mean > 0. **DOES NOT HOLD:** mean <= 0.
- **The SPY version KEEPS the SPX result** if the call HOLDS and its mean on the common trades is no more than 5 points below the SPX call's.
- Power, said first: about 100-140 up trades; one call's result has a standard deviation of 70-130 points, so the standard error is about 7 (in the
  money) to 11 (ATM) points. A true +15% in-the-money result reaches t 1.5 about three times in four.

## Expected, written first
- SPY in 2022-23 trades in cents with a tight quote; the commission is a larger share ($1.30 on about $250-300). The 15:55 sale costs about what it
  cost on SPX. In-the-money call: +13% to +20% (SPX 2022-23: about +20%), HOLDS 65%. ATM call: +22% to +38% (SPX: +30% / +41%), HOLDS 60%.
- SPY minus SPX on the common trades: between -4 and +2 points for the ATM call. KEEPS: 60%.
- The puts on down days: about -10% to 0, as before.
- If it comes out clearly below SPX, the likely cause is the sale at 15:55 (an SPX call can be left to settle; an SPY call cannot).

## What follows (no reserved year anywhere)
- KEEPS: the SPY single call (the better of the two by this run is NOT chosen here; both go) is the form recorded on new days in real prices.
- Does not keep: the result says where the SPY version lost against SPX (entry spread, exit, commission), and the small-account instrument question
  goes to XSP (cash-settled, one tenth of SPX; no quotes on file, so it would start on new days only).
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfy_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found nothing that changes a conclusion: only the 2022-01-10..2023-12-29 quote files can be opened (in the parent and in every worker;
no 2019-2020 or 2021 file); the trade list is the reviewed SPX run's call with the same frozen rule; strikes, range guard, fills, labels and the
KEEPS rule match the plan; no decision minute is late enough for the entry stamps to reach the exit stamps (the last is 15:40).
Changes before any number:
1. The result in SPY cents is after the 9-cent cost, as in the earlier runs (it was before cost), and is taken on the trades that have an ATM figure.
2. The reviewed SPX run's reproduction check (frozen trade count and mean against the filed share result) is repeated here. Said here: the
   self-check against the SPX run means that every 2022-2023 card-UP trade of that run is a frozen trade here with the same decision minute; such a
   trade is priced only if its day also has an SPY same-day file (before mid-November 2022 SPY had no Tuesday or Thursday expiry).
3. The gap to SPX is also computed on the figure that costs a missing exit at $0; KEEPS uses the lower of the two gaps. Both labels are stored.
4. The depth of the SPX in-the-money call on the common trades is shown beside SPY's.
