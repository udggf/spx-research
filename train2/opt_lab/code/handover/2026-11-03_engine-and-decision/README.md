# Handover: the deterministic engine and the decision part (3 November 2026)

For a new agent who will develop the next version of the decision design. Written from commit `60b87b7` on `main`
of `udggf/0dte-workbench`, updated the same day when the rule menu was built (§9). Read `CLAUDE.md` at the repository root first: its ten rules still bind every change.

## Plain summary (for the owner)

- **Code already gets all the market information itself.** It streams SPY and its options from IBKR (or reads a
  recording or a Databento file), builds the bars, works out the time, the limits and the fund. The AI does not
  fetch anything: it only reads a summary ("snapshot") that code builds and answers with a JSON decision.
- **What the AI does today:** it picks the trade (direction, structure, strikes, price ceiling, exit plan, or a plan
  of two waiting entries). Code checks it with 22 gate checks, sizes it and sends it.
- **The problem you named:** the AI does not know which technical strategy to use, so it improvises. The fix is
  the **rule menu**: code works out a few fixed setups every interval (with your numbers), and the AI only picks
  one of them or says no. **Built on 3 November** (§9); it is off until an agent profile says `decides: menu`.
- The folder `source/` holds copies of every file that makes a trading decision or checks one. The real files in the
  repository stay the source of truth; the copies are for reading.

## 1. Who does what today

```
 IBKR / recording / Databento
            │  quotes (every change live; one a minute from Databento)
            ▼
 ┌──────────────────────── CODE (deterministic) ─────────────────────────┐
 │ market.py   latest quote per contract (Decimal prices)                │
 │ band.py     which strikes to stream around SPY                        │
 │ bars.py     SPY bars from the bid-ask midpoint; only complete bars    │
 │ parity.py   SPY from put-call parity when SPY's own quotes are late   │
 │ delay.py    measured delay of a delayed feed (never a guessed 15 min) │
 │ capital.py  tonight's limits from the bot's fund                      │
 │ session.py  the night's states; preopen.py the checks before arming   │
 │ events.py   CPI / FOMC etc. windows that block new entries            │
 │ bundle.py   builds the snapshot the decider reads                     │
 └───────────────────────────────┬───────────────────────────────────────┘
                                 ▼
 ┌──────────── DECIDER (one of two, same JSON contract) ────────────┐
 │ agent.py  an AI model (Claude, Gemini, Qwen, DeepSeek, local)    │
 │ rule.py   fixed code: stand_aside / opening_range / momentum     │
 └───────────────────────────────┬──────────────────────────────────┘
                                 ▼ JSON answer
   contract.py (format)  →  validate.py (makes sense vs the market)
                                 ▼
   pending.py  waiting entries fire on the SPY quote that crosses the trigger (code, ~ms)
                                 ▼
   sizing.py  quantity and limit price (the AI never sets quantity)
                                 ▼
   gate.py    22 checks, all must pass, pure functions
                                 ▼
   orders.py  one bracket at IBKR (entry + stop + target + close-out)   |  book.py SimBook on bench/replay
                                 ▼
   exits.py   invalidation and time exits; flatten.py; reconcile.py (broker is the truth)
```

Every decision, every check result and every fill is written to the SQLite event log (`core/eventlog.py`).

## 2. The answer contract (what any decider must output)

`core/decision/contract.py` (schema in `SCHEMA`), checked in `validate.py`.

- `action`: `enter`, `plan`, `exit`, `adjust_exit`, `hold`, `stand_aside`.
- `enter`: `direction` (long/short), `structure` (from the owner's `gate.allowed_structures`: `long_call`,
  `long_put`, `call_debit_spread`, `put_debit_spread`), `legs` (right, strike, buy/sell), `max_entry_price` (the
  most per share it will pay), `exit_plan` {`stop_premium`, `target_premium`, `invalidation_price` (SPY level),
  `time_exit` HH:MM ET}, optional `trigger` {`when` above/below, `price`, `until`}, optional `size_view` (0–1).
- `plan`: 1 or 2 entries, each with a trigger; at most one above and one below a lower level; one cancels the
  other when it fires. Capped by `agent.max_waiting_entries`.
- `confidence`, `drivers`, `rationale` are logged only; nothing uses them.
- Any size field (`quantity`, `qty`, `size`, `contracts`, `lots`, `units`, `position_size`) is refused.
- An unusable answer (not JSON, wrong shape, stop above entry, invalidation on the winning side, trigger already
  through, time exit before trigger, etc.) becomes `stand_aside` when flat and `hold` when a position is open.

## 3. The gate: 22 checks (`core/gate.py`, pure, all must pass)

Every check is logged, pass or fail. A check that raises fails. "halts" means the night halts, not just the entry.

| # | Check | Refuses when |
|---|---|---|
| 1 | armed | the night was not armed |
| 2 | config_integrity | no hash locked at arming, or the config changed since (halts) |
| 3 | underlying_allowed | not in `underlyings` (SPY only in v1) |
| 4 | allowed_structure | structure not in `gate.allowed_structures` |
| 5 | bench_only | a credit structure on a book that can send orders |
| 6 | defined_risk | legs don't form the structure, same contract twice, not a debit, call spread not buying the lower strike, put spread not buying the higher, debit not less than the width |
| 7 | max_loss_per_trade | debit × 100 × quantity > tonight's max loss per trade |
| 8 | max_open_positions | open positions at the limit |
| 9 | max_trades_per_session | entries today at the limit |
| 10 | daily_loss_stop | today's loss reached tonight's daily loss stop |
| 11 | time_window | outside `session.entry_start` – `session.no_new_entries` |
| 12 | no_share_position | any SPY shares held (halts) |
| 13 | market_data_real_time | SPY or a leg not real-time data (halts) |
| 14 | quotes_fresh | SPY older than `gate.halt_quote_age_seconds` (halts) or `max_quote_age_seconds`; a leg older than the latter |
| 15 | strikes_valid | strike not in today's chain or outside the streamed band |
| 16 | entry_price_sane | a leg without bid, crossed, spread wider than `gate.max_quote_spread`; limit above the decision's ceiling; above the far side; more than `gate.max_entry_above_mid` above the mid (with the price walk on: up to the far side) |
| 17 | friction_within_limit | round-trip friction per contract = 2 × legs × commission + 2 × (limit − mid) × 100, above `gate.max_friction_fraction` of what the entry pays |
| 18 | exit_plan_valid | stop not below entry, target not above, target above a spread's width, etc. |
| 19 | flat_before_bell | flatten or the time exit is not `session.flatten_margin_minutes` before the options' last trade |
| 20 | no_agent_quantity | the answer carries a size field |
| 21 | event_window | a market-event rule blocks new entries now |
| 22 | bracket_attached | no broker-held stop and target |

Adjusting an exit (`evaluate_adjustment`): tightening is never blocked; loosening only within the max loss.

## 4. Money: fund, limits, sizing

- **Fund** (`core/capital.py`): owner's starting amount (`gate.trading_capital_usd`) + net P&L of the bot's closed
  trades since `gate.trading_capital_since`, after commissions, up to last night.
- **Tonight's limits**: max loss per trade = min(`gate.max_loss_per_trade` ceiling, `max_loss_per_trade_fraction` ×
  fund); daily loss stop = min(`gate.daily_loss_stop` ceiling, `daily_loss_stop_fraction` × fund). A ceiling may be
  `none` (percentages only). The owner's current choice: **20% a trade, 40% a night, no US$ ceilings**.
- **Floor**: below `gate.trading_capital_floor_usd`, or a limit under a cent, no night starts.
- **Quantity** (`core/sizing.py`): the most whole contracts whose worst case (the whole debit × 100) fits the max
  loss per trade; 0 means no trade. With the price walk, sized at the walk's top price.
- **Size view** (owner-approved 2 Nov, `agent.size_view: use`): quantity × view, rounded down; below 1 contract,
  no trade. Can only lower the size.
- **Limit price**: the lowest of the far side, mid + `gate.max_entry_above_mid`, and the decider's
  `max_entry_price`, rounded down to the tick.
- **Price walk** (owner-approved 3 Nov, `orders.walk_fractions`, e.g. 0.25, 0.5, 0.75, 1): try k's limit =
  mid + f × (far − mid), re-priced every `orders.requote_seconds`, never above the decider's ceiling; each step
  re-checked by the gate.

## 5. The night (`core/session.py`, `core/preopen.py`)

```
pre-open ─ checks fail ─▶ no session ─▶ report
   │ pass, entry_start
trading ─▶ no_new_entries ─▶ flatten ─▶ verify zero ─▶ report
   └── halt ──▶ halted ──▶ flatten (a halt never re-arms)
```

- Pre-open (any failure → no session, nothing sent): armed, config unchanged since arming, the gateway's account
  matches the config's mode, real-time data, today's expiry/strikes/last trading time/tick loaded, flat (no
  positions or orders), the events calendar covers tonight, the running code is the armed release, the fund is
  above the floor. Half-days and moved closes are refused by `night_refusals`.
- On every quote, code runs without asking the decider: broker-held stop/target (SimBook on the bench),
  invalidation and time exits (`exits.py`), waiting-entry triggers (`pending.py`), the daily loss stop.
- Flatten at `session.flatten` (before the options' last trade by the margin); `flatten.py` buys back short legs
  first, then sells long legs; then verify zero options **and** zero shares with IBKR. Shares at any time → flatten
  and halt.
- Reconcile (`reconcile.py`): any difference between IBKR and the book → flatten and halt.

## 6. When the decider is asked

- `agent.ask_on: interval` (default): every `agent.decision_interval_seconds`.
- `agent.ask_on: events` (agent only; a rule reads every interval): at `entry_start`; when a waiting entry fires,
  lapses or is cancelled; when SPY moves `events.move_fraction` within `events.move_minutes`; when a position gets
  `events.position_progress` of the way to its target or stop; optional heartbeat; at most
  `events.max_calls_per_night`; no asks once tonight's entries are used and nothing is open.
- Deadline `agent.deadline_seconds`; after `agent.max_consecutive_failures` the night does
  `agent.on_repeated_failure` (`rule`, `stand_aside` or `halt`); spend capped by `agent.max_spend_per_night_usd`.

## 7. The fixed rules in use (`agent/rule.yaml`, owner-approved 31 October)

`name: stand_aside` is the release's baseline today (never trades). The other two are measured on the bench.

**opening_range**: range from bars 09:30–10:00 ET. The first time SPY's mid trades above the range high → calls;
below the low → puts. Strikes: the nearest strike past the mid (bought) + the next one out (sold), a debit spread.
Price: the far side (ask of the bought leg − bid of the sold leg). Stop = 0.5 × price; target = 2 × price, capped at
the spread's width. Invalidation = the other side of the range. Out by 15:00. One attempt a night.

**intraday_momentum**: SPY's move from the first bar at/after 09:30 to the close of the last bar starting before
10:00. At the first decision at/after 15:30: if the move ≥ 0.2% of the start price, calls after a rise, puts after a
fall; same strikes, price, stop and target as above; invalidation at the window's start price; out by 15:50. One
attempt a night.

**range_fade, midday_range, trend_pullback** (built and approved 3 November, on the menu):
a failed opening-range break traded the other way; the range break on a midday window; buying a pullback in the
morning's trend. Suggested numbers and ready-to-paste bench candidates: `docs/decisions/PROPOSAL_2026-11-03_new-setups.md`.

**band_reversal** (built 3 November): a completed candle (of `bar_minutes`, built from the 1-minute bars) closing
outside its Bollinger band with the moomoo-formula RSI past the owner's level, optionally confirmed by NEW0's
看顶 / 看底 (the owner's oscillator, formula in the dashboard repository), traded back the other way. Its numbers are
the owner's and are kept out of the repository (blank in `agent/rule.yaml`); the owner runs it from their own bench
file. With `history_sessions`, earlier sessions' bars are carried in (`core/history.py`,
`docs/decisions/DECISION_2026-11-03_history-carry-over.md`), so long candles (15 minutes) start warmed up.

**noise_breakout** and **gap** (built 3 November, numbers blank): the noise-area intraday momentum of Zarattini,
Aziz & Barbon (2024) and the opening gap (fade or follow), both on earlier sessions carried in. Suggested numbers,
condor numbers for the bench, and the GEX plan: `docs/decisions/PROPOSAL_2026-11-03_quant-setups.md`. A trend
filter from support and resistance on longer charts is available to `band_reversal`
(`docs/decisions/DECISION_2026-11-03_trend-filter.md`).

**premium_selling**: bench only (credit spreads / iron condors); the gate refuses it on any book that can send orders.
All its numbers are blank.

## 8. The bench (how strategies are tested, `core/bench.py`, `bench.py`, `replay.py`)

- Nights from Databento (one quote a minute) and own recordings; split once by date into development (170 nights,
  tune freely) and sealed evaluation (79 nights, every look counted in an append-only ledger, owner only).
- Each night replays the same engine with a SimBook: an entry is accepted only if its limit reaches the far side,
  then waits for the next quote; if the far side moved past the limit it is **missed**, otherwise it fills at its
  limit (never better). Stops, targets and exits fill the same unflattering way. Commissions per leg each way.
- Balance compounds night to night with the same fund rules. A provider error stops an AI run and keeps no night.
- Runs are cached by a fingerprint of the code (top-level `.py`, `adapters/`, `core/`, `agent/`, `data/`) so a night
  is never paid for twice.

**Results so far (development nights, US$1,000 measuring run, before the price walk):**

| | trades | wins/losses | profit factor before / after costs | net |
|---|---|---|---|---|
| opening_range (breakout) | 72 | 23 / 49 | 0.84 / 0.69 | −35% |
| intraday_momentum | 7 | 2 / 5 | 0.68 / 0.55 | −5% |

Breakout has no edge before costs. Momentum is unmeasured (most signals refused by the friction check, half the rest
missed). 65 of 134 breakout orders missed the limit, which led to the price walk. AI candidates on their own judgement
are not being run further (owner, 3 November): a general model has no trained strategy. Gemini ran 2 nights only.

## 9. The rethink: the rule menu (approved and built, 3 November)

**Built:** `docs/decisions/DECISION_2026-11-03_rule-menu.md` says exactly what was built, what is logged, and how to
undo it. In short: `agent/rule.yaml` has a `menu` block (`opening_range`, `intraday_momentum`); with
`decides: menu` in the agent profile and the prompt `agent/prompts/v3-menu.md`, code offers each setup's whole trade
when its condition is met, the AI answers `pick` or `stand_aside`, and a pick becomes that setup's own `enter`
through every check as before (`core/decision/menu.py`, `core/engine.py` `_offer`). Rule `name: menu` takes every
setup with no AI, the baseline. Screen work is handed to Antigravity:
`docs/handovers/HANDOVER_2026-11-03_antigravity-ui.md`.

The original proposal, for the record:

1. **Code computes setups.** A menu of fixed technical setups (for example opening-range break, momentum, a
   VWAP reclaim, a range fade), each with owner-approved numbers in a YAML file like `agent/rule.yaml`. Every bar,
   code works out each setup's state (armed / triggered / not), its exact strikes, price, stop, target,
   invalidation and time exit, using the existing `_entry` logic in `core/decision/rule.py`.
2. **The AI only chooses.** It reads the snapshot plus the menu and answers `pick: <setup id>` or `none`, with an
   optional size view (0–1) and a reason. It cannot change a strike, a price or an exit.
3. **The gate and code stay as they are.** All 22 checks, sizing, brackets, flatten and reconcile unchanged.
4. **The bench compares**: each setup alone, all setups always, the AI picking, and `stand_aside`, on the same
   nights, after costs.

Why: the AI's answers become cheap and fast to check, the strategy is testable without the AI, and the AI adds value
only if its picks beat "take every setup". Rules 1–3 of `CLAUDE.md` still hold (code sizes, no defaults, fail
closed). Rule 1's wording in `CLAUDE.md` now says the menu agent only picks.

## 10. Config keys

Required (missing → the config refuses to load, no defaults): `mode`, `underlyings`, `eventlog`,
`gateway.{host, port, engine_client_id, order_client_id, watchdog_client_id, daily_restart}`,
`session.{entry_start, no_new_entries, flatten, flatten_margin_minutes}`,
`gate.{allowed_structures, max_loss_per_trade, max_loss_per_trade_fraction, daily_loss_stop,
daily_loss_stop_fraction, max_open_positions, max_trades_per_session, max_quote_age_seconds,
halt_quote_age_seconds, max_quote_spread, max_entry_above_mid, max_friction_fraction, commission_per_contract,
trading_capital_usd, trading_capital_since, trading_capital_floor_usd}`,
`data.{market_data_type, max_market_data_lines, strike_band_half_width, recentre_move, record_from}`,
`agent.{decision_interval_seconds, deadline_seconds, max_consecutive_failures, on_repeated_failure,
max_spend_per_night_usd}`, `orders.{requote_seconds, max_requotes}`, `events.{calendar, rules}`,
`watchdog.{heartbeat_seconds, stale_seconds}`.

Optional (left out = the older behaviour): `agent.ask_on`, `agent.events`, `agent.max_waiting_entries`,
`agent.size_view`, `orders.walk_fractions`. See `docs/guides/CONFIG_WORKSHEET.md`. In the agent profile, optional
`decides` (`free` when left out, or `menu`).

## Test results

`results/TEST_RESULTS.md`: the code's tests (992 passed with the menu, full list in `results/pytest_full.txt`), the bench
results on the 170 development nights, and the AI model checks. `results/` also holds the laptop session's report.

## 11. Files in `source/`

Copies as of the rule-menu commit (3 November; `git log -- handover/` shows it); `MANIFEST.sha256` lists each file's
hash. Do not edit the copies; work in the real
paths.

| Part | Files |
|---|---|
| Data and market state | `core/market.py`, `bars.py`, `band.py`, `parity.py`, `delay.py`, `clock.py`, `market_hours.py`, `events.py`, `data/events.yaml` |
| Decision | `core/decision/bundle.py` (snapshot), `contract.py` (format), `validate.py` (sense), `agent.py` (AI call), `profile.py`, `rule.py` (fixed rules, the menu), `menu.py` (offers and picks), `agent/rule.yaml`, `agent/profile.yaml`, `agent/prompts/v1.md`, `v2-plan.md`, `v3-menu.md` |
| Engine | `core/engine.py` (the loop), `pending.py`, `exits.py`, `session.py`, `preopen.py` |
| Risk and money | `core/gate.py`, `sizing.py`, `capital.py`, `config.py`, `config/preview.example.yaml` |
| Execution | `core/orders.py`, `book.py` (SimBook), `flatten.py`, `reconcile.py` |
| Testing | `core/bench.py`, `bench.py`, `replay.py`, `config/bench.example.yaml`, `arm.py` |

Tests that pin this behaviour live in `tests/` (not copied): `test_gate.py`, `test_sizing_exits.py`,
`test_capital.py`, `test_engine.py`, `test_engine_orders.py`, `test_decision.py`, `test_rule.py`,
`test_plan_ahead.py`, `test_size_view.py`, `test_price_walk.py`, `test_bench.py`, `test_replay.py`,
`test_flatten.py`, `test_reconcile.py`, `test_session.py`, `test_preopen.py`, `test_menu.py`. 992 tests pass with the
rule menu.

## 12. Rules for the next agent

- Never run `run.py`, `paper_check.py`, `shadow.py` or `watchdog.py`; never touch Prod or `config/prod.yaml`.
- Never commit `config/*.yaml` (other than examples), keys, account numbers, `*.db` or recordings.
- No new default numbers in code. A new setup's numbers are blank until the owner fills them.
- Don't run the sealed evaluation nights; that's the owner's call.
- A change to a safeguard or to rule 1 needs a decision note in `docs/decisions/` and the owner's approval first.
- `pytest` must pass before a push.
