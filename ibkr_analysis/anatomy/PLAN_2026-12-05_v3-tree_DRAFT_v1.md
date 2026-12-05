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

## Honest limits
- The 2024 and 2025 option results have been read. v3 is fitted on 2022-2023 and looked at on 2024-2025, but that look is not proof.
- **Proof:** the nightly forward record, and the reserved year once, on the owner's go.
- Each step gets its plan committed before the run, rehearsals (shuffled, planted), an outside audit, one run.

## Controls in every run
Random entry at the same minutes; one fixed exit against the chosen plan; randomised levels; costs at 5 cents; shuffled days.
