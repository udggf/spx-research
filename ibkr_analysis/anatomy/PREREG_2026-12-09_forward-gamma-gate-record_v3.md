# PREREG: forward paper record of the dealer-gamma rules, v3 (replaces v2's option form; signals and reading as v2)

Written 10 Dec 2026 ~00:10 AEST, before the first v2-recorder snapshot (first slot 10:30 New York, 9 Dec session). No forward result
has been looked at. Why: `RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md` (outside evidence, not our seen data): for a
one-hour hold the cheapest single-option form is a 1-3 day expiry closed the same day, about 0.70 delta, with patient limit fills;
same-day options carry the largest variance premium and spread. Owner, 9 Dec: "Go". Paper only.

## Data
`opt_snap_recorder_v2.py` on train2 (from the 9 Dec session): at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30, 15:55 New York, SPY and
every option of today's expiry (6 strikes each side) and of the next three expiries (8 strikes each side), with bid, ask, delta, IV,
gamma, open interest; then the day's 1-minute and daily SPY bars. GEX from the owner's hand-downloaded DIX.csv (dated copies kept);
VIX from the Cboe public file. Ex-dividend fix as v2.

## Signals (unchanged from v2)
A FOLLOW (LOW gamma, |m| >= k, side of m), U FOLLOW UP ONLY (LOW gamma, m >= k, call), B BOUNCE (HIGH gamma, m <= -k, call); decisions at
the six hourly snapshots 10:30-15:30; exit at the next snapshot (15:30 exits at 15:55).

## Option form (judged)
**The next expiry after today (1 trading day out); the strike whose delta at entry is nearest 0.70 (calls) or -0.70 (puts).**
Entry at the ASK, exit at the BID of the same contract one snapshot later; P&L = (exit bid - entry ask - 0.013) / entry ask.
Baseline: the same form of CALL at the same snapshots on the same days.
Shown, not judged: the 2- and 3-day expiries at 0.70 delta; v2's same-day one-strike-in-the-money form; a "patient fill" line paying 45%
of the quoted spread each way (the research's 42-46% for mid-price limit orders) instead of the full spread; 10:30 and 11:30 only.

## Reading (as v2)
Each rule once at 400 trades (again at 800). Primary: mean P&L per trade after commission. PASS: above 0 with a one-sided day-clustered
p <= 0.05 / 3 and above its baseline. FAIL: the whole 95% range below +2% a trade. NOT RESOLVED otherwise. Before a reading only counts.
The scorer `fgr_score_v3.py` is written, committed and rehearsed on made-up data (planted edge must PASS, a coin must not) before its
first reading.

## Expectation, written first
A and U: NOT RESOLVED or FAIL (mean move about 0 on 2024-25). The research's model puts break-even near 52-53% right for this form;
the 2024-25 up-side hit rate was 60%, the down side 48%. B: open.

## Addition (10 Dec 2026 ~00:55 AEST, before any forward data is scored): own dealer-gamma inputs recorded
From `RESEARCH_2026-12-10_deep-research_dealer-gamma-from-free-data_v1.md` (methods A and B): `chain_oi_recorder_v1.py` on train2 stores,
each session at 09:40 New York, the whole SPY chain out to 60 days within 15% of the price (about 4,300 options, 17 expiries) with the
previous night's open interest, IV, delta and gamma (`rec/chainoi/`). SPX index options are not on moomoo, so the measure is SPY-only.
Purpose: build the research's own measures forward (net gamma from yesterday's open interest repriced at each decision, same-day and
1-60-day buckets, scaled by dollar volume; and the break-even-band gate x hedge-pressure term) and compare them with the SqueezeMetrics
daily GEX as the gamma state for rules A / U / B. Their exact formulas and the comparison test are written in a new rules file and
rehearsed BEFORE any recorded day is scored; nothing is defined after looking.
