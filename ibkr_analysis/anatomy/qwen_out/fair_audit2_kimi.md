FIX FIRST — three concrete defects:

1. **Amendment 1 arming is incomplete** — `day_job`, notably `if m <= free_at ... continue` and the subsequent `for z in relevant(..., top=None)` block. Arming is checked only on in-window bars while flat, so away-excursions during a position are forgotten. A newly seen level can also arm immediately, then arm-and-fire using an S1 touch from `m-2..m` that predates arming. This violates both “has been away since the last trade” and “levels start disarmed when first seen.”  
   **Fix:** update each level’s state chronologically on every completed bar, independently of position/decision filtering; initialize newly seen levels disarmed; record away-excursions persistently; and allow S1/S4 only when the level was armed before the relevant visit/engulfing bar.

2. **Undocumented call-first tie-break** — `for side in (1, -1)` together with `break` after entry. If both sides survive the vetoes at one moment, the call is always taken and the put is not even fully considered. That asymmetric rule is absent from the preregistration.  
   **Fix:** evaluate both sides before selecting a trade and specify/implement a symmetric dual-signal rule before running; do not silently prefer calls.

3. **S2 does not reliably identify a pullback** — `("p", side, float(sw))`. Two distinct confirmed swings at the same price collide, suppressing a later permitted pullback.  
   **Fix:** store each swing’s confirmation index/ID in `swl`/`swh` companion arrays and key `used` by that ID, not its price.

Otherwise, the checked core is consistent: completed-candle indexing is causal, entry is at `j+1`’s open, S3 uses the pre-break snapshot, call/put mirrors are correct, the frozen exit is used, skill equals `(pct-alt)/2`, and the clustered-bootstrap/pass logic matches.

FIX FIRST