# CLAUDE.md — 0DTE Autonomous Workbench

Autonomous SPY 0DTE options trading on Interactive Brokers, running unattended
during the US session (Brisbane night). Two environments on the same live IBKR
market data: **Preview** (paper account, candidate release) and **Prod** (live
account, last approved release). Full design: `docs/SPEC.md`. Start here:
`docs/KICKOFF.md`. v1 trades SPY only (owner, 2026-10-29); SPX is a later release.

## Non-negotiable rules

1. **Agent decides, gate checks, code executes.** The agent makes the trading
   decisions (enter / exit / adjust exit / hold / stand aside, direction,
   structure from an allowed menu, strikes, entry price ceiling, exit plan) as
   JSON per `docs/SPEC.md` §6. It never sets quantity — code sizes from the
   max-loss limit. Owner-approved (2026-11-02): with `agent.size_view: use` the
   agent may give a size view, a share from 0 to 1 of code's allowed size, which
   can only lower it (rounded down; below one contract means no trade); never a
   contract count. Owner-approved (2026-11-03): with `decides: menu` in the agent
   profile, the agent only picks one of the setups code worked out from
   `agent/rule.yaml` (or none) and cannot change their strikes, prices or exits.
   The risk gate approves or rejects; the order manager places
   orders. No LLM output ever reaches IBKR directly, and the agent cannot
   change limits.
2. **No default sizes, thresholds or rules in code.** Every limit comes from
   `config/<env>.yaml`, written by the owner. If a value is missing, fail
   closed. Never invent a number, not even "sensible" defaults in tests that
   leak into runtime.
3. **Fail closed.** Any exception, timeout, missing data, stale quote, delayed
   data, malformed agent answer or reconcile mismatch → reject / stand aside /
   halt. Never retry into an order.
4. **Causal only.** Signals, bars and metrics use data with timestamps at or
   before the decision time. No lookahead in live, replay or reports.
5. **Broker is the source of truth.** On every start, reconcile open orders and
   positions with IBKR before doing anything. Unexplained state → flatten + halt.
6. **Every entry is defined risk with a broker-held bracket.** Long options or
   spreads with a known max loss only. Stop and target live at IBKR.
7. **End every session flat, before the bell.** v1 trades SPY only. SPY options
   are American-style and physically settled: a spread left open at expiry can
   become 100 shares per contract held overnight, a loss not capped by the
   debit paid. Hard flatten at the configured time, before the options' last
   trading time, then verify zero option **and** zero share positions with the
   broker. A share position appearing at any time → flatten it and halt. SPX
   (cash-settled) only as its own later release.
8. **Config is locked during the session.** It is hashed at arming; a hash
   change mid-session halts. A halt never re-arms itself.
9. **Preview can never touch Prod.** Separate containers, separate IBKR
   usernames, separate gateways/ports, config and event logs. The engine
   refuses to start if gateway port and config `mode` disagree.
10. **No MCP server with order permissions** is ever installed where Claude can
    reach the live account.

## Conventions

- Python 3.12, `ib_async` for IBKR, `exchange_calendars` for sessions/holidays,
  SQLite (WAL, append-only) for the event log.
- All time internally in America/New_York via one injected clock object
  (`core/clock.py`) so replay and live behave identically. Brisbane time only
  in reports/UI.
- `core/gate.py` is pure functions, no I/O. Every check has a pass test and a
  fail test.
- Every agent prompt and response is logged in full; replay re-uses logged
  answers rather than calling the model again.
- A release = git tag pinning code + agent model + prompt version + input
  bundle version. Changing any of them is a new release.
- Reports list each event individually (each call, gate decision, fill,
  trade). No averages or summary-only views.
- Secrets in an env file outside the repo. Never commit credentials or
  account numbers.

## Workflow

- Develop and test against recorded sessions (`replay/`) during Brisbane day.
- `pytest` must pass, including fault-injection replays, before a release tag.
- New release → deploy to Preview only. Promotion to Prod is a manual owner
  decision; never automate it, never deploy to Prod from a Claude session.
