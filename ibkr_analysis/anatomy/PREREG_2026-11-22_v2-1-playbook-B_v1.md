# v2.1 Playbook B (Connors dip-buy), fixed and re-tested ALONE (written 22 Nov 2026 BEFORE running; owner "Approved - Step 1, B only")
Why: the owner's audit found 5 bugs in funnel_v2_v1.py. B was never fairly tested:
- L1 hard-coded on, with a "VIX < its EWMA" rule that removes exactly the selloff days a dip-buyer needs;
- excess against the realised full-calendar-year drift;
- the ML label leak.
This file covers B only. Playbook E comes after the owner has inspected B. Playbook A is BLOCKED on bid / ask quotes. C waits.

## Honesty, written before running
- "Rule-A UP" is in the menu because the funnel's Layer 9 breakdown showed B working in uptrends in 2020-23. A setting suggested by
  2020-23 cannot be confirmed on 2020-23.
- So for B, 2020-23 is a COMPARISON period only. The decisive test is the 2024-25 lockbox, then the Massive holdout, each opened
  once, only on the owner's explicit approval. Both stay sealed here.
- Trial ledger: B adds 104 trials. Strict N for DSR = v1 428,291 + v2 structural 29 + v2 funnel 110 + this 104 = 428,534.

## Data (all cut at 2023-12-31; nothing later is used)
- SPY daily, actual (unadjusted) prices: ext\spy_daily.csv.
- Dividends: real SSGA amounts 2015-2023 (market_data\hf_gemini\batch3\spy_dividends_2015_2023_v1.csv, same source as the old file,
  2018-23 identical).
- VIX daily close.

## Prices and signals
- Signals use a FORWARD dividend-adjusted series (each day's prices scaled by tr_t / C_t, with tr_t = tr_{t-1} x (C_t + D_t) / C_{t-1}).
  Only dividends paid by that day are used, so nothing changes in hindsight, and ex-dividend drops do not fire false RSI dips.
- The blotter shows ACTUAL prices. Dividends received are a separate column: paid if the position is held at the close before an
  ex-date.
- Note for eye checks: an actual-price chart can differ slightly from the adjusted series right around ex-dates.

## Rules
- **Base (L4):** cumulative RSI(2) over 2 days < 35 and close > SMA200 -> buy at the close (market-on-close). Exit at the first close
  > SMA5 (market-on-close). One position at a time.
- **L1 regime:** {OFF, VIX(prior close) < 35, Rule-A UP}.
  - Rule-A UP = frozen Layer 1 daily, N = 3: the last two confirmed swing highs AND lows are both higher, known at the signal close.
  - Plateau order: OFF, VIX < 35, UP.
- **L2 location:** {OFF, 0.5, 1.0, 2.0} ATR(14) above an active support at or below the close. Supports:
  - the last confirmed daily swing low;
  - the prior-day low;
  - the prior-week low;
  - SMA200.
- **L3 participation:** relative volume (day's volume / median of the previous 20 days) {OFF, >= 0.8, >= 1.0, >= 1.25} x Corwin-Schultz
  20-day spread {OFF, < its 2016-19 median}.
- **Stop:** {none, 3, 2, 1} ATR(14) below the signal-day low.
  - Checked on each day's low; filled at the stop, or at the open if it gaps through.
  - Plus $0.01 a share slippage.
- **Exit:** {first close > SMA5; AFML OU rule}.
  - The OU rule is x = log(close / SMA5), with phi and sigma fitted by OLS on 2016-19.
  - Profit / stop levels chosen on 10,000 SYNTHETIC paths that start from the median x at BASE design entries; 20 days at most.
- **Costs:** $0.009 a share commission per round trip, plus $0.01 a share for a market-order leg (stops). Market-on-close legs pay
  commission only.

## Choice (2016-19 only; nothing is chosen from 2020-23)
1. **Step 1 (96 trials):** L1 x L2 x L3. The pick is the highest plateau score: the median design excess t of the configuration and its
   one-step neighbours along each dimension. Configurations need >= 20 design trades; the pick needs its own t > 0 and score > 0.
2. **Step 2 (8 trials):** stop x exit with step 1's pick fixed, same plateau rule.

## Units, never mixed
- **Unit rows (100% of a $100k account per trade, no rails):**
  - raw_ret = (exit + dividends - entry - costs) / entry;
  - exc_ret = raw_ret - holding days x SPY's trailing 252-day average daily total return, known at entry (causal).
- **Account rows ($100k, the FIXED rails):**
  - size = min(1, 10% / 36-day EWMA annual vol) of equity, in whole shares;
  - skip a trade whose risk exceeds 6% of equity (stop distance, or 2 x ATR14 with no stop);
  - no entry on a day the account is down >= 2%;
  - at a >= 15% drawdown new sizes x 0.5 until the drawdown is <= 10%;
  - marked to market daily at actual closes, dividends as cash.
  - Reported: CAGR, Sharpe, max drawdown and $ P&L for 2016-19, 2020-23 and 2016-23, beside SPY buy-and-hold with dividends.

## Report order
1. Pure base.
2. Each layer alone against the base: Base + L1 (each option), Base + L2 (each band), Base + L3 (each volume level; spread filter).
3. The best combined L1-L3 (step 1).
4. The full stack (step 2).
5. Then the account.

## Reported checks (comparison only)
- 2020-23: >= 20 trades, mean excess > 0, >= 3 of 4 years up, one-sided p <= 0.05.
- Random-entry benchmark (8,000 runs, same year and hold length): >= 90%.
- Bootstrap of daily account returns: P(total < 0) < 5%.
- PSR / DSR (N = 104 and strict).
- PBO over the 96 step-1 configurations.
- Look-ahead check: rebuild on data cut at 2020-12-31; all 104 rows must give identical entries up to 2020-12-23, and identical choices.

## Outputs
- Blotters, columns: entry_date, exit_date, side, entry_px, exit_px, dividend, vix_prev, ruleA_state, raw_ret, exc_ret, exit_reason,
  size, equity_after, plus rule-check columns.
  - playbook_B_blotter_unit_v1.csv: the comparison rows;
  - playbook_B_blotter_account_v1.csv: base and full stack.
- The first 10 trades printed for the base (unit) and for the full stack (account).
- Then STOP for the owner's inspection.
