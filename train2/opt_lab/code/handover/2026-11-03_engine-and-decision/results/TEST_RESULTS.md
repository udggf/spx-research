# Test results (3 November 2026)

Three kinds of results: the code's own tests, the bench (strategies replayed on past nights), and the AI model
checks (does a model give usable answers, and how fast). Updated after the rule menu was built (3 November).

## 1. The code's tests (pytest)

**992 passed, 0 failed** (this cloud session, Linux, Python 3.13): 956 before the rule menu, plus 36 for it
(`test_menu.py` and one bench test).
Full list, one line per test: `pytest_full.txt`. Run again with `python -m pytest -q` from the repository root.

Most relevant to the engine and decision part: `test_gate.py` (every check has a pass and a fail test),
`test_sizing_exits.py`, `test_capital.py`, `test_engine.py`, `test_engine_orders.py`, `test_decision.py`,
`test_rule.py`, `test_plan_ahead.py`, `test_size_view.py`, `test_price_walk.py`, `test_bench.py`, `test_replay.py`,
`test_flatten.py`, `test_reconcile.py`, `test_session.py`, `test_preopen.py`, `test_drills.py` (fault injection),
`test_menu.py` (the rule menu).

| File | Tests passed |
|---|---|
| `tests/test_agent.py` | 31 |
| `tests/test_arm.py` | 24 |
| `tests/test_async_agent.py` | 7 |
| `tests/test_band.py` | 16 |
| `tests/test_bench.py` | 25 |
| `tests/test_capital.py` | 22 |
| `tests/test_check_databento.py` | 5 |
| `tests/test_clock.py` | 6 |
| `tests/test_compare_sources.py` | 3 |
| `tests/test_config.py` | 171 |
| `tests/test_databento.py` | 27 |
| `tests/test_decision.py` | 57 |
| `tests/test_delay.py` | 5 |
| `tests/test_drills.py` | 26 |
| `tests/test_engine.py` | 38 |
| `tests/test_engine_orders.py` | 7 |
| `tests/test_eventlog.py` | 14 |
| `tests/test_events.py` | 11 |
| `tests/test_feed_check.py` | 3 |
| `tests/test_flatten.py` | 6 |
| `tests/test_gate.py` | 93 |
| `tests/test_ibkr.py` | 39 |
| `tests/test_keepawake.py` | 3 |
| `tests/test_lab.py` | 7 |
| `tests/test_lab_recording.py` | 7 |
| `tests/test_local_model.py` | 16 |
| `tests/test_market.py` | 11 |
| `tests/test_menu.py` | 35 |
| `tests/test_openai_backend.py` | 26 |
| `tests/test_orders.py` | 23 |
| `tests/test_paper_check.py` | 6 |
| `tests/test_plan_ahead.py` | 15 |
| `tests/test_premium.py` | 15 |
| `tests/test_preopen.py` | 22 |
| `tests/test_price_walk.py` | 6 |
| `tests/test_reconcile.py` | 5 |
| `tests/test_recorder.py` | 31 |
| `tests/test_replay.py` | 10 |
| `tests/test_repo.py` | 17 |
| `tests/test_report.py` | 7 |
| `tests/test_rule.py` | 16 |
| `tests/test_run.py` | 15 |
| `tests/test_session.py` | 21 |
| `tests/test_shadow.py` | 9 |
| `tests/test_size_view.py` | 4 |
| `tests/test_sizing_exits.py` | 19 |
| `tests/test_study.py` | 5 |
| `tests/test_watchdog.py` | 5 |

## 2. The bench: development nights (170 nights, Nov 2025 – Oct 2026, Databento data)

Run on the owner's laptop, starting balance US$1,000 so the floor never stops a run, max loss US$50 a trade, daily
loss stop US$100, commission per contract per leg each way. Code before the price walk (fingerprint
`ae9b4006b6cc`). The 79 sealed nights have **not** been looked at.

| Candidate | Trades | Wins / losses | Before commissions | Commissions | After | Ending | Profit factor before / after | Largest drop | Worst night |
|---|---|---|---|---|---|---|---|---|---|
| never trade | 0 | – | 0 | 0 | 0 | 1,000.00 | – | 0 | 0 |
| opening_range (breakout) | 72 | 23 / 49 | −165.00 | 187.20 | −352.20 | 647.80 (−35.2%) | 0.84 / 0.69 | 474.00 (44.4%) | −30.60 |
| intraday_momentum | 7 | 2 / 5 | −31.00 | 18.20 | −49.20 | 950.80 (−4.9%) | 0.68 / 0.55 | 88.40 (8.6%) | −23.60 |

Orders:
- breakout: 134 sent, 72 filled, 65 missed (the ask moved past the limit), 24 refused (mostly
  `friction_within_limit`, 4 `max_loss_per_trade`).
- momentum: 15 sent, 7 filled, 8 missed, 53 refused (all `friction_within_limit`: spreads of US$15–30 against about
  US$4.60 round-trip friction, above the 15% limit).

By SPY's move that day (thirds of the nights: quiet under 0.77%, big 1.26% or more):

| | quiet | middle | big |
|---|---|---|---|
| breakout | 25 trades, −410.00 | 23 trades, +77.20 | 24 trades, −19.40 |
| momentum | 0 trades | 3 trades, −67.80 | 4 trades, +18.60 |

By weekday, breakout: Mon +2.20, Tue −211.00, Wed −51.20, Thu −38.40, Fri −53.80. 168 nights ended flat; the other 2
were half-days a live night would not start. No night carried a market event (the calendar starts November 2026).

**Reading:** breakout has no edge, even before costs. Momentum is unmeasured (7 trades). The middle third's small
profit was found after looking and is not evidence.

### AI candidates on the bench

- **gemini-plan** (Gemini 3.5 Flash Lite, plan prompt): stopped after 2 nights when the free quota refused the 11th
  call (HTTP 429). 10 calls, all usable. 2 plans made, both fired, 0 filled: the 0.02 cap above the mid set limits
  of 0.39 against asks of 0.42 and 0.43. A missed entry still counted as the night's one trade, so the next 4 calls a
  night could change nothing (since fixed: no asks once the night's entries are used and nothing is open). This led
  to the price walk.
- **qwen-plan** and **deepseek-plan**: not run (owner, 3 November). A general AI model has no trained trading
  strategy, so benching it on its own judgement wastes tokens. The next step is the rule menu (README §9): code
  computes the setups, the AI only picks.

## 3. AI model checks (`tools/model_check.py`, 5 made-up decisions each)

"Usable" means valid JSON that passes the contract and the sense checks. The plan prompt (`v2-plan.md`).

| Model | Usable | Typical answer time | Notes |
|---|---|---|---|
| Gemini 3.5 Flash Lite (free tier) | 5 / 5 | 1.6 s | after a worked example was added to the prompt; earlier 2/5 and 3/5 (targets below the entry) |
| Gemini 3.8 Flash (free tier) | 0 / 5 | – | timeouts at 60 s and HTTP 503 "high demand" |
| Qwen 3.8 Flash (Alibaba, Singapore) | 5 / 5 | 7.2 s | with `thinking: 'off'`; earlier 3/5 (invalidation equal to the trigger, time exit before the trigger) |
| DeepSeek v4.1 Flash (Alibaba) | 5 / 5 | 4.2 s | |
| Qwen 3.5 9B on LM Studio (laptop, free) | 2 / 5 | 19.2 s | thinking on: 0 / 5; too unreliable to judge anything |

The checks show a model can follow the format; they say nothing about whether its trades make money. Only the bench
does that.

## Files here

- `pytest_full.txt`: every test and its result.
- `HANDOVER_2026-11-03_laptop-results.md`: the laptop session's full report (a copy of `docs/handovers/`).
