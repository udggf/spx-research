# PREREG: the put candidate gated by the 26 Nov "54%" trend gate in its own form (G4 faithful), open years (v1)

Written 9 Dec 2026 ~10:00 AEST, before any of these readings is computed. Owner, 9 Dec: "Theres a 54% one no". Yes: G4 of
`PREREG_2026-11-26_trend-when-it-works_v1.md` (15-minute trend state; ON when its last 20 settled 60-minute calls are in the top third
AND the day is trending; right 53.0% / 53.8% in 2016-19 / 2020-23, every test year; not confirmed on 2024-25). The 09:25 run
(`ptr`) used an ADAPTED form (the put's own record); the gate itself, with its own signal and record, was never put on the put.

## Rows
335 filed open-year puts (`rdp_trades_v1.csv`, `ITM_at0`). Puts after 31 Oct 2025 have no build rows: left out and counted.

## Inputs (the build the 26 Nov holdout read used; no new data)
`~/mm/in/lockbox_build` base / L1 (`L1_state_15m`), years 2016-2020 and 2022-2025, every row filtered by `holdout_2021.keep` before
use (2021 never loaded). Build minutes are bar-start labels (570 = the 09:30 bar); the card's decision minute t is the END of bar t, so
everything is read at build minute t-1 (the last bar complete at the decision).

## G4 exactly as filed (`trend_when_it_works_v1.py`, horizon 60)
Grid rows: build minutes 600-900, same 5-minute grid with the day offset, early-close days out. Call d = sign of the 15-minute state;
hit = d x the next 60 minutes > 0. Record = hit rate of the last 20 calls settled by the reading minute (same day only if call
minute + 60 <= reading minute). Efficiency = |close m - close 571| / sum of |minute changes| over 571..m. Cut points = top third of
record and of efficiency on 2016-2019 grid rows (as filed). G4 ON = record >= cut AND efficiency >= cut. For a put at card minute t,
record, efficiency and state are taken at build minute t-1 (record from grid calls settled by t-1).

## Readings (3 tries)
1. G4 DOWN: G4 ON and the state says down (d = -1): "the 54% gate is on and calling down".
2. STATE DOWN: the 15-minute state says down, whatever G4.
3. G4 ON: the gate on, whatever the state's side.

## Words (as `ptr`)
Kept (on) vs dropped, z on day-clustered errors (`svs8.score`). **IMPROVES**: z >= 2.4, kept 60+ puts, kept mean above zero in every
period with 10+ puts, kept above dropped in 3 of 4 periods. **LEAN**: z >= 1.5 and kept above dropped in 3+ periods. **WORSE**:
z <= -1.5. **SAME** otherwise. **TOO FEW**: a side under 40.
Also shown: cut points (checked against the filed json), share on, per period and year, SPY-down share each side.

## Expectation, written first
SAME. The adapted form (trending day and record) swung with the regime (2022-23 for, 2024-25 against), and G4 itself was not confirmed
on 2024-25. Honest prior: G4 DOWN is too rare (under 40) or SAME.

## What follows
IMPROVES or LEAN: step 2 on open data (15-minute horizon record; the state at t-5), rules first. Nothing: the owner's hand-judged trend
read tonight is the open lead.

## Files
`pg4_train2_v1.py` (one run; refuses if `pg4_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~10:20 AEST, one run, `pg4_result_v1.json`): SAME on all three; the 54% gate does not help the put
332 puts with build rows (3 without). Grid: 132,159 rows; trend calls right 50.4% in 2016-19 (filed: 50.2-50.3%); cuts record 0.65,
efficiency 0.10.
- G4 DOWN (gate on, state down; 22% on): kept 73 at +2.43% vs 259 at +6.66%, z -0.72. SAME, the wrong way.
- STATE DOWN (81% on): kept 270 at +5.01% vs 62 at +8.84%, z -0.40. SAME.
- G4 ON (22% on): kept 74 at +3.23% vs 258 at +6.45%, z -0.56. SAME, the wrong way.
**Mechanism.** The 15-minute trend state already says "down" at 81% of the puts (the RSI-down signal fires in a falling stretch), so
"trend says down" adds nothing; and when the trend gate is most trusted (good record, straight day) the puts did WORSE, in 3 of 4 periods.
A falling stretch that has been running straight and reliably is the one most likely to have spent itself by the busy hour; the put pays
on the hour that turns down, not on the trend that has been down. With `ptr`, 13 gates today, none separating.
Next: the owner's hand-judged trend read (tonight). Closed for the put: daily, in-hour, outside-market and trend-gate readings as gates.
