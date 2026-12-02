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
