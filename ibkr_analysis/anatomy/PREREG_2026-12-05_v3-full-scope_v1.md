# v3 full scope: the owner's way of trading as one system (5 Dec 2026; owner: "get v3 on speed with wick, trend, momentum and my ways of trading so it doesn't make the mistakes of v2 ... not interested whether those work by themselves, interested in overall v3 full scope"; written before any code or 2022-2025 result)

## What v3 is
One system, judged only as a whole:
1. **Where it looks (his setups):** the setup-first triggers - a candle touches a level ($5 numbers, prior day / 2-day / week highs and lows, opening range) and closes back with a wick of at least 40% of its range, then the next candle pushes his way with a solid body. Open module on 1-minute candles 09:31-09:40, day module on 5-minute candles to 14:30 (`su_build_train2_v1.py`, look-ahead tested).
2. **What it reads at that moment (his reading, all together):** higher-timeframe trends (1-hour, half-day, week), place in each window, higher-timeframe rejection wicks, 5-minute 20 EMA side and wick through it, the candle sizes, risk size, level type, time of day, volume against the clock, step A's break / level answers, step B's "move vs option price" answer, the option's own price, the frozen tree's read, and the regime (VIX, VIX / VIX3M, volatility tercile, price vs 200-session average).
3. **What it does (his plan):** buy the same-day option at the money on the setup's side; stop when SPY trades past the wick tip, target 1.5 x the risk, time stop 20 minutes, one quick re-entry, at most 2 positions a day.
4. **What it learns:** a small tree (depth 2, at least 5% of rows in a leaf, 200 trees, 5 seeds) learns, from setups only, the expected net option result of taking each setup. It never chooses direction (the setup does) and never changes the plan.
5. **How it adapts (owner: "scale for each year, if not monthly refit"):** inputs in today's units; thresholds trailing; the tree refitted **every month** on all earlier setups (expanding window, at least 12 months), applied to the next month only.
6. **What it trades:** setups whose predicted net result is above 0, best 2 a day, one at a time.

## The mistakes of v2 (the frozen tree) it is built to avoid
Every minute -> his setups only; fixed holds -> his plan; chasing stretched moves -> trigger is a touch-and-reject at a level; ignoring candles -> candles are the trigger; one model for all years -> monthly refit and regime inputs; break-even after costs -> it learns the NET option result and trades only above zero.

## Data and prices
Setups 2022 - 19 Nov 2025 with option trade bars (same-day expiry; sessions without one skipped). Fills: entry and exit in the minute after the SPY signal; **pessimistic** (buy at the minute's high, sell at its low) for the main result, plus 1.5 cents fees; optimistic shown. Missing prints logged. 2018-2020 SPY setups are used only for warm-up statistics, never for option results. 2021 closed.

## The run (walk-forward months, Jan 2023 - Nov 2025 traded; 2022 is the first training year)
**Pass, all of:** mean at least +3% of premium a trade (pessimistic); day-clustered 5% lower bound above 0; positive in 2023, 2024 and 2025 separately (or 2 of 3 with the third above -2%); at least 150 trades; at least 3 points better than taking every setup (no model) and than the 95th percentile of 1,000 random-entry placebos run through the same model and plan.
**Reported, not gates:** calls vs puts; each regime; module (open vs day); optimistic fills; 60-minute time stop; 1% in the money; the share of the result from the best 5 trades.

## Rehearsals and checks before the run
Look-ahead test of all inputs; outcomes shuffled between days (no pass); planted +6% on one reading (found); Qwen and Kimi code audits; Fable final check; then one run. If it fails: Carbon is asked for the next design with the full numbers (owner's rule), and nothing is rerun on these months.

## Amendment 1 (5 Dec 2026, owner: "and the supporting VIX model in predicting SPY prices on daily"; before any v3 result)
- **Step V (pretrained support, daily):** a model fitted on daily data 1993-2020 (2021 closed), refitted each January with all earlier usable years, gives for each session, from the previous close only: (1) the chance SPY's close 5 sessions later is above today's open-equivalent (previous close), (2) the expected change of log VIX over 5 sessions. Inputs: VIX level, VIX against its 63-session median, VIX 1 / 5 / 10-session changes, VIX / VIX3M (empty before Sep 2009), SPY 5- and 20-session returns, SPY against its 200-session average, 20-session realised volatility, 2-day RSI sum, days since VIX's 10-session high. Model: LightGBM depth 3, 300 trees, 5 seeds (classification for (1), regression for (2)).
- **Reported (reading, not a gate):** out-of-sample AUC of (1) and correlation of (2) for 2022-2025, by year and regime; script `vixd_train2_v1.py`, output `vixd_out/vixd_scores.parquet`.
- **Into v3:** both numbers join v3's inputs, signed toward the setup's side (chance up minus one half, times the side; expected VIX change times minus the side). Nothing else in v3 changes.
- The separate post-peak call test (`PREREG_2026-12-05_vix-post-peak-calls_v1.md`) stays as written and runs after v3.
- **Step V reading (5 Dec 2026):** chance SPY is up in 5 sessions: AUC 0.56 / 0.53 / 0.64 / 0.56 in 2022 / 2023 / 2024 / 2025 (0.54 pooled, the years' base rates differ). Expected 5-session VIX change: correlation with the actual change 0.30 / 0.29 / 0.52 / 0.19 (0.31 pooled). VIX's own path is clearly predictable; SPY's direction only a little. Both feed v3 as written.

## Amendment 2 (5 Dec 2026, after the first rehearsals, before any real run)
- **What the rehearsals revealed (they keep the real outcomes' overall level):** taking every setup averages about **-14% of premium a trade at the pessimistic fills** (buy at the minute's high, sell at its low, plus fees); random entries with the same plan average about -6%. So v3 must find a subset about 17 points better than the average setup to pass.
- **The planted effect was too small:** +6% on setups where both trends agree cannot lift anything to +3% from a -14% base, so the rehearsal could not pass by construction (the same sizing slip as in steps A and B). Plant raised to +25%; both rehearsals rerun. Fill rule, pass rules and inputs unchanged.
- Noted for the owner: the pessimistic fill charges the whole minute's high-to-low range, which on a same-day option is often several times the real bid / ask spread; it is the rule written in advance and stays the primary result; the optimistic fill (the minute's opening trade) is reported beside it.

## Amendment 3 (5 Dec 2026; code audits by Qwen and Kimi, `fable_out/QWEN_2026-12-05_v3-audit.md`, `fable_out/KIMI_2026-12-05_v3-audit.md`; before any real run)
- **Look-ahead fixed:** the option-price input now uses the contract's last trade BEFORE the decision (it used the entry minute's high). The strike is chosen among contracts that traded in the 15 minutes before the decision, and the $0.60 floor (setup-first Amendment 1, item 4) is applied to that price.
- **Fills:** entry only in the minute after the signal (no print = no fill, logged); exit at the first print from the minute after the SPY exit onward, or, if none that day, the option's exercise value at the close (no invented total loss); a re-entry only after the first leg's actual exit minute; one-at-a-time uses the actual option exit minute. Setup result = total profit of both legs / first entry price.
- **Selection:** "best 2 a day" is implemented as the first 2 qualifying setups in time order (a live trader cannot know later setups). Monthly refit on all earlier setups (no 5-session gap; outcomes are intraday), first scored month once 12 months of history exist. Training target clipped at -100% / +300%; results unclipped.
- **Controls:** "every setup" = all eligible setups without daily limits; placebos run the same plan including the re-entry and the same option rules, with the same one-at-a-time and 2-a-day limits, 1,000 draws in every mode; lower bound clustered by day.
- **Robustness:** open module now 09:32-09:40 (09:40 had been left out); empty selections no longer crash; a missing year fails the year rule; the permission file is consumed only after the result is written; the rehearsal fingerprint covers every input file and the option cache.
- Kimi's point that clamping the risk moves the stop away from the wick tip: kept as written in setup-first Amendment 1 ("risk clamped $0.25-$1.50"), noted.
