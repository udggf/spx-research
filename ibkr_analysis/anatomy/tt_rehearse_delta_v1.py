#!/usr/bin/env python3
"""Amendment 4 rehearsal check: on the planted trades only (one a day), the planted-minus-real change of A_30, matched on (day, side, entry). Prints ONLY the change."""
import pandas as pd
P, R = pd.read_parquet("tt_out/tt_trades_plant.parquet"), pd.read_parquet("tt_out/tt_trades.parquet")
P = P[P["planted"] & (P["kind"] == "third")][["di", "side", "A", "A_30"]]; R = R[(R["kind"] == "third")][["di", "side", "A", "A_30"]]
M = P.merge(R, on=["di", "side", "A"], suffixes=("_p", "_r")).dropna()
d = (M["A_30_p"].astype(float) - M["A_30_r"].astype(float)).mean()
print(f"planted trades matched {len(M)} | mean change of A_30 {d:+.2f} bp (planted 7; need >= 3.5) | rehearsal {'PASS' if d >= 3.5 else 'FAIL'}")
