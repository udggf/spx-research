# Proposal: the AI plans ahead, code fires on the price (with asking on events)

**Status: the plan-ahead design was approved by the owner on 2 November 2026 ("Plan-ahead design: approved") and is
built the same day (see "As built" at the end). The size view was approved the same day ("size view: approved, round
down") and built, switched on by `agent.size_view: use`.** This replaces
`PROPOSAL_2026-11-02_ask-the-ai-on-events.md`, which is merged into it, so there is one decision.

## Why

- **Speed.** An AI answer takes about 5–15 s on the owner's laptop and 1–5 s from a cloud model; the gate takes
  0.06 ms, building the orders about 5 ms, the network to IBKR about 0.2 s. Asking the AI when the price moves puts
  its seconds at the worst moment. Asking it first and letting code check afterwards (engine, then AI) does not help:
  the order still waits for the AI. What helps is the AI deciding **before** the move: "if SPY trades above X before
  11:00, buy this spread up to Y". Code then fires on the quote that crosses X, in about 2 ms, and the gate checks
  the live quotes at that instant. One such conditional entry already exists (owner, 29 October).
- **Cost and bench time.** Asking every minute through a 6-hour window is about 360 answers a night: about an hour a
  night with the free model on the laptop (a week for 170 nights), and an AI bill the bench takes out of the US$65
  fund. Re-planning only when something changes is a few answers a night.
- **What this does not fix.** The breakout and momentum rules decide in milliseconds and still lost on the
  development nights. Speed cannot give a strategy an edge; the bench decides that, so this is judged on the bench
  like everything else.

## What would change

1. **A plan of up to two waiting entries** (`agent.max_waiting_entries`: the owner's 1 or 2; 1 is today). The AI may
   leave one entry that fires above a level and one that fires below a lower level (for example a call spread on a
   break up and a put spread on a break down), each with its structure, strikes, most to pay, exit plan and the time
   it lapses. When one fires, the other is cancelled in the same step, before any order (one cancels the other), so
   both can never fire. The below level must be under the above level.
2. **The answer format** gains a `plan` action carrying those entries. `hold` keeps the plan; `stand_aside`, an
   unusable answer, a halt, the no-new-entries time and each entry's own time cancel it, as today. The AI still never
   sets the size: code sizes a fired entry from tonight's limits at that moment.
3. **When the AI is asked** (`agent.ask_on`: `interval`, as today, or `events`). With `events`, it is asked:
   - once at your `entry_start`, to make the first plan;
   - when a plan entry fires, lapses or is cancelled, to make the next plan;
   - when SPY moves your percentage within your number of minutes without reaching a plan level (the plan may be
     stale);
   - when an open position gets your share of the way to its target or its stop (to tighten the exit);
   - optionally, at most every your-number of minutes with nothing happening (left blank: never);
   - never more than your cap of calls a night, besides the nightly spend cap you already have.
4. **The prompt** gets a version 2 that asks for a plan instead of a reaction. A new prompt is a new release, as
   always.
5. **The bench** gets a candidate key for `ask_on`, so the same AI runs on the same nights as today's design and as
   this one, and the Strategy Lab shows each night's plans, which fired and which lapsed.

**Every number is yours** (the percentage, the minutes, the share of the way, the cap, the heartbeat). With `events`
and any of them blank, the config refuses to load: no default (rule 2). The earlier examples ($0.15 from the range,
0.35% in 15 minutes, 80% of the target) are not used.

## The AI's view on size (owner, 2 November: "the AI can consult size but ultimately the engine decides")

**This changes a safeguard: rule 1 in `CLAUDE.md` says the agent never sets quantity, and gate check 21
(`no_agent_quantity`) refuses any answer with a size in it. It needs the owner's explicit approval.**

- The AI may add a **size view**: a number from 0 to 1, the share of tonight's allowed size it wants to use (1 = all
  of it, 0.5 = half). Never a number of contracts, never more than 1.
- Code works out the allowed size from tonight's max loss per trade as now, then takes the AI's share of it,
  **rounded down**. The result can only be the same or smaller, never larger. Every limit and all 22 checks apply
  as now; `no_agent_quantity` stays and still refuses a contract count or any size field other than this one.
- Left out, or an unusable value: code uses the full allowed size, as today (the view can only lower it).
- **What it means at US$65:** your US$45.50 limit fits one spread, so the allowed size is 1 contract. Half of 1
  rounded down is 0, so at this fund size a view below 1 means **no trade** (logged as "the AI's size view leaves
  less than one contract"). It only works as a real size choice once the fund allows two or more contracts. Your
  choice instead: **round to at least 1** whenever the view is above 0, so at US$65 the view would change nothing.
- Logged on every entry: code's allowed size, the AI's view, and the size used.
- Tests: the view never raises the size; 0.5 of 4 contracts is 2, of 3 is 1, of 1 is 0 (or 1, per your rounding
  choice); a view above 1, below 0 or not a number makes the answer unusable; a contract count is still refused.

## What stays the same (the safeguards)

- Rule 1, except the size view above: the AI decides (now ahead of time), the gate checks every entry at the instant
  it fires, against the live quotes, with all 22 checks; code sizes it and places the order with a broker-held stop
  and target. No AI output reaches IBKR.
- Fail closed: an unusable answer cancels the plan; an event worked out from stale or missing data asks nothing and
  the plan's own lapse time still applies. Your daily loss stop, floor, flatten and end-flat checks are untouched.
- Causal: an event is worked out from quotes at or before that moment, live, in replay and on the bench; a live
  night's logged decision times still replay as logged.
- `ask_on: interval` with `max_waiting_entries: 1` and prompt version 1 is exactly today's bot.

## Files it touches

`core/decision/contract.py` and `validate.py` (the `plan` action), `core/pending.py` (two entries, one cancels the
other), `core/engine.py` (asking on events, the cap), `core/config.py` (the new keys), `agent/prompts/v2.md`,
`replay.py` and `core/bench.py` (`ask_on` per candidate, events worked out causally), `core/lab.py` and
`web/lab.html` (plans on each night), `docs/SPEC.md` §6, `docs/guides/CONFIG_WORKSHEET.md`.

## Tests to add

Each event fires at your threshold and not just short of it, using no later quote. The cap stops further calls.
Two entries: the first to trigger fires and the other is cancelled before any order; a quote can never fire both;
the below level must be under the above level. `hold` keeps the plan; `stand_aside`, an unusable answer, a halt and
the no-new-entries time cancel it. A fired entry is sized from that moment's limits and refused by the gate like any
other entry. With `events` and a threshold missing, the config is refused. Today's settings pass every current
test unchanged. Replay of a live `events` night asks at the logged times. Bench: two candidates differing only in
`ask_on`.

## Risks

- A plan goes stale when the market moves without touching its levels: the move event and the lapse time handle it.
- A break that fires and reverses: the same risk the breakout rule has; the stop handles it, and the bench measures
  it.
- The AI sets levels too close or pays too much: the gate's checks (cost limit, price sanity, max loss) refuse it at
  fire time.
- More code in the decision path: covered by the tests above, and the bench compares it with today's design before
  any paper night uses it.

## Undo

`agent.ask_on: interval`, `agent.max_waiting_entries: 1`, prompt version 1.

## Order of work, if approved

1. The `bench-measure` run first (owner's laptop): does breakout or momentum have any edge over all 170 nights?
2. Build this (a day or two of work, with the tests above).
3. Check the free model on the laptop (5 of 5 usable), then bench it on the development nights, today's design
   against this one, beside the rules and "never trade".

## Your decision

1. "Plan-ahead design: approved" (Claude builds it; the new numbers are added blank to the config worksheet for you),
   or say what to change.
2. The size view: "size view: approved, round down" (safer: at US$65 a view below 1 skips the trade) or
   "size view: approved, at least 1" (at US$65 it changes nothing), or "size view: not now". With approval, rule 1 in
   `CLAUDE.md` is reworded to say exactly this, in the same change.

## As built (2 November 2026)

- `core/config.py`: `agent.ask_on`, `agent.max_waiting_entries`, `agent.events` (move_fraction, move_minutes,
  position_progress, heartbeat_minutes or `none`, max_calls_per_night). All three optional: left out, today's bot;
  with `ask_on: events`, every events number is required (no default).
- `core/decision/contract.py`: the `plan` action and its `plan.entries` (1 or 2, each with a trigger, at most one above
  and one below a lower level); an answer without a `plan` key reads as before. `validate.py` caps the entries at
  `agent.max_waiting_entries` and checks each like an entry.
- `core/engine.py`: up to two waiting entries; the first to trigger fires and the other is cancelled first, both
  logged; asking on events (the agent only: a rule still reads every interval), each ask logged with its reason
  (`ask` events), the heartbeat and the nightly call cap; a replay of a logged night asks at its logged times.
  `core/decision/bundle.py` shows the model `waiting_entries`.
- `agent/prompts/v2-plan.md`: the prompt that asks for a plan (`prompt_file` in the profile; a new prompt is a new
  release). `core/bench.py`: the new settings are tuning overrides, so two candidates can differ only in them.
  The Strategy Lab lists each night's plans and asks.
- Tests: `tests/test_plan_ahead.py` (config, format, sense checks, one cancels the other, asking on events, the cap,
  the heartbeat, a position near its target, a rule still reading every interval).
- The size view: `agent.size_view` (optional, `use` or `ignore`); an entry's `size_view` (0 to 1, or null) in the
  answer format; the engine takes that share of code's size, rounded down, logs both, and below one contract takes no
  trade; `no_agent_quantity` still refuses a contract count. A bench tuning setting, so it can be compared on and off.
  CLAUDE.md rule 1 says the same. Tests: `tests/test_size_view.py`.
