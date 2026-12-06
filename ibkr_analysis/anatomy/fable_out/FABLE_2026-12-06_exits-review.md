**Verdict:** Carbon's benchmark idea is right, but its exits carry more hidden constants than it admits, and its opening story treats an unconfirmed result as fact. The +0.65 bp band exit has a lower bound of -0.06 and a negative 2019, so by the owner's own rules it is not a finding. "Harvesting micro-exhaustion" is a guess that may be nothing more than shorter holds plus bid-ask bounce.

**1. The five exits and the benchmark**

"Nothing hard-coded" is impossible. Every rule has constants (20 bars, 15 minutes, 2 standard deviations). The honest version is constants in volatility units, counted, and frozen before any run.

- **S1 (ridge):** Drop it. It is a 5-minute SPY direction forecast, and we already know we have no direction.
  - R² will be near zero, so the sign of the prediction is set by the intercept.
  - The intercept is the mean post-entry move, about zero or slightly negative, so the rule becomes "exit at once" or a coin flip.
  - "Theoretically optimal" is wrong.
- **S2 (ratchet):** Flawed as written.
  - The formulas contradict the prose. The stop 1.5V/(1+E) and the giveback V(1-E/2) are both tighter in trends, not wider.
  - It has about seven constants, not "one free parameter".
  - It uses the intrabar peak and an intrabar stop in the same 1-minute bar, and the order of the two is unknowable in 2021.
  - A giveback of one 1-minute range is hit by noise within a few bars, so this is a fast time exit in disguise.
  - If kept, fix the sign, update the peak only at bar close, and fill at the next bar's open.
- **S3 (swing structure):** It has no look-ahead if the pivot is used only after bar k closes; check this in the code. "Zero parameters" is false, since there are at least six. It belongs to the same family as the confirmation exits that already scored -0.17 to +0.02. Keep it only as the formal version of his own style, so he can see its score.
- **S4 (variance clock):** The best idea, because it matches his record, but it needs repairs.
  - τ=5 is hard-coded while also listed as fitted.
  - "5-bar favorable midpoint" and "momentum decelerates" are undefined.
  - The 60-minute window is undefined before 10:30, and the first bar's true range contains the overnight gap.
  - Simplify it to a hurdle plus a variance-time stop.
  - Require it to beat a plain wall-clock stop, or the plain clock wins.
- **S5 (quantiles):** Fragile.
  - A 120-minute lookback does not exist before 11:30.
  - Just after the open, the lookback is yesterday's quiet close, so everything looks like a 95th-percentile burst.
  - A 95th percentile of about 118 overlapping returns rests on six observations.
  - The 15th-percentile loss cut fires on roughly one bar in seven, so it is another fast exit.
  - If kept, rank against the same time-of-day window over the prior 20 days.

**The duration-matched benchmark** is the right idea, since most exits here "win" simply by being quick. Carbon's build is vague, so I would do it this way:

1. Record each candidate's hold h_i in minutes for every trade.
2. Stratify trades by entry-time bucket (three buckets) and entry-volatility tercile (trailing data only). Fast exits cluster in high volatility, so matching only the overall distribution is not enough.
3. Set trade i's benchmark to the average of its own signed return from entry to entry+h_j, over the holds h_j of all same-stratum trades on other days. Cut at the close. Use the full average rather than random draws.
4. Use the same fill convention for both: next-bar open.
5. Sum candidate minus benchmark by day, then run the day-clustered bootstrap.
6. Report "benchmark minus baseline exit" separately. That is the pure speed effect. It is real and useful, but it is not adaptive skill.

**2. The scorecard**

- **Cells:** Four at most, fixed at entry so each trade sits in one cell and the cell is known at every exit decision.
  - Trend versus chop: 30-minute efficiency ratio against its trailing 60-day median.
  - High versus low volatility: today's realised range so far against the 20-day median for that time of day.
- **Why so few:** The full-sample standard error on coded entries is about 0.4 bp (implied by +0.65 with a bound of -0.06). Four cells times two years makes it about 1.1 bp per cell-year. Only effects near 2.5 bp would clear a corrected test, which is four times the best effect seen so far.
- **Exits:** Six at most. The baseline, plain clock stops at 3 and 10 minutes as controls, the band take-profit, simplified S4, and S3.
- **Stream A, random entries:** Random minutes matched to his time-of-day mix, random side, about 30 a day. This stream has the statistical power.
- **Stream B, coded entries:** His actual chart locations.
- **Drop Carbon's stream C.** An "oracle tilt" is look-ahead by construction, and the answer depends on how you build the tilt. Whether exits preserve an edge cannot be tested until an entry has one.
- **His 900 real fills:** Descriptive only, since 2022-2025 is spent.

Selection, all pre-registered:

1. Freeze the definitions, cells, benchmark and fills. Any tuning (S4's c and horizon) uses 2019 only, with three grid values at most.
2. On 2019, pick per cell the exit with the highest excess over the duration-matched benchmark. Streams A and B must agree in sign.
3. On 2020, test only those four picks. Use one-sided Holm at 5% across the four, so the first threshold is 1.25%. A cell that fails is labelled "no difference: use the plain clock stop".
4. Run one pooled test on 2020: does the cell-to-exit map beat the single best exit used everywhere? If not, the scorecard collapses to one line and should be reported that way.
5. On 2021, read the frozen map once. The pooled test is primary; per-cell signs are secondary.

Before step 5, use the 2019-2020 1-second data to check that next-bar-open fills are within about 0.1 bp of the first second after the signal.

One caveat: the four earlier exit results already used 2019-2020, so 2020 is not a clean confirmation for the band exit.

**3. What it can honestly show**

With no direction, no exit creates expected SPY profit unless the state predicts the next few minutes. So the scorecard can show three things:

- **The speed effect:** what holding longer costs.
- **State skill:** whether any state-based exit beats a blind exit of the same speed. This is really a small claim that SPY is predictable, and I would expect under 1 bp.
- **Shape:** win rate, tails and hold time, as description only.

It cannot show two things:

- **Option P&L.** We have no option prices. Theta and spreads are untested, and spreads do not cancel, because they widen in exactly the bursts where band exits sell.
- **Which exit is best once entries have an edge.**

A finding worth the 2021 read must meet all of these:

- Excess over the duration-matched benchmark is positive in 2019 and 2020 separately.
- It is positive on both streams.
- The Holm-adjusted lower bound is above zero.
- The size is at least 1 bp. At SPY near $300 that is about 3 cents, or 1.5 cents on a half-delta option, roughly one option spread.
- It survives next-bar-open fills.

If only the speed effect survives, the finding is "exit within N minutes". Test that one simple rule and skip the map. If nothing passes, do not spend 2021 on exits. Keep it for entries, which are the real problem.

**4. The most likely way this fools us**

The scorecard format forces a winner in every cell. Twenty-plus numbers with about 1 bp of noise each will always produce a believable "best exit per scenario" pattern, and fast exits will top it through speed alone.

The check is to put two placebo exits on the card. These are coin-flip exits whose holds are drawn from the real exits' stratified hold distributions. Then compare:

- If the placebos win cells in 2019 about as often as chance (2 in 8 exits), the map is noise.
- If the spread between real exits is no wider than the spread between placebos, the map is noise.

Report that result, together with the pooled map-versus-single-exit test on 2020, before anyone looks at 2021.