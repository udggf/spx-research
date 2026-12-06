# PREREG 6 Dec 2026: setup 1 (three lower closes, then a gap-down open) on reserved 2021, the one read

Owner, 6 Dec 2026, asked directly: "Yes, use 2021 on setup 1". This spends the 2021 reserved read (holdout_2021.py, rule of 2 Dec). Written and committed before the read.

## Setup 1, frozen exactly as found (`rss_train2_v1.py` conditions S5 + C7, UP)
- At the close of day t: S5 = close(t) < close(t-1) < close(t-2) < close(t-3); C7 = open(t) <= close(t-1) x (1 - 0.5 x sd), sd = standard deviation of the 20 daily
  returns before t. Day eligible only when every input of the original search exists (same code, same eligibility).
- Outcome UP hit: the price reaches close(t) + 0.5 x ATR20 before close(t) - 0.5 x ATR20 within the next 2 sessions (open decides; both crossed in one bar = miss).
- Funds: SPY, QQQ, DIA, IWM, XLE, XLF, XLK, SMH, moomoo daily qfq; VIX from `~/mm/oos/VIX_History_ext.csv`.

## The read
- Decision days: 4 Jan - 31 Dec 2021 only. Feature warm-up uses bars from 1 Jul 2013; outcomes of the last 2021 decisions use sessions up to 7 Jan 2022 (inside the
  margin; read for those outcomes only). Nothing on or after 20 Nov 2025 is opened (asserted). `HOLDOUT_READ=1` is set for this script only.
- Run once. Its output is final whatever it shows; no change to the setup or the bar afterwards.

## Pass bar (fixed now)
- Pooled by date over the eight funds (each date = mean hit over the funds where it fired), 2021: rate >= the pooled 2021 base rate + 5 points, AND, if SPY has at
  least 3 cases, SPY's rate above SPY's 2021 base rate. Reported: cases per fund, dates, a date bootstrap 95% range, base rates.
- Small sample warning, written first: about 5-8 SPY cases and 40-60 fund-days are expected; 2021 was a steady rising year (high base rate for UP). A pass makes setup 1
  a candidate for option pricing and forward paper (not money); a fail closes it.

## Expected, written first
- About 58% against a base near 50%: a pass about one time in two.
