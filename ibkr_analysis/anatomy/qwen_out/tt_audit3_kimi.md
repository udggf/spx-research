Two blocking mismatches remain:

- **`detect()` — `if tol is None or kc <= cclose: continue`.** Rebound confirmation must not depend on tolerance already existing. Example: candle 0 closes 100, candle 1 closes 101 (valid rebound), candle 2 closes 100; a matching candle-3 test is confirmed on candle 4. The plan forms a floor, but the code misses candle 0’s test and deletes its candidacy, so no floor exists. **Fix:** confirm and store tests solely from the rebound rule; use `tol` only for subsequent low-matching/floor logic.

- **`detect()` — `thirds = {e["touch"] for e in out if e["kind"] == "third"}`.** This includes gap-through third visits with `A=None`. Consequently, a valid first-touch control at that minute is discarded even though no primary A trade exists there, potentially changing the control gate. **Fix:** use  
  `if e["kind"] == "third" and e["A"] is not None`.

No further blocking side/stop-sign or post-entry look-ahead error found.