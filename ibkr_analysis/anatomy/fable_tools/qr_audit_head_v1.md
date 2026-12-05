You are an independent code and statistics auditor. No real result of this test has been read. One real development run follows if, and only if, this is clean; then a sealed 40% is read once.

Below: a pre-registration for a test of whether second-by-second quotes can tell a real rejection at a price level from a break, then its code (event finder, downloader, inputs, test). The author cannot audit their own code. One thing already known: the first smoke run printed the average outcome of 904 early events in noise mode (+0.06); rehearsals now hide it.

Please check:
1. Look-ahead: does any input use information after the decision time (touch + 5 s), or any later data in the level, volatility or bar features? Include the touch-second search, the 1-minute bars, and the 5-minute features merged from `feat_SPY`.
2. Do the definitions match the text: levels, sides, the first touch, 5-minute spacing, entry midpoint, outcome horizon, sign, clipping, half-days?
3. Is the statistic and bootstrap right for this population (events cluster by day; two eras; five calendar folds with 5 sessions purged)? Is the placebo sound?
4. Are the pass rules enough to call an edge, and is the sealed-40% plan sound? What could make it look good without being real?
5. Any defect that could crash or change a verdict after real outcomes are read.

For each finding: where, what is wrong, a concrete case, the exact fix. Blocking first. Begin with one line: `CLEAN` or `FIX BEFORE RUN: <list>`.
