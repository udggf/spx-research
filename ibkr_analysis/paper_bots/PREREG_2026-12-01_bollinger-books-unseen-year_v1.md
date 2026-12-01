# Owner's Bollinger strategy books on an UNSEEN year of real 0DTE quotes (filed 1 Dec 2026, before any result)
Owner, 1 Dec 2026: "at least the bollinger strategy or what we taught bot to be like me, bring it up". Top priority: SPY / SPX 0DTE / 1DTE.

**What is new.** Books A, B, C, D, R were tested only on 2 Jan 2024 - 30 Oct 2025 (SPX quotes): no book passed; A / C / D were 1-2.5 points better than random.
The owner's Databento SPY chain (3 Nov 2025 - 30 Oct 2026, same-day options, 1-minute quotes) has never been used on these books. It is a clean year.

**Rules.** Exactly the paper-bot / backtest rules (PREREG_2026-11-27_spx-v3-paper-bots_v1.md; the signal functions are imported from the bot file, unread):
- **Signals:** on closed SPY bars.
- **Fills:** entry at the ASK of the quote row at the decision minute (first of e, e+1, e+2); exits at the BID. A NaN or zero bid counts as $0.
- **Exits:** the take / cut / time rules per book; flat by 15:55.
- **Limits:** 2 trades a day; none after a losing trade that day; the weekly loss limit.
- **Contract:** SPY same-day option at the strike nearest SPY (a stand-in for SPX at about 0.50 delta).
  - Dollars are shown per SPX-size contract: SPY option P&L x 10.
  - The weekly limit uses the same scaling.

**Books (9 looks):**
- **Frozen:** A (v3 as written), B (looser V1), C (no take-profit), D (1-minute style), R (random control).
- **New, from the 30 Nov evidence report.** Each is book D's signal and exit with ONE change:
  - **E:** calls only (W5: his puts high in the range lose; D's puts are taken above the upper band).
  - **F:** the first signal of the day only, one trade a day (S2: first trade of the day).
  - **G:** signals 10:00-11:00 New York only (S4).
  - **H:** only when the day's range so far is at least 0.8 x the 20-day average daily range (the cost-vs-move lesson: a same-day option needs a big move).

**Report per book:**
- trades, winners;
- mean % of premium at ask / bid (and at mid);
- $ total;
- the mean without the best 3 trades;
- the two halves (Nov 2025 - Apr 2026, May - Oct 2026);
- points above R.

**PASS:**
- mean at ask / bid > 0;
- at least 5 points above R;
- > 0 in both halves;
- > 0 without the best 3 trades.

With 9 looks a pass is a LEAD for forward paper, not proof. A fail on A-D closes nothing by itself; the forward paper bots continue.

## RESULT (1 Dec 2026, backtest_real_spy0dte_unseen_v1.py -> backtest_real_spy0dte_unseen_v1_trades.csv): no book passes
SPY same-day quotes, 3 Nov 2025 - 29 Oct 2026, ask in / bid out, % of premium a trade (points vs random in brackets):

| Book | Trades | Win | Mean (vs R) |
|---|---:|---:|---:|
| A | 56 | 52% | -0.9% (-0.9) |
| B | 197 | 45% | -2.0% (-2.0) |
| C | 50 | 34% | -1.6% (-1.6) |
| D | 133 | 41% | -3.8% (-3.7) |
| E, calls only | 81 | 40% | -4.4% |
| F, first signal | 107 | 41% | -3.5% |
| G, 10-11am | 56 | 36% | -4.5% |
| H, wide days | 67 | 42% | -2.9% |
| R, random | 267 | 50% | -0.1% (mid +1.1%) |

- **Sign flip.** In 2024 - Oct 2025 (SPX) A / C / D were 1-2.5 points BETTER than random; in this year they are 1-4 points WORSE. Across both periods the Bollinger reversal signal is about equal to random.
- **Calls vs puts.** Calls do better than puts in books A / B / C (calls +0.1% to +2.5%, puts -3.7% to -6.5%). The reversal PUT (taken above the upper band) is the losing leg, the same as W5 in the owner's real trades.
- **Cost.** Almost every trade ends at the +8% take or the -11% cut within minutes. That exit needs about 58% winners to break even. Random entries with this quick exit lose only 0.1% a trade here (spread about 1 point): the hurdle for a quick-exit 0DTE entry is small, about 1-2 points of premium over random.
