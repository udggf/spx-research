# Overnight summary, Sun 6 Dec 22:58 - Mon 7 Dec 2026 (AEST)

## Trading Model V1 (unchanged, on forward paper)
- F1 (dip-buy v2.0 day -> SPY call 16:01, sold 15:55 next day) + setup 1 (three lower closes, third day opens with a gap down -> call 16:01, sold 10:30 next morning).
  About 17 trade days a year. Recorders on train2: `fwd_f1_recorder_v1.py`, `fwd_s1_recorder_v1.py`.

## Leads recorded beside V1 (not in it)
- 4-hour oversold (afternoon 4h bar below lower band with KDJ J < 0) -> `fwd_h4_recorder_v1.py`, from 8 Dec.
- Quarter-end rebalancing (SPY beat TLT by >= 5 points over the quarter -> next day +40 bp in 27 quarters 2010-25, t 2.65; weak since 2022; options lost 2022-25)
  -> `fwd_qe_recorder_v1.py`, from the 31 Dec 2026 quarter end.

## Tested tonight, all FAILED (rules written before each run, each reviewed)
- Capitulation scoreboard 5m / 15m (23,461 combinations): nothing passed discovery.
- VIX curve scoreboard: front-end spike + VVIX 71% in 2011-17, 53% vs 50% later.
- Cross-asset (HYG / TLT / GLD) and SPY option-flow scoreboards: nothing passed discovery.
- Research signal 1, late selloff -> close to next open: SPY -13 bp (other days +4); SPX call -7% a trade.
- Research signal 2, fade CPI / jobs morning with long gamma and VIX > 18: -9.6% a trade (15); all fades +0.4%.
- Fed afternoon, follow the first move after 14:00: -17.7% a trade (29). Fade it at the 14:30 press conference: +16% on 7 big days but -39% without the best 3.
- Gap down 0.30-0.85% in an uptrend, buy the open, sell 10:30: SPY -0.8 bp, 55% winners (claimed 64-88%); SPX call -15%.
- Earlier the same evening: QQQ setup-1 options failed (+12% but -6% without the best 3); DIA / IWM in the side session.

## What it says
- Every scheduled shock (CPI, jobs report, Fed) and every intraday chart / flow / fear combination we can measure is priced in at real option prices.
- What holds is slow, forced-flow or fear-dip behaviour at the daily scale (Model V1, the quarter-end lead), paid through the size of the next-day move.

## Next (named, not started)
- Read DIA / IWM setup-1 option results when the side session finishes; a pass joins Model V1's forward record only on the owner's word.
- Month-end rebalancing (SPY beat TLT by >= 3% in the month -> next day +26.5 bp, 59 cases, t 2.21) was an information line tonight: a forward record, not a new
  backtest, is the honest next step (it was seen on these years).
