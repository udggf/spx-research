# Kickoff — paste this into Claude Code

Read `CLAUDE.md` and `docs/SPEC.md` fully before writing code. Then build the
MVP milestones below in order, one at a time. After each milestone: run the
tests, show me what changed, and stop for my review before the next one.

Do not invent any number for limits, thresholds, sizes, times or intervals.
Where the spec says `<mine>`, read it from config; if the key is missing,
fail closed. Put placeholders in `config/*.example.yaml` as `null` with a
comment, never a guessed value.

## Repo layout

```
0dte-workbench/
  CLAUDE.md
  docs/SPEC.md
  docs/KICKOFF.md
  config/
    preview.example.yaml
    prod.example.yaml
  arm.py                 # pre-session arm: validate + hash-lock config
  core/
    clock.py             # injected clock (ET)
    config.py            # load, validate, hash
    gate.py              # risk gate, pure functions
    decision/
      contract.py        # decision JSON schema (SPEC §6)
      bundle.py          # builds the agent's input bundle
      agent.py           # AI agent decision (logs full prompt/response)
      rule.py            # deterministic fallback/baseline, same schema
      validate.py        # schema + consistency checks; malformed = no entry
    sizing.py            # quantity from max loss; agent never sizes
    exits.py             # monitors invalidation_price / time_exit
    orders.py            # order manager, broker adapter interface
    flatten.py           # close-out + zero-position verify
    session.py           # lifecycle state machine
    eventlog.py          # SQLite WAL append-only
  adapters/
    broker.py            # interface
    ibkr.py              # ib_async implementation
    replay.py            # fake broker from recorded sessions
  watchdog.py
  report.py
  replay/                # recorded sessions (gitignored)
  tests/
  deploy/                # per-env compose / systemd units (later)
```

## MVP milestones

**Standing approval (owner, 2026-10-29):** "continue m3,m4,m5 all approved and m6 whenever finish previous just
continue on the next one": milestones now follow one another without a stop for review; each is still tested,
committed and pushed on its own.

**Build order: test first (owner, 2026-10-29).** Recording, then the pieces that let the agent be tested on
recorded nights and in shadow on live nights, with no order code: M0, M1, M4a, **M2, M3, M5, M8**. Only if the
agent or a fixed rule shows promise there: **M4 (rest), M6, M7, M9**, then Preview nights on paper. Each milestone
still stops for the owner's review.

- [x] **M0** Repo, `pyproject.toml`, pytest, `CLAUDE.md`, `docs/SPEC.md`,
      `.gitignore` (secrets, replay data, *.db).
- [x] **M1** `core/clock.py`, `core/config.py`: schema for every gate/session
      key, strict validation (missing = error), SHA-256 hash. `arm.py` writes
      tonight's arming record (date, env, release, hash) to the event log.
- [x] **M4a** Recorder, moved ahead of M2 (owner, 2026-10-29) so real quotes are
      banked while the rest is built: `record.py`, `core/recorder.py`,
      `core/band.py`, the market-data half of `adapters/broker.py` and
      `adapters/ibkr.py` (read-only connection), contracts / quotes /
      recorder-event tables. Server steps: `docs/guides/SETUP_PREVIEW_SERVER.md`.
- [x] **M2** `core/gate.py`: every check in SPEC §7 as a pure function plus
      `evaluate(intent, state, config) -> Decision`. A pass test and a fail
      test per check; fail-closed tests for missing/invalid inputs.
      Shipped 2026-10-29: 18 entry checks, including the four the M5 line
      lists (structure, strikes, entry price, exit plan; M5 now only wires
      the decision contract to them) and the SPY additions (underlying,
      flat before the bell, no share position, real-time data);
      `evaluate_adjustment` for new exit plans (tightening never blocked,
      loosening only within the max loss). Quote age waits for M4's config
      number; closing orders are checked by M6.
- [x] **M3** `core/eventlog.py` with tables from SPEC §9; `core/session.py`
      state machine from SPEC §4 with transition tests.
      Shipped 2026-10-29: events, bars, agent_calls (full prompt and answer,
      timings, tokens, cost), gate_decisions (every check), orders,
      order_events, fills, all append-only; a `sessions` view with the final
      state from the last `final_state` event. The state machine allows only
      SPEC §4's transitions; a halt never returns to trading.
- [x] **M4** (the rest; the recorder shipped as M4a) `adapters/broker.py` interface + `adapters/ibkr.py`: connect by
      env (port must match config mode), detect delayed/frozen data type,
      SPY quotes, today's SPY 0DTE strikes and last trading time, strike-band quotes, positions, open
      orders. Recorder writes ticks/quotes to the event log.
      Shipped 2026-10-29: positions and every client's open orders read
      read-only; the options' last trading time parsed from contract details
      into ET (unreadable means no session); `core/preopen.py` builds SPEC
      §4's pre-open checks; the gate's 19th check, quote age (config
      `gate.max_quote_age_seconds` stands aside, `halt_quote_age_seconds`
      halts). The environment check is by account kind (paper or live), not
      by port number: stronger, and no port is written in code.
- [x] **M5** Decision layer: `contract.py` (schema for enter / exit /
      adjust_exit / hold / stand_aside), `bundle.py`, `validate.py`
      (malformed or late = no entry, open positions keep their plan; any
      quantity field = violation), `rule.py` baseline, `agent.py` (deadline,
      full prompt/response logging), `core/sizing.py` (quantity from max
      loss), `core/exits.py` (invalidation and time exits). Gate checks for
      allowed structure, valid strikes, sane entry price and valid exit plan
      added to `gate.py` with tests. `rule.py` also runs in shadow every
      interval, logged and never traded (`docs/PROMOTION.md` item 8).
      Shadow mode: on live nights the agent decides and every decision is
      logged, and no order can be sent (the connection stays read-only).
      Shipped 2026-10-29: the contract with conditional entries (`trigger`)
      and its JSON schema, sent to the model as its output format;
      `validate.py` (not JSON, contract broken, or inconsistent with itself or
      the market: no entry, open positions keep their plans, pending entry
      cancelled); `bundle.py` (static box cached, snapshot as sorted JSON);
      `agent.py` (Claude through the API, deadline as a hard timeout, no
      retries, no model fallback, spend cap, failures in a row → the owner's
      `on_repeated_failure`, every call logged in full; replay re-uses logged
      answers); `rule.py` (`StandAside` until the owner's rule exists);
      `core/sizing.py`, `core/exits.py`, `core/pending.py`, `core/bars.py`,
      `core/market.py`; `core/book.py` (simulated fills at the far side);
      `core/engine.py` (the decision loop) and `shadow.py` (live, read-only,
      also records quotes). New owner config section `agent`; the committed
      `agent/profile.yaml` pins model, prompt and bundle settings and is all
      null until the owner picks a model; new `trades` table.
- [x] **M6** `core/orders.py`: limit entry with attached bracket, re-quote
      limit, partial fills, close-out order, reconcile on start.
      Shipped 2026-10-29: each entry is one bracket placed together (entry
      limit; target, stop and a close-out held at IBKR until the flatten time,
      the three as children in one OCA group); re-quotes every
      `orders.requote_seconds` up to `orders.max_requotes`, never letting the
      debit exceed the max loss, then cancel as missed; a partly filled entry
      keeps what filled with its exits resized; an early close re-prices the
      target to the bid so the group still protects it; a rejected exit halts;
      every order, state change and execution (with commission) logged. The
      manager refuses an entry without an approved gate decision. The order
      connection is its own client ID (`gateway.order_client_id`), never the
      read-only market-data one. `core/reconcile.py` names every difference
      between the broker and the book (any share position is one);
      `adapters/fakebroker.py` simulates IBKR's order handling for tests and
      the fault drills. The engine now waits for broker fills before the zero
      check, and halts if shares appear. Wiring reconcile into a restart is M7
      (the runner). To verify on paper before the first Preview night: combo
      stop orders, a third OCA child on a bracket, the close-out's good-after
      time, how IBKR resizes children after a partial fill.
- [x] **M7** `core/flatten.py` (zero option and share positions) + `watchdog.py`
      (heartbeat, cancel all, flatten, halt) as a separate process with its own client ID.
      Shipped 2026-10-29: `core/flatten.py` closes what the broker holds leg
      by leg at marketable limits, short legs first so a long leg never goes
      before the short leg it covers, shares in the first wave, and reports a
      short leg it cannot price rather than guessing; the engine escalates to
      it when spreads have not closed as one order within the owner's own
      entry budget (`requote_seconds` × (`max_requotes` + 1)) or when the zero
      check fails (shares, stray legs). The engine writes heartbeats
      (`watchdog.heartbeat_seconds`); `watchdog.py` (own client ID) trips once
      when they are older than `watchdog.stale_seconds` on an unfinished
      night, or when anything is held that long after the flatten and the
      engine is not flattening it: it writes `watchdog_halt` (from then on the
      engine sends nothing: one flattener at a time), cancels every order
      and flattens through `core/emergency.py`; with no recorded tick it
      cancels nothing, so the broker-held exits stay. `run.py` runs a trading
      night: read-only market data plus the order connection, pre-open checks
      (both connections on the expected account kind), the decision loop with
      the order manager, the night's report at the end; a restart
      mid-session never resumes: it flattens and halts; a lost connection
      halts and flattens on reconnect. Not yet done: Preview needs the paper
      account, the gateway's read-only API turned off for paper only, and the
      paper checks in `docs/ARCHITECTURE.md` §3.
- [x] **M8** `adapters/replay.py` + fault injection; one replay test per row
      of SPEC §10. First (test-first order): replay recorded nights through
      the agent and the rule baseline with fills at the far side of the
      recorded quote, and a plain per-night report of every decision (a
      night recorded on delayed data is replayed as delayed: its times are
      about 15 minutes late and its report says so); the
      fault-injection rows follow with M6–M7.
      First part shipped 2026-10-29: `adapters/replay.py` reads a recorded
      night back in arrival order; `replay.py` runs it through the live
      decision loop with a manual clock, the recorder's own band logic
      (`core/band.py` `Tracker`, now shared) and far-side simulated fills,
      into its own log; decisions by the rule (`--rule-only`), by the agent
      answers a shadow night logged (the default: at the live night's own
      decision times, never an answer asked for later, each acted on after
      its live latency), or by a fresh model run (`--fresh-agent`); a delayed night's quotes are
      treated as real-time so it can run at all, labelled on the report's
      first event and never promotion evidence; `core/report.py` prints the
      night: every event, decision, gate decision and trade, then the totals.
      The rule's shadow calls are logged as `rule_shadow`.
      Fault drills shipped 2026-10-29 (`tests/test_drills.py`): one drill per
      SPEC §10 row, through the market-data fake, the broker simulator and the
      manual clock; a test reads the SPEC table so a new row without a drill
      fails. Three additions they needed: `gateway.daily_restart` (arming
      refuses a restart inside the session), a periodic broker-versus-book
      reconcile in the engine (the same mismatch at two heartbeats, while
      nothing is in flight, halts), and `run.py` retrying an unreachable
      gateway until the entry start, then logging no session.
- [x] **M9** `report.py`: per-event morning report from the event log (no
      averages), plus the promotion scorecard (`docs/PROMOTION.md`): every
      trade listed with its far-side re-priced P&L, then the totals.
      Shipped 2026-10-29: the morning report (`core/report.py`) lists every
      event, decision (with timings, status and problems), gate decision
      (failing checks), order with each state change and fill (commission),
      and trade (with decision → answer → gate → sent → filled timings), then
      the totals and the final state. `core/scorecard.py` checks A1–A3 per
      session (ended flat, stop and target held at IBKR, every entry
      gate-approved; halts listed for the owner to judge; an entry with no
      closing record is not scorable), B (sessions, closed trades), C (every
      Preview trade re-priced at the far side of the quote recorded at each
      fill, after its commissions; net P&L, profit factor against 1.3; the
      StandAside baseline is 0), D (`--since`); simulated trades are listed
      apart and never counted. Fills now carry our order reference; quotes
      gain an index for the look-ups.

MVP done when one full overnight Preview session runs unattended, ends flat,
and the morning report is complete.

**Status 2026-10-29:** every milestone M0–M9 is built and tested against the
fakes (603 tests, including the fault drills). What stands between this and the
first Preview night is the owner's: the paper account and its API username, the
market-data subscriptions shared to paper, the server, every number in
`config/preview.yaml`, the model and bar settings in `agent/profile.yaml`, and
the paper checks in `docs/ARCHITECTURE.md` §3.

## Before the first Preview night (me, not Claude)

- Separate IBKR API usernames for paper and live
- Market-data subscriptions (SPY quotes via a US equity feed covering NYSE
  Arca, OPRA) + sharing to paper
- US-region VM; IB Gateway + IBC; gateway restart outside the US session
- Fill in `config/preview.yaml` with my numbers
