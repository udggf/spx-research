# Pre-registration: layer 2 (option trade) for the GEX signal (19 Nov 2026, before any option outcome is read)

Owner, 19 Nov 2026: "Write it up now ... all approved for layer 2 investigation". Layer 1 PASS:
`PREREG_2026-11-19_gex-layer1-volatility.md` (short dealer gamma at the open -> SPY moves more than VIX implied; +23-28%
overall, only ~+8% in 2022-2023).

**Question.** Do the morning 0DTE prices already charge for this? Two trades, one contract each, scored separately:
- **A. Short-gamma days: BUY the at-the-money 0DTE straddle at 10:00**, hold to the close.
- **B. Long-gamma days: SELL a $3-wing iron butterfly at 10:00** (short ATM call + put, long call K+3, long put K-3;
  defined risk, about $200-250 a contract), held to the close.

**Data.** 0DTE SPY option trade bars (`hf_0dte_2018..2023.parquet`, bar-start stamps, ET), SPY 1-minute bars; the days of
the GEX file that have a 0DTE expiry (before Nov 2022 mostly Mon/Wed/Fri). 2024 locked.

**Prices and costs (the calibrated model, `hf_calibrate.log`).** Entry at 10:00 uses bars labelled 09:55-09:59 (last
trade of each contract). K = SPY's 09:59 close rounded to the dollar. Buy at last trade + $0.01, sell at last trade - $0.01,
$0.65 a leg. A: exit at the close at intrinsic - $0.01 with one $0.65 fee when intrinsic >= $0.05, else worthless.
B: settle at the close, loss = min(3, |close - K|); when the body finishes in the money, $1.30 + $2.00 is charged for
closing it before the bell (no assignment). Days missing any leg's price are skipped (count reported).

**PASS for each trade, all five:**
1. mean $ per trade after costs > 0 with t >= 2 (week-clustered);
2. deflated Sharpe >= 0.95 (Bailey & Lopez de Prado; trials N = 2, per-trade returns, skew/kurtosis corrected);
3. mean > 0 in at least 4 of 5 consecutive windows with equal numbers of trades;
4. mean > 0 in both halves (2018-2020, 2021-2023);
5. mean > 0 in 2022-2023 (today's daily-expiry market).

Otherwise FAIL for that trade; no variants afterwards (no other times, wings, strikes or exits).

**Reported beside, not second chances:** the same trade on ALL days and on the OPPOSITE gamma days (does gamma add
anything?); $5 wings; worst day, worst losing run and largest drawdown at one contract against the owner's ~$1,000.

## Results (run 19 Nov 2026, `ml/gex_layer2.py`, `ml/gex_layer2.log`)

**VERDICT: both FAIL.** 1,021 days with prices (516 short-gamma); median straddle $205 a contract at 10:00.
- A, buy straddle on short-gamma days: -$9.29 a trade (t -1.0), deflated Sharpe 0.07; 2022-2023 -$15.34; win 42%;
  largest drawdown -$8,369 at one contract.
- B, sell $3 iron fly on long-gamma days: +$0.12 a trade (t +0.0), deflated Sharpe 0.31; 2022-2023 -$12.24.
Beside: the straddle loses on ALL days (-$15.98, t -2.9) and more on long-gamma days (-$22.82) than on short-gamma days
(-$9.29), so gamma does show up in the outcome, but the option prices plus costs already take more than it gives.
No variants.
