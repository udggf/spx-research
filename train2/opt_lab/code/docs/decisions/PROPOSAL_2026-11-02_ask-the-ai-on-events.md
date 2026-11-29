# Proposal: ask the AI when something happens, not every interval

**Status: merged into `PROPOSAL_2026-11-02_ai-plans-ahead.md` (2 November 2026), which is the one to decide. Kept for its
corrected cost figures. Nothing is built.** From the owner's handover of
1 November (event-driven agent, written with Gemini), checked against the code and the measured costs.

## Why

- **Today** the engine asks the agent every `agent.decision_interval_seconds` through your entry window. Most answers
  will be "stand aside".
- **Cost, corrected.** The handover's figures are about nine times too high. Measured from the code (about 2,000
  tokens in, 500 out at most), asking every minute costs about US$0.17 a night with Claude Haiku 5.5 (handover:
  US$1.60) and about US$3.40 with Sonnet 5.5 (handover: US$12). The point still stands at small size: the bench
  takes the AI bill out of the US$65 fund, and Haiku every minute is about US$3.70 a month (about 6% of the fund a
  month); Sonnet every minute, about US$74 a month, is more than the fund.
- **Bench time with the free model on your laptop.** An answer takes about 5–15 s there (18–22 tokens a second
  measured on 1 November, plus reading the 2,800-token prompt). Every minute through a 6-hour window is 360 answers,
  about an hour a night, so 170 development nights would take about a week of running. A few answers a night takes
  minutes a night.
- Fewer calls also mean fewer chances for one bad answer to matter.

## What would change

- One new config choice, `agent.ask_on`: `interval` (as today) or `events`. Left as `interval`, nothing changes.
- With `events`, the agent is asked only:
  1. once at your `entry_start` (a look at the open; it can leave conditional entries, which code fires on the quote
     that crosses them, in about 2 ms);
  2. when SPY comes within your distance of the opening range's high or low (the range's minutes are yours);
  3. when SPY moves your percentage within your number of minutes;
  4. when an open position gets your share of the way to its target or its stop (for a "tighten the exit" answer);
  5. optionally, at most every your-number of minutes with no event (left blank: never).
- A cap on calls a night (yours), besides the nightly spend cap you already have.
- **Every threshold is your number in the config, blank until you fill it.** The handover's examples ($0.15 from the
  range, 0.35% in 15 minutes, 80% of the target) are not used; the bench can compare your choices on development
  nights.

## What stays the same

- The agent still decides; an event only decides when it is asked. Sizing, the 22 gate checks, the deadline and
  fail-closed handling are unchanged.
- Stops, targets, the time exit, the flatten and conditional entries still act on every quote, between events too.
- Causal: an event is worked out from quotes at or before that moment, the same way live, in replay and on the bench;
  a live night's logged decision times still replay as they were logged.

## Not part of this

- **The engine picking strikes by delta** (handover §3B): strikes come from the agent or from a rule (rule 1); the
  breakout and momentum rules already pick them mechanically.
- **Kronos**, the price-forecasting model (handover §C): a separate, later proposal, and then only as a bench
  candidate once the rules and one AI have been measured. It would add a second model to the decision path, and its
  "75% confidence" cut-off is not ours.

## Risks

- A move between events is missed. The bench measures it: the same agent on the same nights, `interval` against
  `events`.
- Thresholds chosen on development nights can fit them too well; the sealed nights decide.
- New code in the decision path: each event gets a test that it fires at its threshold and a test that it does not
  fire just short of it.

## Tests to add

Each event: fires at its threshold, not below; uses no later quote. The call cap. `events` with a threshold missing
is refused at loading (no default). `interval` unchanged (every current test still passes). Replay of a live
`events` night asks at the logged times. Bench: two candidates differing only in `ask_on`.

## Undo

Set `agent.ask_on: interval`, or leave the key out.

## Your decision

"Ask the AI on events: yes" (then Claude builds it and adds blank thresholds to the worksheet), or "no".
