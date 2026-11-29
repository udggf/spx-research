# Desk check A (19 Nov 2026, owner "Go"): weekend premium vs costs at $1 width, SPY. Entry prices only, no outcomes.

Fridays 2018-2023 with a Monday expiry and trades at 15:40-15:44: 260 (41-46 a year). Median entry prices a share:
ATM put $0.65-2.18 by year; $1 put credit spread at the money $0.28-0.40 (median credit $34 a contract);
$1 iron condor (shorts ~$1-2 out) median credit $56.
Costs (+-$0.01, $0.65 a leg): put spread $3.30 to open (10% of credit), $6.60 if both legs must be closed Monday (19%);
iron condor $6.60 (12%) / $13.20 (24%).
Published premium (OptionMetrics, SPX 1DTE ATM put-write 2018-25; vendor figures, not checked): Monday expiries ~2/3 of
profit from ~1/5 of trades, roughly 0.05% of collateral a weekend = ~20% of an ATM put's price (my conversion, rough).
If the same share applied to a $1 spread: ~+$7 a spread before costs vs $3-7 costs -> ~$0-4 net. Outcome SD of a
$1 spread ~$45 -> t over 260 Fridays well below 1. Verdict: at $1 width the weekend premium is about the size of the
costs; no test and no forward line proposed.
Also found (`ml/fly_val_6y.log`, 18 Nov): the 182-input 0DTE pricing score ranks straddles well (rank corr +0.23 on
validation) but buyers lose in every decile (-0.9% top) and $2-3-wing iron flies lose $9-15 in every decile: the
buy/sell switch on SPY 0DTE is already tested and loses on both sides after costs.
