# How the 0DTE Workbench fits together

As of 2026-10-29, after M1, M4a (the recorder) and M2 (the risk gate). The rules are in [`../CLAUDE.md`](../CLAUDE.md), the full design in
[`SPEC.md`](SPEC.md), the build order in [`KICKOFF.md`](KICKOFF.md) and the go-live test in
[`PROMOTION.md`](PROMOTION.md). This page shows how the pieces connect. Times marked [measure] are estimates until
the paper nights measure them.

## 1. The picture

The bot runs on a rented server in the US, not on your laptop. Each night, the AI agent reads the market and
decides what to trade. Code checks that decision against your limits and sends the order to IBKR. IBKR holds the
stop and target for every trade. Everything that happens is written to a log, and the log becomes your morning
report.

```mermaid
flowchart LR
  subgraph IBKR["IBKR servers"]
    MKT["Market data<br/>SPY and its options"]
    OMS["Orders<br/>stop and target held here"]
  end
  subgraph VM["Cloud server in the US, one per environment"]
    GW["IB Gateway + IBC<br/>logged-in IBKR connection"]
    subgraph ENG["Engine: one program"]
      REC["Recorder and bars"]
      BUN["Input bundle"]
      AG["Agent call"]
      VAL["Check the answer"]
      SZ["Size from max loss"]
      GATE["Risk gate"]
      ORD["Order manager"]
      EXM["Exit monitor<br/>price and time exits"]
    end
    WD["Watchdog<br/>separate program"]
    LOG[("Event log<br/>SQLite")]
    CFG[["Your config<br/>locked at arming"]]
  end
  MODEL["AI model<br/>over the internet"]
  REP["Morning report"]

  MKT --> GW --> REC --> BUN --> AG
  AG <--> MODEL
  AG --> VAL --> SZ --> GATE --> ORD --> GW --> OMS
  REC --> EXM --> ORD
  OMS -- "fills" --> GW
  CFG --> SZ
  CFG --> GATE
  WD -- "heartbeat, cancel, flatten" --> GW
  ENG --> LOG
  WD --> LOG
  LOG --> REP
```

The AI's answer never goes to IBKR. It is a JSON plan, which code checks (`validate.py`), sizes (`sizing.py`) and
gates (`gate.py`) before the order manager turns it into an order.

## 2. Where it runs, and whether your device must stay on

**Your laptop and phone can be off.** Each environment (Preview on the paper account, Prod on the live one) runs in
its own container on a small cloud server in a US region (`SPEC.md` §3). The server runs:

- **IB Gateway**, IBKR's program without a screen, which holds the logged-in connection, plus **IBC**, which starts
  and logs in IB Gateway on a schedule;
- the **engine**, which does the deciding, checking and ordering;
- the **watchdog**, a separate program that can cancel and flatten on its own if the engine stops answering.

What still needs you:

- **IBKR's login check.** IBKR asks for a full login with two-factor approval about once a week; IBC handles the
  daily restarts in between [verify the current IBKR rule]. You approve it on IBKR Mobile, outside the US session.
  If it is missed, there is no session that night, and no retry (`SPEC.md` §3).
- **Arming each evening** (`arm.py`, built in M1), which locks tonight's config.

Why a US server rather than a computer at home: it is about 200 ms closer to IBKR's US systems on every round trip
than Brisbane is [measure], and it does not depend on home power or internet.

## 3. How a decision becomes an order at IBKR

| Step | What happens | Module | Milestone |
|---|---|---|---|
| 1 | IBKR streams SPY and option quotes to IB Gateway; the engine records them and builds bars | `adapters/ibkr.py`, recorder | M4 |
| 2 | The engine packs bars, quotes, open positions and your limits into the input bundle | `core/decision/bundle.py` | M5 |
| 3 | The agent answers with one JSON decision: enter, exit, adjust exit, hold or stand aside | `core/decision/agent.py` | M5 |
| 4 | The answer is checked against the schema; a late or malformed answer means no entry | `core/decision/validate.py` | M5 |
| 5 | Code works out the number of contracts from your max loss per trade | `core/sizing.py` | M5 |
| 6 | The risk gate runs every check in `SPEC.md` §7 against your locked config | `core/gate.py` | M2 |
| 7 | The order manager sends one limit order with its stop and target attached | `core/orders.py` | M6 |
| 8 | IBKR acknowledges it, routes it to an exchange, and reports fills back | IBKR | — |
| 9 | Every step is written to the event log | `core/eventlog.py` | M1, M3 |

**Step 7 in detail (built in M6).** The engine talks to IB Gateway through IBKR's TWS API, using the `ib_async`
library, on a connection of its own (its own client ID) that only the order manager uses; market data stays on a
read-only connection. For a debit spread the order is a combo: one order covering both legs. The entry is the parent
order, a limit at no more than the agent's `max_entry_price`. Three child orders go with it in one OCA group of IBKR's type 2
(when one fills, in whole or in part, the others shrink by as much, so a partial exit keeps the stop and the close-out
on the rest; type 1 would cancel them; review R5): the target (a limit), the stop (a stop order) and a close-out, inactive until
your flatten time and priced at one tick so it sells to any bid. All four are sent together. Once IBKR accepts them,
they are held at IBKR, so they keep working if the engine, the gateway or the whole server goes down; the close-out
is the backstop that keeps a SPY spread from reaching the bell. To close early, the engine re-prices the target to
the bid, so the same group still protects the position while it closes. An unfilled entry is re-priced every
`orders.requote_seconds`, up to `orders.max_requotes` times, never letting the debit pass your max loss, then
cancelled and logged as missed.

To prove on paper before the first Preview night (decision record §3, item 4): combo stop orders, a third child in
a bracket's OCA group, the close-out's good-after time, how IBKR resizes child orders after a partial fill, and
(review R5, not yet in `paper_check.py`) that a partial fill of one exit shrinks the other two under OCA type 2
rather than cancelling them.
`paper_check.py` does it in one run during the session: it buys a small SPY call spread on the paper account with the
exact bracket a trading night sends, with the close-out a few minutes away, and reports each behaviour as PASS, FAIL
or INCONCLUSIVE, then cancels its orders and sells anything it holds. Exit prices go on the contract's tick: the stop
rounded up and the target rounded down, so the broker-held exits never risk more than the plan.

## 4. Speed: what is fast, what is slow, and what protects you

**The checking is not the slow part.** The gate, sizing and validation are plain code: well under a millisecond
together. The slow part is the AI agent, because each decision is a call to a model over the internet.

| Step | Typical time [measure] |
|---|---|
| A quote reaching the engine | IBKR sends quotes several times a second, not every exchange tick [verify] |
| Building the bundle | milliseconds |
| **The agent deciding** | **seconds**: a few for a fast model with a short answer, tens for a large model that reasons at length |
| Checking, sizing, gate | well under a millisecond |
| Order to IBKR and acknowledged | tens to hundreds of milliseconds from a US server |
| Stop or target triggering | at IBKR, with no trip back to our server |
| Price or time exit (`invalidation_price`, `time_exit`) | milliseconds after the quote, decided by code, not the agent |

What that means in practice:

- **Protective exits never wait for the AI.** The stop and target sit at IBKR. The price and time exits are watched
  by code on every quote. The agent is only needed to decide a new entry or a change of plan.
- **A late decision does not chase the price.** The order is a limit at no more than the agent's ceiling. The gate
  checks it against the live quote at the moment of sending, not the quote the agent saw. If the market has moved
  further than your `max_entry_above_mid`, the order is refused or does not fill.
- **One trade cannot cost more than your max loss per trade, however fast the market moves.** Sizing assumes the
  whole premium is lost, not just the distance to the stop. In a fast move a stop can fill well below its price,
  but a long option or a debit spread cannot lose more than was paid for it, plus commissions. The one exception
  is a SPY spread still open at the bell, which is why being flat before the close is rule 7.
- **Your daily loss stop ends the night.** When realised plus open losses reach it, everything is flattened and the
  bot halts. A fast move can carry the total past the stop before the flatten completes, but never past what the
  open trades could lose at most, each capped by your max loss per trade.
- **The bot is not a scalper.** An AI that takes seconds to decide cannot win trades that are decided in fractions
  of a second; high-frequency firms own that game. Its edge, if it has one, has to come from setups that last
  minutes, not seconds. The promotion test (`PROMOTION.md`) is what tells us whether it has one.

### Approved: let the agent plan ahead so code can fire instantly

The agent could answer with a trigger as well as a trade: "enter this spread if SPY trades above X before HH:MM, at
no more than Y". Code would watch every quote and send the order the moment X trades, with the gate checking the
live quote at that instant. The reaction time drops from seconds to milliseconds, and the agent still makes every
decision. It adds a field to the decision contract (`SPEC.md` §6); the owner approved it on 2026-10-29, and it is
designed in M5.

Every step's timestamps are logged, and the morning report lists each trade's time from quote to decision to order
to fill, so the real numbers replace these estimates within the first paper nights.

## 5. One night, start to finish (Brisbane times, after 1 Nov)

| When | What | Built in |
|---|---|---|
| Evening | You run `arm.py`: the config is checked, locked by its SHA-256 and recorded | M1 |
| Before the open | Pre-open checks: armed, config unchanged, gateway matches the environment, real-time data, today's strikes loaded, nothing already held | M3, M4 |
| 12:30 am (open) to entry cut-off | Trading: the agent decides each interval; the gate and the order manager act | M2–M6 |
| Entry cut-off to flatten | Exits only | M3 |
| Your flatten time, before the 7:00 am close | Everything is closed; the bot confirms zero options and zero shares with IBKR; a spread that will not close as one order is closed leg by leg | M7 |
| All night, beside the engine | The watchdog (`watchdog.py`) checks the engine's heartbeat; if it stops, or anything is still held after the flatten while the engine is not flattening it, it cancels every order, flattens and halts; from then on the engine sends nothing (one flattener at a time) | M7 |
| Morning | The report lists every decision, gate check, order, fill and trade | M9 |

At any point a halt (daily loss stop, bad data, a records mismatch, a share position, the watchdog) means flatten
and stop for the night. A halt never re-arms itself.

## 6. Code map

| Path | Job | Milestone | Status |
|---|---|---|---|
| `arm.py` | Pre-session arming: check, lock and record tonight's config | M1 | built |
| `core/clock.py` | The one clock, in ET; a manual clock for replay and tests | M1 | built |
| `core/config.py` | Loads your config; any missing, unknown or invalid value stops it; SHA-256 lock | M1 | built |
| `core/market_hours.py` | Trading days, holidays and early closes (NYSE calendar) | M1 | built |
| `core/release.py` | A release is a git tag on a clean checkout | M1 | built |
| `core/eventlog.py` | Append-only SQLite log: armings, recordings, events, bars, agent calls, gate decisions, orders, fills | M1, M4a, M3 | built |
| `record.py`, `core/recorder.py`, `core/band.py` | Read-only quote recorder: SPY and today's options around spot, open to close; reconnects by itself until the close; `--summary` prints the latest night | M4a | built |
| `core/keepawake.py` | Keeps a Windows computer awake while the recorder runs | M4a | built |
| `core/gate.py` | Risk gate: 19 pure entry checks and the exit-plan adjustment rules, a pass and a fail test each | M2, M4 | built |
| `core/session.py` | The night's state machine: only SPEC §4's transitions; a halt never returns to trading | M3 | built |
| `adapters/broker.py`, `adapters/ibkr.py` | The broker interface and its IBKR version: market data, positions, open orders and last trading time over a read-only connection; orders over a separate connection with its own client ID | M4a, M4, M6 | built |
| `core/preopen.py` | SPEC §4's pre-open checks, from the event log, config and broker | M4 | built |
| `core/decision/` | The decision contract and schema, answer checks, input bundle, agent (Claude API, deadline, spend cap, full logging, replay of logged answers), rule baseline, agent profile | M5 | built |
| `core/events.py`, `data/events.yaml` | Market events: tonight's CPI, FOMC, election; your rule per type blocks new entries around them (the gate's 20th check); the agent is told | events | built; dates and rules pending |
| `agent/rule.yaml` | The rule baseline: `stand_aside`, or `opening_range` with your numbers | M5+ | built; numbers pending |
| `agent/profile.yaml`, `agent/prompts/` | The release's model, prompt and bundle settings (all null until you choose a model) and the agent's instructions | M5 | built, model pending |
| `core/sizing.py`, `core/exits.py`, `core/pending.py` | Quantity from max loss and the limit price; invalidation and time exits; conditional entries | M5 | built |
| `core/market.py`, `core/bars.py` | The latest quote of every streamed contract; SPY bars built from the midpoint | M5 | built |
| `core/book.py` | Open positions and closed trades; the simulator used in shadow and replay (far-side fills) | M5 | built |
| `core/engine.py`, `shadow.py` | The decision loop; shadow nights: live data, read-only, decisions and simulated fills logged | M5 | built |
| `core/orders.py` | Each entry as one bracket (target, stop, close-out held at IBKR); re-quotes, partial fills, early closes; refuses anything the gate did not approve | M6 | built; combo details to verify on paper |
| `core/reconcile.py` | Broker versus book: every difference named; any share position is one | M6 | built |
| `adapters/fakebroker.py` | A simulated IBKR for tests and fault drills | M6 | built |
| `core/flatten.py`, `core/emergency.py` | Last-resort flatten: legs closed one by one, short legs first; shares sold | M7 | built |
| `watchdog.py` | The separate watchdog: own client ID; trips on stale heartbeats, or positions left after the flatten that the engine is not closing; cancels, flattens, halts; the engine then sends nothing | M7 | built |
| `paper_check.py` | Tries the engine's order types once on the paper account and reports how IBKR handled each | M7+ | built |
| `run.py` | A trading night: market data read-only, orders on their own connection, pre-open checks, the decision loop, the night's report; a restart flattens and halts | M7 | built; needs the paper account |
| `adapters/replay.py`, `replay.py` | Recorded nights read back and run through the live decision loop: rule, logged agent answers or a fresh model run; far-side fills; the night's report | M8 | built |
| `adapters/databento.py`, `tools/import_databento.py` | Past SPY 0DTE nights from Databento's CSV downloads (OPRA definitions and consolidated quotes, SPY quotes) written as recorded nights in their own event log, so replay and the bench can run before the recorder has any (`docs/guides/DATABENTO_SAMPLE.md`) | data | built; your sample pending |
| `bench.py`, `core/bench.py` | The research bench: candidates on recorded nights, ranked by the account they leave (ending balance, drawdown beside it); sealed nights and counted trials | bench | built; your numbers pending |
| `tests/test_drills.py` | One fault drill per row of `SPEC.md` §10 (`PROMOTION.md` A4) | M8 | built |
| `core/report.py` | The night's report: every event, decision, gate decision and trade, then the totals | M8 | built |
| `report.py`, `core/scorecard.py` | Morning report (every order, fill and timing too) and the promotion scorecard: every Preview trade re-priced at the far side after commissions | M9 | built |

## 7. The three environments

| Environment | Account | Market data | Orders | Runs | Status |
|---|---|---|---|---|---|
| **Dev**: build, replay, research bench | none | recorded nights and bought history | none; fills simulated from recorded quotes | your laptop, or the server by day | replay in M8; bench planned (§8) |
| **Preview**: the test environment | paper, own API username | live, real time | paper orders through the full plumbing | every night once M9 is done | not yet set up |
| **Prod**: live trading | separate small live account, own API username | live | real orders, minimum size first | only after a release passes `PROMOTION.md` | idle: no server needed until then |

A strategy moves Dev → Preview → Prod and never skips a step. Prod can stay idle, not even rented, until the first
release passes on Preview.

**Shadow nights (built in M5).** Before any order code exists, `shadow.py` runs a Preview night on live data over the
read-only connection: the agent decides every interval, the gate checks every entry, and a simulator fills it at the
far side of the live quote and plays the stop, target, invalidation and time exits. Every decision, gate check and
simulated trade is logged, the rule baseline's decision beside the agent's each interval, and the quotes are recorded
for replay. `--rule-only` runs the same night with no model and no API cost. Simulated fills are deliberately
unflattering: an entry fills only if its limit reaches the far side, never later at a better price; a stop on a gap
fills below the stop; commissions are not yet counted.

On shadow, paper and live nights the model is asked on a worker thread, so quotes keep flowing while it thinks:
conditional entries, invalidation and time exits, the daily loss stop and the simulated or broker fills all run
meanwhile. The answer is judged against the market as it is when it arrives and acted on at the engine's next look
(within about a second); an answer that arrives after a halt is logged and ignored, and if one is still outstanding
when the next interval comes, that interval is skipped. Replay asks inline so a replayed night is repeatable.

## 8. Planned: research bench, data and market events

The market events part is built (`core/events.py`), and so is the bench (`bench.py`; plan and rules:
`docs/research/BENCH_PLAN.md`).

### The bench

- **New, in this repository.** The dashboard's technical-analysis and formations code is not reused. Its research
  notes on data sources and on overfitting stay useful as references.
- **Profit optimisation, with guard rails.** Searching many strategy variants for the most profitable one finds
  luck as well as skill: the research the dashboard's plan cites puts it at more than about 45 variants tried on
  five years of data producing an in-sample Sharpe ratio of 1 with nothing expected out of sample. So the bench:
  - picks on older data, checks on later data never used for picking, and leaves the final word to fresh Preview
    nights (`PROMOTION.md` part D);
  - counts every variant tried, and the more it tries, the higher the bar;
  - scores profit after pessimistic fills and costs, inside the owner's limits, not win rate.
- **How a strategy reaches the agent.** The winning rule becomes the rule plugin, which is the baseline and fallback
  the agent has to beat. It also goes into the agent's prompt as its playbook, versioned as part of the release.
  The agent then judges when the setup applies, and the gate still checks every order.
- **The agent on past data.** The AI model may remember how days before its training cutoff ended, for example a
  CPI day. Testing it on those days is lookahead (rule 4), so only nights after the model's cutoff are clean tests
  of the agent. Fixed rules can be tested on all of history.

### Data

| Data | From IBKR? | Elsewhere | Use |
|---|---|---|---|
| SPY 1-minute bars, past years | Yes, through the historical-bars API, in paced requests [verify the depth] | Polygon/Massive, Databento (compared in the dashboard's `DECISION_2026-08-17_intraday-data-provider.md`) | studies of the underlying only |
| SPY options while they trade today | Yes, streamed | — | what the bot sees and decides on |
| SPY options already expired (every past 0DTE) | **No**: IBKR keeps no history for expired options (the dashboard's backtester plan) | paid vendors: ThetaData, Databento (OPRA), Polygon/Massive, Cboe DataShop, ORATS; prices and history depth quoted at decision time | backtests with real option prices |
| Our own recordings | Yes: the recorder stores every quote the bot sees | — | realistic replay, but it starts at zero |
| Our own recordings on delayed data | Yes, free: IBKR's delayed quotes, about 15 minutes behind [check the delay] | — | testing the setup and rough research; labelled delayed, never traded on |

Option prices rebuilt from SPY bars with a pricing model (Black–Scholes) get the far out-of-the-money strikes wrong
and have no bid-ask spread (the dashboard's options research). They can steer research with a stated error, but
they never count toward promotion.

**Recording starts as early as possible.** The recorder (M4a, built) needs only the server, IB Gateway, the paper
account and its market-data subscriptions, not the trading code, so it banks nights of real quotes while the rest
is built. Setup: `guides/SETUP_PREVIEW_SERVER.md`. IBKR limits how many quotes stream at once (market-data
lines); the recorder refuses to start if the band would exceed the owner's limit. Vendor prices for the past:
`research/DATA_VENDORS_2026-10-29.md`.

### Market events

- **A dated event calendar** in the repository (FOMC statements and press conferences, CPI, the jobs report, other
  scheduled releases, elections), updated from the official schedules (Federal Reserve, BLS) [verify each year].
- **The agent sees** today's events and their times in its input bundle.
- **The owner's config says what the gate does around each type of event**: allow entries, stop new entries for a
  window either side, or stand aside all day. The windows are the owner's numbers.
- Timing matters. CPI and the jobs report come out at 8:30 ET, before the open, so they move the open. The FOMC
  statement (14:00 ET) and press conference (14:30 ET) fall inside the session [verify for each meeting]. US
  Election Day is a trading day with results after the close.
- **A first bench question:** how SPY has moved around each event type, from SPY 1-minute bars.

## 9. Documents and repositories

| Document | Holds |
|---|---|
| `CLAUDE.md` | The ten rules every change must keep |
| `docs/SPEC.md` | The design, section by section; §17 lists the changes from the handover |
| `docs/KICKOFF.md` | Milestones M0–M9, built one at a time and reviewed by you after each |
| `docs/PROMOTION.md` | The test a release must pass on paper before it may trade real money (confirmed) |
| `docs/ARCHITECTURE.md` | This page |
| `docs/COSTS.md` | What the project costs, by phase, and how the AI bill depends on the model and the decision interval |
| `docs/guides/` | Owner steps: recording on Windows, or on a cloud server |
| `config/*.example.yaml` | Every key you must fill in, all blank; your real `config/<env>.yaml` lives only on the server |

The decision record lives in the dashboard repository, `udggf/Dashboard-V.001`:
`docs/decisions/DECISION_2026-10-29_0dte-autonomous-workbench.md` (why this project exists, your answers, and what
changed from the handover). The dashboard stays research-only and cannot reach this project. Later, by its own
decision, the dashboard's 复盘 journal may import the bot's fills as a separate account stream (`SPEC.md` §12).

Claude Code builds and reviews this code. It is never part of a running night, and no tool that can place orders is
installed where Claude can reach the live account (rule 10).
