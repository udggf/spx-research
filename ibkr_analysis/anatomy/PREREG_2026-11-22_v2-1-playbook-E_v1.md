# v2.1 Playbook E (late-day fade, held overnight), tested ALONE (written 22 Nov 2026 BEFORE running; owner "Go ahead with Step 2: Playbook E only")
Same clean format as Playbook B (PREREG_2026-11-22_v2-1-playbook-B_v1.md). B is parked as understood.
Both holdouts (2024-25 lockbox, 2025-26 Massive) stay SEALED.

## Honesty, written before running
- "Rule-A DOWN" is in the L1 menu because the funnel's Layer 9 breakdown showed E working in downtrends in 2020-23. A setting suggested
  by 2020-23 cannot be confirmed on 2020-23.
- E's base signal itself was first seen in v2 structural (T12) on 2016-23.
- So 2020-23 is a COMPARISON period only; the lockbox (then the Massive holdout), on the owner's approval, is the decisive test.
- Trials: 12 (3 x 2 x 2). Strict ledger N = 428,534 (through Playbook B) + 12 = 428,546.

## Data (cut at 2023-12-31 at load)
- SPY 1-minute panel (Layer 0, full days only) for the signal.
- SPY daily ACTUAL prices (ext\spy_daily.csv) for the fills.
- Real SSGA dividends 2015-23; VIX daily close.

## Base rule (L4)
- Signal: on a full trading day, r = SPY 15:59 close / 15:50 close - 1. Fires when |r| > 1.5 x the standard deviation of that same
  15:50 -> 15:59 move over the previous 60 trading days.
- Trade: FADE it.
  - r > 0: sell short at the official 16:00 close (market-on-close), buy back at the next trading day's official open (market-on-open).
  - r < 0: buy at the close, sell at the next open.
- Prices: the actual daily close and next open (ext\spy_daily.csv), no adjustment.
- Dividends: if the next day is an ex-date, a long receives the dividend and a SHORT PAYS it (separate column).
- Costs: commission $0.009 a share round trip; auction legs, no slippage. Shorts pay borrow at 0.30% a year per CALENDAR night held
  (a Friday short held to Monday = 3 nights).

## Layers, each OFF / ON. All inputs are known at 15:59 on the signal day.
- **L1 regime:** {OFF, calm, Rule-A DOWN} (plateau order OFF, calm, DOWN).
  - calm = VIX(prior close) < 35 and < its EWMA(0.95) (prior close).
  - Rule-A DOWN = frozen Layer 1 daily (N = 3) lower highs AND lower lows. Uses the state at the PRIOR day's close: day t's pivots are
    not final at 15:59.
- **L2 location:** the 15:59 price is in the top 10% (for an up-move fade) / bottom 10% (down-move fade) of the day's 09:30-15:59 range.
- **L3 participation:** the 15:50-15:58 bars' volume >= 1.0x its median over the previous 20 days.

## Choice (2016-19 only)
- Over the 12 configurations: the highest PLATEAU score, i.e. the median design EXCESS t of the configuration and its one-step
  neighbours.
- Configurations need >= 20 design trades; the pick needs its own t > 0 and score > 0.
- There is no stop and no exit choice (the exit is the next open).

## Units, never mixed
- **Unit (100% of a $100k account per trade, no rails):**
  - raw = side x (next open - close) / close, plus the dividend received (long) or minus the dividend paid (short), minus costs and
    borrow;
  - excess = raw - side x SPY's trailing 252-day average OVERNIGHT total return (close -> next open, nights ending on or before the
    signal day: causal).
- **Account ($100k, FIXED rails as B):**
  - size min(1, 10% / 36-day EWMA vol), whole shares;
  - risk check 2 x ATR14 <= 6%; no entry on a day the account is down >= 2%; 15% / 10% drawdown size cut;
  - marked at actual closes; short dividends and borrow as cash.
- Beside SPY buy-and-hold with dividends: CAGR, Sharpe, max drawdown, $ P&L for 2016-19, 2020-23, 2016-23.

## Report order and outputs
1. Pure BASE.
2. Base + L1 (calm), Base + L1 (Rule-A DOWN), Base + L2, Base + L3, each alone against the base.
3. The combined configurations, and the 2016-19 pick.
4. The account view.

Outputs:
- First 10 trades printed (base, unit; pick, account).
- Blotters playbook_E_blotter_unit_v1.csv / playbook_E_blotter_account_v1.csv.
- Reported checks:
  - 2020-23 bar: >= 20 trades, mean excess > 0, >= 3 of 4 years up, one-sided p <= 0.05;
  - random-entry benchmark: 8,000 runs, random full days in the same year, same side;
  - bootstrap of daily account returns: P(total < 0);
  - PSR / DSR (N = 12 and strict); PBO over the 12;
  - look-ahead check: data cut at 2020-12-31 -> identical entries up to 2020-12-23 for all 12 rows, identical pick.
- Then STOP for the owner.
