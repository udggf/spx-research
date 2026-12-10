## BLOCKING

- **L57–58, L65–69 — bootstrap does not resample the preregistered kept-minus-all statistic.** It drops vetoed trades, bootstraps only the kept mean, and subtracts the fixed observed `allm`; vetoed outcomes and the resampled all-trade mean never vary.  
  **Example:** two days, each with `(kept, vetoed)` results `A=(10,11)`, `B=(0,-100)`. Observed kept mean is `5`, all mean `-19.75`. The code’s 5% bound is `0 - (-19.75) = 19.75 > 0`. Resampling whole days and recomputing both means gives 5% bound `-0.5`: an `AA` replicate has kept mean `10`, all mean `10.5`. The bootstrap verdict flips.  
  **Fix:** resample all day clusters and, for every replicate, recompute `kept_sum/kept_count - all_sum/all_count`, including vetoed trades; take its 5th percentile. Using the unused `dif` at L66 would **not** fix this.

- **L72–74 — an extra “vetoes in all four years” requirement changes `V1_helps`.** `len(yrs)==4` is not in the plan.  
  **Example:** at least 40 vetoes occur across 2022–2024, vetoed mean is below kept mean in each of those three years, and 2025 has no vetoes. The plan’s “at least 3 of 2022–2025” test passes; the code returns `False` because `len(yrs)==3`.  
  **Fix:** remove `len(yrs)==4`; require at least three valid yearly comparisons with `vetoed < kept`.

- **L40, L45, L52–53 — the fixed 985/852 samples are not enforced, and unpriced trades can be silently omitted.**  
  **Example:** if one unpriced trade’s date is absent from `px.row`, L45 skips it. The priced-trade merge assertions still pass, but the script emits `spy_bp_all985` using 984 trades, and the look-ahead check also omits that trade. `HO.keep` could similarly reduce the sample without any expected-count check.  
  **Fix:** fail on a missing date instead of `continue`; assert 985 trades after filtering, `len(A)==len(T)`, and 852 priced trades after merging.

## MINOR

- **L57–58, L67 — zero kept trades crashes instead of producing “not shown.”** If every trade is vetoed, `s0` is empty and `b.integers(0, 0, ...)` fails; kept means also become NaN. **Fix:** guard empty kept/all-vetoed cases, emit `None` statistics and a false/help-not-shown verdict.

- **L19, L22, L32 — incomplete price history is silently accepted.** `nanmin`/`nanmax` ignore missing bars. For example, one NaN among the 15 prior lows makes V1 use a 14-bar reference and potentially issue a veto. **Fix:** require finite values for every bar/candle used, or fail on unexpected missing data.

V1/V2 indexing itself shows no look-ahead: entry-bar inclusion and V2’s rounding use only bars through `ent_m`; the spoil test is sound for rows that reach it.