# Gemini Deep Research, 3 Dec 2026: why the confirmed reversal loses, and entry / stop / target fixes. Condensed record with claim status

Owner paste, 3 Dec 2026, answering the prompt about the owner's reversal (fast break + middle-band hold: better odds, losing trade). Numbers are Gemini's report of its sources: UNVERIFIED until checked. Gemini states plainly that no study tests 1-minute Bollinger entries inside a 15-minute SPY stretch; most support is daily-bar backtests, practitioner material or theory.

## Main points
1. **Geometry:** with a 60% hit rate the stop may be at most 1.5 times the target. Waiting for the hold uses up much of the distance to the 15-minute middle band (break-even when more than about 58% is used), so the trade turns negative before costs. Matches our money test (winners 51%, near target, far stop).
2. **Entry:** waiting for confirmation did worst in a daily US-equity mean-reversion backtest (Alvarez 2021, practitioner); pullback limit entries did better there but suffer adverse selection and missed fast reversals live (Lo, MacKinlay, Zhang 2002). Leung and Li 2015 (theory): with a stop, the best entry lies in a bounded zone, so a hold that has used too much of the distance should be skipped.
3. **Stop:** fixed stops reduce returns in pure mean reversion (Kaminski and Lo 2014; Lo and Remorov 2017) but help when the regime switches. A 1-minute middle-band reclaim is such a switch in our data (reversal odds 60% -> 25%), so exiting on the reclaim beats holding to the old extreme. Zarattini, Aziz, Barbon (SPY momentum, working paper): a tighter structural stop raised Sharpe 0.61 -> 1.24.
4. **Target:** intraday reversal autocorrelation in large caps peaks at 15 minutes and fades after 30 (CESA WP 14; Heston, Korajczyk, Sadka 2010): use the 15-minute middle band or VWAP with a short time stop, not the opposite band.
5. **Nesting:** time of day matters most intraday: the first half hour continues, 10:00-15:30 reverts. Daily trend: fading a down-stretch in a daily uptrend is better than fading an up-stretch (daily evidence only). Dealer gamma: contested.
6. **Option wrapper:** single-leg 0DTE buyers lose heavily to spreads and decay (Beckmeyer, Branger, Gayda 2024); suggests credit spreads. **Conflicts with the owner's rule of no option selling (26 Nov): not pursued unless he says so.**

## Tests it proposes, and our status
| test | status |
|---|---|
| Enter on the break itself, stop on a 1-minute close back through the middle band, target the 15-minute middle band, 10-15 minute time stop | R6, run 3 Dec (see its PREREG) |
| Skip entries that have used more than 40-45% of the distance | R6 reports it as a split |
| Split by time of day (9:31-10:00 / 10:00-14:30 / 14:30-16:00) and by daily trend | R6 reports time of day |
| Option structures (credit spreads) | not pursued (owner: no option selling) |
| MAE / MFE study of winners against losers to set the stop buffer | open |
