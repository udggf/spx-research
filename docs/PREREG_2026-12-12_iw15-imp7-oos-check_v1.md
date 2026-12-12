# PREREG 2026-12-12 (~02:10 UTC) - IMPROVEMENT 7 (dip entry) OUT-OF-SAMPLE CHECK, v1

Owner's request: test the dip version (w15 v1.3 / item 7) on out-of-sample Polymarket data; the 12-18 Dec recordings stay reserved for the 19 Dec judge.
Written before the dip rule is run on any of the data below.

## Inventory (15m in-window books, BTC/ETH/SOL/XRP)
| source | used before | status for the dip rule |
|---|---|---|
| PMData 8/22 Sep, 6/20 Oct, 3/17 Nov | the dip rule was FOUND on them (improvement 6) | spent |
| **our recordings 11 Dec 14:00-22:45 UTC** (`rec/quotes_20261211.parquet`, 140 markets, real ticks, 150 ms regime) | cell A first look only; dip never run | **clean - set 1** |
| **Zenodo PolyOrderBooks 21-24 Aug** (`rec/quotes_zenodo.parquet`, 129 markets, 1 s change-only snapshots, 50 ms regime) | cell A coarse bound only; dip never run | **clean but coarse - set 2** |
| our recordings 12-18 Dec | - | RESERVED for the 19 Dec judge, not touched |
| PMData free quota (24 units = 1 coin-day) | - | clean but kept as reserve (ledger); not used without the owner's go |
| HF aliplayer1 updown (to 26 Apr) / outcometick free sample (BTC 5m, 9 Dec) | - | pre-TWAP regime / no 15m markets: not usable |

## Runs (unchanged code paths: `iw15_step3_v1.py sim` for cell A, `iw15_imp6_origin_v1.py` with IW15_ORIGIN=market for the dip rule)
- Set 1: model `model_cut20261201` (the live w15 model; trained to 30 Nov), grid built for 11 Dec, LAT 0.25, outcomes Gamma official (`outcomes_v1`).
- Set 2: model `model_cut20260807` (trained before 7 Aug), existing grid, LAT 1.0 (whole-second snapshots, as in addendum 2), outcomes `outcomes_zenodo`.
- Cell A is re-run on the same grid as the reference. Primary delay d2; the dip rule's table is d2 (its program has no d5 path; stated).

## Reading (fixed now; decides only whether item 7 stays a candidate - not a license, not the judge)
- SUPPORTED: dip rule c/share > 0 pooled over both sets AND dip >= cell A c/share in each set.
- CONTRADICTED: dip rule pooled c/share < 0.
- otherwise INCONCLUSIVE. Expected size: tens of fills per set; +-8c noise per set is normal and is stated with the result.
