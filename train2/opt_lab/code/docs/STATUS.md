# Status

The page with the same content, updated each morning (Brisbane): https://claude.ai/artifact/Sxdd5x2mKvYCFLL4spEqh8
(source: `docs/status/index.html`).

## As of Tuesday 3 November 2026 (Brisbane)

**In one line:** everything is built and tested against a simulated market and a simulated IBKR, and the first real
night is recording on your laptop (paper account, read-only); nothing has traded.

**Where:** 1 Build the bot (done) → **2 Record real nights (recording since 30 October)** → 3 Shadow nights →
**4 Bench (breakout: no edge; the AI next)** → 5 Paper checks → 6 Paper trading (40 nights, 30 trades) → 7 Live at minimum size, only if it passes.

**Waiting on you**
- New, 3 November: after momentum's measuring run finishes, `git pull` on the laptop; then set the fund (your 20% and
  40% need about US$215 or more, on top of the US$500 for data), its start date and floor; check a list of past CPI,
  Fed and jobs dates (November 2025 to October 2026) against the official pages, so the bench can see event days.
- New, 2 November: when the two bench runs (breakout, momentum) finish, send Claude the Strategy Lab's Bench tab
  (double-click `0DTE.cmd`) and the refusal reasons from its Nights tab, to see why the bot doesn't trade. Your
  config is in and `arm.py --env preview --check` passes (fund US$65, US$45.50 a trade, US$32.50 a night, floor
  US$32.50); the config item below is done, and the Databento download is imported (249 nights).
- Config numbers: `docs/guides/CONFIG_WORKSHEET.md`; check with `arm.py --env preview --check`.
- Saturday morning, after the first recorded night: send Claude `record.py --env preview --summary`; `git pull`;
  add `record_from: '07:30'` under `data:` in `config/preview.yaml` (recording now includes SPY options' pre-market
  session; without the line the recorder stops and says so); move the recordings to the laptop's second drive (D:),
  with Claude's steps; set up the weeknight recording task at 9 pm. The fixes of 30–31 October arrive with that
  `git pull`; leave Friday's recorder running until it stops by itself.
- Real-time data: IBKR cancelled the live account's real-time subscriptions on 30 October (its balance is below
  their minimum). On the first night the options still came real-time and SPY delayed, about 15 minutes apart; once
  the options go delayed too, both run about 15 minutes behind. Fine for testing the setup and rough research, never
  for judging trades. Paper trading needs real-time data again: the live account's minimum balance plus the
  subscriptions (`docs/COSTS.md`), when the owner chooses.
- Decided 31 October: the rules' starting numbers (written in), the cost limit (built: $0.65 a contract, 15%),
  bench-only option selling (built: credit spreads and iron condors on the simulated book, never sent), and the config (`PROPOSAL_2026-10-31_config.md`), with your change: the bot
  uses only its own fund, A$100 (about US$65), and both money limits are shares of it (built: 70% a trade, 50% a
  night, under US$50 and US$100 ceilings). Still yours: paste the three config blocks, check US$65 is the right
  figure for A$100, and pick the start date. `arm.py --env preview --check` then shows the fund and tonight's limits.
- Optional: design the screens with Claude Design, from the eleven prompts in `docs/design/CLAUDE_DESIGN_PROMPTS.html`
  (prompt 1, the design system, first); send Claude the link of a design you like.
- Your call, when you want: how to hear about a problem at night (review R26, deferred); whether arming should refuse
  an IB Gateway restart within an hour of the session (now a warning in `arm.py --check`); the low review findings
  that need a choice (`docs/research/REVIEW_2026-10-30.md`).
- When you fill your config's event rules, add `jobs: {mode: flag_only}` (the jobs-report dates are checked).
- Before 15 December: install the latest stable IB Gateway (IBKR notice 2172 in the first recording: version
  1048.1 stops being supported then; 1050.1 or later).
- Later: the Fed's 2027 meeting dates (a screenshot of federalreserve.gov's FOMC calendar for 2027 is enough), so the
  event calendar can run past 31 December; the 2027 CPI dates are in.
- Run the laptop AI setup (free, possible today): install Ollama, then
  `powershell -ExecutionPolicy Bypass -File tools\setup_local_model.ps1`, and send Claude what it prints.
- Download the Databento sample (possible today; the free credit pays): SPY's options with their definitions, and
  SPY's own quotes, for the same dates; settings in `docs/guides/DATABENTO_SAMPLE.md`. Then
  `tools\import_databento.py` turns it into past nights that replay and the bench can run on, before the paper
  account exists.
- Later the bench numbers (`config/bench.example.yaml`) and, optionally, the opening-range rule's numbers.

**Strategies:** the AI agent (decides each interval within your limits; can leave conditional entries); stand aside
(the default baseline, never trades); opening-range breakout (ready, numbers blank). Win rates: none measured yet; no
real night has been recorded.

**Speed (measured, simulated market):** risk gate 0.06 ms; trigger crossed → order about 2 ms; AI answer → four
orders handed to the broker about 5 ms. An AI decision takes seconds, almost all of it the model; then up to about
1 s until the engine's next look. Rerun: `python tools/timing.py`.

**AI cost per month, one call a minute (8,190 calls, about 2,000 tokens in and 500 out each):** GPT-5 nano $2.50,
Qwen Flash $3.30, Gemini Flash-Lite $3.30, Claude Haiku 5.5 $3.70, DeepSeek $3.40–8.90, Qwen Plus $13–21, Qwen Max
$57, Claude Sonnet 5.5 $74, Claude Opus 5.5 $147. Non-Claude prices are unconfirmed (aggregator sites). Which model
decides better is not known until the bench compares them on recorded nights; since 30 October the bench can run
Qwen, DeepSeek, OpenAI and Gemini models beside Claude.

**Budget (yours, 30 October):** A$200 a month from 13 November, about US$130. Run lean, the project costs about
A$7–75 a month before any live trade (`docs/COSTS.md` §0); the nightly AI cap × about 22 nights bounds the AI.

**What testing costs in AI credits:** recording, rule-only shadow nights, replays and rule candidates are free. The
cheapest path to promotion with a cheap model every minute (10 shadow nights, a 3-model bench on 10 nights, 40 paper
nights) is about $12 in all; with Sonnet about $165, with Opus about $330. The nightly spend cap and the bench budget
stop it from costing more. Details: `docs/COSTS.md` §6a.

**Free AI where possible:** the rules ($0); Groq's free Qwen (about 80 calls a night: ask every 5 minutes);
OpenRouter's free models (50 calls a day, 1,000 after a one-off US$10); Gemini's free tier (limits in AI Studio); a
Qwen on your own computer (no limit, needs a capable machine). All through the same connector; trade-offs in
`docs/research/AI_MODELS_2026-10-29.md`.

**Local AI, free per call:** Qwen through Ollama on your own computer (`docs/guides/SETUP_LOCAL_MODEL_WINDOWS.md`);
`tools/model_check.py` measures how fast it answers and whether its answers are valid, and runs today, without the
paper account.

**Independent review (30 October):** four fresh reviewers found 26 problems the tests could not see, because the
simulated IBKR never lags. All 3 critical and all 9 high ones are fixed, each with a test that fails without the
fix: a restart could flatten the wrong account; the engine and the watchdog could flatten at once into naked
shorts; a reconnect to IB Gateway never worked; plus open-position counting, partial exits, frozen prices on held
legs, crashes on finished orders, the armed config and release, the leg-by-leg flatten's timing, arming night one,
and a missing package. All the medium ones are fixed too (30–31 October) except R26, night alerts, which waits on
your choice: working entries cancelled at the cut-off and re-quotes re-checked by the gate; a failed answer cancels a
pending entry; malformed answers never crash; every entry keeps a broker-held stop; no entry through its own
invalidation; replays decide when live did, without lookahead; the bench reuses only matching results and never
loosens your limits; the scorecard checks A3 and the baseline; replay refuses nights live would refuse; reconnects
before the open; IBKR's connection codes acted on; paper nights as services. Three low ones are fixed; the rest are
listed in `docs/research/REVIEW_2026-10-30.md`. The Interactive Brokers connector it found in your Claude settings is
disconnected (owner, 30 October; rule 10). 887 tests pass.

**Done in the last day (2–3 November):** breakout measured over 170 nights at a US$1,000 pretend fund: 72 trades,
23 wins, profit factor 0.84 before costs and 0.69 after (no edge; your bar is 1.3); the plan-ahead design (plans of
up to two waiting entries, one cancels the other; asking on events) and the AI's size view (only lowers code's size),
both your yes and off until switched on; limits as percentages only (`none` caps); one-click recording and the Lab's
new look; LM Studio support; a tool to compare a recorded night with Databento's. 945 tests pass.

**Before that (1–2 November):** 249 past nights imported from Databento (3 November 2025 to 29 October
2026; 170 development, 79 sealed); the Strategy Lab (`0DTE.cmd`: tonight, nights, bench results, buttons for the
usual commands; reads only, laptop only); the fund floor (below US$32.50 no night starts and the bench stops that
strategy); harder simulated fills (next quote, missed if the price moved past the limit) with Sharpe, Sortino,
payoff and results by kind of day; the bench about twice as fast with a line per night; a short AI-role brief for
Gemini's review, whose three suggestions were approved and built. 907 tests pass.

**Earlier:** bridge 3 (`replay.py --shift-delayed`, `shift_delayed` on the bench, and the recorder
staying on after the close on delayed data, by each night's delay measured from its trade times); the first night
studied (SPY 15 minutes late; trading costs 11–17% a round trip, about half the estimate); the delayed-and-live data page in 13 diagrams (`docs/DATA_BRIDGE.html`) and eleven
Claude Design prompts (`docs/design/CLAUDE_DESIGN_PROMPTS.html`), both published; the strategy review
(`docs/research/STRATEGY_REVIEW_2026-10-31.html`) and the system
map (`docs/SYSTEM_MAP.html`), both published; from the review's approved recommendations 1, 2 and 4: the night study
(`tools/night_study.py`, one night or one line per night: spreads, costs, SPY's range and how late it was, no AI),
SPY's price from the real-time options for replay and the bench (`--spot-from-options`, for nights like Friday's),
an intraday-momentum rule (numbers yours), proposed starting numbers for both rules, and an AI playbook draft kept
switched off; decision notes for recommendations 3 and 6; the first real night recording (87,000 quotes in its first minutes); the recorder's
window and summary in plain words (one line per kind of IBKR notice, and a night with real-time options and delayed
SPY explained); the review fixes above; replay fix (a decision on the minute sees that minute's quotes, so one-a-minute data
works); the rest of 2026's CPI and FOMC dates, for you to check; Databento importer (past 0DTE nights from a CSV download, for replay and the bench;
guide `docs/guides/DATABENTO_SAMPLE.md`); one-step laptop AI setup (script, test profile `agent/profile.local.yaml`, `--profile` on
shadow and replay); local AI through Ollama with a speed check; free AI options; Qwen connector (also DeepSeek, OpenAI, Gemini); research bench; AI call off the quote
path; market-event flags; opening-range rule; paper-check script; config worksheet.
