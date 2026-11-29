# Dip-buy calls + GR3 calls, and the size ladder (27 Nov 2026; owner: "Both")
Script `dip_gr3_sizing_v1.py` (Part BA engine: real end-of-day quotes 2014-25 at ask -> bid with 0.7% a side, Black-Scholes estimates 1994-2013),
log `optB_out_v1/dip_gr3_sizing_run.log`, result `optB_out_v1/dip_gr3_sizing_v1.json`. GR3 call fixed before the run: 3 down closes -> ATM call,
>= 7 days, close -> next close, only when no dip-buy position is open, 5% (and 10%) of the account. Research, not advice.

## Study 1: GR3 as calls makes dip-buy WORSE (rejected)
- GR3 calls: 2014-25 real 102 trades, mean -3.9% a call, 42% winners (1994-2013 estimate 199 trades, +0.3%). A one-day SPY edge of a few bp
  does not survive a call's spread and one day of decay.
- Ten-year middle from $5,000 (real quotes): dip only $37,055 -> with GR3 5% $20,353 (10%: $15,917); chance of a >50% drop 0.2% -> 3.9% (22.5%).
- Calendar years from $5,000, real quotes, dip only (15/10/5): 2014 $4,102 | 2015 $5,899 | 2016 $5,453 | 2017 $5,807 | 2018 $4,853 | 2019 $6,885 |
  2020 $8,332 | 2021 $11,307 | 2022 $5,565 | 2023 $5,815 | 2024 $5,660 | 2025 $6,351.

## Study 2: size ladder (dip-buy calls, same share every trigger, all years 1994-2025, 20,000 resampled paths)
| share a trade | 1-yr middle | 1-yr 10th / 90th pct | chance 1-yr ends >= $55k | chance of a >50% drop within 1 yr | 10-yr middle | chance of a >50% drop over 10 yrs |
|---|---|---|---|---|---|---|
| 5% | $5,298 | $4,538 / $7,122 | 0% | 0% | $14,119 | 0% |
| 10% | $5,564 | $4,095 / $9,817 | 0% | 0% | $32,749 | 10% |
| chosen 15/10/5 | $5,660 | $4,102 / $9,482 | 0% | 0% | $33,847 | 8% |
| 15% | $5,741 | $3,672 / $13,187 | 0% | 0% | $64,685 | 43% |
| 20% | $5,871 | $3,269 / $17,344 | 0% | 6% | $102,761 | 78% |
| 25% | $6,247 | $2,889 / $22,410 | 3% | 12% | $153,354 | 89% |
| 30% | $6,419 | $2,530 / $28,521 | 7% | 16% | $189,636 | 96% |
| 40% | $6,661 | $1,883 / $44,478 | 10% | 44% | $185,393 | 100% |
| 50% | $6,753 | $1,333 / $66,543 | 13% | 65% | $93,245 | 100% |
Reading: a bigger share mainly widens the spread of outcomes; the middle year barely moves ($5.3k -> $6.8k). Turning $5,000 into $55,000 in
one year has at best a 13% chance (at 50% a trade), with a 65% chance of losing half the account within that year.
