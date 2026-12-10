# PREREG: our own dealer-gamma state from the daily SPY chain open-interest snapshot, as an alternative gamma state for the forward record (v1)

Written 10 Dec 2026 (Brisbane), before any recorded day is scored, as the forward-record v3 addition requires
(`PREREG_2026-12-09_forward-gamma-gate-record_v3.md`, "Addition"). Owner: standing approval of the queue; "Continue working".
Only the standard measures are defined here (naive open-interest gamma, its scaled form, the flip level, the same-day share). The research
methods A / B (hedging pressure, break-even band) wait for the formula re-pull (`PROMPT_2026-12-10_deep-research_gamma-formulas-plain-text_v1.md`)
and get their own rules. Paper only. No historical data: the chain recordings start 9 Dec 2026.

## Data
`~/mm/gex_live/rec/chainoi/<date>_SPY_chain.csv`, written once a session at 09:40 New York by `chain_oi_recorder_v1.py`: every SPY option
out to 60 days within 15% of the price, with `spy` (price at the snapshot), expiry, type, strike, `oi` (previous close), `iv` (percent),
vendor delta and gamma, bid, ask. SPY daily bars from `rec/optsnap2/SPY_daily.csv`.

## Measures (computed once a day from the 09:40 file; nothing later in the day is used)
- **Gamma per contract:** Black-Scholes gamma from the recorded IV, not the vendor's (the vendor gives 0 for many far strikes):
  gamma = n(d1) / (S * sigma * sqrt(T)), d1 = (ln(S/K) + 0.5 * sigma^2 * T) / (sigma * sqrt(T)), sigma = iv / 100, rate and dividend 0,
  T = (expiry 16:00 New York - 09:40 snapshot) in years of 365 days. Contracts with iv <= 0, oi <= 0 or T <= 0 are skipped.
- **M1, naive net gamma ($ per 1% move):** sum over calls of oi * gamma * 100 * S^2 * 0.01 minus the same sum over puts
  (the SqueezeMetrics-style convention: dealers long calls and short puts).
- **M2, scaled:** M1 / (mean SPY dollar volume of the previous 20 sessions, close x volume).
- **M3, flip level:** the spot S* on a grid from 0.90 S to 1.10 S in steps of 0.1% of S at which M1 recomputed at S* (same IVs and T)
  changes sign, nearest to S; none if it never changes sign. **State NEG** when S < S*, **POS** when S >= S* or no flip exists and M1 > 0;
  NEG if no flip exists and M1 < 0.
- **M4, same-day share:** the part of M1 from today's expiry divided by M1 (shown only).

## Uses (forward only)
1. **Agreement (shown, updated every 20 sessions):** how often the NEG / POS state agrees with the SqueezeMetrics LOW / HIGH state used
   by the record (LOW paired with NEG), and the day-by-day series of M2 against GEX / 20-day dollar volume.
2. **Rules with our own state (scored):** A_own = rule A with NEG in place of LOW; U_own = rule U with NEG in place of LOW; B_own = rule B
   with POS in place of HIGH. Same move threshold, decisions, option form, exits, baseline and reading as v3. Read once each at 400 trades
   (again at 800), PASS needs one-sided p <= 0.05 / 6 (v3's three rules plus these three) and above its baseline; FAIL and NOT RESOLVED as
   v3. Rules A / U / B keep their own alpha of 0.05 / 3 as written in v3; this file does not change them.
3. Expectation, written first: NOT RESOLVED or FAIL for all three (as v3's), but the agreement table is useful either way.

## Build and checks before any recorded day is scored
- `own_gamma_v1.py`: computes M1-M4 and the state for each recorded day into `rec/own_gamma/state.csv` (one row per day). Computing
  these from the 09:40 file reads no outcome.
- **Checks:** (a) a hand-worked example on three made-up contracts (one call, one put, one same-day) matching to 1e-9; (b) the flip
  search on a made-up two-strike chain with a known flip; (c) on the 9 Dec recording, the Black-Scholes gamma against the vendor's where
  both are non-zero (median ratio shown); (d) a guard that the script reads only the 09:40 chain file and the daily bars before that day.
- `fgr_score_v3.py` is extended to read `state.csv` for the three own-state rules, and rehearsed again on made-up data before its first
  reading.

## [fill] and checks (10 Dec 2026, before any recorded day is scored)
- M2's 20-session dollar volume uses only sessions from 9 Dec 2026 (the record's first session) on, so no input comes from the closed
  period; M2 is blank for the first 20 sessions (it is shown only; the state uses the flip).
- Checks run on train2 (`own_gamma_v1.py check`): (a) hand-worked three-contract example matches to 1e-9 (M1 = 6,779,890.98); (b) two-strike
  flip found at 99.94 (between the strikes, M1 > 0 above, < 0 below); (c) 9 Dec recording: Black-Scholes gamma / vendor gamma median 0.983
  on 3,160 contracts with both non-zero; no contract where the vendor shows 0 and Black-Scholes is material. (d) the script reads only
  the chain file and daily bars dated before the day; it refuses a chain file whose snapshot is not before 10:00.
- `state.csv` is rebuilt by the scorer before each count or reading (no new crontab line; the build is cheap and reads no outcome).
- First day built: 9 Dec 2026, state NEG (M1 = -$6.81 billion per 1% move, flip 732.62 above the 09:40 price 724.61, same-day share 0.14).
  A state is an input, not a result.

## Scorer extension and rehearsal (10 Dec 2026, before any reading)
- `fgr_score_v3.py` now runs `own_gamma_v1.py build` before each `count` or `read` and reads `rec/own_gamma/state.csv`.
  A_own = A with NEG for LOW, U_own = U with NEG for LOW, B_own = B with POS for HIGH; same threshold, decisions, option form, exits,
  baseline (A_own as A; U_own, B_own as U, B) and reading as v3; once each at 400 (and 800) with PASS at one-sided p <= 0.05/6.
  A / U / B keep 0.05/3. An own-state day needs its state row and the VIX close; it does not need the GEX row. A day without a state row
  is not scored for the own rules (counted).
- Rehearsal on made-up data including made-up state.csv rows (NEG / POS at random, independent of LOW / HIGH; one day without a row):
  edge planted on the own state, 5 seeds: A_own, U_own, B_own PASS 15/15 (judged mean +6.8% to +12.1%); coin, 20 seeds with spreads
  and 20 fair: 0 PASS for A_own, U_own and B_own; the scorer's own-state signals matched the generator's on every record. Details,
  [fill] choices and the guard test in the v3 file's "Scorer and rehearsal" section and in `fgr_rehearsal_v3.json`.
- Counts so far (10 Dec 2026): 1 day; A_own 1 signal, 1 priced; U_own 0; B_own 0.

## Erratum (10 Dec 2026, Brisbane; adds a line, changes no rule)
- This file builds on the forward-record v3 statement that "SPX index options are not on moomoo"; that statement was wrong: moomoo serves SPX, SPXW (and SPXO) options under `US..SPX` (only the index quote itself is refused), recorded daily from 10 Dec 2026 by `spx_chain_oi_recorder_v1.py` (`NOTE_2026-12-10_spx-chain-recorder_v1.md`). The measures and rules here stay SPY-only as written.
