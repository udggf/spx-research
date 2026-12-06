**solid_against**
- Direction gate `side*(c-o) >= 0 → False`: put (−1) requires green, call (+1) requires red — correct opposing candle. Also forces body > 0, so no doji/zero-body degenerate compare.
- Wick side: `side < 0 → h - max(o,c)` (upper wick, green, put); `side > 0 → min(o,c) - l` (lower wick, red, call). Matches Amendment 2 literally, and matches the script's side convention (side>0 = up/call, per the band test).
- `wick < body` strict, as written. Finiteness checked on o,c,h,l per bar, so a NaN bar returns False rather than silently passing.

**mode W block**
- Profit test `side*(c[j]-px_in) > 0` = 1m close beyond entry in favour → branch (a) with `reversal_sign` (two-in-a-row or big engulf). Correct.
- `elif` covers "not in profit" incl. exactly flat, per wording; contains both the three-solid run **and** `big_engulf_against`. Correct.
- Window `(j-2, j-1, j)` with `j >= 2` guard: three bars ending at the current bar, no negative-index wrap, no future bar. Uses only o/c/h/l up to j, all known at j's close; exit at `o[j+1]` (next open) with the existing finite/fallback guard.
- Pre-entry bars may enter the j−2 window on the first held bars; that is past data, not look-ahead, and the amendment doesn't restrict the window to post-entry.
- Placement after stop/ceiling and before time/opposite/close, and gated to `mode == "W"` only, so XW can only fire at or before OWN — "OWN, or earlier" holds; other modes untouched.

No look-ahead, off-by-one, or wick-side inversion found in the new code. (Wick reading still owner-unconfirmed, as the amendment itself flags.)

RUN