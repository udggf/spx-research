**Verdict: FIX FIRST, one item. If `checks` has already been rerun on this exact file and the mirror shows 0 mismatches, it is RUN as it stands.** I read the code only and ran nothing.

## Your three fixes: all correct

1. **Look-ahead check** (`m_checks.snap`): entries with `m < m_check` and exits with `exit_m < m_check` are identical in the real and truncated worlds. The trade force-closed at the truncation minute is excluded on both sides. No other false-alarm path found.
2. **Zone-break continuation**: `zones_at(K[-1][0] - 1, -side, ...)` returns the zone the candle breaks. It fires on the 5m break candle, on its stale minutes, and on the 1m bar at the same close.
3. **Day extreme**: `ext_before = e - (tf - 1)` gives bars up to e-1 on 1m and up to e-5 on 5m. The pattern candle is excluded in both the candidate test and the final score, and the first candle of the day gets no day level.

The other Amendment 4 changes read correctly: indicators over observed bars, doji tie-break, zone width cap, the 50-draw random control, the rate guard and the hash gate. The second `m_real` overrides the first, and the pass rule matches Amendment 4.

## Blocking: the mirror gate will very likely still fail

- **Evidence**: the mirror showed 30 of 1,060 mismatches before the first zigzag fix and 31 of 1,325 after it. A steady 2–3% of minutes points to something that happens every day, not a rare swing tie. The new doji rule is far too rare to remove it.
- **Likely cause**: exact ties decided by float noise in `candidates_at`. This is inference from the rate; I have not seen the mismatch list.
- **Example**: o 450.10, c 450.12, l 450.08. Wick and body are both 2 cents, but in floats they differ by about 1e-14, so `wick >= body` is a coin flip. After `2*P0 - x` it flips independently. The same happens for `half` (close exactly mid-range), `close - bb <= 0`, and `eh - l >= u` when U lands on a whole tick.
- **Why it matters**: for the newest candle (`p = len(K) - 1`) there is no follow-through path, so the verdict hinges on `wick >= body`. In the real run the owner's "wick >= 1 x body" is also decided at random on ties.
- **Fix**: convert prices to integer ticks at load, `O0, H0, L0, C0 = [np.round(Z * 1e4) for Z in (O0, H0, L0, C0)]`, and set `P0 = 1e7`. All differences, ranges, U and the reflection then become exact, so ties resolve as true in both worlds. Every threshold in the engine is relative, so nothing else changes.
- **Before editing**: for the logged `mwhere` minutes, print which candidate field differs. If it is the verdict or pattern candle on a tie, apply the fix. If mismatches remain after integer ticks, they are a real asymmetry; stop and report them. Do not loosen the gate.

## Run conditions (not logic errors)

- **Stale files**: the hash covers `checks.json`, the plant files and `AUDIT_OK`. It does not cover `cands.parquet`, `calib.json` or `armB.json`. A judged run on candidates from an older engine would not be refused. Either rerun the whole chain in order from an empty `fr_out/` after the last edit, or store and check the hash in those three files as well.
- **Dead code**: since the file is being edited anyway, delete the first `m_real`.