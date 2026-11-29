# Grand book: every sleeve of the kit in one portfolio, then a frozen forward record (plan fixed before results)

Filed 2026-11-26 22:58 AEST (clock-read: 12:57 UTC), BEFORE any result. Owner, 26 Nov 2026: "Can we organise one big test that uses the
toolkit" -> "Go". Research, not advice; paper only. Source of the sleeves: `PLAYBOOK_KIT_2026-11-26.md`.

## Sleeves (rules unchanged from their own plans; results in SPY / ES basis points, 1 bp a round trip)
| Sleeve | Rule | Source |
|---|---|---|
| DIP | dip-buy v2.0 triggers A / B / C, in SPY shares (adjusted closes), entry at the close, exits as the plan (A: 5 days; B / C: first close above the 5-day average, max 10), one position at a time; marked to market daily | `~/fwdV/fwd_v20_tracker_v1.signals` (same code as the forward tracker) |
| R1, R2, R3, R4 | as `PREREG_2026-11-26_ta-time-rules_v1.md` | history trades in `~/fwdTT` (R4 recomputed) |
| LITE | the LITE model's 15:55 head at the first decision at / after 12:00: up-probability in its top 10% -> long to 15:55, bottom 10% -> short (cut-offs from its fit years); out-of-sample only: fit 2016-19 -> 2020-23, fit 2016-23 -> 2024-25 | `combo_lite_features.parquet` |
| CR1 | Crabel contraction ORB 0.3% | round-2 trades |
| TK2 | VWAP reclaim 10:00-11:30 | round-2 trades |
| GR2 | fade a daily close outside the Keltner band (3 days) | round-2 trades |
| GR3 | 3 down closes, buy the close, sell the next close | round-2 trades |
| NIGHT | long ES 20:15 -> 09:15 every roll-safe night (futures-only, flagged) | ES minutes |
Multi-day round-2 trades (GR2) are booked on the entry day.

## Book construction (fixed)
- **Risk-equal book:** each sleeve's daily P&L divided by its own daily-P&L standard deviation on its active days in its first period
  (2016-19; LITE 2020-23); book = mean over sleeves (0 on a sleeve's idle days). Reported as a Sharpe-style figure.
- **Capital-equal book:** mean of the sleeves' daily bp (each sleeve one unit when active), reported in bp a day.
- **Size filter variant:** intraday sleeves (R1-R4, LITE, CR1, TK2) x 1.5 on days after a negative SqueezeMetrics GEX or a VIX close >= 25, else x 1.
- **Also:** both books without NIGHT (options-only reading for the owner).

## Reported (per period 2016-19 / 2020-23 / 2024-25)
Each sleeve: active days, mean bp a day when active, Sharpe; the books: mean bp a day, annualised Sharpe, worst drawdown, share of active days;
sleeve correlations (2016-23); each sleeve's contribution; book Sharpe vs the best single sleeve.

## Reading (fixed)
The history result is biased upward (most sleeves were chosen on these years), so it can rule the book OUT but not IN: if the risk-equal book's
Sharpe is below 0.5 in 2024-25 or negative in any period, the book is not worth a forward record as built. Otherwise the book is frozen and
recorded forward from 30 Nov 2026 (sleeves already recorded individually + a daily assembler for the rest); reading after 60 trading days:
PASS if the forward book's mean daily P&L is > 0 with a 90% lower bound > 0.

---

## RESULT (26 Nov 2026 22:59 AEST, clock-read 12:59 UTC; train2 `~/fwdTT/grand`, `grand_book_v1.py` -> `optB_out_v1\book\grand_book_v1.json`): WORTH A FORWARD RECORD (history is biased upward)
| Book | 2016-19 | 2020-23 | 2024-25 |
|---|---|---|---|
| risk-equal, all 11 sleeves: annualised Sharpe | **0.93** | **1.01** | **2.02** |
| capital-equal, all: bp a day (one unit per sleeve) | +0.47 | +1.60 | +2.19 |
| risk-equal without NIGHT (options-only reading) | 0.26 | 1.11 | 1.78 |
| size filter (x1.5 after negative GEX or VIX >= 25) | 0.94 | 0.99 | 1.85 (no help) |
| best single sleeve Sharpe | NIGHT 1.20 | LITE 1.19 | DIP 1.17 |
- Sleeves barely move together (mean correlation +0.03, max +0.30), so the book is steadier than any sleeve: in 2024-25 Sharpe 2.0 vs the best
  sleeve's 1.2.
- Sleeve Sharpes 2016-19 / 2020-23 / 2024-25: DIP 0.48 / 1.03 / 1.17 (+14 / +42 / +47 bp when on); NIGHT 1.20 / 0.28 / 0.93; CR1 0.97 / 0.40 / 0.85;
  TK2 -0.04 / 0.32 / 0.93; GR3 -0.14 / 1.07 / 1.07; GR2 0.33 / 0.03 / 1.15; R4 -0.19 / 0.56 / 0.59; LITE - / 1.19 / 0.38; R1 -0.57 / 0.12 / 0.46;
  R2 -0.54 / 0.04 / -1.20; R3 0.21 / -0.48 / -0.47.
- **Bias:** CR1, TK2, GR2, GR3 and R4 were picked partly because they were positive in all three periods, including 2024-25; DIP's rule was built
  on 2014-25. The 2024-25 Sharpe of 2.0 is therefore inflated; the history can rule the book out but cannot confirm it.
- In money terms the capital-equal book is small: +2.2 bp a day = about +5.5% a year on the book's capital in 2024-25, +4% in 2020-23, +1.2% in 2016-19.
- R2 and R3 lose in history; they stay in the frozen book as planned (no pruning on the same years).

## Forward record installed (26 Nov 2026 23:01 AEST)
`~/fwdTT/fwd_grand_book_v1.py` (cron `55 21,22,23 * * 1-5` UTC, after the R1-R4 / LITE recorder; crontab backup `crontab_before_grand_v1.txt`)
writes `~/fwdTT/grand/grand_forward.csv` (date, sleeve, bp) and `grand_forward_summary.txt` from 30 Nov 2026. Frozen: LITE cut-offs
`combo/lite_cutoffs_v1.json` (0.4566 / 0.5449), risk scales `grand/grand_scales_v1.json`. Dry run on 2-25 Nov (temp folder, deleted) computed DIP, CR1,
TK2, GR2, GR3 and NIGHT rows. Reading after 60 trading days (about late February 2027): PASS if the forward risk-equal book's mean daily P&L > 0 with
a 90% lower bound > 0.
