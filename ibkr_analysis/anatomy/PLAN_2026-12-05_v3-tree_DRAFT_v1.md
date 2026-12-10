# v3 tree: plan (DRAFT, 5 Dec 2026; nothing fitted; needs the owner's go)

## What we learned today that shapes it
- The option-money tree found better moments than chance (+3.7 points; +1.2% before costs) and still lost 1.5% a trade: it took 5-minute trades, and each one pays the full cost.
- What it used: higher-timeframe rejection wicks and trend (50%), hold length and option price (43%). Last candles, RSI(6), NEW0 and the frozen tree's read: about nothing.
- Every plan loses for the average buyer (5 minutes -3% to -4%, to the close -6% to -14%): an option is priced for more movement than usually comes.
- Both Gemini reports say the same from outside evidence: mechanical wick, level and EMA rules lose after costs; the hurdle for a buyer is cost plus overpricing; a first touch "holding" is partly geometry that random levels also show.

## Design
1. **Fewer, bigger trades.** At most two trades a day. Plans: call or put held 60 minutes, 240 minutes or to 15:55. No 5 or 15 minute plans.
2. **Step A, pretrain (SPY candles only, all usable years, no option data):** two small models.
   - "Does this level hold": at a touch of a look-back level (the owner's windows), will price be back on the near side by N minutes.
   - "Does this break hold": after a close beyond a level, will price still be beyond it N minutes later.
   - **Pass bar for step A:** each must beat the same model on randomised levels at the same distance (the geometry control), on years it was not fitted on. If neither does, step A is dropped and v3 goes on without it.
3. **Step B, "is movement cheap":** a model of how much SPY will move over the hold against what the option price implies. Inputs: first hour's range against the daily range, volatility level, the daily 200 average as a calm / wild flag, volume against the clock, time left.
4. **Step C, the money tree, at most 12 inputs:** the two step A answers, the step B answer, 1-hour and weekly trend, rejection wicks on the weekly and half-day windows, option price inputs, hold length. Half-day candles (195 minutes) replace the uneven 4-hour ones. At most two EMA readings.
5. **Kept from the frozen tree:** its read stays as one input only if step C uses it on the fitting years; the frozen tree itself is untouched and its forward record goes on.

## The test of v3 (owner, 5 Dec 2026: "v3 cant be forward record it has to be 2025 to 2026")
- **v3 is judged once on the reserved year, 20 Nov 2025 to 2 Dec 2026.** Not on a forward record.
- Built and fitted only on the usable years (Nov 2018 - Dec 2020, Jan 2022 - 19 Nov 2025). Nothing from the reserved year is opened, plotted or counted while v3 is being built: no prices, no option quotes, no day lists.
- Before the read: the whole of v3 (steps A, B, C, the trading rule, the cost, the pass rule) is frozen and hashed; the code that builds the reserved-year inputs is audited by an outside reviewer and rehearsed on a usable year treated as if it were reserved; then one run, and the owner says go.
- **Pass rule, fixed now:** at least +3% of the premium a trade after 3 cents, the 5% lower bound above zero, at least 100 trades, still positive at 5 cents, and better than buying the same plans at random at the same minutes.
- **Known about that year already:** on 2 Dec four older frozen books were read on May - Oct 2026 (3 failed, the frozen tree about zero). v3 is not built from those reads. Option prices on file for the reserved year: the owner's Databento chain (Nov 2025 - Oct 2026) and the one-second SPY quotes; the last weeks to 2 Dec 2026 need checking when the time comes.
- 2024 and 2025 (to 19 Nov) option results have been read today: v3 may be fitted and compared on them, but they prove nothing.
- Each step still gets its plan committed before its run, rehearsals (shuffled, planted), an outside audit, one run.

## Controls in every run
Random entry at the same minutes; one fixed exit against the chosen plan; randomised levels; costs at 5 cents; shuffled days.

## The aim: one toolkit of three legs (owner, 5 Dec 2026: "combine this with dip buy v2 ... deep dip, fear dip etc combined strategy to make as high as possible to 10x in a year"; "a short 0dte 1dte strategy + daily level strategy")
1. **Dip-buy calls v2.0** (fear, deep, ordinary): exists, frozen, on paper. Scoreboard 1 Dec: N x q^2 about 0.6 to 1.0 a year (best case).
2. **Short leg, v3:** same-day / next-day options, held 60 minutes to the next day, at most two trades a day.
3. **Daily level leg (new):** trades at daily-chart levels (the owner's week window: prior days' and week's highs, lows, wick clusters, breaks), options about 1 to 2 weeks out, held 1 to 5 days, a few trades a month.
- **Shared step A:** the "does this level hold / does this break hold" models are fitted on both 5-minute and daily candles, so the short leg and the daily leg use the same pretrain.
- **What 10x needs:** N x q^2 about 4.6 a year in total (N trades, q = mean / spread of one trade). Dip-buy gives about 0.6 to 1.0, so the two new legs need about 3.6 between them.
  - Short leg alone at 250 trades a year needs q about 0.12: about **+8% a trade on 60-minute holds** (spread of one trade 0.67) or **+15% held to the close** (spread 1.29). At 500 trades, +6% and +11%. Today's tree reached +1.2% before costs.
  - Daily leg at 40 trades a year needs q about 0.3 to carry 3.6 alone; realistic share 0.5 to 1.
- **Judged together on the reserved year:** each leg frozen on its own, then one combined $5,000 run with the sizes fixed beforehand (at most half the account in one trade). Before counting dip-buy v2.0 there, check whether it was already read on that year in earlier replays; if so, the clean read is of the new legs, and the combined figure is shown with that note.

## Step C first version (from the two step C research answers, 5 Dec 2026; before any step C code)
- **Combining:** equal-weight percentile ranks of step A's and step B's answers plus higher-timeframe trend and rejection wicks (no fitted weights); hard gates: trend agrees with the trade, step B says the move is cheap. A 3-input regularised stacker is a registered comparison only.
- **Trading rule:** 10:00-14:00 New York, at most 2 trades a day and one open position, score above its trailing 60-session 90th percentile, flat by 15:15. Same-day options, 0.70-delta in-the-money as the default.
- **Paired comparisons on the same entries:** at-the-money vs in-the-money; single option vs debit spread; with vs without rejection wicks; delta-equivalent SPY shares.
- **Required diagnostics:** top tenth of scores beats deciles 5-8 by at least +3% gross; a planted rehearsal and a shuffled one; trade-count power from our measured trade spreads.
