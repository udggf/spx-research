# Qwen 4 Max follow-up research after step B (5 Dec 2026; owner's rule: ask Qwen when a v3 step misses its bar)

Brief: `scratchpad q_followup.txt` (our numbers, constraints, 5 questions). Status (set by Claude; Qwen flags its own soft citations; nothing here checked against the papers):
- **Its arithmetic (cost as a share of premium, the +12-18% size hurdle from our 0.89, Kelly growth for 8 trades a year)** -> checked by hand, correct as arithmetic.
- **"Size (buying movement) loses at every expiry; intraday direction is closed by costs; multi-day conditional direction on the cheap side of the skew is open"** -> its view, consistent with our results so far. NOT adopted as a stop: the owner's standing goal keeps the 0DTE / 1DTE search going; its design 4a is a cheap 0DTE test and goes first on that line.
- **Design 1 (strike / expiry split of the dip-buy entries), 2 (call IV vs forecast and skew slope as a dip gate, with a VIX-matched placebo), 3 (exit / monetisation rules on the dip entries)** -> candidates for the dip-buy part of the toolkit; need the owner's go (dip-buy v2.0 is frozen).
- **Design 4a (does the option markup have a clock shape: realised / implied by hour of day and day type)** -> TESTABLE now with step B's data; registered as the next 0DTE measurement.
- **Design 4b (dealer gamma sign as a size predictor)** -> needs open interest by strike; GEX direction already closed; low priority.
- **Design 5a (pre-FOMC drift as a 14-day call) / 5b (event straddles when the markup is small)** -> testable; needs FOMC / CPI / jobs calendars (CPI dates not on file).
- **VIX9D / VIX / VIX3M slope as an input** -> agrees with two earlier reports; we hold VIX only after 2023 (VIX9D / VIX3M need a free download).
- **Sizing: quarter-to-half Kelly (8-17% of the account a trade), not the 50% cap; "10x and survival are in conflict"** -> for the owner's prompt 4 (sizing); not adopted by Claude.

---

Below, every claim is tagged **(a)** = measured in a published or reproducible test, **(b)** = practitioner convention with no evidence I can point to, **(c)** = my inference. Where I cannot name a source I say **no evidence**. I flag places where my recall of a specific number is soft rather than pretending precision.

---

# 0. The arithmetic that decides most of this (read first)

Three quantities, computed from the numbers you gave plus standard option mechanics. These are **(c)**, but they are arithmetic, not opinion, and they eliminate whole branches of the search.

**0.1 Your friction is fixed in underlying terms and variable as a share of premium.**
9c of SPY round trip ≈ 4.5c of option value at delta 0.5, plus the option's own spread. As a fraction of premium:

| Option | Premium | Friction ≈ | % of premium |
|---|---|---|---|
| 0DTE, 1 hour left, ATM | $1.20 | 5.5c | **4.6%** |
| 0DTE, morning, ATM | $4.50 | 5.5c | **1.2%** |
| 14 DTE ATM | $12 | 6.5c | **0.54%** |
| 45 DTE ATM | $22 | 7c | **0.32%** |
| 14 DTE 10-delta call | $0.60 | 3c | **5.0%** |

**(c)** Inference: the same signal has to be ~9x better per unit of time to survive intraday than to survive a two-week hold. And cheap OTM options — the only instruments that mechanically produce 10x — carry the worst friction-to-premium ratio in the entire chain. Your intraday result (edge of +3.7 points of premium gross, −1.5% net) is exactly what this table predicts.

**0.2 The "size" hurdle is not zero, it is ~+12–18%.**
Your realised/implied ratio of 0.89 means a variance-clock straddle needs realised variance to exceed implied by ~12% just to break even gross, and ~15–18% after friction. **(c)** So a variance forecast that merely beats the market's forecast is worthless to you; it has to beat it by a sixth. That is a much higher bar than "predict volatility well."

**0.3 10x/year requires log growth of ln(10) = 2.303 per year.**

- At 8 trades/year: 0.288 log growth per trade.
- At 250 trades/year: 0.0092 per trade.

Take a genuinely strong dip edge — 60% wins, +150% on winners, −70% on losers. Kelly fraction f* = (0.6·1.5 − 0.4)/1.5 = 0.333. Growth per trade at full Kelly = 0.6·ln(1.5) + 0.4·ln(0.667) = 0.081. Eight trades → 0.65 → **1.9x/year**, with routine 35–50% drawdowns **(c)**. To get 2.303 from 8 trades you need 3.5x the growth rate of a full-Kelly bet on an edge that good. Overbetting Kelly by 3.5x on a 60/150/70 bet gives negative expected growth **(c)**.

**Honest answer on the goal:** no documented option-buying edge delivers 10x/year as an expectation. 10x/year is reachable only as a tail outcome of a strategy whose *median* is somewhere between 0.3x and 2x. I'll treat the goal as "maximise P(large multiple) subject to not going broke," and say so explicitly in the designs. Anyone who tells you a durable 10x/year long-premium program exists is describing a lottery ticket they sold, not a strategy.

---

# 1. Where has an index-option BUYER found a durable, cost-surviving edge?

**The blunt finding: almost none of the published option edges are long-premium, unhedged, and cost-surviving. The literature's edges are (i) short premium, (ii) delta-hedged relative value, or (iii) cross-sectional single-name.** Your constraint set — long only, no selling, no margin, no stock hedge — deletes (i), (ii), and (iii) by construction **(c)**.

## 1.1 The baseline you are fighting (all measured)

- **Coval & Shumway (2001), "Expected Option Returns," *Journal of Finance*** — zero-beta ATM index straddles earn negative average returns; the reported magnitude is roughly −3% per week on SPX **(a)**, sample early-to-mid 1990s. Soft recall on the exact figure; the sign and significance are solid.
- **Bakshi & Kapadia (2003), "Delta-Hedged Gains and the Negative Market Volatility Risk Premium," *RFS*** — delta-hedged long index options lose on average **(a)**.
- **Carr & Wu (2009), "Variance Risk Premia," *RFS*** — variance swap longs pay a persistent negative premium on the index **(a)**.
- **Bondarenko (2014), "Why Are Put Options So Expensive?", *Quarterly Journal of Finance*** — OTM index puts have severely negative average returns; the implied risk aversion needed to justify them is implausible **(a)**. Sample roughly 1996–2012.
- **Garleanu, Pedersen & Poteshman (2009), "Demand-Based Option Pricing," *RFS*** — end-user demand pressure (one-way institutional put buying, dealer inventory limits) makes index options expensive, and the expensiveness is measurable from demand data **(a)**. **This is the single most useful paper in the list for you**, because it says *why* the price is above the move: it is a demand/intermediation price, not a forecast. That means the cheap side is wherever demand is absent — and it tells you the overpricing is not uniform across strikes or states **(c)**.
- **Bollen & Whaley (2004), "Does Net Buying Pressure Affect the Shape of Implied Volatility Functions?", *JF*** — net buying pressure by strike moves implied vol, especially index puts **(a)**.

## 1.2 Candidates for a genuine long-side edge, with honest verdicts

**(A) IV minus realised-vol sorts — Goyal & Saretto (2009), "Cross-Section of Option Returns and Volatility," *JFE*.**
Sort on (implied vol − historical realised vol); buy the low spread, sell the high spread; large delta-hedged long-short returns **(a)**, sample ~1996–2006.
**Verdict: not usable.** It is delta-hedged (you cannot hedge), it is a long-short spread, and to my knowledge the long leg alone is small relative to the short leg. **No evidence** of a published, long-only, cost-inclusive, post-2022 replication of the long leg. Your own finding that implied exceeded realised in every group your model found is consistent with the long leg being the weak leg **(c)**.

**(B) Conditional equity premium when implied vol is high — the literature that actually supports your surviving edge.**

- **Bollerslev, Tauchen & Zhou (2009), "Expected Stock Returns and Variance Risk Premia," *RFS*** — the variance risk premium (implied minus realised variance) positively predicts short-horizon excess market returns; small monthly R², larger at quarterly horizons **(a)**. High VRP states = high subsequent equity returns.
- **Nagel (2012), "Evaporating Liquidity," *RFS*** — the profitability of short-term reversal rises sharply with VIX; reversal is compensation for supplying liquidity, and the pay is largest in high-vol states **(a)**. Cross-sectional stocks, not index calls — but it is the cleanest published statement of "buying after fear pays more when fear is high."
- **Moreira & Muir (2017), "Volatility-Managed Portfolios," *JF*** — scaling equity exposure inversely to *realised* vol raises Sharpe, 1926–2015 **(a)**. **This points the opposite way from your edge.** Two honest caveats: (1) **Cederburg, O'Doherty, Wang & Yan (2020), "On the performance of volatility-managed portfolios," *JFE*** find the out-of-sample gains do not reliably survive across factors and implementations **(a)**; (2) the signal is realised vol, not implied vol, and in a crash realised and implied diverge **(c)**. My read: your edge and Moreira–Muir are not in conflict, because you are conditioning on *implied* vol plus a price drawdown, which is a VRP/liquidity-provision state, not a realised-vol state. **Label this reconciliation (c) — it is my inference, not a tested result.**
- **Sign disagreement worth knowing:** Bali & Hovakimian (2009), "Volatility Spreads and Expected Stock Returns," *Management Science*, find the implied–realised spread *negatively* related to future returns in single names **(a)**, opposite in sign to the market-level BTZ result. The literature does not speak with one voice here **(a)**.

**Verdict on (B): this is the real thing, and you have already found it.** There is **no evidence** in peer-reviewed work of a test specifically of "long SPY calls when VIX ≥ 30 and 2-day RSI very low, held days-to-weeks, net of option bid-ask." The nearest measured anchors are BTZ and Nagel. Your out-of-sample result is, as far as I can tell, a private replication of a mechanism the literature supports but has not tested in that exact form. Treat it as your property, not as a known published edge — which means it deserves the harsher robustness tests in §5.

**(C) Pre-FOMC drift — Lucca & Moench (2015), "The Pre-FOMC Announcement Drift," *JF*.**
S&P 500 earns ~49bp in the 24 hours before scheduled FOMC announcements, 1994–2011, ~8 events/year, and this accounts for a large share of the realised equity premium **(a)**. Follow-up work by the same authors documents that the drift weakened and/or shifted after 2011 **(a)**; my recall of the exact follow-up outlet is soft — verify before relying on the post-2011 magnitude.
**Verdict:** the strongest published *directional, calendar-timed* index effect, but (i) its post-2011 status is contested, (ii) I know of **no evidence** testing it as a *long-call* strategy net of the event's implied-vol markup. See design 5.

**(D) Macro-announcement premium — Savor & Wilson (2013, *JFQA*; 2014, "Asset pricing: a tale of two days," *JFE*)**; theoretical treatment in **Ai & Bansal (2018), *Econometrica***.
Average equity returns are much higher on scheduled CPI/FOMC/NFP days than on other days **(a)**.
**Verdict:** measured for the *underlying*. Whether the option is cheap on those days is a separate question, and there is **no evidence** either way in published work I can name. Practitioner convention is that event vol is *overpriced* **(b)**. This is testable and is design 5.

**(E) Turn-of-the-month — McConnell & Xu (2008), "Equity Returns at the Turn of the Month," *FAJ*.**
A disproportionate share of the month's equity return falls on the last trading day and the first three of the next **(a)**, long sample. **No evidence** of a post-2022, option-net-of-cost test.

**(F) Overnight drift.**
**Lou, Polk & Skouras (2019), "A Tug of War: Overnight Versus Intraday Expected Returns," *JFE*** — overnight and intraday returns have opposite signs for large parts of the cross-section, with momentum profits accruing overnight **(a)**. **Bogousslavsky (2021), "The cross-section of intraday and overnight returns," *JFE*** — related decomposition **(a)**. **Boyarchenko, Larsen & Whelan, "The Overnight Drift"** (NY Fed staff report, later journal version) — positive average overnight returns in equity index futures, robust across subperiods, concentrated in specific hours of the overnight session **(a)**; my recall of the exact clock decomposition is soft.
Commercial validation attempt: NightShares launched overnight-session ETFs in 2022 and shut them down in 2023 **(a)** on existence; **(b)** on my recall of the closure date — verify.
**Verdict for you: unusable directly.** You cannot buy an option at 4pm and sell at 9:30am at a fair price; the overnight variance and the overnight drift are both in the quote, and you cross two spreads. The usable version is *close-to-open conditional information*, not capturing the drift **(c)**.

**(G) Index-level pinning / expiration effects.**
**Ni, Pearson & Poteshman (2005), "Stock price clustering on option expiration dates," *JFE*** — expiration-day prices cluster at strikes **(a)**. **Golez & Jackwerth (2012), "Pinning in the S&P 500 futures," *JFE*** — pinning mechanism in the index **(a)**.
**Verdict:** these are measured, but the tradeable expression is short gamma / short straddles near strikes. Long-only, you are on the wrong side. **No evidence** of a long-option pinning edge.

**(H) 0DTE specifically.**
There is academic work on retail 0DTE trading finding systematic retail losses (I believe Beckmeyer, Branger & Gayda, working paper, ~2023, on retail 0DTE losses and learning) **(a) on the direction of the finding, soft on the citation** — verify before quoting. Cboe publishes 0DTE volume-share statistics **(a)**.
**No evidence** of any published, reproducible, cost-surviving *long-premium* 0DTE index edge. Your own 0.89 ratio and 35% beat-rate are, as far as I know, the best evidence on that question that exists anywhere, including the literature.

**(I) The public reproducible benchmarks — do this before anything else.**
Cboe publishes downloadable daily histories for rules-based long-premium and hedge indices **(a) on availability**:

- **PPUT** (S&P 500 5% Put Protection) — buys 5% OTM monthly puts. Long-run it materially lags SPX total return **(a)** on direction; exact drag verify from the data.
- **VXTH** (VIX Tail Hedge) — holds SPX total return plus a monthly purchase of ~30-delta VIX calls, with a weight that *shrinks as VIX rises* and goes to zero above a threshold. My recall of the buckets is 1% / 0.5% / 0.25% / 0% across VIX ≤15, 15–30, 30–50, >50 **(b) — verify against the Cboe methodology PDF**. Over its published history it has been reported to beat SPX total return with smaller drawdowns **(a) on the index data existing, soft on the magnitude)**.
- **PUT, BXM, CLL** — short-premium indices, useful only as *your* benchmark for what you are refusing to do.
- **Cboe Eurekahedge Long Volatility and Tail Risk indices** — downloadable **(a)**; these are the honest track record of professional long-vol: long flat-to-bleeding stretches punctuated by spikes **(a)** on shape, **(b)** on specific annualised numbers.

**(c)** Inference: the existence of VXTH is the most important fact in this section for your account. It is a *published, rules-based, long-only-option* program whose weight rule is explicitly "buy convexity when it is cheap, stop buying when it is expensive" — the inverse of the naive tail-hedge, and structurally the same instinct as your dip edge. It is free to download and gives you a 15+ year out-of-sample check on the *principle* you are already trading.

## 1.3 Summary table for Q1

| Candidate | Published? | Long-only usable? | Net of costs? | Post-2022? |
|---|---|---|---|---|
| Short VRP / straddle selling | (a) strong | **No** (barred) | yes | yes |
| Goyal–Saretto IV−HV long leg | (a) | needs delta hedge | **no evidence** | **no evidence** |
| High-VRP / high-VIX dip call buying | (a) mechanism only | **yes** | your test only | your test only |
| Pre-FOMC drift, long calls | (a) underlying | yes | **no evidence** | contested (a) |
| Macro-day premium, long options | (a) underlying | yes | **no evidence** | **no evidence** |
| Turn-of-month, long calls | (a) underlying | yes | **no evidence** | **no evidence** |
| Overnight drift via options | (a) underlying | **no** (two spreads) | no | n/a |
| Pinning | (a) | **no** (wrong side) | no | n/a |
| 0DTE long premium | — | — | **no evidence** | **no evidence** |
| VXTH-style cheap-convexity buying | (a) index | **yes** | index is costless-ish | (a) data available |

---

# 2. Which information beats the option price that your 17/34 inputs lack?

I'll separate three things that get conflated: **(i)** predicts the *underlying's* move, **(ii)** predicts it *beyond what the option price already embeds*, **(iii)** predicts it enough to clear ~12–18% variance overpricing plus friction. Almost everything in the literature is (i). Very little is (ii). Essentially nothing tested is (iii) **(c)**.

## 2.1 Order flow (signed trades, aggressor imbalance)

**Evidence:**
- **Cont, Kukanov & Stoikov (2014), "The Price Impact of Order Book Events," *Journal of Financial Econometrics*** — order-flow imbalance explains *contemporaneous* price changes with high R² **(a)**. This is explanation, not forecasting. Widely misread as prediction **(c)**.
- **Kolm, Turiel & Westray (2023), "Deep order flow imbalance," *Mathematical Finance*** — multi-horizon predictability from the book with deep nets **(a)**; horizons are seconds-to-minutes and the achievable edge is small relative to spread **(a)** on horizon, **(c)** on net-of-spread.
- **Chordia, Roll & Subrahmanyam (2005)** — convergence to efficiency on NYSE within roughly 5–30 minutes **(a)**.
- **Hu (2014), "Does option trading convey stock price information?", *JFE*** — delta-adjusted option order flow predicts underlying returns **(a)**.
- **Pan & Poteshman (2006), "The Information in Option Volume for Future Stock Price Returns," *RFS*** — put/call ratios built from **buyer-initiated opening** volume predict next-day stock returns; the reported daily long-short spread is large (order of tens of basis points) **(a)**, soft on the exact figure. **Critical detail: the informative variable is the open/buy classification, which requires exchange open-close data. Public total put/call volume is a much weaker proxy** **(a)**.
- **Johnson & So (2012), "The option to stock volume ratio and future returns," *JFE*** — O/S negatively predicts returns using *public* volume **(a)**. **Ge, Lin & Pearson (2016), *JFE*** decompose the mechanism (synthetic shorting / informed traders) **(a)**. Mostly single names; index-level applicability untested **(c)**.

**Verdict:** the honest ranking is that option-market *positioning* flow (open-close, buyer-initiated) has the best published predictability, and it is the one you cannot get cheaply. Underlying aggressor imbalance is mostly contemporaneous **(a)/(c)**. At your holding periods, **no evidence** it clears friction.
**Cost:** ES futures trades+top-of-book ~$10–40/month via CME/Databento/Rithmic **(b)** on price. SPY full depth is materially more **(b)**. Cboe option open-close data: paid, institutional **(b)**. Total put/call: free at Cboe **(a)**.

## 2.2 Dealer positioning / gamma

**Evidence:**
- **Ni, Pearson, Poteshman & White (2021), "Does option trading have a pervasive impact on underlying stock prices?", *JFE*** — market-maker delta-hedging demand moves prices **(a)**. This is the strongest measured link between dealer hedging and the underlying.
- **Barbon & Buraschi, "Gamma Fragility"** (working paper, ~2021) — dealer net gamma relates to intraday volatility and return dynamics **(a) on existence and direction, soft on specification/sample)**.
- Practitioner gamma-exposure levels (SpotGamma, MenthorQ, Perfiliev-style GEX, dealer "flip" levels): **(b)**. The construction requires assumptions about who is long/short each strike that are not observable **(c)**. Your own test — fake levels at the same distance scoring almost the same as real levels — is a direct falsification of the *level* version of this claim, and it is the cleanest evidence on the question I have seen **(a), yours)**.

**Verdict:** dealer hedging demonstrably affects prices **(a)**. There is **no evidence** that commercially available gamma levels give an option buyer a cost-surviving edge. Your fake-level control result should shift your prior strongly against paying for this **(c)**. One genuinely untested-by-you variant: not *levels* but *aggregate sign of dealer gamma* as a **variance** predictor (negative dealer gamma → amplified realised vol). That is a size question, not a direction question, and it is the one version worth a test — see design 4.

## 2.3 Cross-asset (bonds, dollar, VIX futures, credit)

**Evidence:**
- Contemporaneous stock–bond correlation flipped strongly negative in 2022–2024 **(a)**, easily reproducible from free daily data.
- **VIX futures basis** mechanically predicts VIX-ETP roll returns **(a)**; it is not a forecast of SPY direction **(c)**.
- Lead-lag between credit (CDX/HYG) and equity at intraday horizons: **no evidence** of a durable, cost-surviving directional signal for an option buyer. The literature on cross-asset lead-lag is mostly about daily/weekly and about liquidity transmission, not tradeable intraday prediction **(c)**.
- **No evidence** that adding TLT/DXY/HYG/VIX-futures changes to an intraday SPY variance or direction forecast produces anything beyond what the option price holds.

**Verdict:** the honest use is *contemporaneous explanation and regime classification* (e.g. is this a rates-driven selloff or a growth scare), which is a coarse daily state variable, not a minute-level predictor **(c)**. Free: TLT, DXY-ish (UUP), HYG, VIX/VIX9D/VIX3M, ^TNX daily and intraday via most brokers **(a)**.

**One concrete free thing your inputs lack:** the **VIX9D / VIX / VIX3M term structure shape**, not the VIX level. VIX level and VIX change are in your 17 inputs; the *slope* is not. Slope distinguishes "event imminent" from "regime panic" from "calm" at the same VIX level **(c)**. Free at Cboe **(a)**. Cheap to add and worth adding.

## 2.4 Breadth inside the index

**Evidence:** **no evidence** that intraday advance/decline, % above VWAP, or tick-style breadth predicts index moves beyond the index price itself at horizons an option buyer can trade. The academic breadth work is about cross-sectional returns and long horizons **(c)**.
**Verdict:** low prior. Free-ish (constituent data costs, but equal-weight ETF RSP vs SPY is a free one-ticker breadth proxy) **(a)**.

## 2.5 News / event timing

**Evidence — this is the strongest category in the whole list:**
- **Savor & Wilson (2013, 2014)** — equity premium concentrated on scheduled macro days **(a)**.
- **Lucca & Moench (2015)** — pre-FOMC drift, ~49bp, 8x/year, 1994–2011 **(a)**; attenuation post-2011 **(a)**, soft recall on the follow-up.
- **Andersen & Bollerslev (1998), *JF*** — intraday volatility has sharp, deterministic, announcement-locked spikes **(a)**. This is the foundation of the variance clock you are already using.
- Unschedule news (headlines, geopolitical): **no evidence** of tradeable prediction for a retail option buyer.

**Verdict:** scheduled events are the one place where the *distribution* of the move is genuinely more knowable than average, because the timing is public and the shape is repeatable **(a)**. Whether the option is mispriced is a separate, open question **(c)**. Free: FOMC calendar, BLS/BEA release calendars with timestamps **(a)**.

## 2.6 Intraday seasonality around specific clock times

**Evidence:** the U-shape / intraday periodicity in volatility is one of the most robust facts in financial econometrics **(a)** (Andersen–Bollerslev 1998 and the whole realised-vol literature). You already model it with a variance clock. Beyond that: 10:00 data releases, 14:00 FOMC, 15:00 bond-close/MOC imbalance, 15:50–16:00 close auction. The **closing auction imbalance** data (NYSE publishes imbalance feed) is a real, mechanically-linked-to-price flow **(b)** on tradeability, **(a)** on the data existing.
**Verdict:** deterministic *variance* seasonality is already in your clock and in the price **(c)**. The residual worth testing is whether the **variance risk premium itself has a clock shape** — i.e. is the last hour's implied variance more overpriced than the first hour's? **No evidence** published. You can measure it from your own data in an afternoon. That is a genuinely new, cheap, high-information test and I've made it design 4.

## 2.7 Overnight session

**Evidence:** overnight returns are informative about the next day's realised volatility — adding overnight components improves realised-vol forecasts relative to intraday-only estimators **(a)** on the general HAR/realised-kernel result (Corsi 2009 and successors), **(c)** on the specific claim of incremental forecast gain in your setup. Overnight drift itself is measured **(a)** (see §1.2F).
**Verdict:** you already have "overnight gap" in your 17 inputs. What you lack is the **overnight *range* and *path*** (ES high-low and whether the overnight move was one-way or round-tripped), which is a different variable from the gap **(c)**. Cheap: ES continuous contract 1-min, ~$10–30/mo **(b)**. Prior: modest for direction, better for variance **(c)**.

## 2.8 Ranked answer to Q2

| Information | Beats price? | Evidence | Cheap? |
|---|---|---|---|
| Scheduled event calendar + event-conditional variance | best candidate | (a) underlying, (c) option | free |
| VIX9D/VIX/VIX3M slope (not level) | plausible state variable | (c) | free |
| Overnight ES range/path | plausible variance input | (a) general, (c) specific | ~$20/mo |
| Buyer-initiated option open-close flow | measured predictor | (a) | **no** |
| Dealer aggregate gamma sign → variance | plausible, untested | (a) mechanism | derived free from chains |
| Dealer gamma *levels* | your test says no | (a) yours | paid, skip |
| ES aggressor imbalance | mostly contemporaneous | (a)/(c) | ~$20/mo |
| Breadth | no evidence | — | free proxy |
| Cross-asset intraday | no evidence | — | free |
| Unscheduled news | no evidence | — | — |

---

# 3. Direction or size?

**Answer: direction, at multi-day to multi-week holding periods, expressed on the cheap side of the skew. Size (long straddle/strangle) is a structurally losing game for you at every expiry from 0DTE to two weeks.**

The evidence chain:

1. **Size loses on average, and the loss is measured across independent methods**: straddle returns (Coval–Shumway) **(a)**, delta-hedged gains (Bakshi–Kapadia) **(a)**, variance swaps (Carr–Wu) **(a)**, put returns (Bondarenko) **(a)**. Your 0.89 ratio is a fifth, independent measurement **(a), yours)**.
2. **To win on size you must forecast variance ~15–18% better than the market, in the right direction, often enough to matter.** No published long-only variance-timing strategy does this net of costs. **No evidence.**
3. **Direction has documented conditional predictability at daily-to-quarterly horizons** (BTZ variance risk premium **(a)**; Nagel liquidity/reversal **(a)**; Lucca–Moench **(a)**; McConnell–Xu **(a)**; trend/momentum, Hurst–Ooi–Pedersen **(a)**). None of these are intraday.
4. **The friction table in §0.1 says the same thing from the cost side**: multi-day holds divide your fixed cost by 10 **(c)**.
5. **The skew gives you a second, independent reason to prefer direction**: index put expensiveness is concentrated in OTM puts **(a)** (Bondarenko; Bollen–Whaley; Garleanu et al.). The mirror-image implication — that in high-VIX states the *call* side is the relatively cheap side — is **(c)** my inference, and it is directly testable from your chain data. It also explains why your surviving edge is *calls after fear*, not *straddles after fear*: you are not harvesting variance, you are harvesting a conditional equity premium plus the cheap side of a demand-distorted skew **(c)**.

**Holding period, concretely (c):**
- 0DTE to 1 day: dead. Friction 1–5% of premium plus 11% variance shortfall.
- 2–5 days: viable if the signal is strong; friction ~0.5–1%.
- 5–20 days: sweet spot for your dip edge; friction ~0.3–0.6%; theta decay is slow relative to the conditional drift; you keep vega and skew.
- Beyond ~30 days: friction still lowest, but you dilute the signal — the conditional premium after a fear dip decays over days-to-weeks, and a 60-day option gives you mostly market beta **(c)**.

**One nuance worth stating plainly:** "buy movement when it is underpriced" *does* have one plausible home — **before scheduled events whose realised move is systematically underestimated**. That is the only situation where I would expect the market's variance forecast to be beatable by a public, mechanical rule, because the market has to price a mixture of event outcomes and mixtures are systematically wrong in the tails **(c)**. Whether it is *under*-priced rather than *over*-priced is an empirical question with **no evidence** either way, and design 5 tests it. Everything else in the "size" bucket is a losing proposition for you.

---

# 4. How do successful systematic option buyers actually make money?

## 4.1 Tail-hedge funds (Universa / Spitznagel–Taleb type)

**Reported:** Universa's tail-hedge sleeve returned ~+3,612% in March 2020 **(b)** — widely quoted from investor letters and press, **not audited public data**. Treat the number as marketing until you see an audited series.

**The mechanics that are real (b)/(c):**
- The sleeve is **0.5–2% of the client's portfolio**; the other 98% is equities. The "3,612%" on a 1% sleeve is ~+36% on the portfolio, and the *product* being sold is "hold more equity beta with less drawdown," not "make 36x" **(c)**.
- They buy **far OTM, ~1–3 month puts** and, critically, **monetise into the crash and re-strike** rather than holding to expiry. Most of the reported P&L comes from selling the option while its implied vol is exploding, not from intrinsic value at expiry **(b)**. This is the single most transferable mechanic in this entire answer **(c)**.
- Historically they have used spread/ratio structures to reduce carry **(b)** — which you cannot do.
- The published theoretical justification is in Spitznagel's *Safe Haven* and Taleb's work on convexity and fat tails **(a) on existence, (b) on the empirical claims about net-of-cost superiority)**.

**Reachable for you:** the monetisation discipline and the "buy convexity only when it is cheap" rule. **Not reachable:** the sleeve economics. A tail hedge only makes sense as an *overlay on a large equity book you do not have*. Standalone, on $5k, with no selling, far-OTM put buying is a documented negative-expectancy activity **(a)** (Bondarenko).

## 4.2 Crisis alpha / trend

**Measured:** trend following has positive expectancy across a century of data **(a)** (Hurst, Ooi & Pedersen, "A Century of Evidence on Trend-Following Investing," *JPM*, 1880–2016), with the important qualification that it delivered in *prolonged* drawdowns (2000–02, 2008, 2022) and not in *fast* crashes (1987, Feb–Mar 2020) **(a)**. AQR's practitioner research on tail hedging makes exactly this put-versus-trend distinction **(a) on the research existing, (b) on specific figures** — Roni Israelov's body of work on the cost of put protection is the sober counterweight to the tail-hedge marketing.

**Reachable for you:** partially. Trend is expressible as long calls/puts, but:
- The measured evidence is for **futures**, i.e. linear, cheap, no theta **(a)**.
- **No evidence** that the same signal expressed as long unhedged options beats the futures version net of theta and the variance premium. The variance premium is a permanent headwind that the futures version does not pay **(c)**.
- On $5k with no margin, you cannot run diversified trend across 20 markets, which is where the measured Sharpe comes from **(c)**. Single-market SPY trend with options is a much worse bet than the literature's trend **(c)**.

## 4.3 The honest taxonomy of who actually makes money buying options

**(c)**, informed by the above:

1. **People who buy options as a hedge on a book they cannot otherwise lever or hold** — their profit is portfolio-level, invisible in the option P&L. Not you.
2. **People who buy the cheap leg of a structure and sell the expensive leg** — put spreads, calendars, ratios, dispersion, skew RV. The edge is *relative*, and the short leg is where the measured premium lives. **Barred to you.**
3. **People who buy convexity and monetise it before expiry into a vol spike** — vega/gamma trading, not "wait for the move." Requires an exit rule, and the exit rule is the strategy. **Reachable.**
4. **People who buy directionally when the conditional equity premium is unusually high and the skew makes their side cheap** — your dip edge. **Reachable, and you already have it.**
5. **People with a genuinely better conditional variance forecast in a narrow, repeated, publicly-timed situation** — rare, mostly institutional, mostly event-driven. **Possibly reachable; untested.**

**The reachable synthesis for $5k, long-only, no margin:** categories 3 and 4 only. That means your program should be *a small number of conditional directional bets, on the cheap side of the skew, in high-premium-per-contract options, with a hard monetisation rule.* Not a volatility-forecasting business.

---

# 5. Five concrete testable designs, most promising first

Costs used throughout: 9c of SPY round trip in underlying terms + option spread + the measured ~11% variance overpricing where relevant. Every "size that matters" is stated as **percent of premium paid**, because that is the only unit that makes intraday and multi-day comparable **(c)**.

---

## Design 1 — Is your dip edge a *skew* edge or a *drift* edge? Strike/delta decomposition of the same entries.

**Why first:** it costs you nothing new, uses trades you already have, and if the answer is "skew," it tells you how to double the edge without finding a single new signal **(c)**.

**Exact event:** your existing fear-dip and deep-multi-day-dip entries, unchanged. ~8/year × 4 years ≈ 32 events; extend the sample back to 2010 to get ~100+ events (VIX ≥ 30 clusters in 2010, 2011, 2015, 2018, 2020, 2022, 2025).

**Comparison group:** *the same entries*, different expression. Five arms, all long-only, all same notional-at-risk:
1. ATM call, delta ≈ 0.50, 21 DTE
2. ITM call, delta ≈ 0.70, 21 DTE
3. OTM call, delta ≈ 0.25, 21 DTE
4. ATM call, 45 DTE
5. ATM call, 7 DTE

**Option and holding:** as above; hold to a fixed 10-trading-day exit, no stops, so the comparison is clean.

**Size that matters:** report each arm's mean return **as % of premium**, net of the §0.1 friction. You need the *spread between arms* to exceed ~3% of premium to be actionable, and you need it to be consistent across the 2020, 2022 and 2025 clusters **(c)**.

**The diagnostic that answers the actual question:** for each entry, decompose the realised P&L into delta, gamma, vega and theta contributions using the chain's own Greeks and the realised path. Then regress each arm's net return on (i) the subsequent SPY return and (ii) the change in that strike's implied vol.
- If the edge loads on **ΔIV**, you are trading skew/vega mean-reversion, and the right expression is the strike whose IV falls most relative to the others — probably OTM calls, and you should be picking strikes by *IV cheapness*, not by delta **(c)**.
- If it loads on **spot return** with theta as a drag, you are trading drift, and the right expression is high-delta, longer-dated, minimal theta **(c)**.

**Data needed:** your existing chain archive + SPY 1-min + VIX. Nothing new.

**Falsification:** all five arms' net returns are within 1 standard error of each other, and the Greek decomposition shows the P&L is ~all delta with no IV contribution. That would mean there is no strike-selection edge and you should stop looking for one. **Also falsified if** the OTM arms win only because of one or two events — check by leave-one-cluster-out.

---

## Design 2 — Does the *price of the convexity* gate your dip edge? Condition on IV-vs-forecast-RV and on skew slope, not on VIX level.

**Why second:** your 17-input model found no group where options were cheap. But that model was asking "will the move beat the price?" on *all* moments. This asks a much narrower question: on the ~100 dip moments, is the *call* cheap relative to a mechanical variance forecast? Different question, different sample, and the prior is better because you already know the direction works **(c)**.

**Exact event:** same dip entries, extended sample.

**Two conditioning variables, both computable at entry:**
- **A = call IV − forecast realised vol**, where the forecast is a plain HAR-RV (daily/weekly/monthly realised vol, Corsi 2009) fitted only on data before the entry. This is a mechanical, reproducible benchmark **(a) as a method**.
- **B = skew slope** = 25-delta put IV − 25-delta call IV, in vol points, and its percentile versus the trailing year.

**Comparison group:** dip entries split into terciles on A and on B, independently and then jointly. Also a **placebo group**: random non-dip days matched on VIX level, split the same way. The placebo is essential — it tells you whether A and B do anything *outside* the dip state, which distinguishes a real interaction from a generic IV effect **(c)**.

**Option and holding:** delta-0.50 call, 21 DTE, hold 10 trading days, fixed exit.

**Size that matters:** you need the best tercile to beat the worst by **≥ 8% of premium** net, with the ordering monotone across terciles, and you need it to survive leave-one-cluster-out. Anything smaller is not worth the extra degree of freedom on ~100 events **(c)**.

**Data needed:** chain archive with Greeks/IV per strike (you have it), SPY daily for HAR, VIX. Free.

**Falsification:** no monotone ordering in either variable; or the ordering exists in the dip group *and equally in the placebo group* (meaning you have found a generic IV effect, not a dip interaction — still useful, but a different strategy); or the effect is driven entirely by 2020.

**Note on the sign you should expect (c):** VXTH's rule — buy convexity when VIX is *low*, stop when high — and your rule — buy calls when VIX is *high* — look contradictory. My hypothesis is that they are consistent because VXTH buys *VIX calls* (pure vol, no drift, and VIX is mean-reverting from highs) while you buy *SPY calls* (drift plus the cheap side of the skew). If design 2 shows your edge is strongest when call IV is *not* elevated despite VIX being high, that reconciles them and gives you a much sharper entry filter.

---

## Design 3 — Monetisation: is the exit rule worth more than the entry?

**Why third:** on 8 trades/year, exit rules are the highest-leverage free parameter you have, and this is where the tail-hedge funds' actual mechanic lives (§4.1). It requires no new data and no new signal **(c)**.

**Exact event:** same dip entries, extended sample.

**Comparison group:** the *same* entries under six exit rules, evaluated on the same paths:
1. Fixed 10-day hold (baseline)
2. Fixed 20-day hold
3. Profit target: exit at +100% of premium
4. Trailing: exit on a 40% giveback from peak option value
5. **Vega-monetise: exit when the option's IV rises by ≥ X vol points above entry IV, regardless of spot** — this is the crash-monetisation mechanic
6. Signal-decay: exit when VIX closes below 20, or when 2-day RSI > 70

**Option and holding:** delta-0.50, 21 DTE at entry. Also run the whole grid on delta-0.25 to see whether the exit answer depends on the strike answer from design 1.

**Size that matters:** report **geometric mean log growth per trade** and the implied annual multiple at f = 0.25 and f = 0.50, plus max drawdown and the fraction of paths that ruin. You need the best rule to beat the 10-day baseline by **≥ 0.04 log growth per trade** (≈ +0.37x/year at 8 trades) to be worth adopting **(c)**. Report the *distribution*, not the mean — with 8 trades/year the mean is nearly meaningless **(c)**.

**Data needed:** existing archive. Free.

**Falsification:** all six rules within noise of each other on log growth; or the winner changes when you drop any single vol cluster; or the winner is a profit target that only wins because it truncates the two events that produced the entire edge. **That last check is mandatory** — a profit target on a convexity strategy is usually a way of destroying the thing that makes it work **(c)**.

**Bonus, cheap and important:** run the same grid with **entry timing randomised within ±1 day** of the signal. If the edge survives sloppy entry timing, it is a state effect and is robust. If it needs the exact minute, it is probably fitted **(c)**.

---

## Design 4 — Two questions nobody has published on: does the variance premium have a *clock shape*, and does aggregate dealer gamma *sign* predict realised variance beyond the clock?

**Why fourth:** this is the only genuinely new *size* information I would spend time on, it is free, and it is directly falsifiable. It also converts your existing negative result into a positive piece of knowledge **(c)**.

**Part 4a — the clock shape of the premium.**
**Exact event:** every 60-minute window of every trading day in your archive, bucketed by minutes-from-open (7 buckets) and, separately, by minutes-to-close.
**Comparison group:** the same buckets, but conditioned on day type (FOMC / CPI / NFP / opex / ordinary) and on VIX9D−VIX slope sign.
**Measure:** realised/implied variance ratio per bucket, using your existing variance clock, plus the fraction of windows where realised beats implied.
**Size that matters:** you need a bucket where the ratio is **≥ 1.05** with at least ~150 independent observations and a t-stat > 3, *and* it must persist in a held-out final year. A ratio of 1.00 is not enough — friction on a 1-hour option is 1–5% of premium **(c)**.
**Falsification:** every bucket below 1.00. That is the likely outcome and it is worth having: it closes the intraday-size branch permanently and stops you revisiting it **(c)**.

**Part 4b — dealer gamma sign as a variance predictor.**
**Exact event:** every day, compute an aggregate dealer-gamma proxy from the full SPY/SPX chain: sum over strikes of open interest × gamma × contract size, with the standard convention that dealers are short calls / long puts (or the more defensible variant: sign by whether the strike's IV rose on net buying). **State your convention explicitly and test both** — the convention is the weak link **(b)**.
**Comparison group:** days matched on (i) your existing variance-clock forecast, (ii) VIX level, (iii) trailing realised vol. The test is *incremental*: regress next-hour realised variance on your clock forecast, then add the gamma proxy. Also run your **fake-level style placebo**: shuffle the open-interest distribution across strikes, preserving total OI, and recompute. If the shuffled version explains as much, the signal is just total OI, i.e. activity **(c)**.
**Size that matters:** incremental R² ≥ 0.02 with the shuffled control at ~0, and — the only thing that counts — a simulated long-straddle strategy in the top gamma-sign decile whose realised/implied ratio exceeds **1.18** net **(c)**.
**Data needed:** daily SPY chain with open interest (free-ish from most brokers historically, or Cboe DataShop, paid) **(b)**, SPY 1-min you have.
**Falsification:** shuffled control matches real; or incremental R² < 0.01; or the ratio never clears 1.18 in any gamma bucket. Given your fake-level result, I expect this to fail, and I rank it fourth for that reason **(c)**.

---

## Design 5 — The event branch: is the *pre-announcement* window cheap, and is the *announcement* move underpriced? Two separate, opposite hypotheses.

**Why fifth:** best-documented underlying effects in the whole literature **(a)**, but zero published option-level evidence, and the prior from practitioner convention is that event vol is overpriced **(b)**. High information value either way, low probability of a usable edge **(c)**.

**5a — pre-FOMC drift as a long call (direction).**
**Exact event:** buy at the close two trading days before a scheduled FOMC statement; the Lucca–Moench window is the 24h before the announcement **(a)**.
**Comparison group:** (i) the same option held over the *same* clock window on matched non-event days (match on VIX level, day of week, and trailing 5-day realised); (ii) the identical strategy on 2010–2019 versus 2020–2025 separately, because the drift is reported to have attenuated **(a)**; (iii) a **placebo calendar** — same rule applied to randomly chosen non-FOMC Wednesdays.
**Option and holding:** delta-0.60 call, ~14 DTE at entry (so you are not paying the front-month event markup), hold ~2 days, exit before the statement.
**Size that matters:** the drift is ~49bp on the underlying **(a)**. On a 14-DTE delta-0.60 call costing ~$10, 49bp of SPY ≈ $3.60 × 0.60 ≈ $2.16... recompute properly: 49bp of a $600 SPY = $2.94; × delta 0.60 = $1.76 = **17.6% of premium gross**. Friction ~0.6%. Two days of theta on a 14-DTE option ≈ 4–6% of premium. So the net is plausibly +10% of premium per event × 8 events = meaningful **if the drift is still there** **(c)**. You need the post-2020 subsample alone to show **≥ +4% of premium per event** net, t > 2.5, and to beat the placebo calendar. That is the whole test.
**Falsification:** post-2020 subsample net ≤ 0, or indistinguishable from the placebo calendar. **This is my expected outcome** and it is worth knowing **(c)**.

**5b — announcement-day straddle (size), the opposite hypothesis.**
**Exact event:** buy an ATM straddle at the close *before* CPI / NFP / FOMC, hold to the close *of* the release day.
**Comparison group:** (i) the same straddle bought on matched non-event days; (ii) the *same event* straddles split by whether the front-month IV markup (event-day implied variance minus the variance-clock baseline for that day) is in the top or bottom half of its own history. **The second split is the real test** — the hypothesis is not "events are cheap," it is "events are cheap when the markup is small relative to the historical realised event move" **(c)**.
**Option and holding:** ATM straddle, nearest expiry ≥ 1 day after the release (never 0DTE — friction).
**Size that matters:** you need realised variance / implied variance **≥ 1.18** net in the low-markup half, over ≥ 40 events, persisting out of sample. Given your 0.89 unconditional ratio, this requires the event conditional to be ~30% better than average **(c)**.
**Data needed:** release calendar with timestamps (free, BLS/BEA/Fed) **(a)**, your chain archive, your variance clock.
**Falsification:** low-markup half ratio < 1.10, or the effect exists only in 2022 (the CPI-dominant regime) and vanishes in 2023–2025. **Check that subsample split explicitly** — 2022 CPI days were an unusual regime and a result that lives only there is a regime artefact **(c)**.

---

# 6. What I would actually do with $5,000

**(c) throughout this section.**

1. **Run designs 1, 2, 3 first.** They need no new data, they operate on the one edge you have, and together they can plausibly move you from ~1.5x/year to ~2–3x/year at aggressive sizing. That is the realistic ceiling of what is documented plus what you have found.
2. **Trade few, expensive contracts.** Two ATM 21-DTE contracts ≈ $2,000–2,400 = your half-account cap, with friction ~0.5% of premium. Never buy a $0.30 option; the spread is 6% of your capital **(c)**.
3. **Sizing:** with ~8 trades/year and an edge of the magnitude in §0.3, quarter-to-half Kelly is f ≈ 0.08–0.17 of the account per trade — i.e. **$400–850, not $2,500**. Your half-account cap is *not* a target; using it on 8 trades/year with 70% loss tails produces a median outcome well below the mean and a real chance of ruin **(c)**. If you want the 10x tail, you must accept that you are deliberately overbetting, and the honest number is: overbetting Kelly 3x on that bet distribution has negative expected log growth. **The 10x goal and the survival goal are mathematically in conflict, and no design fixes that.**
4. **Do not buy** dealer gamma levels, breadth feeds, or intraday cross-asset data. Your own fake-level control is better evidence than anything a vendor will show you **(a), yours)**.
5. **Do download** PPUT and VXTH and the Cboe Eurekahedge long-vol indices (free) and put your dip strategy's equity curve next to them. If your curve is not clearly better than a free published rules-based index, you have not found anything **(c)**.
6. **The one sentence version:** your evidence says the intraday size game is closed, the intraday direction game is closed by costs, and the multi-day conditional-direction game on the cheap side of the skew is open. Everything in the published literature that is durable and long-only points at the same place. Work there, and reset the target from 10x to "high-variance 2x with a fat right tail," because that is what the arithmetic supports.