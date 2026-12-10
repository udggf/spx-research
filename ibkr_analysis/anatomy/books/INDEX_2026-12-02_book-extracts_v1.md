# Book extracts (read by Gemini with `PROMPT_2026-12-02_gemini-read-books-extract-factors_v1.md`): what each holds and the status of its claims

**Kept by:** Claude. **Rule:** a book rule is `unchecked` until we test it on SPY; `checked` names the test and its result; `contradicted` means our data says the opposite. A book's own numbers are the author's claims, never our results.

## 1. The Wyckoff Methodology in Depth (Rubén Villahermosa, 2019, 217 pages)
- **File:** `wyckoff_methodology_in_depth_GEMINI_EXTRACT_2026-12-02.md` (from the owner, 2 Dec 2026; copied from his Downloads folder at his request).
- **Coverage:** every chapter has a "chapter done" line, every row a page number. The file holds 93 rule rows (its own coverage table says 69; the difference is rows split by direction). 
- **Statistics: none.** The book contains no win rates, sample sizes or backtests; the extract says so plainly and invents none. So this book gives definitions, not evidence.
- **A caution on the extract's "exact" labels:** 61 rows are marked exact, but most of those are the multi-week accumulation / distribution structures and phases, which need a person to name the events. Only the bar-level rules below can be coded without judgement.

### Rules that can be coded, and where they stand
| Rule (page) | What the book says | Status on SPY |
|---|---|---|
| Effort and result, harmony (p. 59) | High volume with a wide range, or low volume with a narrow range: the move continues | Built in Layer 3b (21 Nov: range against volume, "strong close on high volume") and swept on 26 Nov with 720 indicators: nothing passed alone. In line with it: on 2 Dec heavy volume went with continuation, not reversal (S1 factor F6, t -2.1 for the fade) |
| Effort and result, divergence (p. 59) | High volume with a narrow range (stopping volume), or low volume with a wide range: watch for a reversal | Built in Layer 3b / 3c (volume sequences, climax), swept 26 Nov: nothing passed alone |
| No-supply / no-demand test (p. 122) | A narrow bar against the move on volume lower than the two bars before it, at an earlier high-volume zone: the move resumes | **Unchecked as the book states it** |
| Significant bar (p. 193) | Wider range, higher volume, close in the outer half, close beyond the prior level: a real break | Close relatives checked: solid candle through the mid band +5.5 cents (t 1.7, NB-D); breakouts in Layer 4 (plain breakout does as well as the dressed-up ones). The four criteria together: **unchecked** |
| Weis wave effort and result (p. 62) | Compare volume by swing, not by bar | Weis columns were in the 26 Nov sweep: nothing passed alone |
| Spring / upthrust (pp. 128-139) | A poke through the range edge that fails | Checked as Crabel spring / upthrust and the failure test (Layer 4, 22 Nov): they find turns more often than a random bar but about as often as "after a 3-bar move". R30 failed breakdown (NB-C, 2 Dec): +2.7 cents, t 1.1 |
| Volume-profile level and VWAP as trading areas (p. 202) | Trade only at these levels | Levels checked in Layer 2 (no different from random prices) and in the 26 Nov sweep |
| Do not enter on the breakout bar; wait for the test (pp. 143, 151, 187) | Breakouts often fail | Consistent with ours: R17 broke-and-held +2.9 cents (t 0.5) |
| Do not enter on a climax (pp. 106, 114) | Too risky | Consistent with ours: his "worst case" combination leaned to a bounce, not a continuation (NB-D D2) |
| No trailing stops (p. 199) | They stop trades out too early | Unchecked |
| Risk 1% or less a trade (p. 197) | Position size | A sizing rule, not a signal. Far below the owner's 50% ceiling |

### What it says about combining signals
A hierarchy, not points: (1) context: trade with the larger timeframe; (2) structure: know which phase you are in; (3) trading area: act only at a level. Then an entry trigger (a significant bar, then a reversal). No weights or scores are given.

### For the scorecard
From this book: at most two new votes, both from the volume family (the no-supply / no-demand test; the significant bar with all four criteria). Everything else is either already tested or cannot be coded without judgement.

## 2. Chip Distribution (筹码分布, Chen Hao, 2001, 257 pages)
- **File:** `chou_ma_fen_bu_chip_distribution_GEMINI_EXTRACT_2026-12-02.md` (from the owner, 2 Dec 2026).
- **Coverage:** 41 rule rows (its table says 38) and 6 statistics, all with page numbers. **Chapter 4 ("applying it in practice", pp. 209-250) has zero rows:** 42 pages with nothing recorded is unlikely; it may have been skimmed. One figure in its summary (the base "Tianhu No. 1" rule at 80% or more) has no row in the statistics table.
- **What the book is about:** single Chinese A-shares on daily bars, 1997 to 2001, and the idea that one large operator ("the main force") accumulates, locks and distributes a stock. The tool estimates what every holder paid from the daily turnover rate.

### Its statistics (the author's claims, from his software's own test screen; none is ours)
| Claim (page) | Number | Why it cannot be taken at face value |
|---|---|---|
| Buying when everyone is already in profit (p. 41) | Reaches +10% before -10% only 46% of the time | The author's own warning that it does not work |
| Long "game candle" on low turnover (p. 82) | 55% reach +10% before -20% | **A loser by its own numbers:** 0.55 x 10 minus 0.45 x 20 = -3.5% a trade. No sample size |
| The same, only when the stock is low in its yearly range (p. 83) | "About 530%" return | A total over a bull market, no sample size, no benchmark |
| The same with a second low-price filter (p. 183) | 67.45% reach +10% before -10%, 103 trades, 1999 to 2001 | The one claim with a sample size. About +3.5% a trade before costs, in a period that held a large bull market; the filter value was read off the same data |
| Adding a market-mood filter (p. 194) or a money-inflow filter (p. 198) | "Above 90%", and "100%" at the strongest setting | Filters picked on the same years they are scored on; no sample sizes; the 100% rests on two episodes (May 1999 and early 2000) |
- **Costs are not stated in any of them.** All are in-sample: the thresholds were chosen from the same test screens that produced the win rates.

### Does it carry over to SPY same-day and next-day trading?
| Idea | For SPY | Status |
|---|---|---|
| Holder cost distribution from the turnover rate | Does not carry over. SPY shares are created and redeemed every day, so "what holders paid" cannot be rebuilt from turnover, and there is no single operator controlling an index | Not applicable |
| Dense cost peak as support / resistance, the valley between two peaks | The same thing as volume-at-price levels | Checked: levels did not differ from random prices (Layer 2; the 26 Nov sweep) |
| Price far below the 13-day cost average, 16% or more: a bounce (p. 136) | A daily "stretched below its recent average cost" read. SPY almost never falls 16% below a 13-day average, so the threshold cannot be used as printed | The family is checked: daily dip rules find bottoms far more often than chance (Layer 4: 60 to 80% against 37%); the dip-buy call line is the 0DTE session's. As printed: unchecked and not usable |
| Rising through an old congestion zone on very low volume is bullish (p. 80) | Could be coded on SPY bars | **Unchecked. It contradicts Wyckoff,** who reads a wide move on low volume as a warning of reversal (his p. 59). Two books, opposite claims, neither with evidence that applies here |
| Market-level filters: trend up, mood neither cold nor hot, money flowing in (pp. 192-198) | The idea of a market-state filter carries over; the indicators are the software's own | Our market-state inputs (VIX, gap, daily position) are in the design as coarse bands |
| Cost band width narrowing then widening (p. 45) | The same family as range contraction | Checked in the 26 Nov sweep (contraction patterns): nothing passed alone |

### For the scorecard
Nothing that is both new and usable as printed. One idea worth a single test because the two books disagree about it: a wide move on low volume through an earlier high-volume zone (continuation according to Chen, reversal warning according to Wyckoff).

## 3. Trades About to Happen (David Weis, 2013, 232 pages)
- **File:** `weis_trades_about_to_happen_GEMINI_EXTRACT_2026-12-02.md` (from the owner, 2 Dec 2026). 37 rule rows, every chapter accounted for, page numbers throughout.
- **Statistics: none.** The author says so himself: he has "made no statistical study" (p. 80). 42 years of chart reading, no measured numbers.
- **What it holds:** the same Wyckoff family as book 1, told through four setups at the edge of a trading range (spring, upthrust, absorption, test of a breakout), hand-drawn channel lines, and volume by swing (the Weis wave).

| Rule (page) | Status on SPY |
|---|---|
| Spring / upthrust: a poke through a range edge that fails (pp. 95, 119) | Checked: Crabel spring / upthrust and the failure test (Layer 4), R30 failed breakdown (NB-C, +2.7 cents, t 1.1): no better than "after a 3-bar move" |
| **Springs work in uptrends and fail in downtrends; upthrusts the reverse (pp. 110, 132)** | **Unchecked.** A conditional claim that joins two families (a level event and the larger trend); codable |
| **Low-volume retest of a broken level, then continuation (pp. 142, 149)** | **Unchecked as stated.** Related: R17 broke-and-held +2.9 cents (t 0.5), without the volume condition |
| Effort against reward on a bar; ease of movement (pp. 68, 88) | Checked in Layer 3b / 3c and the 26 Nov sweep: nothing alone |
| Inside day / narrowest range of 7 as a continuation precursor (p. 77) | Checked: Crabel NR4 / NR7 / inside-day columns were in the sweep; the 4-hour inside day predicts a wider range (59% against 49%), not a direction |
| Weis wave volume by swing (p. 198) | Checked in the 26 Nov sweep: nothing alone |
| Net up-volume minus down-volume (p. 154); volume at each price (p. 182) | SPY option order flow and volume-profile levels were in the sweep: nothing alone |
| Channel lines, "nexus" of several lines (pp. 16-42) | Drawn by eye; cannot be coded without judgement |
- **On combining:** never trade one line alone; look for two or three independent lines meeting at one price, then a reversal bar there; always inside the larger trend. No weights.

## 4. A Complete Guide to Volume Price Analysis (Anna Coulling, 2013, 222 pages)
- **File:** `coulling_volume_price_analysis_GEMINI_EXTRACT_2026-12-02.md` (from the owner, 2 Dec 2026). 28 rule rows, every chapter accounted for.
- **Statistics: none.** The author: "VPA is an art, it is not a science" and does not lend itself to automation (p. 54).
- **What it holds:** the same family again. Wide candle with high volume = genuine; wide with low volume = a trap; narrow with high volume = a struggle; hammer or shooting star only with high volume AND at a level.

| Rule (page) | Status on SPY |
|---|---|
| The four volume-and-spread cases (pp. 55-66) | Checked in Layer 3b (21 Nov) and the 26 Nov sweep: nothing alone. Ours: heavy volume went with continuation |
| Hammer / shooting star with high volume at support or resistance (pp. 100-104) | Candle plus volume: Layer 3b. Candle at a level: the 28 Nov screen (398 cells, none survived). All three together as she states: **unchecked** |
| Stopping volume / topping-out volume: wicks with very high volume inside a trend (pp. 112-116) | Climax codes in Layer 3c, swept 26 Nov: nothing alone |
| Low-volume test of the range floor (p. 88) | Same as book 1's no-supply test: **unchecked as stated** |
| A breakout is real only on high volume; then buy the low-volume retest (p. 132) | Same as Weis: **unchecked as stated** |
| Three timeframes in agreement (p. 198) | In the models' inputs; waiting for the short frames to agree did not help (TF1) |
| Risk 1% a trade, reward at least twice the risk (p. 202) | A sizing rule |
| Wide candle on low volume is a trap (p. 63) | Agrees with Wyckoff, disagrees with Chen (book 2): **unchecked** |

## Across the four books (2 Dec 2026)
- **One family.** All four are about volume against price, read through trading ranges and their edges. Three give no statistics at all; the fourth gives its vendor's in-sample figures on Chinese stocks. So they add definitions to test, not evidence, and for the scorecard they are one or two votes together, not four books' worth.
- **What they agree on, and what our data says:** (1) trade with the larger trend: in the inputs already; (2) do not buy the breakout bar, wait for the retest: our plain breakout checks found nothing either way; (3) a reversal candle counts only with volume and at a level: the pieces were tested apart, never all three together.
- **Unchecked claims that can be coded, in one batch if the owner wants it:** (a) spring / upthrust split by the larger trend (Weis); (b) low-volume retest of a broken level (Weis, Coulling, Villahermosa); (c) the no-supply / no-demand test bar (Villahermosa, Coulling); (d) reversal candle with high volume at a level (Coulling); (e) a wide move on low volume: continuation (Chen) or trap (Wyckoff, Coulling).
- **Still missing for the scorecard:** families other than volume: time of day and calendar, breadth and other markets, volatility state, and any book with measured statistics.

## Batch NB-E (2 Dec 2026): the five unchecked claims are now CHECKED
`PREREG_2026-12-02_notes-batch-e-book-claims_v1.md`. SPY, 5-minute decisions, 60 minutes ahead, against a matched base.
| Claim | Books | Result |
|---|---|---|
| Springs / upthrusts work with the larger trend | Weis | checked: +1.6 cents (t 0.2). Not shown |
| Low-volume retest of a broken level | Weis, Coulling, Villahermosa | checked: -7.4 cents (t -0.8). Not shown, leans the other way |
| No-supply / no-demand test bar | Villahermosa, Coulling | checked: -0.8 cents (t -0.2). Not shown |
| Reversal candle needs high volume, at a level | Coulling | checked: -2.1 cents (t -0.4). Not shown |
| Wide move on low volume: continuation (Chen) or trap (Wyckoff, Coulling) | all | checked: the quiet wide bar reversed by 26 cents, 30 cents worse than a loud one (t -1.85, same sign in both periods, 188 moments). Leans to "trap"; contradicts Chen; not firm |

## Earlier extracts already on file and already tested (26-27 Nov 2026). Check here before asking for a book
| Source | File | Tested in | Result on SPY |
|---|---|---|---|
| Fisher, The Logical Trader (33 setups) | `SETUPS_EXTRACT_2026-11-26.md`, `r3_fisher_NOTES.md` | `PREREG_2026-11-26_specialist-book-r3_v1.md` | 0 of 28 pass |
| Larry Williams, Long-Term Secrets to Short-Term Trading (29) | same, `r3_williams_NOTES.md` | round 3 | 0 of 31 pass; the long multi-day holds are SPY's up-drift |
| Carter, Mastering the Trade (26); Raschke, Trading Sardines (14) | same, `r3_carter_NOTES.md` | round 3 | 0 of 25 pass |
| Connors and Raschke, Street Smarts; Crabel; Grimes; Trader's Toolkit | `book_extracts/EXTRACT_2026-11-26_*.md` | `PREREG_2026-11-26_specialist-book-r2-books_v1.md` | 0 of 28 pass. Positive in all periods but weak: Crabel contraction breakout, VWAP reclaim 10:00-11:30, three down closes then buy (the dip-buy family) |
| Eight papers on the overnight session and the intraday clock: Boyarchenko-Larsen-Whelan; Bondarenko-Muravyev; Lou-Polk-Skouras; Heston-Korajczyk-Sadka; Lucca-Moench; Baltussen-Da-Lammers-Martens (market intraday momentum); Hendershott-Livdan-Rosch; Bogousslavsky | `SETUPS_EXTRACT_2026-11-26.md` (Source 6), `r3_papers_NOTES.md` | round 3 | 7 of 116 pass = 3 findings: the plain overnight drift (+3.6 / +3.3 / +2.1 bp a night); the pre-FOMC drift (+6.9 / +34.6 / +17.8 bp, about 8 a year; went to forward paper); jump continuation (fails 2024-25). Last-half-hour momentum: coded, did not pass |
| 6,155 time-of-day "specialists" (a time window, a condition, a side) | `PREREG_2026-11-26_specialist-book_v1.md` | round 1 | No more than luck (1 confirmed against a luck level of 2.4) |
| Volman (5-minute), Beggs (YTC) | `ag_intraday/*_EXTRACT_2026-11-27.md` | Antigravity's intraday line | see its files |
| Augen (two books), Passarelli, McMillan, Elder | `book_skills/` and `book_skills/SYNTHESIS.md` | the option tests of 24-27 Nov | see SYNTHESIS |
- **Not accessed in those rounds:** Kaufman, Trading Systems and Methods; Gao-Han-Li-Zhou 2018; Cliff-Cooper-Gulen 2008.
- **What this means for new requests:** the time-of-day and calendar family, the classic short-term setup books and the overnight papers have been through SPY already. What they left standing is overnight and daily, not intraday: the overnight drift, the pre-FOMC day, and buying after down closes.

## CORRECTION (2 Dec 2026, late): the large earlier research folders. These were on file all along and I had missed them twice
The owner: "we had their summary from Antigravity and you saved it". Correct. Three folders under `research/`:
| Folder | What it holds |
|---|---|
| `research/books/` (round 1, 21 Nov) | `BOOKS_INDEX.md` and one file per layer (data clock, levels, momentum and volume, setups, trade plan, risk, execution, exits, journal; Aronson is in the journal file) |
| `research/books2/` (round 2, 22 Nov; `BOOKS2_INDEX.md`): 12 books and 18 papers, 126 methods | Natenberg; Grimes; **Chan, Quantitative Trading and Algorithmic Trading**; **Sinclair, Volatility Trading**; Bulkowski chart patterns 2nd and 3rd editions (`BOOKS2_BULKOWSKI3_PATTERN_STATS`); **Bulkowski, Encyclopedia of Candlestick Charts: all 103 patterns, 85 columns (`BOOKS2_BULKOWSKI_CANDLESTICK_STATS.md` / `.csv`)**; Davey; Tharp; Carver; Lopez de Prado; Dalton (market profile); Connors and Alvarez; Elder; Weinstein. Papers: macro-announcement days, turn of the month, option-expiry week, closing auction, daily RSI(2), opening gaps, VIX extremes, volatility-managed scaling, clock seasonality, leveraged-ETF rebalancing |
| `research/papers/` | `PAPERS_L4_setups.md`: **Zarattini-Aziz-Barbon (SPY intraday momentum)**, Zarattini VWAP and opening-range papers, **Gao-Han-Li-Zhou**, Baltussen et al., Lucca-Moench, Boyarchenko et al., Heston et al., Lou et al. `PAPERS_L5_instrument.md`: **Vilkov, 0DTE Trading Rules (with his corrected replication tables)**, Dim-Eraker-Vilkov, and others. `PAPERS_L5_forced_flows` |
| `research/GEMINI_2026-11-21_prompt1..5` | Gemini deep-research reports on momentum, regime, exits, instruments, risk |
- **Tested from these:** Zarattini's SPY intraday momentum = Playbook H1 (24 Nov): FAIL on 2016-23 (+0.033% a traded day, 5 of 8 years positive). Bulkowski harmonics, flags, Tharp, Grimes, Carver, Crabel: Layer 4 identification (22 Nov; `LAYER4_IDENTIFICATION_PASSES_v1.md`). Nison / Bulkowski candles on SPY: the 28 Nov screen (398 cells, none survived).
- **Bulkowski's own warnings in the saved file:** his numbers are daily single stocks 1996-2006 and he says they do not carry to ETFs or futures; 31% of textbook candles work the opposite way to the textbook (36 of 103 in the table); only 13 are "investment grade"; a high reversal rate does not mean a large move (bearish engulfing reverses 79% of the time and ranks 91st of 103 for the move that follows); and he rejects the idea that weak candles become strong in combination.
- **Truly not on file as of 2 Dec 2026:** Morris (market breadth), Murphy (intermarket), the Stock Trader's Almanac, Kaufman's full book.

## Added 3 Dec 2026: Huang Weizhong, Master Control Strategy Volume (2nd ed., 2015; Taiwan original 2005)
- File: `huang_zhukong_zhanlue_chengjiaoliang_GEMINI_EXTRACT_2026-12-03.md` (copied from `0dte-workbench/docs/research/books/zhukong_zhanlue_chengjiaoliang_complete.md`; 214 rule rows with pages, 348 scanned pages read by Gemini).
- **What Claude has read:** the inventory, the three summaries (E.1-E.3) and the final check. The 214 rows have NOT been read line by line; read the chapter table before coding any single rule.
- **The book has no measured statistics at all** (0 rows in every statistics table). Every example is one Taiwan stock or index on a daily chart, 1990-2005. The percentages in the prose are the author's experience, with no sample.

| Claim (page) | Status against our tests |
|---|---|
| Volume alone cannot time an entry or exit; it must be read with the candle and with where price sits in the move (pp. 1, 58, 123) | Consistent with ours: volume codes alone gave nothing (Layer 3c sweep 26 Nov; NB-E 2 Dec) |
| The second "attack volume" bar, after the low of the first has held, is safer than the first (pp. 87-88) | Not coded as written. Same shape as the re-entry lead under test in N4 (first trade of a day loses, later ones pay) |
| Volume-average cross MV5 over MV21 counts only when MV21 itself is rising and price is not under a falling 65-day average (pp. 65-68, 297-306) | Not found in our log under this form: unchecked |
| OBV(21) zero-line crosses, used normally or inverted by the 21-day trend (pp. 135-139); VPT divergence at index bottoms (pp. 146-147); VR above 150% with averages aligned (p. 151) | Not found in our log: unchecked. All daily |
| In a bull market watch for volume ebbing, in a bear market watch for the start of a swing (pp. 64-65) | Unchecked; regime-conditional reading, daily |
| Accumulation, washout and distribution patterns of a "main force" in one stock (ch. 4-6); price targets from (H - L) x 1.618 / 2.618 / 4.236 | Single-stock operator behaviour: does not carry to SPY as written. The author himself says his stock parameters must not be used on an index (p. 124) |
| Volume versions of W%R, KD, MACD are unproven (p. 123); OBV fails long-term and in bear rebounds (pp. 134-139); VR under 10 days is unreliable (p. 148) | The author is against them: no reason to test |
| Intraday confirmation: first 30 minutes, inner / outer tape, volume-backed gaps on the 5-minute chart (pp. 92, 291, 322-323) | The time-of-day family went through SPY in round 1 (26 Nov): no more than luck. Tape data we do not hold |
| Good news at a high lags price by two to three months and often covers distribution (pp. 313-331) | Not testable with our data |
- **Reading for the 0DTE / 1DTE work:** a daily single-stock book. What could carry over is daily, for the next-day call: the volume-average filter (MV5 / MV21 with the slope condition) and the second-attempt idea. Neither comes with a number from the author, so any threshold would be ours and would need a search range.
