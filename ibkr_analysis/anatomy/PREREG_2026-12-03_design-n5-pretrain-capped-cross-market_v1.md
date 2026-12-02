# PREREG N5: pre-train on the chart inputs, other markets capped (written 08:40 AEST 3 Dec 2026 by the server clock, before any fit)

**Owner (3 Dec 2026):** "we should start to consider doing some pre-training so the model doesn't go and start learning things that's maybe not the best to follow, and maybe we'll set a percentage limit of the maximum weight that something can get attached to" and, after my reply, "Yep, let's fix it ... let's do a pre-train". **Author:** Claude (A-line). Not audited by Antigravity before the run; flagged.

## 1. What the opening of N2 showed (the reason for this design)
Fold with test year 2025, all SPY decision rows, cents at $680 (`n2_open_calibration_train2_v1.py`):

| signal strength | predicted | real in 2025 | real in the training years (seen) |
|---|---|---|---|
| weakest half | 1.2 | -0.0 | +2.2 |
| 50th-80th percentile | 2.7 | +7.8 | +21.0 |
| 80th-95th | 5.8 | +10.6 | +49.4 |
| 95th-98th | 9.7 | +19.3 | +91.9 |
| 98th-99.5th | 13.8 | -35.3 | +116.2 |
| strongest 0.5% | 26.7 | -74.5 | +348.8 |
| tradable (2% bar and above 9 cents) | 16.5 | -47.7 | +144.8 |

- In the years it was fitted on, the stronger the signal the larger the real outcome (up to +349 cents). In 2025 the middle of the range is weakly positive and **the top turns negative**. The tree ranks its own memories highest.
- 72% of the gain sits in the other-markets columns, most of it in the 14 "move since the open" columns. Those change slowly inside a day, so together they mark the day, and outcomes inside one day move together: a tree can learn "which days fell" in the fitted years (2020, 2022: selling a broad sell-off kept paying; 93% of its picks there are puts). In N1 the day-level inputs were cut to three bands for exactly this reason; the since-open columns were added in N2 without that treatment. That is a gap in the hygiene, and mine.
- The entry bar is not the main fault: the tradable rows lose at normal volatility too (-30.8 under 1.5 times normal, -126 above) and both low and mid/high in the daily band (-61.2, -30.6).

## 2. The design (five-minute decisions, same data, same parameters, same entry as N1 / N2)
1. **Hygiene:** each of the 14 since-open columns is cut to three bands (terciles of that fit's training rows), like the day-level inputs of N1. The 5-minute and 30-minute columns of the other markets stay as they are.
2. **Stage 1, the pre-train:** the tree of design N1, on the 68 chart inputs only (bands, momentum, candles, context). Nothing from other markets.
3. **Stage 2:** a second tree on the 42 other-market columns only, fitted to what stage 1 left unexplained (outcome minus the stage-1 prediction, volatility units, same cap). Same parameters, same five seeds, same leaf audit (30 distinct days a leaf).
4. **The cap (the percentage limit):** final prediction = stage 1 + stage 2, with the stage-2 part limited to the size of the stage-1 part, row by row and action by action. So other markets can at most double a chart signal or cancel it; they can never create a signal alone or turn one around. **Other markets carry at most half of any prediction.**
5. Entry, exits, cost, folds, one position at a time: unchanged from N2 (top 2% of the previous 60 sessions strictly prior AND above 9 cents; test years 2022 / 2023 / 2024 / 2025).

Nothing else is searched: no cap levels, no band counts, no parameter grid.

## 3. Stage 0: null run (one shuffle, fold with test year 2024)
Passes if, with the bar, fewer than 30 trades or |t| at most 2.8; and without the bar, |t| at most 2.8. (2.8 = 2 times the 1.4 by which this pipeline was found generous.) If it fails: stop and report.

## 4. Gate (all four)
1. At least 30 trades in each test year. 2. Pooled mean above 9 cents. 3. At least 3 of 4 years positive. 4. Day-clustered t at least 2.1 (1.5 times 1.4).

## 5. What is not clean, said before the run
- This design was chosen after seeing how N2 failed in 2025, so 2025 is no longer an untouched test year for it. A pass on these folds would be a reason to ask the owner for a read of reserved calendar 2021, not a result by itself.
- N1 (stage 1 alone) made 13 trades in four years. With the cap, a trade needs a chart signal of at least about 4.5 cents that the other markets fully confirm. **My expectation: few trades; more likely to fail on trade count than to lose money.** That would still answer the question asked: does capping remove the upside-down top.

## 6. Reported beside the gate, deciding nothing
The same strength table as in section 1 for N5 in 2025 (is the top still upside down), trades by year against N1 and N2, and the share of the final prediction that came from stage 2.

## 7. What follows
- Pass: nothing booked or frozen by me; reported; 2021 is the decision of the owner.
- Fail: logged with numbers; the next concrete test named.
- Script `n5_fit_train2_v1.py` (runs the N1 code itself for stage 1), output `n5_out/`.

## STOPPED (08:49 AEST 3 Dec 2026 by the server clock): no gate result exists
The owner: "We got to carefully design this new test". The chain was killed while the gate was fitting its first fold: the null run had finished (pass, not otherwise read), `gate.log` holds no result line, no trade file was written. This plan is therefore a draft only. Next: audit and ideas from Antigravity (`PROMPT_2026-12-03_antigravity_n5-design-ideas-and-audit_v1.md`), then one full plan for the owner and Antigravity to read before anything is fitted.
