# Handover: to a Claude Code session on the owner's laptop (2 November 2026)

From the cloud session that built the Strategy Lab, the bench, the bot's fund and the Databento importer. This
session runs on the owner's Windows laptop, where the data lives (`D:\0dte\...`), so it can read results the cloud
session could not. The owner reads on a phone in Brisbane and English is a second language: short, plain steps.

## Safety first (in addition to CLAUDE.md)

- **Research only on this laptop.** Run only: `arm.py --check`, `record.py` (read-only recorder, paper login) and
  `record.py --summary`, `replay.py`, `bench.py`, `tools\night_study.py`, `tools\check_databento.py`,
  `tools\model_check.py`, `lab.py`, `git pull`. **Never run `run.py`, `paper_check.py`, `shadow.py` or
  `watchdog.py`** without the owner asking for that exact command in this session: `run.py` and `paper_check.py`
  can place paper orders, and the other two belong to a live night. Never touch `config\prod.yaml` or anything for the live account.
- **Never open, print or copy** the env file with credentials, account numbers or API keys. Do not commit
  `config\*.yaml`, `*.db`, recordings or anything under `D:\`.
- **Sealed nights are the owner's alone.** Do not run `bench.py --set evaluation` (a counted look at the 79 sealed
  nights) unless the owner asks for it in this session.
- Do not change limits, the floor or any safeguard. Proposals go in `docs/decisions/` and wait for the owner.

## Where things stand

- Main branch, 919 tests. The latest work: the Strategy Lab's dark look, the recording card (one click to record,
  weeknight switch), the design-bot changes, LM Studio support (`agent\profile.lmstudio.yaml`).
- Data: `D:\0dte\databento\databento.db`, 249 nights (20251103 to 20261029), split 170 development / 79 sealed, 0
  looks at sealed. Recordings from the paper account: the event log in `config\preview.yaml` (`eventlog:`).
- The owner's fund: US$65 (A$100), max loss per trade 70% (US$45.50, ceiling US$50), daily loss stop 50% (US$32.50,
  ceiling US$100), floor US$32.50, commission US$0.70 per contract per leg each side.
- **Bench result so far:** breakout and momentum both lost money on the development nights at US$65. Likely cause
  to check first: the bench stops a strategy for good once the fund is under the US$32.50 floor, which one or two
  normal losses do, so each was probably judged on 1–3 trades.

## What to do, in order

1. **Read the bench results already on disk first, before any `git pull`**: newer code changes the bench's
   fingerprint, and then the next bench run replays every night again. `git status` (look only), then
   `.venv\Scripts\python bench.py --spec config\bench.yaml --set development --only breakout,momentum`, which
   reuses the saved nights and prints in seconds; the per-night files are in the folder next to the spec's `ledger`
   file, named `<ledger name>-runs`. Report per strategy: nights run before it stopped, trades, wins and losses,
   gross before commissions, commissions, how each night ended, and the gate's refusal reasons (`entry_rejected`
   events in the night files). Answer: did it lose before costs, or only after; did the floor stop it early; were
   most entries refused, and by which check?
2. **Then update.** If `git status` showed `core\decision\agent.py` or `agent\profile.local.yaml` modified, those
   are an earlier hand edit (Gemini's) that the cloud session replaced properly: tell the owner, and with the
   owner's yes run `git restore core\decision\agent.py agent\profile.local.yaml`. Then `git pull`.
3. **The measuring run** (the owner agreed to it): copy `config\bench.yaml` to `config\bench-measure.yaml`, set
   `starting_balance_usd: 1000` in the copy (nothing else), then
   `.venv\Scripts\python bench.py --spec config\bench-measure.yaml --set development --only breakout,momentum`
   (about 25 minutes a strategy). Each trade stays about one spread (the US$50 ceiling), but the floor is far away,
   so all 170 nights are measured. Report the same figures, and the profit factor over all trades. Note: the daily
   loss stop becomes US$100 instead of US$32.50 here.
4. **The free local model**: `.venv\Scripts\python tools\model_check.py --calls 5 --deadline 120 --profile
   agent\profile.local.yaml` (Ollama; thinking off by itself). Target 5 of 5 usable. With LM Studio instead: the
   owner must switch the model's thinking off in LM Studio first, then use `agent\profile.lmstudio.yaml`.
5. Write what you found in a new `docs\handovers\HANDOVER_<date>_laptop-results.md` (figures, no account numbers,
   no amounts beyond those above), commit it and push, so the cloud session can read it.

## Waiting on the owner (do not build until they answer)

- `docs\decisions\PROPOSAL_2026-11-02_ai-plans-ahead.md`: the AI plans ahead (up to two waiting entries, one cancels
  the other), asked on events, and the AI's size view (a change to rule 1: it may only lower code's size).
- A Kronos forecast study (offline, no bot change) was offered; not yet approved.
