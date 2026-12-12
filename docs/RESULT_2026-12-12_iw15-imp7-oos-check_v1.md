# RESULT 2026-12-12 - IMPROVEMENT 7 (dip entry) OUT-OF-SAMPLE CHECK - reading **SUPPORTED** by the pre-set rule, on small, weak samples

PREREG `PREREG_2026-12-12_iw15-imp7-oos-check_v1.md` (commit cc06435, before running). Driver `iw15_imp7_oos_v1.sh`; log `train2_results/imp7_oos_v1.log`.
The 12-18 Dec recordings (reserved for the 19 Dec judge) were not touched. The PMData free quota (one coin-day) was not used.

## What ran
- Set 1: our recordings 11 Dec 14:00-22:45 UTC (140 markets, real ticks, 150 ms regime), model `model_cut20261201` (the live w15 model), grid built for 11 Dec, LAT 0.25.
- Set 2: Zenodo PolyOrderBooks 21-24 Aug (129 markets, 1 s snapshots, 50 ms regime), model `model_cut20260807`, LAT 1.0.
- Same simulators as before: cell A via `iw15_step3_v1.py sim` (reference), dip rule via `iw15_imp6_origin_v1.py` with IW15_ORIGIN=market. Delay d2. Fees 0.05 BTC / 0.01 others.

## Result (c a share after fees)
| set | dip rule (v1.3 / item 7) | cell A (w15 v1.1) on the same data | dip - A |
|---|---|---|---|
| 11 Dec recordings | **+12.29** (49 fills, won 77.6% at 0.649) | +12.11 (77 fills, 77.9% at 0.654) | +0.2 |
| Zenodo 21-24 Aug (coarse) | **+3.66** (35 fills, 71.4% at 0.673) | -1.83 (84 fills, 63.1% at 0.644) | +5.5 |
| pooled | **+8.7** (84 fills) | +4.7 (161 fills) | |

## Reading (rule fixed before running)
Dip pooled > 0 (+8.7c) AND dip >= cell A in each set (+0.2c and +5.5c) -> **SUPPORTED**.

## What this cannot show (stated plainly)
- 84 fills in total: noise is about +-8c per set. Set 1 is ONE session (35 correlated windows per coin); every rule was strongly positive that afternoon, so the dip filter
  added ~nothing there (+0.2c). Set 2 is whole-second snapshots in an older fee/hold regime (a coarse bound, as for cell A in addendum 2).
- The mechanism did not replicate cleanly. Classifying cell A's own fills by origin (the improvement-6 diagnostic): on 11 Dec model-led fills earned +14.8c (37) and
  market-led +7.7c (30), the opposite order to the PMData days; on Zenodo market-led fills earned -4.4c (12) vs model-led -8.1c (55). The rule version (which enters at the
  first dip second, not only on cell A's fill) is what was positive in both sets.
- (The imp6 program's "DECISION" line about November does not apply to these runs: no November rows.)
- Not a license: the dip rule stays a post-hoc hypothesis. Its confirmatory test is still the 19 Dec judge (13-17 Dec recordings since addendum 5), then a fresh week if it passes as a secondary.

## Improvement 8 (flow vs requote, PREREG imp8) - 11 Dec, diagnostic
`iw15_imp8_flow_v1.py 20261211 imp7oos_dec11_rule.parquet` (depth rebuilt by `iw15_rec_depth_v1.py`; best-ask parity with the parsed quotes 23,481 / 23,502):
49 dip fills; F30/DEPTH median 0.03 (p25 0.00, p75 0.09). flow-driven (r >= 1.0): 2 fills +37.8c; middle: 6, +1.2c; **quote-driven (r < 0.25): 41 fills, +12.7c**.
Almost every dip on 11 Dec was a maker requote, and those earned money - the opposite of Fable's "skip quote-driven dips". With 2 flow fills the split says nothing yet;
12 Dec runs tonight in the same job. Not a rule change.

## Dip = real ask drop? (Carbon's concern, diagnostic)
Dip fills where our token's ASK fell >= 1c over the 30 s: PMData 611 of 621 (+2.55c), 11 Dec 49 of 49 (+12.29c); mean ask move -9.3c, bid move -9.4c.
"Only the bid fell": 2 fills. The dip is a real drop in the price we pay, not a pulled bid.
