# PREREG 2026-11-29: MB1.1 - one reversal rule, tested once on 2025-26, then priced with real SPX options (v1)

Filed 2026-11-29 ~17:00 AEST, before the rule's 2025-26 trades were computed. Owner: "sure". This is a NEW, separate test: under MB1's own
registered Holm rule nothing passed, so MB1's verdict stays "no pass". MB1.1 fixes ONE rule now, chosen from MB1's FIND + CONFIRM results
only (the top CONFIRM row of `colab_kit/method_bot_mb1/results/mb1_find_confirm.csv`).

## The rule (fixed)
- Setup: reversal (long; short is the mirror).
- At least 3 of 15m / 1h / 4h / D at or below the lower band (position <= -1.0); NEW0 not used.
- The 1m close is above its middle line and was below it within the last 3 bars.
- Solid up candle: body / range >= 0.5 and body >= 1.0 x the median body of the 20 before.
- Lower lows stopped over 5 bars.
- No support-level filter, no chase filter.
- Gap filter: no entry before 10:30 on a day that gapped > 1.0%. No entry when all 4 higher frames are stretched the other way.
- Exit: E2-60. Entries 10:00-15:00, first minute of each signal run.
- Known before the test: 2017-21 +0.071% a trade (272 trades); 2022-24 +0.074% (135 trades).

## TEST = 2025-01-02 .. 2026-11-25 (opened once; parts of it were opened by earlier, unrelated SPY tests)
- **SPY pass:** mean move > 0, day-clustered t >= 1.65, above random timing in >= 95% of 2,000 draws (same days, same sides, random minutes
  10:00-15:00, same exit).
- **Money (the trades with SPX quotes on train2, `~/mm/gex/friend_spx`, 2025-01 .. 2026-10):**
  - buy the same-day SPXW ATM call (long) or put (short) at the ask in minute t+1; ATM from put-call parity;
  - sell at the bid of the latest quote at or before the exit minute; NaN bid = $0;
  - report the mean and median option return, the share of winners, and the total on a fixed $100 per trade.
- **Verdict:** "worth trading" only if the SPY pass holds AND the mean option return is > 0. If the SPY test fails, it is reported and the
  money check is shown for information only.

## RESULT (2026-11-29 ~17:15 AEST; colab_kit/method_bot_mb1/mb1_1_test_v1.py, mb1_1_price_spx_v1.py, mb1_1_priced.csv)
- Check: the laptop code reproduces the A100 run exactly: 2017-21 272 trades +0.0713%; 2022-24 135 trades +0.0741%.
- **TEST 2025-26: SPY FAIL.**
  - 96 trades on 32 days (65 long / 31 short); mean -0.023%, 40% right, day-clustered t -0.39.
  - Above random timing in 88.1% of draws (random mean -0.061%), short of the 95% bar.
- Options (information only, because the SPY test failed): 73 of 96 trades priced.
  - mean +5.2% but median -15.7%, 40% winners; $100 a trade gives +$380 in total;
  - calls +19.2%, puts -13.8%;
  - the mean comes from a few large 0DTE winners and is not a pass.
- **Verdict: not worth trading.** The reversal setup's small edge in 2017-24 did not carry into 2025-26. MB1 and MB1.1 are closed.
