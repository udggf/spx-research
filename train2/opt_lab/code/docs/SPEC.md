# 0DTE Autonomous Workbench — Spec v0.1

As of 2026-10-29. Owner sets every number marked `<mine>` in config; code
contains none.

v0.1 (2026-10-29): owner correction "mainly SPY to start with" — v1 trades SPY
0DTE options; SPX moves to a later release. Changes from v0 are listed in §17.

## 1. Purpose and scope

Trade SPY 0DTE options unattended during the US cash session (11:30pm–6am
Brisbane; 12:30am–7am after US DST ends 1 Nov), inside hard limits set while
awake.

In scope (v1): SPY same-day expiry options via IBKR; defined-risk
positions only; Preview (paper) + Prod (live) environments on live data; a
morning report.

Non-goals: LLM in the order path; system-proposed sizes/thresholds/rules;
overnight positions; any option or share position held past the bell;
undefined-risk shorts; SPX or other underlyings in v1;
any release reaching Prod without running in Preview first.

## 2. Environments and releases

|                | Preview                         | Prod                          |
|----------------|---------------------------------|-------------------------------|
| IBKR account   | Paper, own API username         | Live, separate small account, own API username |
| Market data    | Live, via market-data sharing   | Live                          |
| Release        | Candidate (newest)              | Last approved                 |
| Orders         | Paper orders, full plumbing     | Real orders                   |
| Limits         | `config/preview.yaml`           | `config/prod.yaml`            |
| Runs           | Every session from day one      | Only after first promotion    |

Release path: Dev (replay, tests, fault drills) → tag release vN (code, model,
prompt, input bundle pinned) → Preview nightly → owner promotes in evening
review → Prod. Prod keeps the previous release; rollback is one command.
Preview keeps running the newest candidate after Prod is live.

To verify with IBKR: paper and live gateways logged in simultaneously with
market-data sharing on; how market-data line limits apply across both.

## 3. Architecture

Per environment, one container on a US-region cloud VM:

| Process            | Job                                                              | Talks to                         |
|--------------------|------------------------------------------------------------------|----------------------------------|
| IB Gateway + IBC   | Headless broker connection; scheduled restart + login            | IBKR                             |
| Engine             | Data, agent signal, risk gate, order manager (modules, one proc) | Gateway client ID 1; event log   |
| Watchdog           | Heartbeats; can cancel + flatten on its own                      | Gateway client ID 2; event log   |

Flow: market data → agent decision (enter / exit / adjust / hold, with
structure, strikes and exit plan; no quantity) → sizing (code, from max loss)
→ risk gate (fail closed) → order manager (limit + bracket) → IBKR.
All events → event log → morning report. Locked config feeds signal and gate.
Claude Code builds and reviews; never in the order path.

Ops: systemd timers on ET clock (start at pre-open, report after close). IB
Gateway default ports 4002 paper / 4001 live. Dedicated API username per
environment (same username logged in elsewhere kicks the gateway). Gateway
restart scheduled outside the US session; arming fails otherwise. Failed login
or missed 2FA = no session that night, no retry loop.

## 4. Session lifecycle (state machine)

Pre-open → Trading (until entry cut-off) → No new entries (exits only) →
Flatten (at close time `<mine>`, before the options' last trading time) →
Verify zero (options and shares) → Morning report → off.

- Pre-open checks: armed tonight, config hash (of the config the process
  loaded, not the file read again), the code is the armed release (tag and
  commit, clean checkout, read when the process starts), gateway port matches
  mode (checked as the account kind both connections reach, refused at
  connect), data type is real-time (not delayed/frozen), today's SPY expiry,
  strikes and last trading time loaded, zero option and share positions. Any
  failure → No session (logged, nothing sent).
- Trading / No new entries → Halted on: daily loss stop, bad data, reconcile
  mismatch, a share position, watchdog trip. Halted → Flatten.
- A halt never re-arms itself.

## 5. Market data

Subscriptions: real-time SPY quotes (a US equity feed covering NYSE Arca) and
US options (OPRA) on the live account, shared to paper [verify the IBKR
bundle]. SPX and VIX are optional drivers. The recorder may run on IBKR's free
delayed data instead (config `data.market_data_type: delayed`): every quote is
stored with its data type, so delayed nights stay labelled, and the gate never
trades on them.

0DTE strike window: pull today's SPY expiry, strikes, minimum tick and last
trading time from contract details at pre-open (don't hard-code spacing or
times). Stream a band of strikes around spot
(width `<mine>`); re-centre when spot moves past `<mine>`. Respect IBKR
market-data line limits. The legs of held positions and working orders stay
streamed wherever the band moves; if they and the band need more lines than the
limit, band strikes go from the far edge, never a held leg (review R6).

Checks before every decision:
- Delayed or frozen data type → halt.
- Last SPY quote older than `<mine>` s → stand aside; longer → watchdog event.
- No bid, crossed market, or spread wider than `<mine>` → contract untradeable.
- SPY bars built by the engine from streamed ticks and stored (same code live and
  replay).

## 6. Decision layer: the AI agent

The agent makes the trading decisions — whether to trade, direction, timing,
structure, strikes, and when to exit. Code decides size, checks limits and
executes. Pattern: agent decides → risk gate checks → order manager executes.

**The rule menu (owner, 3 November 2026; `docs/decisions/DECISION_2026-11-03_rule-menu.md`).** With
`decides: menu` in the agent profile, code works out a menu of fixed setups every interval (the rules of
`agent/rule.yaml`, listed under its `menu`), each with its whole trade, and the agent is asked only when one is
offered. It answers `{"action": "pick", "pick": {"setup": "<id>", "size_view": <0 to 1 or null>}}` or
`{"action": "stand_aside", "pick": null}` (plus `confidence`, `drivers`, `rationale`); code turns a pick into the
setup's own `enter`, and every check below applies unchanged. Left out, the agent designs its trades as described here.

### Input bundle (each decision interval `<mine>`)

- SPY bars (built by the engine) and current price
- Driver values (owner-defined list)
- Option quotes for the streamed strike band (bid, ask, mid, spread)
- Open positions with entry price, current P&L, time held, active exit plan
- Session state: trades used, P&L vs daily loss stop, minutes to entry
  cut-off and to flatten
- Allowed structures menu and limits (read-only, so the agent knows the box
  it is deciding inside)

### Output (one JSON object per decision)

```json
{
  "ts": "2026-11-02T14:36:00-05:00",
  "release": "vN",
  "underlying": "SPY",
  "action": "enter | exit | adjust_exit | hold | stand_aside",

  "enter": {
    "direction": "long | short",
    "structure": "long_call | long_put | call_debit_spread | put_debit_spread",
    "legs": [
      {"right": "C", "strike": 585, "side": "buy"},
      {"right": "C", "strike": 586, "side": "sell"}
    ],
    "max_entry_price": 0.32,
    "exit_plan": {
      "stop_premium": 0.16,
      "target_premium": 0.60,
      "invalidation_price": 583.50,
      "time_exit": "15:30"
    }
  },

  "exit":        {"position_id": "...", "reason": "invalidation | thesis_done | other"},
  "adjust_exit": {"position_id": "...", "exit_plan": {"...": "same fields as above"}},

  "confidence": 0.0,
  "drivers": {"<name>": "agree | disagree | neutral"},
  "rationale": "one or two sentences, logged for the morning report"
}
```

Only the block matching `action` is filled. `hold` and `stand_aside` carry no
block. Plan-ahead design (owner, 2 November 2026): a `plan` action carries one or two
waiting entries in `plan.entries`, each an `enter` block with a trigger; when one
fires, code cancels the other first (`docs/decisions/PROPOSAL_2026-11-02_ai-plans-ahead.md`). The numbers above are illustrative, in SPY units; `invalidation_price` is
in the underlying's units.

### What the agent decides vs what code enforces

| Agent decides                                   | Code enforces (cannot be overridden)                                   |
|-------------------------------------------------|------------------------------------------------------------------------|
| Trade or stand aside                            | Quantity: computed from max loss per trade `<mine>` and the order's worst-case loss |
| Direction and timing                            | Structure must be in the allowed menu `<mine>`                         |
| Structure from the menu, and strikes            | Strikes must be in today's SPY 0DTE chain and the streamed band        |
| Limit price ceiling for entry                   | Entry price must be within `<mine>` of current mid; spread width limit |
| Stop, target, price invalidation, time exit     | Stop can never imply loss above max loss; time exit never after flatten time |
| Early exit of an open position                  | Broker-held bracket always exists; hard flatten at `<mine>`            |
| Tightening or loosening the exit plan           | `adjust_exit` may tighten freely; loosening only within max loss       |

- The agent never sends a quantity. Any quantity field in its output is
  ignored and logged as a violation.
- The agent may suggest changes to its own parameters in `rationale`; only
  the owner changes limits, in evening review.

### Handling the answer

- Validate against the JSON schema. Malformed, late (deadline `<mine>`), or
  internally inconsistent (e.g. strikes don't match structure, stop above
  entry) → treated as `stand_aside` for entries, `hold` for open positions,
  and logged.
- `invalidation_price` and `time_exit` are monitored by the engine and fire an
  exit without asking the agent again.
- Every prompt and response logged in full, with the time each stage started
  and ended (quote, bundle, request, answer, gate, order sent, acknowledged,
  filled); replay re-uses logged answers
  (the agent's output is not repeatable).
- Model, prompt and input-bundle versions pinned per release.
- A deterministic rule plugin returning the same JSON is the fallback when
  the agent fails repeatedly, and the baseline to compare against.
- Estimate model cost (decisions per session × price) before fixing the
  interval.

## 7. Risk gate

Separate module of pure functions; every order must pass all checks. The two money limits are set at the start of
each night as the owner's shares of the bot's own fund (its starting amount plus its results since the owner's
start date, after commissions), never above the owner's USD ceilings (`core/capital.py`; owner, 31 October 2026):

| Check                         | Rejects when                                              |
|-------------------------------|-----------------------------------------------------------|
| Max loss per trade            | Worst-case loss > `<mine>`                                |
| Max open positions            | New entry exceeds `<mine>`                                |
| Max trades per session        | Entry count reached `<mine>`                              |
| Daily loss stop               | Realised + open loss ≥ `<mine>`; also halts session       |
| Time window                   | Outside entry window / past no-new-entries time `<mine>`  |
| Defined risk                  | Not a long option or spread with known max loss (known only while flat before the bell) |
| Underlying allowed            | Underlying not in the config allow-list `<mine>` (v1: SPY) |
| Flat before the bell          | Flatten time or `time_exit` less than `<mine>` min before the options' last trading time |
| No share position             | Any share position in the underlying; also halts session  |
| Allowed structure             | Structure not in the menu `<mine>`                        |
| Strikes valid                 | Strike not in today's chain or outside the streamed band  |
| Entry price sane              | Limit too far from mid `<mine>`, or spread too wide       |
| Exit plan valid               | Stop implies loss > max loss; time exit after flatten     |
| No agent quantity             | Agent output contains a size field                        |
| Bracket attached              | Entry has no broker-side stop and target (a stop of 0 places none: refused; an adjustment may not remove the stop) |
| Armed                         | Tonight's arming not done                                 |
| Config integrity              | Hash differs from the one locked at arming                |

Fail closed. Every decision logged with the failing check. Set matching
account-level limits at IBKR where available. Deferred (needs history):
oversize-vs-median check, giveback-triggered halt.

## 8. Execution

Order manager: gate-approved intents only; limit orders priced from live
bid/ask; re-quote `<mine>` times then log missed entry; bracket attached on
entry; time-conditioned close-out order held at IBKR for the flatten time
(verify on paper); idempotent — reconcile on restart. Same interface for
replay, paper and live.

For SPY the close-out order held at IBKR is the main backstop: a missed
flatten turns into shares (American-style, physically settled). Spreads close
as a combo; if one leg closes alone, the other closes before the bell.

## 9. State, storage and recovery

SQLite event log (WAL, append-only): `ticks`/`bars`, `agent_calls` (full
prompt + response), `gate_decisions`, `orders` (broker IDs, bracket child
IDs), `fills`, `events` (state changes, missed heartbeats, disconnects, halts,
flatten results), `sessions` (date, env, release, config hash, armed, final
state).

On every engine start: verify config hash vs arming → pull open orders and
positions → compare with log → anything unexplained = flatten + halt →
re-attach brackets → resume only if state allows entries.

## 10. Failure modes

| Failure                          | Detected by               | Response                                                    |
|----------------------------------|---------------------------|-------------------------------------------------------------|
| Gateway login fails / 2FA missed | Engine at pre-open        | No session; logged                                          |
| Gateway disconnect mid-session   | Engine + watchdog         | Brackets protect; reconnect in grace period + reconcile; else flatten on reconnect |
| Same username logged in elsewhere| Disconnect error code     | As above; prevented by API-only usernames                   |
| Delayed or frozen data           | Market data type check    | Halt, no new entries                                        |
| Stale quotes                     | Tick age                  | Stand aside; prolonged → halt                               |
| Unusable option quote            | Spread / no-bid check     | Skip contract                                               |
| Agent malformed / late answer    | Schema + deadline         | No entry; open positions hold their exit plan; repeated → rule plugin or halt |
| Agent sends quantity or loosens stop past max loss | Gate     | Reject, log violation                                       |
| Entry not filled                 | Order timeout             | Cancel, log missed entry                                    |
| Partial fill                     | Fill event                | Bracket sized to filled qty; cancel rest                    |
| Bracket child rejected           | Order status              | Flatten that position, halt                                 |
| Engine crash                     | Watchdog heartbeat        | Cancel all, flatten, halt                                   |
| Position ≠ log                   | Reconcile                 | Flatten, halt                                               |
| Daily loss stop                  | Risk gate                 | Flatten, halt until re-armed                                |
| Whole VM down                    | Nothing on VM             | Broker-held brackets + close-out order; later second host. For SPY a missed close-out means exercise into shares: verify the close-out order on paper first |
| Share position appears (exercise/assignment) | Reconcile / position stream | Flatten shares, halt                          |
| Flatten incomplete near the last trading time | Watchdog         | Close legs one by one at marketable limits, halt            |
| IBKR closes a position itself before expiry | Reconcile      | Log the broker-initiated close, halt                        |
| Gateway scheduled restart        | Arming check              | Must be outside US session; arming fails otherwise          |

## 11. Dev and test: record and replay

- Record every SPY quote and option quote in the window from night one, before
  trading.
- Replay feeds a recorded night through the same engine/gate/orders via a fake
  broker adapter; fills from recorded quotes.
- Fault injection: drop connection, freeze quotes, reject bracket, kill engine
  at chosen times — one test per failure-mode row.
- One injected clock for all code.

## 12. Morning report

Generated server-side from the event log, rendered verbatim; each item listed
individually (no averages): every agent decision (time, action, structure,
strikes, exit plan, confidence, rationale, release),
every gate decision, every order and fill (price, spread, slippage, time from quote to fill), every
closed trade (option P&L, hold time, exit reason), every watchdog/connection
event, end-of-session zero check (options and shares), session P&L, whether a halt fired. One
report per environment.

Later: import bot fills into the existing trade journal tagged
`source = bot`.

## 13. MVP

Build now: per-env config + arm command (CLI) with hash lock; agent decision
layer (enter / exit / adjust / hold) with rule fallback, SPY only; sizing from
max loss; risk gate; IBKR adapter (paper first); order
manager with brackets; flatten + zero check; watchdog; event log; plain
morning report; record + replay.

Deferred until earned: UI / trading-terminal console (see §15); journal
import; oversize/giveback halts; SPX; phone alerts; second watchdog host;
evening-only edit enforcement + breach record; strategy lab (compare candidate
strategies on paper or recorded nights; the pick re-qualifies on later nights,
`docs/PROMOTION.md` §D).

MVP done when: one full overnight Preview session runs on its own, ends flat,
and produces a complete morning report.

## 14. Rollout and promotion

1. Dev on replays (tests + fault drills pass, release tagged)
2. Preview: paper orders nightly on live data (fills match replay expectations,
   all drills pass)
3. Prod at minimum size; owner watches the first hour of a few sessions
4. Prod unattended inside locked caps

Promotion numbers are the owner's, decided in evening review. The Preview → Prod
criterion is `docs/PROMOTION.md`. Any limit breach
or watchdog failure drops back one phase automatically.

## 15. MCP servers and services

| Item                         | Use                                                        | Status                   |
|------------------------------|------------------------------------------------------------|--------------------------|
| Workbench MCP (build own)    | Read-only event-log queries + run a replay, for Claude     | After MVP                |
| ThetaData (Terminal v3 MCP)  | Historical SPY option quotes for replay before own recordings | Optional, paid; MCP beta |
| Massive (formerly Polygon)   | Alternative historical source                              | Optional; experimental   |
| IBKR Claude connector        | Research only (screeners, earnings)                        | Not in order path        |
| Community IBKR MCPs          | Not used                                                   | Unofficial, can trade    |
| Cloud VM (US region)         | Runs gateways, engines, watchdogs                          | Required                 |
| IBKR market data             | Real-time SPY + OPRA, shared to paper                      | Required                 |

UI later: a terminal-style console per environment (SPY chart with agent calls
marked, gate decisions, fills, countdown to flatten, call log, env switch,
report history), reading the event log. Use the workbench's own name and
look; third-party products are layout references only.

## 16. Open decisions

- [ ] All `<mine>` numbers in `config/preview.yaml` and `config/prod.yaml`
- [ ] Agent model, prompt and decision interval (cost estimate: `docs/COSTS.md` §3)
- [x] Project budget (owner, 2026-10-30): A$200 a month from 13 November 2026, AI testing
      only where necessary (`docs/COSTS.md` §0)
- [ ] Agent spend cap per night (built in M5: config `agent.max_spend_per_night_usd`;
      once reached, no more agent calls that night, open positions keep their
      exits, no new entries): the owner's number
- [ ] Rule-plugin baseline definition: `agent/rule.yaml` chooses `stand_aside` (never
      trades; the committed choice) or `opening_range` (the first break of the opening
      range, one attempt a night), whose six values are the owner's and are blank
- [ ] Agent settings in config `agent` (interval, deadline, failures in a row and
      what follows them: rule, stand aside or halt) and the bundle's bar length and
      look-back in `agent/profile.yaml`: the owner's numbers
- [x] Promotion evidence, Preview → Prod: `docs/PROMOTION.md`, confirmed by the
      owner 2026-10-29 (Prod scale-up: a later criterion)
- [ ] Cloud host and region
- [ ] Alert channel for halts (push / SMS / call)
- [ ] Confirm with IBKR: simultaneous paper + live gateways with data sharing
- [x] Conditional entries (owner, 2026-10-29: approved; designed in M5): the agent's decision may carry a trigger ("enter if SPY
      trades above X before HH:MM, at no more than Y") that code fires on the
      quote, cutting reaction time from seconds to milliseconds
      (`docs/ARCHITECTURE.md` §4); needs the owner's yes before M5
- [ ] Historical SPY options data for backtests: vendor and budget (IBKR keeps no
      history for expired options; prices gathered in
      `docs/research/DATA_VENDORS_2026-10-29.md`, unconfirmed)
- [ ] Market events (built: `data/events.yaml`, config `events.rules`, the gate's
      20th check `event_window`, and the agent sees tonight's events): the owner's rule
      per type, and the FOMC and CPI dates added from the official pages (only the
      3 November 2026 election is in; the build session could not reach federalreserve.gov
      or bls.gov)
- [x] Research bench: plan approved 2026-10-29 as an optimisation of the account's
      ending balance (drawdown shown beside it); built (`bench.py`)
- [ ] Bench numbers: starting balance, commission per contract, AI budget, the night
      split, and the first candidates (`config/bench.example.yaml`)
- [ ] Model comparison on the bench: Haiku, Sonnet and Opus on the same recorded
      nights and playbook (Batch API); a dearer model must beat a cheaper one and
      the free rule baseline by more than its cost (owner's question, 2026-10-29)
- [ ] Max loss per trade counts the debit only, not commissions (about $2.60 a
      one-lot spread round trip); counting them needs an owner commission
      figure in the config
- [ ] Daily loss stop checks today's realised and open loss (§7); it does not add
      a new entry's worst case before approving it. Adding that is stricter and
      the owner's call
- [ ] Allowed structures: the menu buys premium only (long options, debit
      spreads). Defined-risk credit spreads also have a known max loss (rule 6);
      whether to test them on the bench is the owner's decision
- [x] Recorder first (owner, 2026-10-29): shipped as M4a
- [x] Test-first build order (owner, 2026-10-29): M2, M3, M5 (with shadow mode), M8
      replay before any order code (`docs/KICKOFF.md`)
- [x] Which live account for Prod: a separate small account (owner, 2026-10-29)
- [x] Loosening a limit: applies from the next session (owner, 2026-10-29);
      limits are edited only at the evening review and locked at arming
- [x] Model call off the quote path: built (a worker thread on live nights; a
      replay of logged answers stays repeatable on its own clock, each answer
      arriving after the latency it had live)
- [ ] Commissions in the simulator: shadow and replay P&L counts none until the
      owner sets a commission figure (the scorecard uses the broker's real ones)
- [ ] Verify with IBKR: last trading time of expiring SPY options; whether IBKR
      closes expiring positions itself, and when; pattern day-trader rules on
      the Prod account; the SPY quote subscription and its sharing to paper

## 17. Changes from v0

Owner correction 2026-10-29, "mainly SPY to start with"; owner answer "SPY only in
v1". Decision record: `udggf/Dashboard-V.001`,
`docs/decisions/DECISION_2026-10-29_0dte-autonomous-workbench.md` §10–§11.

- v1 underlying SPY (was SPX); SPX deferred to its own release.
- SPY options are American-style and settle in shares, so being flat before the
  bell is the protection that matters most: zero option and share positions are
  verified, and any share position halts the session.
- §5: SPY quote feed in place of the Cboe index feed; last trading time read from
  contract details.
- §6: decision gains `underlying`; `invalidation_spx` becomes `invalidation_price`;
  example numbers rescaled to SPY.
- §7: new checks — underlying allowed, flat before the bell, no share position.
- §8, §10: close-out order as the main backstop; three new failure rows.
- §16: open decisions from the decision record added.

v0.2 (2026-10-29, the owner's questions on speed): every stage of a decision is
timestamped in the event log (quote, bundle, agent request and answer, gate,
order sent, acknowledged, filled), and the morning report lists each trade's
timings; conditional entries added to §16 as an open decision. M1: SPEC §9's
`sessions` table starts as `armings` (one append-only row per arming); the
final state arrives in M3 as a later row, never an edit.

M4a (2026-10-29): the recorder streams SPY and today's options in the band
around spot over a read-only connection, from the exchange open to the close,
and stores every update; config gains `data` (band half width, re-centre move,
market-data line limit; SPEC §5's numbers), which the recorder checks without
needing `session` or `gate`; a preview config refuses a live account and a
prod config a paper one. Since 30 October (owner): it starts at `data.record_from`
(ET; the options' pre-market session, which exchanges opened in October 2026),
or the regular open if that is earlier; the bot still trades only inside the
session times the gate allows.

M5 (2026-10-29), the decision layer:
- §6 output: `drivers` is a list of `{"name", "view"}` (the API's schema format
  allows no free-form keys); `ts` and `release` are stamped by code on every logged
  call, not taken from the agent; `enter` may carry `trigger` `{when: above|below,
  price, until: HH:MM}` (conditional entries, approved 2026-10-29); every block is
  present, the unused ones null. The contract's JSON schema is sent to the model as
  its output format.
- §6 handling: an unusable answer also cancels a pending conditional entry. A
  refusal counts as a failed answer; no other model is ever asked in its place
  (the release pins the model).
- Config gains `agent` (decision interval, deadline, spend cap, failures in a row,
  `on_repeated_failure`: rule, stand_aside or halt), required for arming and
  shadow, not for recording. The release pins `agent/profile.yaml` (provider,
  model, prompt file, max tokens, effort, bar length and look-back, token prices
  for the spend cap) and the prompt, whose version is its SHA-256.
- §9: a `trades` table, one row per closed trade (simulated or not), for the
  morning report and the scorecard.
- Shadow mode (`shadow.py`): a Preview night on live data over the read-only
  connection, with simulated far-side fills (`core/book.py`).

M6 (2026-10-29), the order manager:
- Config: `gateway.order_client_id`, the one connection that can place orders
  (all three client IDs must differ; a recording config may omit it), and `orders`
  (`requote_seconds`, `max_requotes`; SPEC §8's re-quote number).
- §8: the close-out order is the bracket's third child, in the same OCA group as
  the stop and target, inactive until the flatten time, priced at one tick. An early
  exit re-prices the target to the bid instead of sending a separate order, so the
  position stays protected while it closes. A re-quote never lets the whole debit
  pass the max loss. A stop at 0 sends no stop order.
- §10: a bracket child the broker rejects or cancels while its position is open
  halts the night (and flattens).

M7 (2026-10-29), flatten, watchdog and the runner:
- Config: `watchdog` (`heartbeat_seconds`, `stale_seconds`, the second longer).
- §9: a `heartbeats` table. On a restart mid-session the engine does not resume:
  it cancels every order, closes everything leg by leg and halts (the stricter
  reading of "anything unexplained = flatten + halt"; resuming is a later release).
- §10 "Flatten incomplete": the engine closes legs one by one once spreads have not
  closed as one order within `orders.requote_seconds` × (`orders.max_requotes` + 1)
  after the flatten time, or when the zero check fails; short legs first; a short leg
  with no ask is reported and halts, never priced by guess. Before each wave the account
  settles (review R10): nothing else working in the underlying; before the first wave,
  `orders.requote_seconds` of quiet, so an exit that filled during the cancel shows in
  IBKR's positions; before each later one, the positions showing the last wave's fills
  (after `orders.requote_seconds`, IBKR's report decides). The same in the watchdog's
  and the restart's emergency flatten.
- §10 "Engine crash": the watchdog trips when the heartbeat is older than
  `watchdog.stale_seconds` on an unfinished night, or when anything is held that long
  after the flatten time while the engine is not flattening it (its heartbeat stale, or
  the night declared over); it writes `watchdog_halt`, cancels every order on the
  account and flattens. Without a recorded minimum tick it cancels nothing, so the
  broker-held exits stay in place. One flattener at a time (review 2026-10-30, R2):
  once `watchdog_halt` exists the engine, alive or restarted, sends nothing more; the
  restart and reconnect flattens write heartbeats as "flatten", so the watchdog waits
  for them. A night is over for the watchdog only at a final state of report, off or
  no session, never at a crash's final state mid-flatten (R8).

M8 fault drills (2026-10-29):
- Config: `gateway.daily_restart` (ET); arming refuses a restart inside the session
  (§10 "Gateway scheduled restart"). A recording config may omit it.
- §9 reconcile runs during the session too: each heartbeat, while nothing is in
  flight, the broker's positions are compared with the book; the same mismatch at
  two heartbeats in a row halts (§10 "Position ≠ log", "IBKR closes a position
  itself").
- §10 "Gateway login fails": the runner retries the gateway until the entry start,
  then logs no session.

