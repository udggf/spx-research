# Digest: option strategy combinations reference (pasted by the owner, 19 Nov 2026; source not stated)

A textbook-style table: legs, max profit / loss, Greeks, "when to deploy" by direction and IV, risk tiers, sizing rules.
Status of its claims against our own work:

**Correct mechanics (checked by reading, standard):** leg definitions and max profit / loss of verticals, iron condor,
iron butterfly, butterflies, broken wings, ratios, backspreads, jade lizard, calendars, diagonals; box spreads only on
European cash-settled options (SPX, NDX, Nikkei 225); SPY / equity options are American and physically settled (pin
and early-exercise risk around ex-dividend dates). Small slip: "Big Lizard" usually names short straddle + long OTM call,
not the reverse jade lizard.

**Rules of thumb, NOT evidence:** the "decision matrix" (high IV -> sell premium, low IV -> buy) and IVR thresholds
(> 40-50). On SPY 2018-23 our closest test, options cheap vs recent realised moves (Z1, `PREREG_2026-11-19_layer1-size-vs-straddle.md`),
worked 2018-20 and reversed 2021-23. Literature (Vilkov 2023 via CXO summary): fixed 0DTE sell rules ~0 before costs.
IV rank vs its own past is not yet tested; it would face the same power wall (`NOTE_2026-11-19_seller-side-power-check.md`).

**Agrees with our measurements:** every extra leg pays another half-spread + fee each way (our model: +-$0.01 and
$0.65 a leg on SPY); close short legs before the bell (SPY assignment); pre-earnings long straddles must exit before the
release (our run-up test did).

**Consequence for USD 2,000 (its own sizing rule, 1-2% max loss a trade = $20-40):** SPY cash-secured puts and covered
calls need ~$74,000 (SPY ~740); short strangles / straddles need Tier 3 margin. A $5-wide SPY credit spread risks about
$400 (20% of the account); even a $1-wide spread risks ~$60-90. Within the table's rule only $1-wide SPY spreads,
cheap butterflies and small debit trades fit. Narrow spreads make the fixed per-leg costs a larger share of the credit.
