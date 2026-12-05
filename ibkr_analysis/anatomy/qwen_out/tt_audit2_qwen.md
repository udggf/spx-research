## Re-audit — the six original faults

All six are fixed: ceiling returns use raw closes × `side` with mirrored candles for the stop (`outcome`, `mirror` maps h↔l correctly); the "lowest of last two" filter is gone (every candle is a candidate); holding is checked (`cclose > prior - tol`); departure is required (`after_level`); the control's 15-min wait is gone (same `after_level`); the plant is on a copy of the closes, not the result column.

## New BLOCKING

**1. The plant never enters the detection chain, and the exit price is inconsistent with the stop candle.**
Line: `cplant[k, j+1:j+31] = cplant[k, j+1:j+31] * (1 + side*7e-4)`; `events` is built once from `C` before the plant; `outcome` takes `a,b` from `craw` but the stop from `Km` (real closes).
Example: floor F=500, tol=0.20, A=600, stop candle ends 605 with real close 499.70 (<499.80). Planted close at 605 = 499.70×1.0007 = 500.05 — **above** the stop line, yet the trade is exited there. On a put plant the inconsistency is worse: the printed exit price is 7 bp *better* than the level that supposedly stopped it. Also H/L/O are untouched, so planted closes can sit outside the bar's high/low; rerunning `detect` on them (as Amendment 7 requires: "the whole chain is rerun") is impossible. So the registered check validates only the arithmetic, not the chain.
Fix: build the plant as a smooth path on o,h,l,c together (e.g. ramp ×(1+side·7e-4·i/30) for i=1..30, carried thereafter), then rerun `detect` + `outcome` on the planted arrays, and require the planted primary to be found by the *rerun* events.

**2. The first-touch control is not independent — it can be the same trade as the primary.**
Line: `singles.append(...)` is never invalidated when a floor later forms at that level; both kinds then call the same `after_level`.
Example: test low 500.0 at q=10 → single (est 625). No 5-min close >500.2 until q=22, when the second test (low 500.05, q=20) confirms a floor (est 680). Departure for *both* = candle 690, touch for *both* = minute 693. Row(kind=first, A=693) and row(kind=third, A=693) are the identical trade, so `control_first_touch_A30` contains primary trades and the registered "≥3 bp better than control" gate is measured against itself.
Fix: when a floor is appended, drop singles within tol of F; and drop any first event whose touch minute ≥ that floor's `est_at` (or whose (di,side,touch) equals a third-visit touch).

## Should fix (not blocking)

- **Tolerance frozen at establishment.** `floors.append((F, e, tol))` / `singles.append((clow, e, tol))`: a floor made at 09:50 keeps the 3-candle tol for a 14:30 visit and for the stop, though the plan defines tol as the day's mean range *so far*. Causal, but state it in the amendment or recompute tol at the touch (and keep the establishment tol for cluster matching).
- **Extra unplanned condition on B.** `if k[4] < F - tol: break` inside the B scan is not in the plan's B definition ("first candle after the touch closing above F and above its own open"). Shown-only, but it is the same class of fault as the original unplanned filter — remove it or register it.
- **Break window anchored to the touch, not to A.** `k[0] > min(touch+30, LAST_ENTRY)`: gap-through rows (A=None) still produce a `brk_30` and enter `break_trade_30`. Restrict the break statistic to rows with A, or report the gap rows separately.