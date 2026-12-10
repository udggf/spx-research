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

## Amendment 1 (5 Dec 2026, after the Qwen and Kimi audits `qwen_out/tt_audit_qwen.md`, `qwen_out/tt_audit_kimi.md`; before the real run)
The first script had serious faults (no real run was made): ceiling (put) returns had the wrong sign; a test needed an unplanned "lowest of the last two candles" condition; "it holds" was never checked; the third visit did not need price to leave the level; the first-touch control had a 15-minute wait not in the plan; the plant was added to the result column. Rewritten:
1. Every complete 5-minute candle is a candidate test of its own low; it is a test once a close within the next 2 candles is above its close. A floor = two tests at least 3 candles apart, lows within tol, the later one holding (its close above the earlier level - tol).
2. Third visit and first touch both need a departure (a 5-minute close above F + tol after the level exists), then the first 1-minute bar whose low comes within the band; a bar that gaps wholly through the band is not a touch (counted, no trade).
3. All returns on raw closes with the trade's side; the stop is a 5-minute close beyond the level, the candle ending at the entry included (an immediate stop = 0); holds capped at 16:00.
4. B and the break are scanned separately; entries by 15:00; the break is looked for within 30 minutes of the touch.
5. Random control: the same stop and exit as the trade, using that event's level (a no-stop version shown).
6. Look-ahead: every entry (A, B, B15, B20, break, first-touch A) recomputed with all prices after it spoiled; the same event must give the same entry.
7. Plant: real third-visit A entries get +0.3 sd of the 30-minute result (7 bp) in the trade's direction over the next 30 minutes, on a copy of the closes; the whole chain is rerun. It passes.
**Note:** a first plant run at 4 bp (too small for the registered 0.3 sd) printed the planted primary's 5% bound (+3.6 bp) and which gates failed (only "mean at least 4 bp"); with 4 bp planted, this hints that the real primary mean is under about 4 bp. Recorded here before the real run.

## Amendment 2 (5 Dec 2026, after Qwen's re-audit `qwen_out/tt_audit2_qwen.md`; Kimi's re-audit failed on a dropped connection and is retried on this version; before the real run)
1. The plant is a smooth path on open, high, low and close together (+7 bp ramped over the 30 minutes after each real third-visit A entry, carried on after), and the whole chain (detection, entries, stops, controls, statistics) is rerun on the planted prices.
2. First-touch control: a control touch is dropped once a floor exists at that level by the time of the touch (causal), and a control trade never equals a primary trade (same touch minute).
3. B no longer stops scanning at a close below the floor (that condition was not in the plan); the break statistic uses only rows with an A entry.
4. Kept as is, stated here: each floor's tolerance is the one at the time the floor formed (the day's mean 5-minute range so far at that moment); it is used for the touch, the stop and the controls.

## Amendment 3 (5 Dec 2026, after Kimi's re-audit `qwen_out/tt_audit3_kimi.md`; before the real run)
1. A test is confirmed by the rebound alone (a later close within 2 candles above its close), also in the first candles of the day before a tolerance exists; the tolerance is used only to match tests into a floor.
2. A control touch is dropped only when it equals a primary trade that has an A entry (gap-through third visits no longer remove controls).
3. Rehearsal criterion corrected: with the full-chain plant (Amendment 2), the planted run did not reach the pass gates (mean under 4 bp; under +3 bp against the first-touch control) because stops cut many planted holds short and first-touch trades overlapping the planted paths gain too. The pass gates are the wrong yardstick for a rehearsal. The rehearsal now asks whether the chain recovers the plant: planted-minus-real change of the primary mean at least half the planted 7 bp (3.5 bp), and at least 2 bp more than the change of the first-touch control. The script that checks this prints only these two differences, not the real values. The real result is read only if the rehearsal passes.

## Amendment 4 (5 Dec 2026, before the real result was read)
The Amendment 3 rehearsal failed: the primary mean rose only +2.2 bp for a 7 bp plant (first-touch control -0.4 bp). Cause: the rule finds about 7-8 third visits a day across floors and ceilings, so planted up-paths (calls) and down-paths (puts) overlapped and cancelled. The rehearsal now plants one trade a day (the day's first third-visit A, either side) and measures the change of A_30 on exactly those trades (matched on day, side and entry): it must be at least 3.5 bp. The real run (look-ahead check 0 of 52,845 entries) is not read until this passes. Noted for the result: about 7.7 third visits a day is far more often than the owner trades.

## RESULT (5 Dec 2026, read after the Amendment 4 rehearsal passed: +6.46 bp of a 7 bp plant recovered on 1,493 planted trades; `tt_result_v1.json`): FAIL
- 1,469 days; look-ahead check 0 of 52,845 entries changed; 11,402 third-visit trades (about 7.8 a day across floors and ceilings), 8,958 first-touch controls.
- **Primary (entry A at the touch, 30 minutes with the 5m-close stop): +0.05 bp a trade** (5% bound -0.28, 47% winners). 2019-2020 +0.22, 2022-2025 -0.03. Floors (calls) +0.19, ceilings (puts) -0.10.
- First-touch control -0.03 bp; random minutes with the same stop -2.45 (the stop cuts random entries placed away from any level), without the stop -0.31. Same entries without the stop +0.06.
- Shown: A at 15 / 60 minutes +0.21 / -0.20; B (after the first up-candle) -0.40 to -0.53; B with a wick of 1.5x / 2x the body -0.23 to -0.97; the break trade (floor broken, put) +0.26.
- **Reading:** a floor or ceiling the day built, tested twice and touched a third time, carries no SPY edge on its own in this mechanical form: the third touch behaves like any touch (first-touch control the same) and like no trade at all. The rule also fires about 7.8 times a day, far more often than the owner trades: it has the level but not the rest of his read (trend type, the candle story at the level, the 1m clarity signs, the timing). Those are the parts the full-read check (`PREREG_2026-12-05_owner-full-read_v1_DRAFT.md`) adds; this result says any edge has to come from them, not from the level alone.
