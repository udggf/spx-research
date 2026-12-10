**Verdict: FIX FIRST.** I found no look-ahead, sign or fill-timing error in the judged path (candidates, levels, swings, entries, exits, put mirroring all read correctly). But three things need fixing before the run; I read the code only and ran nothing.

## Blocking

**1. `m_checks.snap`: the look-ahead check gives false alarms, so the gate cannot pass honestly.**
- In the truncated world, `manage` sees `last_bar == m` and closes any open position with reason "close" at `exit_m = m`. That trade passes `t["exit_m"] <= m` and enters `bk`. In the real world the same trade exits after m and is excluded.
- Example: arm A enters at 11:02 and the check minute is 11:10. The truncated `bk` has the trade and the real `bk` does not, so it is counted as a mismatch.
- At about 2.6 trades a day held 15 minutes, expect roughly 30 of 300 false mismatches, all at index 4, and `m_real` refuses.
- Fix: compare `(m, side)` for all trades with entry < m, and `(exit_m, bp)` only for trades with `exit_m < m`. Do not fix it by dropping the trade comparison.

**2. `candidates_at` (continuation) with `levels`/`zones_at`: the zone-break continuation almost never fires.**
- The continuation condition (`side*(c - edge) > tol`) is exactly the condition that sets `broken_at = e` in `levels`. `zones_at(m)` then drops zones with `broken_at <= m`, so the zone is gone at the candle that breaks it.
- Example: 5m floor 450.00–450.10, tol 0.15. The 11:00 5m candle closes at 449.70. The floor is marked broken at 11:00, `zones_at(11:00, +1)` no longer returns it, and no floor-break put is produced.
- The only live path is a 1m close through a 5m zone between 5m closes. The owner's floor-break put on a 5m close is effectively absent unless a swing low also breaks.
- Fix: take the references from zones known just before the deciding candle closed: `day.zones_at(K[-1][0] - 1, -side, kinds=("zone5","zone1"))`.

**3. `zones_at` "dayext" with `level_score` (after Amendment 1.4): the day-extreme level refers to itself.**
- `seg = l[:j+1]` includes the pattern candle, and the score is now measured at that candle's own low. Any candle that makes a new session low gets distance 0 and level 1.0 (the 1.5-weight sign). `at_lvl` is also true automatically.
- Example: the 10:42 bar makes a new day low of 448.20 and the next bar closes higher. The code reads this as a recovery call sitting perfectly on a level that is the candle's own low. Every new high gets the mirror treatment for puts.
- This is not a tested level. It was arguably acceptable when the score was taken at the last close, but not now.
- Fix: use the day extreme over bars strictly before the pattern candle's first bar (pass the candle start; `seg = l[:j_start]`).
- If the owner really wants a fresh extreme to count as a full level, he must say so in writing; otherwise fix it.

After fixes 2 and 3, regenerate cands, calib, fitB, calibB, checks and plants. Reprint fidelity and report it, but do not tune to it.

## Not blocking, but note in the report or a one-line amendment

- **Side-shuffled control is identically zero.** A 50/50 random side has expectation 0 whatever the entries are, so `vs_shuffle` is the same test as `lb_gt0`. It cannot fail on its own and should not be reported as a second control. The random-minute control (same day, bucket and side) is the only real one; it tests timing, while direction is tested only by the bound above 0.
- **Random-minute control uses one draw per trade.** That makes the paired difference about twice as noisy as it needs to be and risks a false fail. Average 50 draws per trade into the per-day mean.
- **`m_calibB` has no rate guard.** With sign weights near 0, arm B's predictions are nearly discrete (hour, trend, timeframe). The quantile grid may not get near 2.62 a day. Assert `rate_at_cB` is within about ±10% of the target, or stop.
- **Arm B is not his read.** With those weights it is an hour/trend context model. Label it that way in the result.
- **Plant `found_share` threshold is too loose.** The planted trade is the day's first and all data before it is unchanged, so it should be found about 100% of the time. Treat anything under about 98% as a look-ahead or spillover signal, not 80%.
- **Mirror check may show spurious mismatches.** The doji tie-break `c >= o` is not symmetric when c == o, and `2*P0 - x` changes float rounding at exact-equality thresholds (`wick >= body`, the 0.5 half test, `<= min(lows3)`). Check these first if mismatches appear.
- **Mirror check covers candidates only.** It does not exercise put-side `manage` (stop and floor-touch exits). Those read correctly, but a mirrored `run_book` comparison would be cheap.
- **Check files can go stale.** `m_real` trusts `checks.json`, the plant files and `AUDIT_OK` without tying them to the code. Store a hash of the engine file in each and compare.
- **The seven case days sit in the judged period.** Amendment 1 was shaped on them. Report the primary result with and without those days.