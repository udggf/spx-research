My edge-origin prediction was wrong, so weight my microstructure priors accordingly.

**1. One input family: whether a dip came from flow or from a requote**

Item 2 confirms Binance-only inputs are exhausted. The only family with information beyond the price is Polymarket's own flow. For dip signals (our side's mid fell at least 0.05 logit in 30 s, |dq| < 0.05):

- F30 = net signed taker shares against our side in [n-30, n), counting sells of our side plus buys of the other side, minus the reverse.
- Divide F30 by the displayed depth within 2c of mid on our side at n-30.
- **Flow-driven dip:** F30 ≥ 1.0. Takers pushed the price while Binance was flat. Hypothesis: this reverts, so buy.
- **Quote-driven dip:** F30 < 0.25. Makers requoted down unprompted. Hypothesis: they know something, so skip.

This is a rule, not a model input, because there is too little history to train on. Run the diagnostic on 11-12 Dec and the spent PMData days if they carry trades, then judge on a fresh week. My prior that the split has the sign I state is about 55%.

**2. Item-3 band**

- **Better single candidate:** the band (ask 0.70-0.90, s 60-300). It is positive in all three months, while the dip rule's spent-data profit is all September (+9.4, -0.5, +0.3). On the only 150 ms data the dip filter added +0.2c, and its mechanism reversed there.
- **Caveats on the band:** it was the best of 12, its November figure is +4.5c with roughly ±7c of noise, and the earlier print tests on favourites were negative.
- **Do not combine.** Band plus dip leaves about 20 fills a day, which is untestable and one more forking path.
- **Do not relax the 150-fill rule after the fact.** The check failed and should stay recorded as failed. The honest route is a dated amendment, written before any judge day is opened, admitting the band as a named secondary with the deviation disclosed. Apply the Bonferroni bar across all secondaries (now band and dip), and require a fresh week before it replaces anything.
- **Judge is shrinking.** Using 12 Dec as a check leaves 13-17 Dec. Stop taking days from it.

**3. Live today**

Keep v1.1 (cell A) live, with v1.3 and the band in dry run as shadows logging decision asks.

- At $3 a trade the money at risk is trivial, roughly -$0.15 a trade even at November's rate. The pilot's value is fill data (item 4), which calibrates the simulator for the 19 Dec judge.
- That calibration only works if the live rule is the judged primary. Neither challenger has earned a swap: the dip is a post-hoc hypothesis with 84 out-of-sample fills, and the band failed its own check.
- The dip filter would also cut fills by about half and delay item 4.
- If the owner insists on a change, I would pick the band over the dip. Either way it is a pilot of a hypothesis.

**Stop number for the first 40 fills**

P&L cannot be the trigger, since its noise is about ±7c at 40 fills. Use the 10 s markout: our side's mid at fill + 10 s minus the mid at decision, averaged over fills. Its noise is about ±0.6c.

- Stop if the mean is ≤ -1.5c. That means fills are being adversely selected beyond what the simulator assumes.
- Compute the same number for simulated fills on the recordings. A live-minus-simulated gap worse than -1c also means the simulator's P&L cannot be trusted.