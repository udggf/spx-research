# Pre-registration: replay of the owner's own SPX 0 DTE trades (21 Nov 2026, before any replay result)

Owner 21 Nov 2026: "based on that can we please restart another spx option test i really need it".
Data: owner's IBKR fills (local); SPY option 1-minute consolidated bid/ask (Databento OPRA cbbo-1m, files dated before
2026-07-10 only; the sealed nights from 2026-07-10 are not opened).

## Sample
Owner's SPX 0 DTE round trips entered and closed during US regular hours (09:30-16:00 ET), before 2026-07-10: 98 trades
on 23 days. Trades in the US overnight / pre-market session (220 before the seal, -$36.2k) cannot be replayed (no SPY
option quotes then) and are reported as they happened.

## Replay
Each SPX trade is mapped to the same-day SPY option of the same right whose mid x 10 is closest to the owner's SPX entry
price at the entry minute. Counterfactual exit price = 10 x SPY bid at the exit minute (long positions; a short trade
uses 10 x SPY ask), x 100 multiplier, minus the owner's actual SPX commission ($1.34 a contract a side).
**Validity check first:** replaying the owner's ACTUAL exit time must track the actual P&L (correlation and mean gap
reported). If the correlation is < 0.5 the replay is not trusted and only the actual results are reported.

## Rules (all reported; nothing is chosen on these results)
- Exit: actual | 5 | 10 | 15 | 30 min | stop -30% / target +30% within 30 min, else at 30 min.
- Day filter: all trades | first 2 trades of the day | stop after the first losing trade of the day.
- Rule named in advance as the main one (from the record already seen): exit at 15 min + first 2 trades of the day.

## Skill check (are the entries better than chance?)
For every owner trade, 200 placebo entries on the same day, entry minute uniform within +/-60 min of the owner's,
call or put at random, premium-matched the same way; same exit rule. Owner mean vs the placebo distribution
(share of placebo means >= owner mean, resampling days). Also: same minute, opposite side (direction skill).

## Honesty
The rules come from patterns already seen in this record (in-sample); 98 trades on 23 days cannot confirm a rule. A rule
that looks good here is a candidate for forward paper trading only. SPY is a proxy for SPX (same index, ~1/10 price).

## Amendment 1 (21 Nov 2026, after the validity check FAILED: corr 0.39 < 0.5, median price-match error 14.5%)
The rule and skill results of the first replay are void (they were printed, but the replay failed its own validity bar).
One repair, written before re-running: instead of the nearest SPY strike, the SPX trade is mapped to an interpolated
strike between the two SPY strikes whose 10 x mid brackets the owner's entry price (exact premium match); its bid / ask
over time are the same interpolation of the two strikes. Validity bar unchanged (corr >= 0.5 at the actual exit). If it
fails again, the SPY proxy is abandoned and only the owner's actual results are reported.

## RESULT (21 Nov 2026)
Amendment 1 also FAILED the validity bar: exact premium match, but corr 0.31 between the replay at the owner's actual exit
and the IBKR actual P&L (sums -5,063 vs -4,360 on 89 trades / 19 days). Per the rule above the SPY proxy is abandoned:
1-minute SPY quotes cannot reproduce trades that last seconds to minutes on SPX. No exit-rule or skill result from this
replay is valid. What stands is the owner's actual record (SUMMARY_2026-11-21.md): SPX 0 DTE trades outside US regular
hours lost most of the money; regular-hours 0 DTE trades before the seal were close to flat (-2.5k on 98).
A valid test needs SPX (SPXW) quotes at second level for the owner's trade days (paid data: owner's decision), or the
rules traded forward on an IBKR paper account and scored from the fill store (free).
