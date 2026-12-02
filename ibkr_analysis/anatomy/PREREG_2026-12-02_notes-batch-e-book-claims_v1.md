# PREREG NB-E: five claims from the owner's four books that were never tested as the books state them

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 22:45 AEST (train2 clock 12:28 UTC at the last reading). Identification checks. No model, nothing fitted, no book touched. Both reserved years excluded (`holdout_2021`), no 2021 price.
**Owner:** "No standdown" (2 Dec), after being offered this batch or a stand-down. Books and their status: `books/INDEX_2026-12-02_book-extracts_v1.md`.
**None of the books gives a measured number for any of these claims.** Three have no statistics at all; the fourth's are in-sample figures on Chinese stocks.

## Data and statistic (as Batches B to D)
SPY, every 5-minute decision 09:45 to 15:40, allowed rows (Dec 2018 to 22 Dec 2020; 10 Jan 2022 to 19 Nov 2025). Outcome: SPY move from the next minute's close to 60 minutes later (30 minutes and to the close shown), cents at $680, signed by the side the claim gives. Read against a matched base, difference of means over all rows, day-clustered standard error. **VALID:** |t| at least 2 at 60 minutes, same sign in 2019-2020 and 2022 to Nov 2025, in the direction claimed. OPPOSITE, NOT SHOWN, TOO FEW as before. Five judged checks; no threshold revisited.

## Units
"1m range" = average range of the last 20 one-minute bars. "Median volume" = median of the 20 bars before. "Hourly trend" = the slope of the hourly midline (the models' input): up above +0.5, down below -0.5.

## The five checks
**E1. Springs work in uptrends and fail in downtrends; upthrusts the reverse** (Weis pp. 110, 132).
- Event (as R30 in Batch C): the last 10 bars went below the low of the 30 bars before them and the decision bar closes back above that low by at least half a 1m range (a spring; side up). The mirror is an upthrust (side down).
- Read: the event WITH the hourly trend (spring in an hourly uptrend, upthrust in an hourly downtrend). Base: the event AGAINST the hourly trend. Claim: read better than base.

**E2. A low-volume retest of a broken level, then continuation** (Weis pp. 142, 149; Coulling p. 132; Villahermosa p. 153).
- Break: within the last 30 bars (not the last 3) a bar closed above the session high, and that high had stood for at least 20 bars. Level = that high.
- Retest: in the last 3 bars the low came back to within one 1m range of the level, the decision bar closes no more than half a 1m range below it, and no bar since the break closed more than one 1m range below it. Side up. The mirror below a session low, side down.
- Read: the average volume of the last 3 bars is 0.8 of the median volume or less. Base: 1.2 or more. Claim: read better than base.
- Left out, stated: the books also want the breakout bar itself on high volume.

**E3. The no-supply / no-demand test bar** (Villahermosa p. 122; Coulling p. 88).
- In an up-move (the 5-minute midline sloping up beyond 0.5): the decision bar closes down, its range is 0.7 of a 1m range or less, and its volume is lower than each of the two bars before it. Side up. The mirror in a down-move, side down.
- Base: a counter-move bar in the same up- or down-move that is not narrow-and-quiet. Claim: read better than base.
- Left out, stated: "at an earlier high-volume zone".

**E4. A reversal candle counts only with high volume, at a level** (Coulling pp. 100-104 and her summary).
- Candle, in the last 2 bars: a hammer (lower tail at least twice the body, upper tail at most a quarter of the range) whose low is within one 1m range of, or below, the low of the 30 bars before the last 5. Side up. The mirror is a shooting star at the 30-bar high, side down.
- Read: that candle traded at least 1.5 times the median volume. Base: the same candle at the same place on less. Claim: read better than base.

**E5. A wide move on low volume: continuation or trap?** (Chen p. 80 says a low-volume rise shows control and continues; Wyckoff / Villahermosa p. 59 and Coulling p. 63 say it is a warning.)
- The decision bar has a range of at least 1.5 times the 1m range. Side = the bar's direction.
- Read: its volume is 0.7 of the median volume or less. Base: 1.0 or more.
- **Two-sided:** a positive difference supports Chen (quiet wide bars continue more than loud ones); a negative one supports Wyckoff and Coulling. Also shown: the quiet wide bar's own mean (does it reverse outright?).
- Left out, stated: Chen's version is a daily move through an old congestion zone on a single stock.

## What a result leads to
- A VALID claim becomes a candidate vote for the second scorecard (volume family, at most two votes from this batch however many pass) after Antigravity's audit.
- Claims that are not shown are marked `checked` in the books index with their numbers. None is re-coded to make it pass.

## RESULT (2 Dec 2026, about 22:55 AEST): none of the five is VALID; one leans toward "a wide move on low volume is a trap"
106,272 decisions on 1,476 days. Difference against the matched base at 60 minutes, cents.

| # | Claim | Read moments (days) | Read | Base | Diff (t) | 2019-2020 / 2022-Nov 2025 | 30 min diff (t) | Reading |
|---|---|---|---|---|---|---|---|---|
| E1 | Spring / upthrust WITH the hourly trend (vs against it) | 3,809 (774) | +3.7 | +2.1 | +1.6 (0.2) | +10.9 / -3.4 | +5.7 (1.2) | NOT SHOWN |
| E2 | LOW-volume retest of a broken session level (vs high-volume) | 736 (463) | -8.8 | -1.4 | -7.4 (-0.8) | -2.1 / -10.4 | -3.7 (-0.6) | NOT SHOWN (leans the other way) |
| E3 | No-supply / no-demand test bar (vs an ordinary counter bar) | 3,282 (1,291) | -3.0 | -2.3 | -0.8 (-0.2) | +9.3 / -5.0 | +1.0 (0.4) | NOT SHOWN |
| E4 | Hammer / shooting star at the range edge WITH high volume (vs without) | 2,265 (1,152) | -6.3 | -4.3 | -2.1 (-0.4) | +10.3 / -10.4 | -1.9 (-0.5) | NOT SHOWN; the candle itself loses a little either way |
| E5 | QUIET wide bar (vs a loud one), side = the bar | 188 (175) | -26.1 | +4.1 | -30.3 (-1.85) | -34.5 / -26.5 | -12.5 (-1.3) | NOT SHOWN by the bar (t under 2), same sign in both periods |

**Reading.**
- **E5 is the only one with a consistent lean:** a wide bar on low volume was followed by a move of about 26 cents the OTHER way over the next hour, in both periods, while a wide bar on normal or high volume went on by about 4 cents. That sides with Wyckoff and Coulling ("a trap") against Chen ("continuation"). It rests on 188 moments in six years (such bars are rare: about one day in eight), so it is a lean, not a finding.
- **E1 to E4: nothing.** The hourly trend does not make springs or upthrusts work better; a quiet retest is not better than a loud one (it leans worse); the no-supply bar adds nothing; a hammer or shooting star at the range edge loses a little whether or not it has volume.
- **With this batch, 36 judged checks of the owner's reads and his books' rules have been run on SPY five-minute decisions: 1 pass (weakened), the rest at chance.** The volume-and-price family, as single events on one-minute bars, does not predict the next 30 to 60 minutes.
- **One thing does repeat across the batches,** each time under the bar: volume goes with continuation, and its absence with reversal (S1 factor F6: fading a heavy-volume candle lost 6.7 cents, t -2.1; the 26 Nov sweep's one standout was a heavy-volume up sequence continuing; E5 here). Three weak leans the same way from three codings are worth one pre-registered test as a single factor, not three.
