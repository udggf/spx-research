# PREREG 6 Dec 2026: daily-chart filters on F1 - wick, momentum into the close, late sell-off, floor, 5-minute rejection at the close (written before any result)

Owner, 6 Dec 2026: "F1 add wick, momentum, everything we had in v3.2, floor / ceiling - any use?" -> "Yep". v3.2's 1-15 minute tools do not apply to an overnight hold;
their daily-chart versions do. F1 = buy the next listed SPY (SPX from May 2022) call at the money at 16:01 on a dip-buy v2.0 signal day, sell at 15:55 the next session.

## Trades (already priced, unchanged)
- Build: F1 signal trades 4 Jan 2016 - 22 Dec 2020 (`~/mm/conf_v1/c30/cycle30_sessions_v1.csv`, signal rows, column r1601, all expiries).
- Check: 10 Jan 2022 - 19 Nov 2025: cycle 30 rows to 28 Apr 2022, then `~/mm/conf_v1/cycle33_sessions_v1.csv` rows grp == DIP, column ATM (the F1 recheck's sources).
- Calendar 2021 and anything from 20 Nov 2025 are not read (reserved).
## Filters, each known by the signal day's close (fixed now)
SPY 1-minute bars (panel to 19 Nov 2018, moomoo after; END-labelled), the regular session of the signal day D:
1. WICK: close position in the day's range, (close - low) / (high - low); split at its median over the BUILD signal days (no outcome used).
2. LASTHOUR: SPY return from the 15:00 close to the 16:00 close; rising (> 0) or falling.
3. LATESELL (the 3 Dec definition, C7): LH = log return 15:30 -> 15:55; strong sell-off = LH < 0 and |LH| at or above the 80th percentile of |LH| over the previous 250
   sessions (at least 200 of them within 400 calendar days; else no value).
4. FLOOR: the close at or below 1.01 x the lowest low of the previous 20 sessions (within 40 calendar days; else no value).
5. REJ5: the last 5-minute candle (15:55-16:00) made a low below the previous three 5-minute candles' lowest low and closed back above it (the owner's 5-minute
   rejection wick at the close, the 5 Dec V2 code on the call side).
Each filter gives two subsets (has / has not): 10 subsets.
## Choice and read (fixed now)
- On BUILD, the subset with at least 15 trades and the highest mean F1 return a trade is chosen.
- PASS: on CHECK (read once), the kept trades' mean is above 0 and above the dropped trades' mean with a Welch t of at least 1. FAIL otherwise.
- Expectation written now: low. Build has about 70 signal trades and check about 55; a filter halves them. The late sell-off (+2% vs +57% on 70 trades of 2019-2025,
  found after the fact on overlapping years) is the strongest prior; it has to win the choice on 2016-2020 and hold on 2022-2025 to count.
- If it passes, it only changes which F1 signals are traded (fewer trades), goes to the forward record as a second line, and is the owner's decision for any money.
## Checks
Independent code review before the run; every feature from bars of the signal day up to its close (the look-ahead test spoils the next day's bars).
