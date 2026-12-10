[fable] thread qraudit | input 118085 tokens | this call up to about $3.58 | spent $48.12 of $199.00 cap
`FIX BEFORE RUN: (1) no evidence the feat_SPY look-ahead check was run; (2) nothing in the code freezes a model or a cut, or tests the sealed part; (3) Amendment 1 was not in what you sent, so the gates now in the code cannot be matched to a registered text.`

I read the code only; nothing was executed.

## Status of the seven items

| # | Item | Status |
|---|---|---|
| 1 | feat_SPY merge | Open. A staleness window and a P tripwire were added; the truncation check itself is not shown. |
| 2 | Downloader | Fixed: failed pages raise, limiter, order asserts, files named by moment, identity assert. |
| 3 | float32 / touch test | Fixed: float64, rounded mid, touch found from trades. |
| 4 | Levels, half-days, side | Fixed in code. The text cannot be checked (item 3 below). |
| 5 | Placebo, size gate | Fixed: same-day swap now gates; bootstrap lower bound; P top bucket printed. |
| 6 | Sealed plan | Open. `FROZEN.json` is required, but nothing writes it. |
| 7 | One shot | Fixed. Hash coverage is incomplete (below). |

## Blocking

**1. feat_SPY (`qr_features`, `c = g[(g["m"] <= m-1) & (g["m"] >= m-6)]`).**
- **Wrong:** the new window limits staleness, not look-ahead. If `m` there is a bar-start label, or a `b0_*` column uses a later bar or today's daily close, the leak is still in P and Q alike.
- **Case:** the leak cannot produce `info_ok`, but it can carry the size gate once Q has any small real effect. `top15_P_mean_y` is printed and gates nothing.
- **Fix:** for 100–300 random events, rebuild the 11 columns from bars cut off at label m−1 and require a maximum difference below 1e-9. Write the number into the pre-registration. If this was done, send the output.
- **Also check:** the printed "NaN share max". A large value means `feat_SPY` has no row within 5 minutes of most touches.

**2. Freeze and sealed test.**
- **Wrong:** `qr_events` and `qr_download` demand `FROZEN.json`, but no code writes it, saves a model, computes a cut or tests sealed events. The dev run fits 75 models and keeps none, and its cut is still a rank inside each test fold.
- **Case:** after a pass, the frozen model would be built by code written with the dev result known.
- **Fix, inside the real run after the gates:**
  - Fit final P, Q and placebo models: train before the last 15% of days, stop on the last 15%, 5 seeds. Save them.
  - Set the cut at the 85th percentile of the final Q prediction on that last 15%.
  - Write `FROZEN.json` (hashes, cut, input lists) only if `pass`.
- **Fix, now:** write the sealed test script. It needs C(Q,P) and C(Q,placebo) at p < 0.05, both halves instead of both eras, the top-bucket rule as numbers, and the share selected.

**3. Amendment 1.**
- **Wrong:** the text you sent has the original body and Amendment 2 only. It still says midpoint touch, 5-minute spacing, 15,948 events, +0.25 and an other-day placebo.
- **The code now uses:**
  - first regular trade at the level as the touch;
  - a level not reached for 15 finished minutes;
  - half-days and the day after dropped;
  - u10 from at least 15 sessions;
  - same-day placebo with C(Q,placebo) > 0 at p < 0.01;
  - top 15% ≥ 0.50 with lower 5% bound ≥ 0.40.
- **Fix:** confirm each of these is written in Amendment 1 and dated before the real run.

## New, not blocking

The test file is hash-locked to the rehearsals, so make these edits now and rerun the three rehearsals.

- **`shown3` writes a verdict.** `qr_shown3.json` gets `info_ok`, `tradable_ok` and `pass`, but Amendment 2 says it cannot pass or fail. Fix: `if MODE == "shown3": o["info_ok"] = o["tradable_ok"] = o["pass"] = None; o["shown_only"] = True`.
- **Hashes cover scripts, not data.** Rehearsals and the real run could read different `feat_dev_v2.parquet`. Fix: add that file and `lw_common.py` to `SHA`.
- **Touch tolerance.** `-1e-4` is one tick of the 4-decimal grid, so a print at level − 0.0001 counts or not by float rounding. Odd lots also count, though they normally do not set bar highs.
  - **Case:** t0 can precede the print that made the minute an event, so inclusion depends on a later trade. I expect this to be rare.
  - **Fix:** count events whose first print at the level (tolerance 5e-5, no odd lots) comes more than 5 s after t0. Under 1%: leave it and write it down. Otherwise change both scripts, wipe `sec/` and re-download. Do not edit one script alone, because quotes were fetched around the downloader's t0.
- **Uncounted drops.** `outcome()` drops events with a stale or crossed quote at entry without counting. Also `len(z["t"]) < 20` is tested before the touch, so no-touch files are logged as no_quotes. Fix: print both counts. By my count, your 141 drops are roughly what the missing u10 in the first 14 sessions of each era explains, so both should be near zero.
- **Size gate never rehearsed as true.** A +0.30 plant cannot reach a 0.50 top bucket. One planted run at +0.60 exercises `tradable_ok = true`.
- **RSI centring.** `s * b0_rsi*` still assumes RSI is centred at 0. This is harmless now that side is in P.

## Look-ahead and sign

None found in the code shown.
- **Touch:** first regular trade at the level in seconds 20–80.
- **Inputs:** quotes and trades stop at t0 + 5 s; bars stop at m−1; u10 uses prior sessions only.
- **Entry:** last quote at or before t0 + 6 s.
- **Outcome:** sign and clip are right.
- **3-minute version:** same entry, first close at least 3 minutes later, u10 × √0.3.

About 97% of events survive to the test, which is good evidence that bar labels and the two feeds agree.

## Wrong pass or crash

- **Crash:** the real-only lines run before any outcome is read. Everything after is the path the rehearsals ran. I found no crash risk.
- **Wrong pass:** the one route I see is item 1 combined with a small real quote effect.
- **Scale of the gate:** a top-15% mean of 0.50 needs a correlation of about 0.3 between the prediction and a 10-minute SPY move. If it passes, treat it as a defect until item 1 and `top15_P_mean_y` are cleared.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+118081 cache write, 0 cache read) out 54778 | $3.3720 | total $51.49 of $199.00 | saved /home/replay/fable/out/qraudit_02.md
