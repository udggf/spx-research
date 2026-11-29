# 0DTE Workbench

Unattended SPY 0DTE options trading on Interactive Brokers inside hard limits the owner sets while awake.
The agent decides, the risk gate checks, code executes. Preview runs on a paper account; Prod runs on a live
account and only takes a release the owner has promoted.

Status: **M1** (clock, config, arming), **M4a** (read-only quote recorder), **M2** (risk gate), **M3** (event log,
state machine), **M4** (positions, open orders, pre-open checks), **M5** (decision layer and shadow mode), the first
part of **M8** (replay of recorded nights), **M6** (order manager) and **M7** (flatten, watchdog and the trading-night
runner). Everything that places orders is tested against a simulated broker; the first Preview night waits for the
paper account and the paper checks in `docs/ARCHITECTURE.md` §3.

Recording on your own Windows computer: [`docs/guides/SETUP_RECORDING_WINDOWS.md`](docs/guides/SETUP_RECORDING_WINDOWS.md).
On a cloud server: [`docs/guides/SETUP_PREVIEW_SERVER.md`](docs/guides/SETUP_PREVIEW_SERVER.md).
Past nights bought from Databento, for replay and the bench: [`docs/guides/DATABENTO_SAMPLE.md`](docs/guides/DATABENTO_SAMPLE.md).

How the pieces connect: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md). What it costs: [`docs/COSTS.md`](docs/COSTS.md).

- Operating rules: [`CLAUDE.md`](CLAUDE.md)
- Design: [`docs/SPEC.md`](docs/SPEC.md) (v0.1, SPY first)
- Milestones: [`docs/KICKOFF.md`](docs/KICKOFF.md)
- Preview → Prod criterion: [`docs/PROMOTION.md`](docs/PROMOTION.md) (confirmed by the owner 2026-10-29)
- Decision record: `udggf/Dashboard-V.001`, `docs/decisions/DECISION_2026-10-29_0dte-autonomous-workbench.md`

## Tests

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

## Arming (each evening, on the server)

Filling in the config: [`docs/guides/CONFIG_WORKSHEET.md`](docs/guides/CONFIG_WORKSHEET.md) explains every value;
`arm.py --env preview --check` lists everything arming would refuse, without arming. Arming needs a clean,
tagged release: your choices in `agent/profile.yaml`, `agent/rule.yaml` and `data/events.yaml` go to Claude, who
commits and tags them; then `git fetch --tags && git checkout v1` (the worksheet explains).

```bash
cp config/preview.example.yaml config/preview.yaml   # once; then fill in every null
.venv/bin/python arm.py --env preview
```

It refuses, and records nothing, if any value is missing or invalid, if today is not a trading session, if
entries would start before the open or the flatten falls inside your margin before the close (early closes
included), if it is already past the entry start, or if the checkout is not a clean, tagged release.

## Shadow nights (live data, nothing sent)

```bash
.venv/bin/python arm.py --env preview                 # each evening, as for a trading night
.venv/bin/python shadow.py --env preview --rule-only  # the rule baseline decides; no model, no cost
.venv/bin/python shadow.py --env preview              # the agent decides: fill agent/profile.yaml and set
                                                      # ANTHROPIC_API_KEY in the env file first
```

The connection is read-only. Every decision, gate check and simulated trade goes to the event log, and the night's
quotes are recorded for replay. It needs the whole config filled, including the `agent` section, and the bar settings
in `agent/profile.yaml`.

## Replaying a recorded night

```bash
.venv/bin/python replay.py --env preview --day 2026-11-02 --rule-only    # the rule baseline: free
.venv/bin/python replay.py --env preview --day 2026-11-02                # the agent answers a shadow night logged
.venv/bin/python replay.py --env preview --day 2026-11-02 --fresh-agent  # ask the model again: costs money
```

It prints the night's report and writes its own log under `replay/`, never into the night's log. A night recorded on
delayed data runs with its quotes treated as real-time and says so at the top; it is never promotion evidence.

## The paper checks (once, on the paper account, during the session)

```bash
.venv/bin/python paper_check.py --env preview --contracts <n> --closeout-after-minutes <m> --stop-test
```

It tries the engine's exact bracket on the paper account and reports how IBKR handled each part, then cleans up.

## A Preview trading night (paper account; once the paper checks pass)

```bash
.venv/bin/python arm.py --env preview          # each evening, by you: checks and hash-locks tonight's config
```

On the server, the watchdog, the engine and the morning report then run as systemd services on timers
(`docs/guides/SETUP_PREVIEW_SERVER.md` §7), so a dropped SSH connection or a closed laptop stops none of them. Never
start them from an SSH shell with `&`: when the connection drops, both die, and the engine's positions are left
without the watchdog. To watch one by hand, use `journalctl -u engine-preview -f`.

`run.py` writes the night's report at the end (the report service also saves it each morning). Prod (`--env prod`) is started only by you, on the Prod host, with a
release that has passed `docs/PROMOTION.md`; never from a Claude session.

## The morning report and the scorecard

```bash
.venv/bin/python report.py --env preview               # the latest night, every item listed
.venv/bin/python report.py --env preview --scorecard   # docs/PROMOTION.md: every Preview trade re-priced at the far side
```

## The research bench: which candidate leaves the most in the account

```bash
cp config/bench.example.yaml config/bench.yaml        # once; fill in every null
.venv/bin/python bench.py --spec config/bench.yaml --split
.venv/bin/python bench.py --spec config/bench.yaml --set development
.venv/bin/python bench.py --spec config/bench.yaml --set evaluation --only <name>   # a counted trial
```

Candidates run on recorded nights from your starting balance; they are ranked by the ending balance after
commissions and the AI bill, with the drawdown and worst night beside it. Rules: `docs/research/BENCH_PLAN.md`.
