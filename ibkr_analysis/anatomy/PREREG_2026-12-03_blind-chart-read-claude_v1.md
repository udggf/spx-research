# PREREG: blind chart read by Claude on N6 entries (3 Dec 2026 night, before any chart is drawn)

Owner: "yeah you do it" / "with the knowledge you learnt from me all those days". Claude reads the charts the way the owner taught (`OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`, clarifications 1-11; memory notes on candles + momentum and the EMA stack): higher frames set the side, 1m / 5m time it; never enter into a stretch; wicks and solid bodies as confirmation; stall counts as a loss for an option buyer.

**Moments.** 40 of the 907 N6 gate trades (`n6_out/n6_gate_trades_v1.csv`, 2022 - 19 Nov 2025, already seen data), drawn at random (seed 20261203), excluding the 12 shown on `n6_moments_v1.html`. Each is cut at the decision bar: no bar after the decision minute is drawn.

**Chart (one PNG per moment, no prices, no dates):** daily (last 40 sessions, today's forming candle last), 15-minute (40), 5-minute (30) and 1-minute (40) candles, each with Bollinger (20, 2); RSI(6) strips under the 5m and 1m panels. A text list gives only the moment id, N6's side (CALL = bet up, PUT = bet down) and the New York time of day. The key (date, result, path) stays on train2 in `blind_v1/sealed/` and is not read until Claude's calls are committed.

**Claude's call per moment:** TAKE or SKIP N6's trade, the expected path over the next 15 minutes (continue / stall / reverse) and one line of reasons.

**Scoring (after the calls are committed with a hash):**
- Primary: mean N6 result after the 9-cent cost on TAKE minus on SKIP; one-sided label permutation (10,000, seed 20261203). Pass: difference > 0, p <= 0.05, at least 10 moments in each group.
- Secondary: path accuracy. Unit u = median |15-minute SPY return| at that slot over the previous 20 sessions; continue if the 15-minute return in N6's direction >= +0.5u, reverse if <= -0.5u, else stall. Compared with the majority class and with N6's implied call ("continue" always).

**Expectation, written first.** 40 moments give little power: only a large difference (tens of cents a trade) could pass. This tells us whether chart reading in the owner's way adds anything to N6's entries, as a first look, not a rule. A pass would justify a larger blind read (owner's OK on usage) and using the reads as labels or inputs for the wick-context design.

## RESULT (3 Dec 2026 night AEST; calls committed `5c0bd38`, sha256 3aa5b0a6...86b9, before the key was read; `blind_v1/score.json`, `scored.csv`): NO PASS, the wrong way
- TAKE 24 moments: -50.3 cents a trade after cost (median -77). SKIP 16: +44.0 (median +46). Difference -94 cents, p 0.95. The whole 40: -12.6.
- Path over 15 minutes: Claude right on 30%; "always continue" (N6) 35%; majority class (reverse) 40%. Worse than both baselines.
- The SKIPs were mostly the owner's rules as Claude applied them (no entry into a stretch on every frame, hold after a big gap, no trade against the higher frames); on these 40 those trades made money. 40 moments are few, so this does not show the rules are wrong, only that this chart reading did not improve on N6's entries.
