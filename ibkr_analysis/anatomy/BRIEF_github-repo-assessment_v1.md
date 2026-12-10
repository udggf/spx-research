# BRIEF: what to do when the owner sends a GitHub link (v1, 8 Dec 2026)

The owner sends a link to a public indicator or strategy repository. Assess it on its own terms and report in a few plain lines.
Worked examples from 8 Dec: `neb_`, `nes_`, `paz_`, `bwf_ v2`, `fb2_ v2`, `wv11_ v2`, `don_` (prereg + script + result each).

## Rules that never bend
- Each idea is assessed individually, on ITS OWN entries and exits, all day. Never tie it to our busy hours, our 60-minute clock or the part 5 candidate.
- Check first that it is not already tested: grep `CYCLE_LOG_0dte_v1.md`, `research/books/BOOKS_INDEX.md`, `MANUAL_REVIEW_LIST.md`, and the closed list in the memory note `zdte-outside-indicator-links-2026-12-08`. If it is, say so with the old result and stop.
- Rule file (PREREG) committed before any number. One run. Result file read-only. Never open 2021 or 2 Dec 2025 onward (the holdout guard in `hen_train2_v1.E.bars_of` stays on).
- No paid data, no trading, single options only, heavy work on train2 with `nice`. Never edit Model V1 files, recorders or reviewed scripts: new files only.
- Do not run their code. Read the source (Pine / Python) as text in a temp folder and re-code the rules. Note the licence.

## Step 1: read and sort (no data yet)
Read the README and the main source file. Write down, in the prereg:
- What it claims, and whether it gives any results of its own.
- Its exact entry, exit, stop and default settings. Where the source leaves a number open, fix a small range now (2-4 values).
- Any look-ahead in the source (repainting, `security()` with future bars, pivots known late, zones drawn after the fact). Re-code so every signal uses closed bars only, and say what you changed.
- Sort it: STRATEGY (has its own entry and exit), SCORE CANDIDATE (a reading with a direction but no exit), or NEITHER (drawing tool, alerts only). Many repos hold several of each: list them.

## Step 2a: a STRATEGY is tested as a strategy first
- SPY, periods 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025, regular session, on the bar sizes the source names (else 5, 15, 60 minutes and daily).
- Two forms: as designed (may hold across days) and same-day (no entry after 15:30, flat at the close). Long and short reported apart.
- Stop and limit orders fill at the level, or at the open if the bar opens beyond it. 9c cost a trade per US$680 share (0.013%).
- PASS: 60+ trades, above zero after cost in each period, day-unit score (`svs8 H.score`) 2.5+. LEAN: each period above zero, score 1.5+. TOO FEW under 60.
- A long system held across days must beat simply holding SPY for the same bars, or it is SPY's own rise.
- If something passes or leans, step 2 on that one cell only: one unit at a time, each year, chance test (random bars, same year / side / bars held, 2,000 draws, p < 0.01), neighbour settings. Then check overlap with what we hold: is the money on the same days as the RSI-down signal?

## Step 2b: a SCORE CANDIDATE (or a strategy that failed, if its readings have a direction) is tested as a card vote
- Follow `PREREG_2026-12-08_williams-readings-as-card-votes-pool11_v1.md` and `wv11_train2_v2.py`: same judge, same bar for VALID, a control vote that must pass, and the split "where the card already agrees / does not agree".
- A vote that is only positive where the card already agrees adds nothing.

## Checks before any real-data run
- Truncation test: signals on the first two thirds of the data must equal the full-data signals.
- A stop-fill simulator is checked on driftless paths built from fine steps (200 per bar): it must average zero.
- Count conditions with `int()` before adding (numpy true/false values do not add up to a count).
- Write the expected result in the prereg before the run.

## Report (phone, plain words, no tables)
- What the repository is, in one line. What was already covered.
- Result in percent a trade first (cents per US$680 in the file), how many tries, how many pass.
- Why it won or lost, from a breakdown (which side, which years, which hours), never just "no edge".
- What is closed, and the next concrete test. Never suggest stopping the search.
- Append the RESULT to the prereg, one line to `CYCLE_LOG_0dte_v1.md`, one line to the memory note, commit only your own files.

## What I would do with an unclear repository
If it is a bundle of twenty indicators with no rules, pick the ones with a stated direction, test those as votes in one pool, and say which were left out and why. If it needs data we do not have (order flow, options flow, level 2), say so and stop: do not substitute a proxy without asking.
