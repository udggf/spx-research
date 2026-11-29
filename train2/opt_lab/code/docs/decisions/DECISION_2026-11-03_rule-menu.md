# Decision: the rule menu, code works out the setups and the AI only picks (3 November 2026)

**Status: approved by the owner and built the same day.** The owner, 3 November: "ai doesnt know what technical
analysis strategy to use", "our design was a deterministic engine then ai", then "lets continue the build from here …
your job is to get core reasoning complex logic done".

## Why

- A general AI model has no trained trading strategy. Asked to design a trade, it improvises strikes, prices and
  exits, and on the bench (3 November) its plans missed fills or broke the format until the prompt carried worked
  examples.
- The fixed rules are testable without the AI, for free, on every bench night. The AI's only useful job is judgement
  the rules lack: is tonight's context (the day's move, a nearby event, a wide quote) a reason to skip this signal?
- The AI is asked only when a setup is offered, a few times a night at most, instead of every interval: fewer tokens,
  and its seconds of thinking happen once the signal is known.

## What it does

1. **The menu** is a block in `agent/rule.yaml` (pinned by the release, as the rules are):
   `menu: {setups: [opening_range, intraday_momentum]}`. Each setup is the rule of that name, with every value of
   its block filled (the owner's numbers of 31 October). `premium_selling` is never on it. A broken menu block
   refuses the file when it loads, whatever the rule's name.
2. **Every decision interval**, code runs every setup on the snapshot. A setup whose condition is met is **offered**
   with its whole trade (direction, structure, strikes, most to pay, stop, target, invalidation, time exit), worked
   out by the same code as the rule alone. Open positions are left out of what the setups read; whether another entry
   fits stays the gate's call. Each setup gets one offer a night.
3. **The AI is asked only when something is offered** and an entry could still happen (entries allowed now, tonight's
   trade count and open positions under the owner's limits). Otherwise no call, no cost. The snapshot gains `setups`:
   every setup, whether offered, the rule's reason, and the offered trades.
4. **The answer** is `pick` (one offered setup's id, and an optional size view from 0 to 1) or `stand_aside`. Any other
   key, an unknown or not-offered setup, or a size view outside 0 to 1 makes the answer unusable (stand aside), never
   repaired. A pick becomes that setup's own `enter`; from there the sense checks, code's size (the view can only
   lower it), all 22 gate checks and the broker-held bracket apply exactly as before.
5. **The switch** is the agent profile's optional `decides: menu`, with the prompt `agent/prompts/v3-menu.md`. Left
   out, the agent designs its trades as before. `agent.ask_on: events` with a menu agent is refused (it is asked on
   offers). The answer format sent to the model follows the profile.
6. **The baseline**: rule name `menu` takes every setup as soon as it is offered, with no AI and no cost. If an AI
   picking does no better than taking every setup, it adds nothing.

## Safeguards kept

Rule 1 is narrowed, not loosened: the AI decides less than before (it cannot set a strike, a price or an exit), and
it still never sets quantity. Rules 2 to 10 are unchanged: no new number in code (the setups' numbers are the
owner's, in `agent/rule.yaml`); fail closed (a broken setup offers nothing; a bad answer stands aside); causal (the
setups read the same snapshot of completed bars); the gate, the bracket, the flatten and reconcile are untouched.

## Logged

- `setup_offered` event for each offer: `"<id>: <structure> <legs> up to <price>; <the rule's reason>"`.
- `no_decision` event when an offer comes but nobody is asked: `"setup offered but not asked: <why> (the setup's one
  offer is used)"`.
- The agent's call in `agent_calls` with `bundle_version` `2-menu`; its `response` is the raw pick, its `decision` the
  resolved `enter`. A replay of logged answers reads `2-menu` and replays the night as a menu night, deciding on its
  interval so the setups see every bar.

## Files

`core/decision/menu.py` (new: offers, the answer format, `resolve`), `core/decision/rule.py` (`Menu`, `TakeEvery`,
`load_menu`, `menu_from_data`), `core/decision/validate.py` (`Context.offered`), `core/decision/profile.py`
(`decides`), `core/decision/agent.py` (answer format and bundle version by profile), `core/decision/bundle.py`
(`MENU_BUNDLE_VERSION`), `core/engine.py` (`menu=`, `_offer`), `replay.py`, `core/bench.py` (`Candidate.new_menu`),
`run.py` and `shadow.py` (load the menu before connecting), `tools/model_check.py` (a made-up offer for a menu
profile), `agent/rule.yaml`, `agent/prompts/v3-menu.md`, `agent/profile.yaml` and `config/bench.example.yaml`
(commented examples). Tests: `tests/test_menu.py`.

## Undo

Leave `decides` out of the agent profile. The menu block in `agent/rule.yaml` then changes nothing.

## Next, the owner's to decide

1. Bench `take-every` (free, no AI) against `breakout`, `momentum` and `never trade` on the development nights.
2. More setups for the menu. Each new setup is a new rule with its own block of numbers, blank until the owner fills
   them. Ideas to discuss: an opening-range fade (SPY breaks the range, then closes back inside), a gap fill, a
   midday range break. SPY volume is not in the data, so nothing volume-based (VWAP) is possible yet.
3. Only once a menu setup shows an edge on its own: whether an AI picking adds anything.
