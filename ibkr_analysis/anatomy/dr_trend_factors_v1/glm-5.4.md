# glm-5.4 answer to PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md
(settings {"enable_thinking": true, "thinking_budget": 81920, "max_tokens": 32768}; no web search; sources must be checked; usage {"prompt_tokens": 1173, "total_tokens": 33941, "completion_tokens": 32768, "prompt_tokens_details": {"cached_tokens": 1024, "image_tokens": 0, "text_tokens": 1173}, "completion_tokens_details": {"reasoning_tokens": 26335}}; reasoning 99257 chars; finish length)

# Candidate Factors for Intraday Trend Prediction in US Index Markets — Evidence Inventory

**How to read this.** Types are your numbering (1–11). "TF" = timeframes the source claims. Ratings: **strong** (peer-reviewed, long sample, OOS or multi-market), **moderate** (peer-reviewed but adjacent market/horizon, or replicated industry study), **weak** (public tests exist but thin), **anecdotal** (practitioner claim, no published statistics — computable and worth your test rig, but treat as hypothesis). Citations are from memory: authors/years/titles should be reliable, but **verify exact numbers and samples before relying on them**; I have not fabricated URLs, so I give searchable citations instead of links. Approximate effect sizes are marked "~".

---

## Type index (which factors speak to which outcome)

- **Type 1 (clean up-continuation):** F05, F07, F13, F14, F15, F16, F25, F31, F38, F44, F49, F51, F55, F56, F58, F59, F62, F63, F67
- **Type 2 (pullback then resume):** F01, F02, F03, F04, F20, F36, F65
- **Type 3 (up-trend stalls):** F05, F06, F08, F10, F11, F22, F26, F32, F37, F39, F47, F60
- **Type 4 (reversal down):** F01 (deep variant), F02, F09, F12, F17, F21, F34–F37 (failures), F39–F41, F43–F47, F50, F54, F61, F70
- **Type 5 (clean down-continuation):** mirrors of Type 1 factors; see leverage-effect note under F05
- **Type 6 (bounce fails):** F03, F04, F20, F36, F65, F66
- **Type 7 (support holds for now):** F06, F08, F10, F11, F22, F26, F32, F37, F39, F47, F57, F60
- **Type 8 (reversal up):** mirrors of Type 4 factors; F29, F30 are up-side specific
- **Type 9 (range holds):** F22, F25 (long-gamma), F26, F31, F32, F37, F38 (hold), F39, F43, F57, F60, F62 (low), F63 (low)
- **Type 10 (break up) / Type 11 (break down):** F15, F16, F18, F19, F25 (short gamma), F34, F35, F37–F39, F44, F53, F58, F62, F67, F68

---

## Family A — How the move was made (price structure)

**F01 · Pullback depth (leg retrace ratio).** Types 2 vs 4 (6 vs 8 mirrored). TF: claimed 5m–1h. Def: for an up-leg from L to H, retrace = (H − pullback_low)/(H − L). Claim: ≤0.38–0.5 → resumption more likely; >0.62 → reversal odds rise. Data: free OHLCV. Evidence: no published statistics; practitioner consensus (Al Brooks, *Trading Price Action Trends*, 2011; Wyckoff tradition). Rating: **anecdotal**. Decay: none known; pure structure.

**F02 · Pullback shape (time vs price correction).** Types 2/4/6. Def: pullback where counter-move bars are overlapping, small-bodied, numerous (slow grind against trend) → trend resumption claimed more likely than a sharp, fast V-shaped pullback of equal depth. Brooks (2011); Market Profile "rotation vs rejection" logic (Dalton, *Mind Over Markets*, 1986). **Anecdotal.** Computable via body/overlap statistics of counter-trend bars.

**F03 · Volume contraction on counter-trend bars.** Types 2, 6 (your example's first half). TF: claimed all. Def: mean volume of pullback bars ÷ mean volume of prior trend bars; <0.7–0.8 → resumption more likely. Sources: Wyckoff "effort vs result"; Volume Price Analysis (Anna Couling, 2013) — practitioner. Academic mechanism is split and testable: Campbell–Grossman–Wang (QJE 1993) find high-volume moves *reverse* more (liquidity-driven); Llorente–Michaely–Saar–Wang (RFS 2002) find return–volume interaction identifies informed (continuing) vs hedging (reversing) trades — both daily, individual stocks. Rating: **weak** (mechanism supported adjacent-horizon; no direct index-intraday test known to me). Decay: should be re-checked post-2020 retail boom.

**F04 · Follow-through bar after the pullback low.** Types 2, 6. Def: at a suspected pullback low, a bar that closes beyond the prior bar's high (up-trend case) with delta ≥0 → resumption; failure of follow-through → deeper correction. Brooks (2011) "signal bar / follow-through" framework. **Anecdotal** but precisely computable.

**F05 · Move concentration (share of leg from few large bars).** Types 1/5 vs 3/7. Def: share of leg return contributed by the top-3 absolute-return bars in the leg. High concentration (jump-like) → partial fill / stall claimed; evenly distributed → cleaner continuation. Related academic: jump-driven moves show more subsequent reversal than diffusion-driven moves in daily equity literature (e.g., Bollerslev–Law–Tauchen work on jump variation; daily horizon). Rating: **weak/anecdotal** for intraday index. *Asymmetry note for Types 5–8:* the leverage effect (volatility rises on declines) is one of the most robust facts in equity data (Black 1976; French–Schwert–Stambaugh, JFE 1987) — down-legs are on average faster and bounces sharper, so mirror factors should be tested with asymmetric thresholds.

**F06 · Overlapping doji clusters at extremes ("poor structure").** Types 3, 7. Def: at a new extreme, ≥3 of last 5 bars with range overlap >50% and small bodies → price "attracted" back to that zone → stall. Brooks (2011). **Anecdotal.**

**F07 · One-timeframing.** Types 1, 5. TF: any (per source). Def: on 15m or 30m bars, each successive bar holds the prior bar's low (uptrend) — condition remains valid until violated; violation → trend-end warning. Steidlmayer/Dalton market-profile tradition. **Anecdotal** (widely agreed, no published stats I know of). Distinct from your excluded "trend state" factor: it is an event-triggered stop rule on bar sequences, not a state classification.

**F08 · ADR exhaustion.** Types 3, 7. Def: |move from session open| ÷ 10-day average daily range. >1.0 → stall/fade more likely; <0.5 midday with intact structure → room to extend. Practitioner (day-trading literature, e.g., "ADR projection"). **Anecdotal; no published stats.**

**F09 · Short-horizon return z-score (speed).** Types 4, 8. Def: z of trailing-30m return vs 20-day same-time-of-day distribution; |z|>2.5–3 → snapback claimed. Academic support is adjacent: strong short-term reversal in daily stock returns (Jegadeesh 1990; Lehmann 1990), interpreted as liquidity provision (Nagel, RFS 2012). Index intraday evidence mixed. Rating: **weak–moderate** (mechanism strong, index-intraday direct evidence thin). Decay: careful with bid-ask bounce — use mid or 5m+ bars.

**F10 · Decelerating pace of new extremes.** Types 3, 7 (early warning). Def: time between successive intraday highs expanding, or micro higher-lows shrinking while price still rises → stall odds up. This is a second-derivative refinement of trend structure, deliberately different from excluded trend-state features. **Anecdotal.**

**F11 · Measured-move completion.** Types 3, 7. Def: second leg length ≈ first leg (within ±5–10%) → profit-taking zone. Books: Brooks (2011), classic Wyckoff. **Anecdotal.**

**F12 · Overnight-inventory mislocation at the open.** Types 4, 8 (and 10/11 failures). Def: RTH open outside the full overnight (Globex) high/low range, followed by re-entry into that range within the first 30 min → gap-direction trap claimed (fade). Dalton (1986), Market Profile "open outside inventory." Data: 24h ES (paid, e.g., Databento; or approximate with broker feeds). **Anecdotal**, directly testable.

**F13 · Gap-and-go open hold.** Types 1, 5. Def: gap open; price never re-crosses the opening print in the first 30 min (15m bars all close on one side of open) → directional day odds up. Linda Raschke's trend-day descriptions (interview in Schwager, *The New Market Wizards*, 1992). **Anecdotal**, easily testable.

**F14 · VWAP-side persistence and first reclaim.** Types 1/5 vs 3/7. Def: hours above session VWAP without a 15m close below → continuation quality; the *first* 15m close back through VWAP → stall odds rise. Practitioner VWAP lore. **Anecdotal–weak.**

---

## Family B — Volume and order flow

**F15 · Order-flow imbalance (OFI).** Types 1, 5, 10, 11 (short horizon). Def (Cont–Kukanov–Stoikov, *J. Econometrics* 2014): OFIₙ = Σ over events in window of [bid-size changes at best bid minus ask-size changes at best ask] per their formula; regresses strongly on next-step returns. Evidence: large contemporaneous explanatory power (order ~30–65% of next-event return variance in their CITI data; ~verify), decaying within minutes. Data: **paid** (full-depth L2). Rating: **strong** at seconds–minutes; **weak** by 5m–15m. Decay: arbitraged at HFT scale; still informative as a 1–5m tilt.

**F16 · Aggressor volume delta (trade-sign imbalance), trailing window.** Types 1, 5, 10, 11. Def: (buyer-initiated volume − seller-initiated volume) ÷ total over trailing 10–30m; positive → next-bar continuation claimed. Academic: Chordia–Roll–Subrahmanyam (*J. Finance* 2002; *JFE* 2008) — order imbalance predicts returns at hourly/daily horizons on NYSE stocks, modest R². Data: trade signs from tick data (**paid**; Polygon/Databento), or approximations from candle-range heuristics (**free**, noisy). Rating: **moderate**.

**F17 · Cumulative-delta divergence at extremes (absorption).** Types 4, 8. Def: price makes new session high while cumulative session delta makes a lower high (or flatlines) → aggressive buyers absorbed by passive sellers → reversal claimed. MarketDelta/practitioner literature. Rating: **anecdotal** (mechanism plausible; no published test I can cite).

**F18 · Breakout delta share.** Types 10/11 vs failure→9. Def: at a range break, delta share = |delta|/volume over the breakout bar + 2 following bars; ≥~70% → true break; ~50% → fade. **Anecdotal.**

**F19 · Breakout volume z-score vs same-time baseline.** Types 10, 11. Def: breakout-bar volume ÷ 20-day mean volume for the same clock minute; z>2 → follow-through more likely. Mechanism support: high-volume events associate with subsequent return continuation at daily horizon (Gervais–Kaniel–Mingelgrin, *J. Finance* 2001). Rating: **weak–moderate.**

**F20 · Large-trade share rising in pullbacks.** Types 2, 6, 7. Def: share of volume from prints ≥ top-decile size during pullback vs during trend; rising at pullback lows in an up-trend → accumulation → resumption. Mechanism: medium/large trades carry information (Barclay–Warner, *JFE* 1993). **Anecdotal–weak** intraday.

**F21 · Odd-lot imbalance as contrarian signal.** Types 4, 8 (amplifies reversals). Def: odd-lot (retail proxy) buy−sell volume imbalance over trailing 30–60m; extreme positive after an up-move → reversal more likely. Academic: Boehmer–Jones–Zhang (*J. Finance* 2021) show retail-net-buying predicts reversal at daily horizon in stocks. Rating: **moderate mechanism, weak intraday index evidence.** Decay: definition of "retail" changes as odd lots became HFT territory (post-2010s); verify proxies.

**F22 · Session (and composite) volume profile nodes.** Types 3, 7, 9 (and fast traverse of LVNs → 1/5). Def: build volume-by-price histogram of the session (variant: prior 5 days composite); HVN at current price → stall/rotate; LVN above/below → fast traverse claimed. Market Profile / volume-profile practitioner literature. **Anecdotal.**

**F23 · Same-time-of-day normalization (methodological factor).** All types. Def: any volume/vol/flow signal should be z-scored against the 20-day distribution for the same clock time, because volume and volatility have strong, stable intraday U-shapes. Evidence: Wood–McInish–Ord (*J. Finance* 1985); Admati–Pfleiderer (*RFS* 1988) theory and data. Rating: **strong** (as seasonality); it will materially clean your other factors.

**F24 · VPIN (flow toxicity).** Magnitude conditioner, not direction. Def per Easley–López de Prado–O'Hara; claims to forecast volatility spikes. Contested: Andersen–Bondarenko (*J. Econometrics* 2014) find it does not outperform simple volume-based predictors of toxicity/vol. Rating: **weak** (contradicted). Include only as a vol-regime input.

---

## Family C — Options and dealers

**F25 · Dealer gamma exposure sign (GEX).** Types: short gamma → 1, 5, 10, 11 amplified (trend continuation); long gamma → 9 holds, 3/7 stalls (mean reversion around strikes). Def (practitioner convention): GEX = Σ-strikes [call OI×Γ×(spot²×0.01)] − [put OI×Γ×…], dealer position = −net customer position (assumed). Sources: SqueezeMetrics "Flows and Liquidity" notes (~2018+), SpotGamma — practitioner, no peer review. Data: OI free (delayed Cboe/OCC), greeks computable. Rating: **anecdotal–weak**. Decay: the 0DTE explosion after 2021 changed the mapping between OI and hedging behavior — test pre/post-2021 separately.

**F26 · Open-interest strike magnet / pinning.** Types 3, 7, 9. Def: distance in σ to the largest nearby OI strike (or max pain); price within X of a large strike into the close/expiry → pinning claimed. Academic anchor: Ni–Pearson–Poteshman (*JFE* 2008), "Stock price clustering on option expiration dates" — strong evidence of pinning in single stocks around expiration due to hedging. Index/0DTE intraday version: **weak** (plausible extension, thin direct evidence). Decay: monthly-OPEX results predate 0DTE; weekly/intraday pinning needs fresh testing.

**F27 · Charm/vanna drift into the close.** Types 1, 5 (late-day drift direction), 9 (pins). Def: on high-gamma days, dealer hedging decay (charm) and vol-sensitive flows (vanna) are claimed to produce drift toward or away from strikes in the final 2 hours; computable as interaction of F25 sign, time-of-day, and distance to max-OI strike. Sources: Tier1Alpha, SpotGamma newsletters. Rating: **anecdotal.** No peer-reviewed intraday test I can cite.

**F28 · Buyer-vs-seller-initiated option volume (index).** Types 4, 8 (as contrarian sentiment). Def: buyer-initiated call volume minus buyer-initiated put volume (Cboe free daily; intraday paid). Evidence: Pan–Poteshman (*RFS* 2006) find predictive information in *single-stock* option volume (buyer-initiated calls minus puts → positive future returns) but little for index options — the index version is more sentiment than signal. Rating: **moderate** for "no directional signal in index option flow" (see §4); **weak** as a contrarian overlay.

**F29 · Skew change at intraday extremes.** Type 8 (bounce) and 1 (melt-up). Def: 25Δ put IV − 25Δ call IV on SPX; a sharp steepening during a sell-off followed by flattening → capitulation/bounce claimed. Adjacent academic: steep put skew predicts negative future returns at daily/weekly horizon in stocks (Xing–Zhang–Zhao, *RFS* 2010); volatility-spread signals (Bali–Hovakimian, *JFE* 2009; Cremers–Weinbaum, *RFS* 2010). Intraday index: **weak.** Data: paid for intraday chains (Cboe DataShop), delayed free.

**F30 · VIX divergence at extremes.** Types 8 (and 1). Def: SPX makes new session low but VIX makes a lower high vs the prior low (or VIX rolls over while SPX still falls) → bounce claimed; mirror: SPX new high with VIX making higher lows → continuation. Classic practitioner divergence. Data: VIX free (Cboe). Rating: **anecdotal** (no published stats).

**F31 · VIX move magnitude regime.** Types 9 vs 1/5. Def: |ΔVIX| over trailing 30m; large spikes (>~5–8%) associated with whipsaw/mean-reversion conditions; quiet VIX with directional price → cleaner trends. Practitioner consensus; mechanically entangled with price (VIX is a function of SPX options, not independent). Rating: **weak**; be careful about tautology in testing.

**F32 · 0DTE volume-share regime.** Types 9, 3, 7 (dampening) vs 1, 5. Def: 0DTE index-option volume ÷ total SPX/SPY option volume (Cboe publishes; free). Claim: high share → hedging flows suppress intraday trends and increase pinning; low share → classic trend behavior. Evidence: Cboe research notes and 2023–25 SSRN papers, **mixed findings**, no consensus. Rating: **weak**; era-specific by construction (barely exists before 2016, dominant after 2022).

**F33 · Vanna aftermath (post-vol-crush drift).** Types 1, 5 (multi-day drift after event). Def: day after a large one-day IV crush (e.g., post-CPI/FOMC), existing price trend claimed more likely to persist as dealer re-hedging unloads. SqueezeMetrics practitioner research. Rating: **anecdotal.**

---

## Family D — Levels and location

**F34 · Prior-day high/low with acceptance vs rejection.** Types 10, 11 (success) vs failure→9/4/8. Def: 2 consecutive 15m closes beyond PDH/PDL with volume z>1 → acceptance → continuation; wick-through-and-back → rejection → fade. Nearest academic: Osler (*FRBNY Econ. Policy Rev.* 2000; *J. Finance* 2003) — published support/resistance levels (round numbers) show predictive effects in intraday FX via order clustering. Index intraday direct evidence: **weak–anecdotal.**

**F35 · Overnight high/low as RTH barriers.** Types 10, 11; failures → 4, 8 at the open. Def: break of the full Globex-session high/low during RTH with delta confirmation → trend claimed; failure at these levels → reversal. Practitioner (futures community). Data: 24h ES paid. **Anecdotal.**

**F36 · Anchored VWAP from the session extreme (your example's second half).** Types 2, 6 (hold → resume); decisive 15m close beyond → 3/7 → 4/8. Def: AVWAP anchored at the day's low (up-trend case): pullbacks holding above AVWAP(low) with improving delta → resumption claimed. Practitioner literature (AVWAP popularized ~2010s). **Anecdotal** — precisely computable, exactly the kind of hypothesis your rig should price.

**F37 · Prior-day Value Area and the "80% rule."** Types 9, 10, 11, and failures → 4/8. Def: prior-day Value Area = price range covering ~70% of prior-day volume; open inside VA → rotation (9); open outside and holding → range extension (10/11); if price re-enters VA, claim is ~80% probability of traversing to the other side. Dalton, *Mind Over Markets* (1986). Rating: **anecdotal** (the "80%" is book lore, not a published backtest).

**F38 · Initial Balance (first-hour range).** Types 1, 5 (IB break → extension), 10/11, 9 (IB hold). Def: break of the first-60-min range → range-extension day claimed; "IB double" (range expanding to 2× IB) → trend-day flag. Dalton (1986). Note: distinct from your excluded ORB in that it uses acceptance/extension structure rather than the first break as an entry trigger; still test separately. **Anecdotal.**

**F39 · Round numbers (SPX/SPY at 00/50 handles).** Types 3, 7, 9 (micro-stalls at rounds), 10/11 (clean break → acceleration). Phenomenon evidence: price clustering at round numbers is robust (Harris, *J. Finance* 1991; Niederhoffer 1965/66); predictive S/R at round levels supported in FX (Osler 2003). Index intraday predictive version: **weak.** Free data.

**F40 · Gap-fill behavior.** Types 1/5 (unfilled gap + trend) vs 4/8 (fill + rejection). Def: opening gap vs prior close; track time-to-fill and reaction at the fill. Evidence: blog statistics are inconsistent and definition-sensitive — I know of **no reliable published number**; treat "80% of gaps fill" folklore as unverified. Rating: **no solid data; test it.**

**F41 · Open location relative to prior-day range.** Types 1, 4, 5, 8, 10, 11. Def: open above prior high / below prior low / inside. Claims conflict (strength vs exhaustion), so treat as a conditioning variable rather than a signal. Rating: **anecdotal/contested.**

---

## Family E — Cross-market

**F42 · Use ES (not SPY) as the signal vehicle.** All types; methodological. Evidence: price discovery in US index markets is overwhelmingly in ES futures (Hasbrouck, *J. Finance* 2003, ~90%+ information share; Kawaller–Koch–Koch, *J. Finance* 1987; Stoll–Whaley, *J. Finance* 1990 found futures leading by minutes in the late 1980s; now milliseconds). Not alpha — signal quality. Rating: **strong** (as microstructure fact). Decay: lead-lag now sub-second; only the data-quality argument survives.

**F43 · NQ–ES divergence (beta-adjusted).** Types 4/8 (catch-up) or continuation; 9. Def: 30-min return spread NQ − β·ES, z-scored; |z|>2 → ES catch-up to NQ claimed. Pairs/stat-arb logic; academic intraday evidence for index pairs is thin. **Weak–anecdotal.**

**F44 · Breadth confirmation at breaks.** Types 1, 10 (confirmed) vs 4, 11-fail (divergence). Def: % of S&P 500 constituents above their own session VWAP when SPY breaks to a new high; >60% → continuation; <40% → fade. Zweig-style breadth logic; no published intraday index test. Data: free but compute-heavy (or paid $ADD feed). **Anecdotal.**

**F45 · NYSE TICK extremes.** Types 4, 8 (extremes → fade), 9 (flat). Def: consolidated NYSE TICK = Σ(upticks − downticks); ±extreme thresholds. **Anecdotal** — and a data warning: NYSE consolidated TICK was discontinued/changed (2017-ish tape changes), so historical tests are difficult and old claims are effectively unverifiable on modern data.

**F46 · Advance–Decline divergence at price extremes.** Types 4, 8. Def: SPX new high with net A/D lower than at prior high → reversal claimed. Same data caveats as F45. **Anecdotal.**

**F47 · Sector narrowness of the move.** Types 3/4 (narrow → fragile) vs 1 (broad → durable). Def: number of S&P sectors (11 GICS) with positive 30-min return during an index up-leg; ≤3 → fragile. **Anecdotal.**

**F48 · Bond lead on macro days.** Types 1/5/4/8 in release windows. Def: on CPI/FOMC/retail-sales days, sign of the 10-year future's 5-min post-release return vs SPX's; claim: rates lead equities for the first minutes. Event-study literature shows fast incorporation and strong rates–equity dependence (Fleming–Remolona, *RFS* 1999 for Treasuries; Gürkaynak–Sack–Swanson 2005 for equities' response to rate surprises). As a *lead* signal: **weak**; test on release days only.

**F49 · Overnight global agreement.** Types 1, 5 at the open. Def: sign agreement of Nikkei/DAX/EuroStoxx overnight session returns with the ES gap → first-hour continuation claimed. Related: international lead–lag and overnight spillover literature (multi-market intraday momentum in Gao et al.'s cross-asset results). **Weak.**

**F50 · Megacap leadership (NVDA/SOX proxy).** Types 4, 8 (leadership breaks → index reverses), 1. Def: when 15-min return dispersion between SOX/NVDA and ES is large, index claimed to follow the leader. Era-specific (2023–24). **Anecdotal**; regime-dependent by construction.

---

## Family F — Time and calendar

**F51 · First-half-hour → last-half-hour momentum.** Types 1, 5 (into the close). Def: sign(last-30m return) predicted by first-30m return; Gao–Han–Li–Zhou, "Market Intraday Momentum," *JFE* 2018: SPX 1982–2013 and ~60 liquid futures/ETFs; positive, robust coefficient (t-stats ~3–5), modest R² (<~2%); stronger in their later, higher-volume subperiod (~verify). Rating: **moderate–strong** (published, multi-asset, long sample; weaker OOS in some replications). Decay: multiple replication notes claim weakening post-2015 and again post-2020 — plausibly 0DTE-related; test 2016–2025 separately.

**F52 · Same-time-of-day cross-day momentum.** Def: return in a given half-hour interval predicts the same interval's return next day. Heston–Korajczyk–Sadka (*JFE* 2010) — statistically strong but a **cross

---
(continuation; usage {"prompt_tokens": 7658, "total_tokens": 21239, "completion_tokens": 13581, "prompt_tokens_details": {"cached_tokens": 1024, "image_tokens": 0, "text_tokens": 7658}, "completion_tokens_details": {"reasoning_tokens": 9256}}; finish stop)

-sectional** effect (relative returns across a portfolio of stocks), not a time-series effect in the index itself — Heston–Korajczyk–Sadka, "Intraday Patterns in the Cross-Section of Stock Returns," *JFE* 2010 (US stocks, ~1986–2005, ~verify sample). Same-interval next-day persistence is statistically strong across stocks; the index-only version is **weak/unverified**. Free data. Rating: **moderate** (as stated).

**F53 · Time-of-day breakout reliability.** Types 10/11 (success rate by clock time); failures → 9. Def: identical breakout rule conditioned on time bucket; claim: breaks in the first ~90 min and last ~90 min follow through more often; midday breaks rotate more. Evidence: the U-shaped volume/volatility seasonality is **strong** (Wood–McInish–Ord 1985; Admati–Pfleiderer, *RFS* 1988); the breakout-reliability-by-time extension is practitioner lore (Brooks 2011; Dalton 1986). Rating: **weak.** Free.

**F54 · Macro-release window behavior.** Types 1/5 (release-initiated trend days) vs 4/8 (full retrace of the release spike). Def: on 8:30 ET CPI/retail-sales and 14:00 FOMC days, measure the first 5-min post-release return and whether it extends or retraces ≥100% within 30 min. Evidence: event studies show fast incorporation and vol spikes (Fleming–Remolona, *RFS* 1999 for Treasuries; Gürkaynak–Sack–Swanson 2005 for equities) — **moderate** for magnitude, **weak** for direction persistence. Decay: FOMC format changes (press conference every meeting from 2019), faster news ingestion.

**F55 · Pre-FOMC afternoon drift.** Type 1 (up-drift on 8 afternoons/year). Def: SPX return from morning to 14:00 on FOMC days. Evidence: Lucca–Moench, "The Pre-FOMC Announcement Drift," *Journal of Finance* 2015: 1994–2011, ~49bps average pre-announcement afternoon return (~verify), statistically very strong in-sample. Rating: **moderate–strong**; later replications report attenuation post-2015. Decay: crowding is the standard explanation.

**F56 · Expiry-week pinning (monthly/quarterly).** Type 9. Def: on OpEX Fridays, rate of price convergence to the largest OI strike into the close. Evidence: Ni–Pearson–Poteshman (*JFE* 2008) is strong for **stocks**; index version thin. Rating: **weak** for index intraday. Decay: 0DTE made every day an expiry day after ~2021, plausibly diluting monthly-OpEX effects — test pre/post.

**F57 · Time-of-day autocorrelation map.** Types 3/7/9 midday; 1/5 near open and close. Def: per clock bucket, trailing 20-day mean autocorrelation of bar returns; negative buckets → fade breaks, positive → follow. Evidence: intraday periodicity of volume/vol is **strong**; return autocorrelation by time of day documented in FX (Andersen–Bollerslev work) — **moderate**; for SPX intraday directly: **weak**. Free.

**F58 · Intraday-component vs overnight-component momentum ("tug of war").** Types 1, 10 (intraday persistence). Def: stock's (or index's) past intraday-component return predicts next-day intraday return, opposing the overnight component. Lou–Polk–Skouras, "A Tug of War: Overnight versus Intraday Expected Returns," *JFE* 2019 (US stocks, ~1992–2016, ~verify): **strong cross-sectionally**. Index time-series version: **weak**. Rating: **moderate** (with that caveat).

**F59 · Turn-of-month drift.** Type 1 (up). Def: last 2 + first 3 trading days of the month; intraday variant: last-hour strength on month-end days. Evidence: Lakonishok–Smidt (*JF* 1988); Ogden (*JFQA* 1990) — daily horizon, **moderate**; intraday variant **weak/anecdotal**. Decay: small but persistent.

**F60 · Open-drive failure (first-hour round trip).** Types 3/7 → 9. Def: if the first 60-min directional move retraces fully before ~11:30, rotational-day probability claimed up; if the opening print is never recrossed (non-gap case), directional-day odds up. Dalton (1986) "open drive" taxonomy. Distinct from F13 (gap-specific) and from excluded ORB (no entry trigger; a day-type classifier). **Anecdotal.**

**F61 · Named reversal windows (≈9:50–10:10, 11:15–11:45, 13:30–14:00, 14:40–15:00 ET).** Types 4/8. Def: trend making its extreme inside these windows reverses with elevated claimed probability; test as clock dummies on reversal hazard. Practitioner folklore (Brooks 2011 lists reversal times; similar lists in older day-trading books). **Anecdotal — no published statistics exist that I know of.**

**F62 · Volatility-level regime.** Types 1/5 (signals work better in high vol); 9 (low vol → ranges hold, breaks fail). Def: 20-day realized vol or VIX percentile; claim: continuation signals are stronger above the ~80th percentile. Evidence: Gao–Han–Li–Zhou (*JFE* 2018) find last-half-hour predictability concentrated in high-volatility periods; Zarattini–Aziz–Barbon (SSRN, ~2022–23) find 5-min intraday momentum on SPY/QQQ profitable mainly in high-vol regimes. Rating: **moderate** (published + SSRN-level, within-sample splits).

**F63 · VIX term-structure regime.** Types 5/6 (backwardation: downtrends extend, bounces fail); 2/9 (steep contango: dips bought). Def: VIX/VIX3M ratio >1 = backwardation; <0.9 = contango. Evidence: variance risk premium predicts daily index returns (Bollerslev–Tauchen–Zhou, *RFS* 2009) — **strong at daily horizon**; intraday trend-conditioning is practitioner extension — **weak**. Free data (Cboe).

**F64 · Intraday vol-trend break.** Types 3/9 (vol expansion mid-trend → chop); 1/5 (stable or falling vol with direction). Def: RV(last 30 min) ÷ RV(prior 30 min) > ~2 → vol-expansion regime; directional moves inside it are faster but claimed less persistent. Mechanism support: intraday vol clustering (strong as a volatility fact); directional implication **weak/anecdotal**.

**F65 · Prior-day close / midpoint hold.** Types 2 (hold → resume) and 6 (bounce stalls below it → fails). Def: in an up-trend, a pullback whose 15m bars hold above the prior day's close or prior-day midpoint resumes more often; mirror for downtrend bounces. Level+trend interaction from practitioner practice. **Anecdotal.** Free.

**F66 · Broken-support retest rejection (failed bounce).** Type 6 (and mirrored Type 2). Def: after support S breaks (swing low broken by ≥0.5×ATR with negative delta), a bounce reaching within ~0.25×ATR of S from below that closes back under S → continuation down claimed ("old support becomes resistance"; Wyckoff upthrust/spring logic; Brooks 2011). **Anecdotal**, precisely computable.

**F67 · Prior-week high/low breaks.** Types 1, 10/11. Def: intraday break of the prior week's high/low with acceptance (two 15m closes beyond) → follow-through; rejection wick → fade. Multi-day-level practitioner canon. **Anecdotal.** Free.

**F68 · Prior-day range contraction → expansion.** Types 10/11 after narrow days; 9 after wide days. Def: prior-day range ÷ 20-day ADR < 0.7 → breakout-day odds claimed up; > 1.3 → rotational day. Partially mechanical (range mean reversion / vol clustering). Rating: **weak**; no intraday conditional test published to my knowledge.

**F69 · Published closing-auction imbalance.** Types 1/5 (last 10–20 min). Def: exchange-published MOC/LOC imbalance (NYSE/Nasdaq indicators ~15:50) vs contemporaneous price; large same-direction imbalance with price already extended → continuation into the print; imbalance with flat price → drift. Evidence: closing-auction studies show imbalance explains a large share of the closing return (**moderate**); predictive use is constrained because publication is late. Data: live paid, delayed free; historical imbalance backfill paid. Decay: MOC imbalance publication rules changed (2018+); ETF closing-flow growth altered magnitudes.

**F70 · Closing-extension overnight reversal.** Types 4 (after up-extension) / 8 (mirror). Def: last-30-min return z-score (vs 20-day same-time baseline) > 2 → next-open partial retrace claimed. Evidence: Gao et al. find their momentum effect ends at the close (does not extend overnight); Lou–Polk–Skouras document the opposing overnight component — **moderate** for "intraday extension does not persist overnight" (mostly cross-sectional); index-specific magnitude **weak**.

That completes the list: **70 entries** (F23 and F42 are methodological inputs rather than standalone signals; the rest are testable factors, giving ~68 candidate signals — comfortably over your 60).

---

## Section 2 — Factors with any evidence of working across timeframes (1m/5m/15m/1h)

Honest summary first: **almost no published study tests the same directional rule on multiple intraday timeframes on index data.** The multi-timeframe claims below are mostly structural or anecdotal, not demonstrated. Ranked by how defensible the cross-timeframe claim is:

1. **F23 (same-time-of-day normalization)** — applies at any bar size by construction; the seasonality itself is **strong** at every granularity studied.
2. **F15/F16 (order flow imbalance / delta)** — measured at event/1m scale with **strong** evidence; horizon studies consistently show the effect decays with aggregation, so expect 1m > 5m > 15m ≈ noise. This is a claim about *decay across timeframes*, not scale-invariance — test it as such.
3. **F36 (anchored VWAP hold), F39 (round numbers), F34–F35, F65–F67 (levels)** — price-level logic is timeframe-agnostic by construction (a level either holds or not regardless of bar size), but the *evidence* (Osler 2003 for FX; anecdotal for index) does not compare timeframes.
4. **F03 (volume contraction on counter-trend bars)** — claimed at all timeframes in the Wyckoff/VPA literature; no published multi-TF test. Your rig can test all four TFs cheaply.
5. **F62/F63 (volatility regime conditioners)** — regime variables are bar-size-agnostic; the underlying evidence (Gao et al.; Bollerslev–Tauchen–Zhou) is single-horizon.
6. **F07 (one-timeframing)** — defined *per* timeframe by its nature; the interesting question for your scorecard is whether 15m and 1h one-timeframing carry independent information.
7. **F51 (first-half-hour → last-half-hour)** — defined on the session clock, not bar size; do not expect it to transfer.

The popular claim that intraday trends are fractal/self-similar is **supported for volatility and volume scaling** (strong literature) but **unverified for directional predictability**. Practical suggestion for your test rig: run every factor on all four TFs and add a TF-interaction term rather than assuming transfer.

---

## Section 3 — Regimes where trend continuation is more vs less predictable in general

1. **High volatility regimes make continuation more predictable.** Strongest and most replicated result here: the last-half-hour effect is concentrated in high-vol periods (Gao–Han–Li–Zhou, *JFE* 2018); 5-min intraday trend-following profits concentrate in high-vol regimes (Zarattini–Aziz–Barbon, SSRN ~2022; verify). Mechanism: vol clustering means a large move implies large subsequent moves, and slower informational diffusion on busy days gives trend signals more to work with. Rating: **moderate** (directional claims) on top of **strong** vol-clustering facts.
2. **Time of day.** Open and close are the trendiest windows; midday is the most mean-reverting (U-shaped liquidity: Wood–McInish–Ord 1985; Admati–Pfleiderer 1988 for theory; Gao et al.'s construction depends on it). Rating: **moderate** as a continuation conditioner, **strong** for volume/vol seasonality.
3. **Asymmetry: downtrends run faster and sharper.** The leverage effect (vol rises on declines) is **strong** (Black 1976; French–Schwert–Stambaugh *JFE* 1987). Downside continuation and bounce-failure (Types 5–6) should be modeled with different thresholds than upside; published intraday momentum studies also tend to find weaker or less stable effects for the downside half.
4. **Event days.** Macro-release days have wider ranges and a violent, fast trend-like first minutes (event-study literature: **moderate** for magnitude). Whether the initial direction persists through the day is **mixed/weak** — test F54.
5. **High aggregate volume days.** Gao et al. report stronger effects in high-volume periods — **moderate**, but note it correlates with the vol regime above; disentangle in your regressions.
6. **Dealer-gamma regimes (0DTE era).** Claims that short-gamma days amplify trends and long-gamma days pin (F25, F27, F32) are coherent and widely repeated but **anecdotal-to-weak**; treat as hypotheses, and note the regime barely exists pre-2021, so your 2016–2025 sample is split by construction.
7. **Thin liquidity days (holidays, summer Fridays).** Ranges hold and breakouts fail more — **anecdotal**; partly an artifact of failing to normalize volume by same-time baseline (F23).

---

## Section 4 — Evidence contradicting popular claims

1. **Index option volume has little directional information.** Pan–Poteshman (*RFS* 2006) found buyer-vs-seller-initiated option volume predicts underlying returns for **stocks**, but explicitly weak/no results for **index options**. This contradicts the huge practitioner literature on reading SPX/SPY put-call *volume* for index direction. Rating of the contradiction: **strong** (peer-reviewed, large sample). Consistent with your own null result on put share.
2. **"Max pain" as a predictor has no peer-reviewed support that I know of.** The legitimate academic result (Ni–Pearson–Poteshman 2008) is about *pinning near large open-interest strikes* on expiration dates in stocks — a different construct from the retail "max pain" calculation. Treat max-pain-as-magnet as **no data behind it**.
3. **Candlestick patterns do not create value after costs.** Marshall–Young–Rose (*Journal of Banking & Finance* 2006) tested canonical candlestick rules on DJIA stocks 1992–2002: no profitability after transaction costs. Supports your exclusion. Rating of contradiction: **strong** for daily stocks; intraday index untested academically but unlikely to differ.
4. **Technical-rule profits are transient.** Bajgrowicz–Scaillet (*JFE* 2012), on a large family of trading rules with data-snooping controls: significant in-sample rules lose their edge out of sample; apparent performance is largely selection bias. Park–Irwin (2007) survey: mixed results with strong OOS decay. This is the correct null prior for every factor above.
5. **VPIN does not predict flash crashes.** Andersen–Bondarenko (*Journal of Financial Markets* 2014) show the Easley–O'Hara–López de Prado flash-crash claims don't survive scrutiny; VPIN adds little beyond simple volume metrics. Contradiction rating: **strong**.
6. **"80% of gaps fill" folklore is unverified.** I know of no peer-reviewed study establishing a stable fill rate for index gaps; blog estimates vary from ~55% to ~90% purely with the definition (fill by close? within N days? partial?). Mark as **no reliable data** and test F40 yourself.
7. **Intraday momentum is decaying.** Multiple post-publication replications and extensions of Gao et al. report the first-half-hour → last-half-hour effect weakening after ~2015, with some recent windows near zero (SSRN-level; ~verify specific papers before citing). This contradicts the common claim that it is a stable structural effect — consistent with your planned held-out-years design.
8. **Vol-ETP end-of-day rebalancing died.** Pre-~2017, studies showed VXX-type products' late-day hedging flows predictably moved the close (Alexander–Korovilas ~2013 and related notes; ~verify), and practitioners traded "the VXX close." After the collapse of inverse-vol ETPs (Feb 2018) and shrinking AUM, the effect is widely regarded as defunct — a clean documented example of factor death by market-structure change.
9. **Very short-horizon "momentum" is actually reversal.** At tick-to-1-minute horizons, index returns show reversal, not continuation (bid-ask bounce plus liquidity provision; Nagel, *RFS* 2012 for the returns to liquidity provision at short horizons). This contradicts the naive "trade with the momentum" advice at 1-minute granularity — one reason your excluded fast-EWMAC identified trends without predicting them.
10. **NYSE TICK and A/D claims are now unfalsifiable.** The consolidated TICK feed was redefined/discontinued (~2017 tape changes), so classic TICK-extreme claims cannot be backtested on consistent modern data. Not evidence of non-effect — evidence of **non-verifiability**; be skeptical of anyone claiming a long TICK backtest.
11. **ORB conflict worth noting.** Zarattini–Aziz (SSRN, ~2022) report a profitable 5-min opening-range breakout on QQQ, concentrated in high-vol regimes — in tension with your null result on 2016–2025 SPY. The discrepancy may be regime- or instrument-dependent; worth a conditional re-check rather than dismissal.

---

**Final caveats.** All citations above are from memory: author/year/title pairs are reliable at the level given, but verify exact samples, statistics, and journals before treating any number as fact; items flagged ~verify are the ones I'm least certain of. Factors rated **anecdotal** have no published backtest behind them — they are included because they are precisely computable and your rig can price them, not because they are demonstrated.