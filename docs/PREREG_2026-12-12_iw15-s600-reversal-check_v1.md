# PREREG 2026-12-12 (~05:35 UTC) - do sides priced 0.65-0.85 with 5 minutes left lose more often than their price says? (owner: "Add the 5-minute check") - measurement, v1

Prompted by live w15: 5 of 6 losses were ahead 0.70-0.87 (model) / 0.64-0.83 (market) at s 600 and reversed in the last 5 minutes (RESULT_2026-12-12_w15-why-losers-entered_v1.md).
## Check (program `iw15_s600_calib_v1.py`, our recordings, all markets x both tokens, nothing traded)
At n = t0 + 600: token mid = (best bid + best ask) / 2; keep 0.65 <= mid <= 0.85. Record won (official outcome). Report n, mean mid, won%, (mid - won) in points, by band 0.65-0.75 / 0.75-0.85,
and the number of distinct windows (the four coins in one window are correlated). Days: 11 Dec (now) and 12 Dec (tonight's job). The 13-17 Dec judge days are NOT used.
## Reading (fixed now)
"Late reversals more common than priced" only if on BOTH days won% is below mean mid by >= 5 points with >= 50 cases per day. Otherwise: priced fairly; the live losses
are ordinary late risk. Nothing changes on the bots either way; a later exit rule would need its own PREREG and a fresh-week test.

## RESULT 11 Dec (12 Dec ~05:37 UTC)
32 tokens (20 windows; below the 50-case rule) priced 0.65-0.85 at s 600: mean mid 0.749, won 84.4% -> sides that were ahead won MORE often than priced (-9.4 pts):
0.65-0.75: 17, mid 0.706, won 82.4%; 0.75-0.85: 15, mid 0.799, won 86.7%. By coin: SOL the only one below price (9 cases, 66.7% vs 0.749). 12 Dec runs tonight.
