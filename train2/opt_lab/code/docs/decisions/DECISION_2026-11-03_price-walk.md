# Decision note: the price walk

**Status: approved by the owner on 3 November 2026 ("agreed", to: steps of 25%, 50%, 75% and 100% of the way from the
mid to the ask, 5 seconds apart live) and built the same day.** Not part of it: whether a missed entry uses up the
night's trade (still counted, as before; the owner's decision).

## Why

The first Gemini bench nights (3 November) planned sensible entries that fired within seconds, and both missed: the
owner's `gate.max_entry_above_mid` of 0.02 put the limit at 0.39 against asks of 0.42 and 0.43. Breakout's 65 missed
orders out of 134 are likely the same. The bench also tried one price only, while live re-priced at the same
allowance each time, so neither offered more.

## As built

- `orders.walk_fractions` (optional; left out, nothing changes): each try's limit is that share of the way from the
  mid to the far side (1 = the ask), one share per try, re-priced every `orders.requote_seconds`; after the last
  share, cancelled (missed). Never above the far side, never above the agent's `max_entry_price`.
- Every re-price passes all 22 gate checks again (the cost check and max loss included); one it refuses ends the
  walk as a miss. With the walk, the gate's price check allows up to the far side instead of the mid plus the
  allowance.
- The size is worked out at the walk's highest price (the ask, or the agent's ceiling if lower), so every step
  fits the max loss.
- Live (`core/orders.py`) and the bench's simulated book (`core/book.py`) walk the same steps; on one-minute data a
  step waits for the next minute's quote, so the bench stays a little harsher than live.
- Tests: `tests/test_price_walk.py` (the config, the bench walking to the ask and filling, no walk missing as
  before, a refused step ending the walk, live re-prices rising to the ask).

## Owner's config

```yaml
orders:
  requote_seconds: 5
  max_requotes: 3        # used only without the walk
  walk_fractions: [0.25, 0.5, 0.75, 1]
```

## Undo

Remove `walk_fractions`.
