# Proposal: starting numbers for the two trading rules

**Status: approved by the owner on 31 October 2026 ("rule numbers: yes"); written into `agent/rule.yaml` (both
blocks; stand_aside stays the baseline until the bench has compared them) and the bar settings into
`agent/profile.yaml`. The momentum rule uses the 15:30 entry.** Originally: Proposed 31 October 2026 after the owner approved recommendation 4
of the strategy review ("give the AI a playbook, and give the bench a baseline that trades") and chose for Claude to
propose starting numbers. Nothing in `agent/rule.yaml` or `agent/profile.yaml` changes until the owner says yes;
then Claude writes them in, commits, and they become part of the next release. Every number below is a starting
point for the bench to test, not a recommendation to trade.

## Opening-range breakout (`opening_range`)

| Key | Proposed | Why |
|---|---|---|
| `range_start` | `09:30` | The open. |
| `range_end` | `10:00` | The 30-minute range is the most common variant; 5- and 15-minute ranges trade more often and are noisier. |
| `structure` | `debit_spread` | The sold leg offsets part of the time decay and caps the cost; the loss is known. |
| `stop_fraction` | `0.5` | Out when the spread has lost half its price. |
| `target_multiple` | `2` | Out when it has doubled (capped at the spread's width). With these two, the trade breaks even before costs if it wins one time in three. |
| `time_exit` | `15:00` | Before the last hour, when 0DTE prices swing most. Must not be after your config's flatten time. |

## Intraday momentum (`intraday_momentum`)

The finding behind it (Gao, Han, Li & Zhou, 2018) uses SPY's move from the previous close to 10:00 to predict the
last half-hour, 15:30 to 16:00. Our recordings start in the morning and hold no previous close yet, so the proposal
measures from the open; that is a variant the paper did not test, and the bench will say whether it holds.

| Key | Proposed | Why |
|---|---|---|
| `measure_start` | `09:30` | The open. |
| `measure_end` | `10:00` | The paper's first half-hour. |
| `entry_after` | `15:30` | The paper's last half-hour. |
| `min_move_fraction` | `0.002` | A move of 0.2% (about $1.50 with SPY near 750); the effect is reported stronger on bigger, busier mornings, and small moves mostly add costs. |
| `structure` | `debit_spread` | As above. |
| `stop_fraction` | `0.5` | As above. |
| `target_multiple` | `2` | As above. |
| `time_exit` | `15:50` | Leaves ten minutes before the 16:00 close. Must not be after your config's flatten time. |

**This rule needs late session times in your config:** `session.no_new_entries` at 15:30 or later, and
`session.flatten` at 15:50 or later with your `flatten_margin_minutes` still ending by the close (for example a
10-minute margin). If you would rather flatten earlier, a variant with more room is `entry_after: 15:00` and
`time_exit: 15:40`; it trades 30 minutes the paper did not study.

## Bar settings both rules read (`agent/profile.yaml`, rule-only nights)

| Key | Proposed | Why |
|---|---|---|
| `bar_seconds` | `60` | One-minute bars; both windows fall on minute boundaries. |
| `bars_lookback` | `30` | The last half-hour of bars in each snapshot; the rules keep what they measured. |

## Known weakness

Both rules buy the nearest strike past SPY. Late in the day a one-wide spread there can cost $0.20 or less, where
friction is a third of the price or more (`docs/research/STRATEGY_REVIEW_2026-10-31.html`). The friction floor
(`docs/decisions/DECISION_2026-10-31_friction-floor.md`) would refuse those entries; the night study shows how often
it would bite.

## Ready for the bench

Once the numbers are agreed, these three candidates go in `config/bench.yaml` (from `config/bench.example.yaml`) so
the bench compares them on the same nights: `flat` (stand aside), `breakout` and `momentum`, each with
`bar_seconds: 60` and `bars_lookback: 30`.

## The AI's playbook (draft, switched off)

`agent/prompts/v2-draft.md` is today's instructions (`v1.md`) with two sections added: **Method** (the two setups,
described in words, as reasons to look rather than orders) and **Costs come first** (friction on cheap spreads, time
decay, no trading to be active). The agent profile still points at `v1.md`, so nothing changes. The suggestion is to
switch only after the bench has run the two rules on real nights, keeping in the Method only a setup that beat
standing aside after costs; the switch is a new release (the prompt is part of it), and the bench should then
compare the AI on v1 and on the playbook.

## The owner's decision

1. The opening-range numbers: yes, or your changes.
2. The momentum numbers, and which entry time (15:30 or 15:00): yes, or your changes.
3. The bar settings: yes, or your changes.
4. Your config's session times, if they need to move later for the momentum rule.
5. The playbook: agree to switch to it only after the bench results, or ask for changes to the draft.
