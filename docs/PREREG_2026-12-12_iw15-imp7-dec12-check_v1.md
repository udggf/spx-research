# PREREG 2026-12-12 (~02:20 UTC) - IMPROVEMENT 7 (dip entry) check on 12 Dec recordings + JUDGE WEEK SHIFT, v1

Owner's decision (12 Dec, asked and answered in chat): use today's 12 Dec recordings now for the dip-rule check. Consequence, recorded here before anything is run:
**12 Dec leaves the reserved judge for EVERY rule.** PREREG step 3 addendum 4's single judge becomes **13-17 Dec at 150 ms** (5 days); 18 Dec stays the separate 100 ms read.
Bar unchanged (>= 50 fills, >= +2c a share, info b lower > 0, d5 > 0; amendment 1: day-block lower 95% > 0, multiplicity rules).

## The check (12 Dec 00:00-24:00 UTC, our ct-bookstream recordings, real ticks, 150 ms regime)
Same as the 11 Dec run of `PREREG_2026-12-12_iw15-imp7-oos-check_v1.md`: model `model_cut20261201` (the live w15 model), grid for 12 Dec, LAT 0.25,
outcomes Gamma official; cell A via `iw15_step3_v1.py sim`, dip rule via `iw15_imp6_origin_v1.py` (IW15_ORIGIN=market), d2.
Run once, after 00:20 UTC 13 Dec, by `iw15_dec12_local_v1.sh` (laptop: copies only bookstream3/20261212 read-only from the VPS) and `iw15_dec12_job_v1.sh` (train2).
Disk: train2 copy of the raw 11 Dec recordings is deleted first (already parsed to rec/quotes_20261211.parquet; the original stays on the VPS).

## Reading (fixed now; decides only whether item 7 stays a candidate - not a license, not the judge)
- 12 Dec alone: SUPPORTED if dip c/share > 0 AND dip >= cell A; CONTRADICTED if dip < 0; else INCONCLUSIVE.
- Also reported: pooled over the three clean sets (Zenodo Aug, 11 Dec, 12 Dec), fill-weighted.
- One day (~96 windows per coin, correlated): expect +-6-8c noise; stated with the result.
