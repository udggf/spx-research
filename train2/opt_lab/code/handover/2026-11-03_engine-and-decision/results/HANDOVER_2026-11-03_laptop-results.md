# Handover: results from the laptop session (2–3 November 2026)

From the Claude Code session on the owner's laptop, answering `HANDOVER_2026-11-02_laptop-session.md` steps 1 to 4.
Development nights only; 0 looks at the sealed nights. Nothing was changed in code, config limits or safeguards.

## Housekeeping first

- **Hand edits stashed, not restored** (owner's choice): `git stash` entry "hand edits (Gemini) before 2026-11-02
  laptop session". Three files, not two: `core\decision\agent.py` (broken Python: an indentation error, so nothing
  that loads the agent could run), `agent\profile.local.yaml` (pointed at LM Studio, `max_tokens: 1500`) and also
  `core\decision\contract.py`, which filled in `underlying = "SPY"` when the answer left it out (against rule 3, fail
  closed). The saved bench nights must come from clean code, since the edited code could not import.
- Pulled twice: to `ae9b400` after step 1, and to `5da0092` after step 3 (the owner asked to hold the pull until the
  measuring run had finished).
- **The bench's report crashes on the Windows console**: `UnicodeEncodeError` on "→" (cp1252) in `bench.report`, after
  every night has run and been kept. Worked around with `PYTHONIOENCODING=utf-8`. Worth a fix (or a note in the
  guide).
- **Commission in `config\bench.yaml` is US$0.65** a contract a leg a side (US$2.60 a spread round trip), not the
  US$0.70 the earlier handover gives. All figures below use US$0.65.
- **"Reuses the saved nights" did not hold in full**: step 1 replayed breakout from 2026-01-13 and momentum's 50
  nights afresh (about 18 minutes). The measuring run replayed everything (about 5 nights a minute for breakout).
  The first measuring run was stopped by Claude Code for low memory at momentum night 96; the restart reused all
  kept nights.
- Two nights (2025-11-28, 2025-12-24, half-days) end "live would not arm this night": the 15:50 flatten is after the
  13:00 close. Counted as 0-trade nights in all figures.

## Step 1: the bench at US$65 (development, as saved)

| | breakout | momentum |
|---|---|---|
| Nights run | 170 (not stopped) | 50, then **stopped by the floor** on 2026-01-15 (balance 27.60) |
| Trades | 1 | 4 |
| Wins / losses | 0 / 1 | 1 / 3 |
| Gross before commissions | −23.00 | −27.00 (+31, −21, −21, −16) |
| Commissions | 2.60 | 10.40 |
| Net | −25.60 → 39.40 | −37.40 → 27.60 |
| Nights ended | all clean (off; flat), 2 half-days not armed | same |
| Gate refusals (`entry_rejected`) | 158: 138 `max_loss_per_trade` (quantity 0), the rest `friction_within_limit` | 9, all `friction_within_limit` (limit 15%) |

Answers: both lost **before** costs. The floor stopped momentum; breakout was not stopped by the floor but sized out:
after one loss the max loss per trade was 27.58 USD, below one spread, so every later entry sized to 0 contracts.
Either way 1 and 4 trades judge nothing.

## Step 3: the measuring run at US$1,000 (development, all 170 nights)

`config\bench-measure.yaml` = `config\bench.yaml` with `starting_balance_usd: 1000` only (not committed). Max loss
50 USD a trade, daily loss stop 100 USD.

| | breakout | momentum |
|---|---|---|
| Trades | 72 | 7 |
| Wins / losses | 23 / 49 | 2 / 5 |
| Gross before commissions | −165.00 (wins +841, losses −1,006) | −31.00 (wins +66, losses −97) |
| Commissions | 187.20 | 18.20 |
| Net | −352.20 → 647.80 (−35.2%) | −49.20 → 950.80 (−4.9%) |
| Profit factor, before / after commissions | 0.84 / 0.69 | 0.68 / 0.55 |
| Average winning / losing night | +33.97 / −23.13 (payoff 1.47) | +30.40 / −22.00 (payoff 1.38) |
| Worst night | −30.60 | −23.60 |
| Largest drawdown | 474.00 (44.4%) | 88.40 (8.6%) |
| Sharpe / Sortino (yearly scale) | −1.75 / −2.51 | −0.88 / −1.18 |
| Orders | 134 sent, 72 filled, 65 missed (price moved past the limit), 24 refused | 15 sent, 7 filled, 8 missed, 53 refused |
| Refusal reasons | mostly `friction_within_limit`, 4 `max_loss_per_trade` | all `friction_within_limit` (spreads of 15–30 USD) |

By SPY's move that day (thirds of the nights; quiet under 0.77%, big 1.26% or more):

| | quiet | middle | big move |
|---|---|---|---|
| breakout | 56 nights, 25 trades, −410.00 | 57 nights, 23 trades, +77.20 | 57 nights, 24 trades, −19.40 |
| momentum | 56 nights, 0 trades, 0 | 57 nights, 3 trades, −67.80 | 57 nights, 4 trades, +18.60 |

By weekday, breakout: Mon 13 trades +2.20; Tue 15 −211.00; Wed 17 −51.20; Thu 14 −38.40; Fri 13 −53.80.
Momentum: Mon 1 −21.60; Tue 0; Wed 2 −42.20; Thu 1 +28.40; Fri 3 −13.80. No night was flagged with a market event.

Reading: **breakout is measured and has no edge**: it loses before costs (PF 0.84), and commissions roughly double the
loss. Most of the loss is on quiet days; the middle third's small profit was found after looking and is not
evidence. **Momentum is still unmeasured**: 7 trades in 170 nights, because most of its signals fail the 15% friction
check and half the rest miss the limit.

## Step 4: the free local model

Ollama was not used. LM Studio at `http://localhost:1235/v1` with `agent\profile.lmstudio.yaml`, except the model
name: LM Studio's API identifier is `qwen/qwen3.5-9b`, not `qwen3.5:9b` as the profile says (a temporary copy was
used; the profile in git is unchanged; worth updating it or noting it in the guide).

- Thinking on (LM Studio "Reasoning Budget" unticked = unrestricted): **0 of 5** usable; 4 ran out of `max_tokens`
  thinking, 1 malformed. About 30 s a call.
- LM Studio "Reasoning Budget" ticked and set to 0 (message "I have to answer now."; this is the way to switch
  thinking off in this LM Studio version, worth adding to the guide): **2 of 5** usable (one enter, one stand aside).
  Typical 19.2 s, slowest 29.8 s; about 18–20 tokens a second. Failures: stop at or above the entry and target below
  it; entry above the spread's width (3.0) with the target below the entry; one answer cut off mid-JSON (malformed).
  The contract check caught all three.

The owner and this session agreed not to try Ollama: the failures are the model's reasoning, not the server, and the
same 9B weights would give much the same. A 9B model on an 8 GB card is not reliable enough to judge anything; it
stays a free stand-in for practice runs.

## Waiting on the owner

- Whether to drop the hand-edit stash (`git stash drop`) or keep it.
- What to do with breakout (no edge) and momentum (too few trades to judge; the friction check refuses most entries).
  No limit or check was changed.
