# Pre-registration: the owner's full rule with NEW0 (21 Nov 2026, before any result)

Owner pasted the NEW0 formula (moomoo / tdx syntax), 21 Nov 2026:
- RSVn = (CLOSE - LLV(LOW, n)) / (HHV(HIGH, n) - LLV(LOW, n)) x 100; tdx SMA(X, N, 1) = exponential average with weight 1/N.
- 短线 = SMA(SMA(RSV8, 3, 1), 3, 1); 中线 = SMA(RSV21, 5, 1); 长线 = SMA(RSV55, 5, 1).
- 看顶 = 中线 > 80; 看底 = 中线 < 20; 黄金坑 = all three < 15.

## Rule (Trading Strategy V1, on 15-minute bars)
PUT when the 15-minute close > upper Bollinger Band (20, 2) AND RSI(6) > 80 AND NEW0 看顶 (中线 > 80);
CALL when the close < lower band AND RSI(6) < 25 AND NEW0 看底 (中线 < 20). Fires when the full condition becomes true.
- **Primary: the rule above + hourly RSI(6) confirmation (as in the previous test) + 20-minute hold.**
- Reported beside: the rule without hourly confirmation (the document's literal rule); calls without NEW0 (the document
  says 看底 is "not always necessary"); 60-minute hold.
- Same execution, discipline (one position, max 2 a day, none after a loss), Set A / Set B and PASS bar as
  PREREG_2026-11-21_15m-hourly-confirm.md. 15-minute and hourly bars use real highs / lows (Set A: the dataset's 1-minute
  OHLC; Set B: highs / lows of the 1-minute SPY mids).

## Honesty
Set A (2022-25) is being used a second time for this rule family (the first use was the hourly-confirmation test, FAIL),
so even a PASS here is weaker evidence; the owner's free forward paper test is the clean check.

## RESULT (21 Nov 2026; full_rule_new0_report.txt, direction_diagnostic.txt)
**PRIMARY FAIL.** Set A, full rule incl. NEW0 + hourly RSI + 20-min hold: 121 trades, -$2.78 a contract a trade (45% wins),
P(mean > 0) 0.17, -$4.78 after the spread stress. Without the hourly check -$4.05 (201 trades). Set B (real bid / ask):
-$26 to -$46 a trade on 21-29 trades. Diagnostic (no options, no costs): after the signal SPY moved the predicted way
50-53% of the time, mean +0.3 bp at 20 min (t 0.2) and +3.7 bp at 60 min (t 1.3): the signal does not predict direction,
so no option structure or exit rule can make it pay.
