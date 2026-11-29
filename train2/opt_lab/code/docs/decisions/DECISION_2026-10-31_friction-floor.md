# Decision note: a friction floor in the risk gate

**Status: approved by the owner on 31 October 2026 ("cost limit: yes", at the 15% the first night's study suggested) and built: the gate's `friction_within_limit` check and the two config keys below.** Proposed the same day (strategy review, recommendation 3).

## Why

On a one-contract debit spread, four executions at $0.65 and about a cent above the mid on each leg in and out cost
about $6.60 a round trip: 66% of a $0.10 spread, 22% of a $0.30 one, 6.6% of a $1.00 one
(`docs/research/STRATEGY_REVIEW_2026-10-31.html`). Nothing in the limits stops the agent or a rule from choosing the
cheap spreads where that friction is worst, and the studies find that trading costs are most of what 0DTE buyers
lose.

## Measured on the first recorded night (30 October 2026, night study)

The owner's first night gave real figures: the bid-ask spread within $1 of SPY was one cent (0.7% of the price); a
one-strike-wide debit spread nearest the money cost $0.37–0.43 for most of the session, and its round-trip friction
(four commissions at $0.65 plus the far side paid in and out) was 10.7–14.2%, rising to 15.9–17.0% in the last
half-hour as prices fell to $0.31–0.33. That is about half the review's estimate, because the market was one cent
wide rather than two. So a floor of 10% would have refused nearly every such trade that night, and one near 15% would
have refused only the last half-hour's. One night is one night: the study of more nights (`night_study.py --all`)
should inform the number.

## What would change

- **Config, two new keys in `gate:`, both required (no defaults, rule 2):**
  - `commission_per_contract`: the broker's rate per contract per leg per side, in USD (your plan's figure).
  - `max_friction_fraction`: the most a round trip's friction may be, as a share of what is paid (above 0, below 1).
- **Gate, one new check `friction_within_limit`** (pure, with a pass and a fail test): friction = 2 × legs ×
  commission per contract, plus 2 × (limit price − mid) × multiplier, per contract; refused when friction exceeds
  `max_friction_fraction` × limit price × multiplier. Logged with every other check in `gate_decisions`.
- **The agent's instructions** would name the floor in the box it decides inside, so it stops proposing cheap spreads.
- **The bench and the night study** already price commissions; the bench's candidates may only tighten the floor
  (review R19).

## Data and provenance

No new data. The check uses the quote the gate already sees and the owner's two numbers; the decision log shows the
friction worked out for each entry.

## Risk

Fewer trades: at 10% and $0.65, a one-contract spread would need to cost about $0.66 or more, which rules out most
one-strike-wide spreads near the money at midday; long options and wider spreads stay possible. A floor set too
tight leaves the bot standing aside all night, which is safe but teaches nothing. No user or regulatory change: the
system stays one owner's research and paper trading.

## Tests to add

The gate check's pass and fail; config refusal when either key is missing or out of range; an engine night where a
cheap spread is refused and logged; a bench candidate that tries to loosen the floor is refused.

## Migration and rollback

The owner adds the two keys to `config/preview.yaml` before the next armed night (the recorder does not read the gate
section, so recording is unaffected). Rollback: check out the previous release tag; the keys are then unknown and must
be removed from the config.

## The owner's decision

1. Approve the check: yes or no.
2. If yes: your commission per contract (from your IBKR plan) and your `max_friction_fraction` (for example 0.10).
