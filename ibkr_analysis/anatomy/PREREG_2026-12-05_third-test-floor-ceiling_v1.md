# PREREG: the owner's third test of a floor / ceiling the day built itself (5 Dec 2026, written before any run)

Owner, 5 Dec 2026 (his own blind cases 3 and 4, drawn by him): the 5-minute chart "tried to break lower multiple times, trend seem negative but each time it rebounded and went higher"; "levels should not be fixed; the more the test better; for a floor two would be good, usually the third bounces, if not it will be downtrend"; a test is "whether it same level holds and rebound up the next candle usually or 2" (no wick rule for a test); "lost most of the gain": "try 2, maybe 1.5 does good as well"; stop "a 5-minute close beyond the level: yes". The mirror (a ceiling, his case 3: a failed retake of the day's high, put) is the same rule upside down. Claude. A measurement of the owner's read on SPY: nothing fitted or tuned.

## Data
SPY 1-minute bars END-labelled (`lw_common`), regular hours, 2 Jan 2019 - 31 Dec 2020 and 10 Jan 2022 - 19 Nov 2025 (allowed dates). 5-minute candles = bars e-4 .. e for e a multiple of 5 (complete only).

## The rule (floor; ceiling mirrored)
- **Tolerance** tol = 0.5 x the mean high-low range of the day's 5-minute candles so far (at least 3 candles).
- **Test of level F:** a 5-minute candle whose low is within tol of F (at or above F - tol) and whose close is above F - tol (it holds), followed within the next 2 candles by a close above that candle's close (the rebound). The level F of a cluster = the lowest low of its tests.
- **Floor:** at least 2 tests of the same level (lows within tol of each other), the later one at least 3 candles after the earlier; the floor is the lowest low of those tests.
- **Third visit:** after a floor exists, the first later 5-minute bar period in which price comes back within tol of the floor. Only the first third visit of each floor counts; at most one trade per floor; floors from 09:45 to 15:00 (entries by 15:00).
- **Entry A (primary):** at the close of the first 1-minute bar whose low comes within tol of the floor (the touch, while the 1-minute chart is still falling into it); call (floor) / put (ceiling).
- **Entry B (shown):** at the close of the first 5-minute candle after the touch that closes above the floor and above its own open. B15 / B20 (shown): B plus that candle's lower wick at least 1.5x / 2x its body.
- **Stop:** a 5-minute close below F - tol (floor; above F + tol for a ceiling): out at that close. Otherwise out at 30 minutes after entry (15 and 60 shown).
- **Break (shown, separate):** a 5-minute close below F - tol at the third visit: the trend trade the other way (put after a broken floor), entered at that close, held 30 minutes, no stop.

## Controls
- **First touch:** the first return of price to any level that has been tested only once (same tolerance, same entry and exits).
- **Random minute, same day:** an entry at a random minute between 09:45 and 15:00 on the same days, same side, same exits.

## Judged (SPY stage)
Primary = Entry A, floors and ceilings pooled, 30-minute exit with the stop: mean SPY move in the trade's direction (bp). **Pass** if: at least +4 bp a trade (break-even of a same-day ATM option), day-clustered 5% bound above 0, at least +3 bp better than the first-touch control and the random-minute control, the same sign in 2019-2020 and in 2022-2025, and at least 100 trades. Only a pass goes to the option stage (same-day ATM calls / puts, the bars of `v3_opt`, fair and pessimistic fills), written as an amendment before it runs.

## Checks
Look-ahead: every trade's entry recomputed with all prices after the entry minute spoiled must match; a planted effect (SPY + 0.3 sd after real third visits, in a copy) must be found; Qwen and Kimi read the code before the result is opened.
