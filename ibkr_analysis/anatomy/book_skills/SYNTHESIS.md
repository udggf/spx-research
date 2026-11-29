# Five option books against our own tests: synthesis (25 Nov 2026)

Built from the skill notes in this folder, not from the books themselves. Research only. Nothing here is advice.
Book tags: **AE** = Augen, Trading Options at Expiration (2009). **AD** = Augen, Day Trading Options (2010).
**P** = Passarelli, Trading Option Greeks (2008). **M** = McMillan, Options as a Strategic Investment (5th ed.).
**E** = Andrew Elder, Day Trading Strategies (2020; chapters, no page numbers).
Our tests (files in `D:\0dte\ibkr_analysis\anatomy\`): `PREREG_2026-11-25_structural-diagnostics_v1.md`,
`PREREG_2026-11-25_augen-overnight-fly_v1.md`, `STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`, and the parts of
`PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` named below. Same-day figures also come from
`PREREG_2026-11-24_playbook-K-selling-option-premium_v1.md`, `PREREG_2026-11-25_0dte-price-map_v1.md`,
`PREREG_2026-11-25_spx-0dte-lasthour_v1.md` and `PREREG_2026-11-25_what-changed-2020-calls_v1.md`.
Our results are SPY, mostly in-sample, and paper only.

## 1. What the five books say together

For a small no-margin trader of short-dated SPY / SPX options, the books point one way. The option itself gives no edge:
priced fairly, neither the buyer nor the seller wins (P pp. 88-91). So the money has to come from a view on the
underlying over days, not from the structure and not from the minute chart (AD pp. 26-33, 67-73; M p. 91). The bid-ask
spread is the main enemy, and every extra leg pays it again (M p. 159; P pp. 188, 195, 219). Time decay is the buyer's
main cost and it speeds up in the last days (P p. 42; M pp. 13-14). A fast move favours one option; a slow move held to
expiry favours a spread (P p. 162; M pp. 164-166). The strategies the books like best (naked premium selling, ratios)
need margin. Their defined-risk twins pay four spreads and are break-even trades at best (P pp. 194-195; M p. 325).

## 2. Where the books agree, and what our tests say

1. **The spread decides short-dated trades; options are poor day-trade tools.**
   M pp. 91, 159; P pp. 63, 188, 195, 219; AD p. 59.
   Ours: confirmed. The same-day reversal trade is flat at mid after 5 minutes (+0.3%) and -5.0% once the spread is crossed.
2. **Minute patterns and chart signals carry no usable edge.**
   AD pp. 28-29, 51-58, 67-73; M p. 91. (E and P offer chart prompts with no evidence: E Ch 5-6, 12; P pp. 187, 281.)
   Ours: confirmed. Reversal, MACD + KDJ, opening range, late momentum and minute models all failed on same-day options.
3. **Fast move: buy the single option. A spread needs time at the short strike.**
   P pp. 160-162, 169; M pp. 164-166, 724-727, 733.
   Ours: confirmed for early exits. Dip-buy call +26.2% a trade; 1%-wide call spread +4.5% (+15.0% at mid).
4. **Time decay is the buyer's main cost and must be budgeted before entry.**
   P pp. 42, 74, 85-86; M pp. 96-97, 977; AE p. 41.
   Ours: confirmed. Decay took 41.7 of the 83.2 points that direction earned.
5. **In-the-money is steadier; out-of-the-money needs a large fast move.**
   M pp. 87, 91-93, 977; P pp. 77-83; E Ch 28 ("cushion").
   Ours: confirmed on steadier (74% winners against 64%). Not on return: +11.4% against +26.2% per dollar at risk.
6. **Buying short-dated volatility loses unless one big day comes.**
   P pp. 285, 289; M pp. 708, 850-852; AE pp. 96-101.
   Ours: confirmed. Same-day straddles and long butterflies lost at every hour, 2016-2023.
7. **A defined-risk premium sale near the money is a break-even trade before costs, a loser after.**
   P pp. 188, 194-195; M pp. 325, 326-328.
   Ours: confirmed. Same-day $2 iron butterfly: +$1.52 to +$2.15 before costs; after the spread negative to break-even
   by entry hour (about -$10 in the first test, 10:00 entry, full costs); the late-day version failed on SPX quotes.
   Next-day (244 nights): +$0.51 at mid, -$13.21 with the spread crossed and fees, 11% winners, 0 of 12 months positive.
8. **Overnight and weekend decay is priced in ahead of time.**
   AE pp. 43-45, 126; AD pp. 7, 158-163; P pp. 38-39 (a floor anecdote).
   Ours: consistent. The next-day straddle opens a median 10% cheaper, and nothing is left to collect. Friday nights were
   no different (-$12.58 against -$13.36). The daytime half of the claim is not measured (idea 5).
9. **Stops on the option's own price work badly.**
   M pp. 29, 97; P pp. 96-97.
   Ours: confirmed. A -50% option stop hurt in every cell (Part AJ).
10. **Keep bought options to about 15% of capital.**
    M pp. 86, 243, 975; E Ch 13.
    Ours: consistent. Our sizing run chose 15 / 10 / 5%; 40% a trade gave a drop over 50% in almost every simulated decade.

## 3. Where they disagree

1. **Are options cheap during the day?**
   Yes: AD pp. 96-98, 106-112. No built-in edge: P pp. 88-91, 289; M pp. 850-852.
   Evidence: against Augen. His count uses only days that moved. Our same-day straddle was priced above the move in
   7 of 8 years and lost at every hour. Still open for options with a day or more left: his own trade used about
   15 days, and the next-day and 2-day forms are untested.
2. **Can the night before expiry be sold?**
   Yes: AE pp. 46-48, 89-96 (his form is a naked 1:3 call ratio, outside the owner's rules). He doubts it himself:
   AE pp. 126, 128.
   Evidence: against the defined-risk twin we tested (next-day iron butterfly). Flat at mid, 0 of 12 months positive
   after costs. His naked form is untested.
3. **Is premium selling the best strategy?**
   Yes: M pp. 976-977 (naked and covered writing: margin or stock, outside the owner's rules); index options
   "consistently overpriced", M pp. 693-694.
   No: M pp. 744, 750-751, 765 (his own pages); P pp. 194-195.
   Evidence: a premium exists before costs (straddle sold at 10:00 at mid: +4.5% of its price). No defined-risk form kept it.
   Multi-week forms are untested (idea 4).
4. **Take profits or let it run?**
   Fixed targets: E Ch 27 (+100%), Ch 28 ($50 a contract). Partial exits: E Intro yes, E Ch 4 no; M p. 97 in chop.
   Hold in a trend, every tactic is "something bearish": M p. 101. Selling half has no evidence: AD p. 126.
   Evidence: ours, against percent targets. 1 of 20 option-exit cells passed (+25 / +50 / +100% targets and a -50%
   stop, Part AJ). The $50-a-contract target is untested. Three exit models lost. The few
   +296% to +414% winners carry the book.
5. **Which strike?**
   High delta for a 1-2 week hold, out-of-the-money "generally not recommended": M pp. 92-93.
   $1-2 out of the money: E Ch 28. It depends on the size and speed of the move: P pp. 71-83.
   Evidence: ours, in-sample. Slightly out-of-the-money made more money on fear and deep dips (in the money: 73% winners
   but +2.6% a year against +8.9%, Part BC). In 2014-19 no contract worked (Part AH). McMillan is right on risk, not on return.
6. **Buy options when implied volatility is low?**
   Yes: M pp. 769-770; P p. 254. Yet a VIX spike peak is a buy signal for stocks: M p. 899.
   Evidence: ours. Dip-buy calls were best at VIX >= 30. Cheap against dear (realised / VIX) separated 0 of 5 cells.
   Direction mattered more than the option's price.
7. **Pinning.** Measured only in a few heavy single stocks: AE pp. 30, 35, 57. Stated as general: M p. 426.
   Evidence: Augen's own count limits it. Our dealer-gamma test found nothing on SPY.

## 4. Book claim against our result

| Claim | Book, page | Our test | Verdict |
|---|---|---|---|
| Options are poor day-trade tools because of the spread | M p. 91 | Same-day reversal: +0.3% mid, -5.0% crossed | Confirmed |
| The next minute does not continue; chart rules profit on noise | AD pp. 28-29, 67-73 | Every intraday signal on 0DTE | Confirmed |
| Options are cheap intraday: buy at 9:30, sell at 16:00 | AD pp. 106-112 | Long straddle loses at every hour | Contradicted (same-day) |
| At-the-money options open "nearly one-third" cheaper on expiry morning | AE p. 43 | Median 10.4% cheaper | Contradicted (size) |
| Sell the evening before expiry, buy back at the open (book: naked 1:3 call ratio, outside the owner's rules) | AE pp. 46-48, 89-96 | Defined-risk twin, next-day iron butterfly: +$0.51 mid, -$13.21 crossed, 0 of 12 months | Contradicted for the twin; naked form untested |
| Buy the last-day straddle at a strike cross, midday | AE pp. 50, 132-136 | Long straddle at every hour; cross trigger not coded | Contradicted without the trigger; trigger untested |
| A fair iron condor loses after the bid-ask | P pp. 194-195 | Same-day and next-day butterflies | Confirmed |
| Fast move: the call beats the spread | P p. 162; M p. 733 | +26.2% against +4.5% | Confirmed |
| The spread wins if held to expiry on a slow rise | P p. 162; M pp. 164-166 | Not run | Untested |
| In-the-money call: steadier, only time value at risk | P pp. 81-83; M p. 977 | 74% winners, +11.4% | Confirmed; lower return |
| Out-of-the-money calls are not recommended | M p. 93 | Best on fear dips; worst same-day and on ordinary dips | Contradicted on fear dips only |
| Decay is the buyer's main cost | P pp. 74, 85-86; M pp. 96-97 | Time takes half of direction | Confirmed |
| A winning call gives back value as volatility falls | P pp. 65-66, 75-76 | Call's own IV 16.6 -> 17.0 at exit | Not seen |
| Take +100%, or $50 a contract | E Ch 27, 28 | +25 / +50 / +100% targets and a -50% stop: 1 of 20 cells | Contradicted for percent targets; $50 untested |
| Selling half to bank cost has no evidence | AD p. 126 | Scale-out better in 3 periods, not the filed choice | Open |
| Premium collection ranks first (book: naked and covered writing, outside the owner's rules) | M pp. 976-977 | Defined-risk same-day, next-day | Contradicted as tested; his forms untested |
| A VIX spike peak is a buy signal | M p. 899 | Fear trigger +46.6% (19 trades) | Consistent; exact trigger untested |
| Buy options when volatility is low | M pp. 769-770 | Best at VIX >= 30; 0 of 5 cells | Contradicted for this signal |
| When calls are dear, add a put credit spread | M pp. 328-330, 728-731 | Not run | Untested |
| One-standard-deviation condor only if realised < implied | P pp. 194-195, 270-272 | Not run at 20-45 days | Untested |
| Next-day options are marked down through the day | AE p. 44; AD pp. 7-8 | Not run | Untested |
| At most 15% of capital in bought options | M p. 86; E Ch 13 | Sizing run: 15 / 10 / 5% | Consistent |

## 5. Untested ideas, ranked (the ranking is my judgment)

Every one needs a plan filed first, fills at bid / ask, $0.70 a leg, and a paired difference against the current rule.

1. **Dear-option combination on fear dips** (M pp. 328-330, 728-731).
   On each trigger-A day buy the v2.0 call (5% OTM, >= 30 days). Add: sell the put nearest delta -0.25, buy the put $10
   lower, same expiry (width is my choice; the book's 10% / 20% below does not fit $5,000). Exit all legs at the close
   5 trading days later. Report per dollar of (call cost + width - credit). Second line: trigger B.
   Data: SPY end-of-day quotes 2014-2025. May fail: 19 trades; collateral is several times the call's cost; in a failed
   dip the call and the put spread lose together (M p. 733).
2. **Structures that expire at the horizon** (P pp. 161-162, 188-190; M pp. 164-166).
   On trigger B and C days buy the call nearest spot and sell the call nearest spot x (1 + (IV / 16) x sqrt(N)), N =
   trading days to the first expiry at least 3 trading days out. Hold to that expiry day's close. Second line: a call
   butterfly centred on the same target. Compare with the v2.0 call.
   Data: SPY end-of-day quotes 2016-2025. May fail: rolling 1-day calls was much worse (Part AU); the ordinary bounce
   (+0.3%) is under one standard deviation; no exit on the bounce.
3. **Winner tactics: sell the next strike, or roll up** (M pp. 98-101).
   On A and B trades, at the first close with the call bid >= 2 x the price paid: (T1) sell; (T2) sell the higher call,
   same expiry, whose bid is nearest the price paid, hold both to the rule's exit; (T3) sell, then buy the strike whose
   ask is nearest (proceeds - price paid); (T0) do nothing.
   Data: SPY end-of-day quotes 2014-2025. May fail: T2 caps the few very large winners; two more crossings; few trades trigger.
4. **Multi-week iron condor with gates** (P pp. 193-195, 270-272; M pp. 326-328, 763, 782).
   Each Monday close: short strikes at spot +/- (IV / 16) x sqrt(trading days) x spot, expiry nearest 30 days, $5 wings.
   Enter only if VIX > 20-day realised volatility and VIX is above its 600-day median. Close 5 days before expiry, or at
   the first close beyond a short strike. Run it ungated too. (Gate and exit numbers are my coding, not the books'.)
   Data: SPY end-of-day quotes 2014-2025, VIX. May fail: the book itself calls it a loser after the bid-ask; risk is
   $4-5 per $1; daily data hides intraday breaches; our realised / VIX filter separated nothing.
5. **Daytime markdown of next-day and after-weekend options** (AE p. 44; AD pp. 7-8, 158-163; P pp. 38-39).
   Step 1, no trade: mid of the at-the-money straddle on the next expiry at 09:45 and at 15:50, same contracts, by
   weekday, Fridays and pre-holiday days apart. This also answers Augen's "buy at the open" trade (AD pp. 106-112).
   Step 2: sell the $3 iron butterfly at 09:45, buy back 15:50, every leg crossed.
   Data: whole SPY chain Nov 2025 - Oct 2026. May fail: four legs twice cost about $14 against a mid edge of a few
   dollars; one year, about 47 Fridays.
6. **Weekend and time-of-day cost on the dip-buy's own calls** (AD pp. 7, 109; AE pp. 43, 105; P pp. 38-39).
   For each trade: call mid Friday 15:55 to Monday 10:00 less delta x SPY change, against other nights. Bid-ask width
   as % of mid at 15:55 against 10:30 and 12:00. Then, paired: sell at 10:30 the morning after the exit signal
   against selling at the signal close.
   Data: 1-minute quotes of the dip-buy calls 2016-2025. May fail: one weekend is a small share of a 7-30 day option;
   85 trades; the overnight SPY move swamps any spread saving.
7. **VIX reversal as the timing of trigger A** (M pp. 875, 880, 899).
   Enter when A's condition was true today or in the last 3 days, VIX made a 10-day high in the last 3 days, and VIX
   closes below yesterday's close. Same call, same 5-day exit. (The 10 and 3 are my numbers; the book gives none.)
   Data: VIX closes, SPY end-of-day quotes 2014-2025. May fail: about 19 episodes; waiting skips the first rebound day;
   some lows have no spike (M p. 880).
8. **Loser repair** (M pp. 102-105).
   At a close where the call bid is <= half the price paid: turn it into a spread (long a lower strike, short the
   original strike) if the net cost is <= $0.05. Hold to the rule's exit. Against holding.
   Data: SPY end-of-day quotes 2014-2025. May fail: it caps the rebound, which is where the profit is; three crossings;
   rarely available at even money.
9. **Long calendar in quiet markets** (P pp. 205, 213-214; M pp. 178-183, 734-736; AD pp. 86-87).
   VIX in the lower third of its 252-day range, no Fed or CPI day before the short expiry: sell the at-the-money call
   2-5 days out, buy the same strike 21-35 days out. Close at the short expiry, or when SPY is more than one expected
   move from the strike.
   Data: SPY end-of-day quotes 2016-2025. May fail: it is short gamma and loses on big days; the far leg has twice the vega.
10. **Buy volatility before a known event** (P pp. 243-246).
    At the close 3 trading days before a Fed decision buy the at-the-money straddle that expires after it. Sell at the
    close before the decision.
    Data: SPY end-of-day quotes 2014-2025, Fed dates. May fail: his own sum says the decay paid exceeds the IV gained
    (P p. 246); index event moves in IV are small.

## 6. What the books say about Dip-buy calls v2.0

**Structure (one call, no spread).** Agrees with P p. 162 and M p. 733. Our result agrees too.

**Strike.**
- A, about 5% OTM: against the general rule (M p. 93; P pp. 77-81: such a call ends below its strike over four times in
  five). Both allow it when a large fast move is expected (M p. 87; P pp. 77-81). Fear dips are that case: SPY +2.62% in 5 days.
- B, about 2% OTM with >= 7 days: breaks M's rules. He wants delta above .80 for a 1-2 week hold (p. 92) and never an
  out-of-the-money call with a week left (pp. 87-88). Our test: in the money won more often and made far less (Part BC).
  B's weak point is the one M and P name: a cheap call ($63) loses 11% of its price to spread and fees (M p. 87; P p. 63).
- C, at the money: P's default for a short hold (pp. 73-77). M would go in the money (p. 92). No book fixes C: its
  bounce (+0.30%) is too small in every vehicle.

**Expiry.**
- A, >= 30 days: fits P pp. 85-86 (look at theta on the exit day; leave before the last stretch). Decay took 25 of 89 points.
- B and C, >= 7 days: about 4 days are left at the exit. That is the steep part of P's table (p. 42: 0.075 at 10 days,
  0.118 at 4, 0.443 on the last). Decay took 64 of 155 points on B. M says take the short expiry only if sure of an
  immediate move (pp. 87-88). Our test: 14 days gave more winners and less money (Part BC).

**Holding time.** 1-5 days fits M p. 92 and P p. 86 ("act fast if the move is late"). Our day-3 time stop was no better.
Augen says never carry long premium over a weekend (AD p. 109) and also that Friday's close already holds the decay
(AD p. 7). Trigger A always spans a weekend. Untested on our calls (idea 6).

**Sizing (15 / 10 / 5% of the account in premium).**
- One trade: at M's ceiling of 15% of risk capital (p. 86).
- Over a year: about 89% of the account goes into premium (my sum: 1.8 x 15 + 2.8 x 10 + 6.8 x 5). M's plan allows
  10% a year, never above 20%, counting each purchase as a possible total loss (pp. 407-410). v2.0 is far more aggressive.
- E: risk 0.25% to 1% a trade (Ch 1, 3). No evidence behind it, but it is 15 to 60 times smaller.
- Our own run: one year in ten ends near $4,100 from $5,000.

**Exits.**
- No stop: against M pp. 29, 97 (mental stop on the underlying; sell losers). Our tests: every stop sold at the low.
- B and C exit at the first close above the 5-day average. My reading: that is P's "Would I do it now?" (pp. 97, 323) as a rule.
- No profit target: against E Ch 27-28; in line with M p. 101 and AD p. 126. Our tests side with M and Augen.
- Not tried: M's sell-the-next-strike and roll-up (pp. 98-101), his repair (pp. 102-105), and closing when the open
  profit exceeds the expected profit of holding (p. 480). Ideas 3 and 8.

**Orders.** A limit from the mid and a skip above a 10% spread fits M p. 159 and P pp. 63, 96.
**Entry at 15:55.** AE p. 132 warns against long premium in the last hour, but for expiry-day options. AE pp. 43, 105
say afternoon bids drop while asks hold: that hurts the seller at the close more than the buyer. Exit side untested (idea 6).
**VIX >= 30 trigger.** Fits M p. 899. M would add a put credit spread there (pp. 728-731): idea 1.

## 7. Reliability for this purpose (my judgment)

1. **Passarelli.** Sound mechanics, honest about no built-in edge; its predictions matched our tests most often. No trade evidence.
2. **McMillan.** The most usable rules for choosing and managing a long option. Weak evidence, contradicts itself on
   buying against selling, written for monthly stock options.
3. **Augen, Day Trading Options.** The minute-efficiency tests are large and match ours. Its option trades are contradicted.
4. **Augen, Trading Options at Expiration.** Honest behaviour counts on single stocks; every trade is hand-picked and
   cost-free, and most are naked; the one we tested (as its defined-risk twin) failed after costs.
5. **Elder.** No evidence, several errors. A list of beginner rules to test, nothing more.

## Update, 25 Nov 2026 23:55 AEST: untested idea 1 has been tested (Part BI)

McMillan's call plus put credit spread on fear dips is **not a lead**. 19 fear-dip trades, real SPY quotes: lone 5%-out call +46.6% on
capital at risk; call plus puts 4% / 8% below +20.6% (paired -26.0 points, better on 7 of 19). More dollars a unit (+$311 against
+$230) and more winners (79% against 74%), but 3.5 times the capital ($1,580 against $447) and about twice the dollar loss on the
worst day. Verdict for the table in section 4: contradicted per dollar at risk, confirmed per unit. The remaining untested ideas
keep their order.
