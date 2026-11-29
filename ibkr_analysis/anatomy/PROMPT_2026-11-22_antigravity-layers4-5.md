# Brief for Antigravity: second reading round for Layers 4 and 5 (22 Nov 2026)

## Where the project stands
Read first: D:\0dte\ibkr_analysis\anatomy\SPEC_2026-11-21_trade-anatomy-v1.md (bottom sections) and
D:\0dte\ibkr_analysis\anatomy\LAYER4_RESULTS_FOR_OWNER.md.

- Layers frozen: 0 data, 1 market structure, 2 levels, 3 momentum and volume, 6 risk governor, 9 journal.
- Layers 4 (setups) and 5 (trade plan and instrument) found NO edge on SPY 2016-2023, using every method you extracted last
  round, each tested before-registered, chosen on 2016-19 and confirmed on 2020-23.
  - Candle patterns in context: fail.
  - Volume sequences: fail.
  - Shannon AVWAP cross: fail.
  - Crabel opening range: fail.
  - Pivots: fail.
  - FOMC pre-announcement drift: the only pass, and fragile.
  - The owner's reversal rule: a small lean in direction, but it loses money after costs.
- So we need NEW methods for Layers 4 and 5.

## Who reads what (no overlap)
Claude's helpers are already reading these open-access papers. Do NOT re-extract them, and do NOT edit their files
(research\papers\PAPERS_L4_setups.md, research\papers\PAPERS_L5_instrument.md):
- Zarattini / Aziz / Barbon (SPY intraday momentum, VWAP, opening range "stocks in play");
- Gao et al. (market intraday momentum); Baltussen et al. (hedging demand);
- Lucca & Moench (pre-FOMC drift); Lou, Polk & Skouras (overnight vs intraday); Heston, Korajczyk & Sadka (intraday periodicity);
- Vilkov (0DTE trading rules); Beckmeyer, Branger & Gayda (0DTE retail); Bandi, Fusari & Reno (0DTE pricing);
- Muravyev & Ni (option returns day vs night); Dim, Eraker & Vilkov (0DTE gamma); CBOE 0DTE notes;
- (Colin Bennett "Trading Volatility": not used - no author-released free copy found; do not obtain unofficial copies.)

YOUR reading list:
1. **Sheldon Natenberg, *Option Volatility and Pricing* (2nd ed.)** - the owner's own copy in
   C:\Users\ZheZheng Xin\Document\投资\有空看书\. Layer 5:
   - choosing an option structure for a short-horizon directional view;
   - break-even moves;
   - time decay by time to expiry;
   - spreads vs naked options;
   - plus Layer 8 (managing / exiting option positions).
2. **Any of the books on the recommendation list that the owner gives you** (do not obtain copies yourself):
   research\BOOK_RECOMMENDATIONS_2026-11-22_layers4-5.md. Grimes, Chan, Bulkowski, Raschke & Connors, Connors & Alvarez,
   Kaufman, Sinclair "Volatility Trading", Tharp, Davey.
3. **Open-access papers NOT on Claude's list** that test exact intraday or 1-3 day setups on US index ETFs / futures with
   out-of-sample or after-cost results. Use SSRN free PDFs, arXiv, Fed / exchange research, Quantpedia's free summaries (follow
   them to the original paper). Topics:
   - opening gaps and gap fills;
   - end-of-day / closing-auction effects;
   - turn-of-month and option-expiration-week effects;
   - short-term mean reversion (e.g. RSI(2)-type rules) on SPY;
   - VIX-based timing;
   - intraday seasonality;
   - leveraged-ETF rebalancing.

## Output format (same as last round)
- One file per layer, BOOKS2_L4_setups.md and BOOKS2_L5_trade_plan.md (and BOOKS2_L8_exits.md if Natenberg gives exit rules), in
  D:\0dte\ibkr_analysis\anatomy\research\books2\, plus BOOKS2_INDEX.md.
- Use exactly the 12-field template from research\books\BOOKS_INDEX.md / last round's brief: layer, method name, source with page,
  claim, exact rule with every number, timeframes, inputs, open parameters, how the author confirms, author's claimed result
  (marked unverified), how it could be measured on SPY 1-minute 2016-2023, conflicts.

## Rules (please follow strictly)
- **Exact numbers only.** Where the source gives no number write "not specified". Mark your own ideas "[Suggestion]" and keep
  them separate. Our rule: methods with invented numbers go straight to the manual review list.
- **Say what is already disproven here.** For each method, note whether it resembles something that already failed above, and
  what is genuinely different.
- **Free / owner-provided sources only:** no shadow-library downloads. Summarise in your own words, no long quotations.
- **Prefer evidence:** methods with out-of-sample or after-cost tests on US index ETFs / futures come first. For papers, give
  the reported numbers and any later replication or decay.
- **Do not modify** any project code or any file outside research\books2\. Do not run tests. Claude codes and tests, and the
  owner decides.

## UPDATE 22 Nov - files you must NOT overwrite or edit (Claude's helpers already wrote them)
- research\books2\BOOKS2_L4_connors_alvarez_v1.md (Connors & Alvarez, Short Term Trading Strategies That Work - done by Claude)
- research\books2\BOOKS2_L5_natenberg_v1.md (Natenberg, Option Volatility and Pricing - done by Claude)
So SKIP Natenberg and Connors & Alvarez. Write your own results only to NEW files (e.g. BOOKS2_L4_grimes.md, BOOKS2_L4_chan.md,
BOOKS2_L4_bulkowski.md). Before writing, check whether the file name already exists; if it does, pick a new name.
Naming rule (owner, 22 Nov): every file Claude or its helpers write ends in "_v1" (Claude's version 1). Files without "_v1" are yours.
Never edit a "_v1" file.
