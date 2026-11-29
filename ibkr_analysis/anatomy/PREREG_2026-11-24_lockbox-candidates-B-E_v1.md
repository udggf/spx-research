# Lockbox candidates: base B, base E, E-highVIX (owner "Go", 24 Nov 2026, BEFORE the lockbox is opened)
These rules are frozen now and scored ONCE, on the owner's word, when the 2024-25 lockbox is opened, alongside any model Stage 2 or
later stages freeze. Nothing here is re-chosen after the lockbox is seen.

## 1. The three candidates (rules exactly as in v2.1; no new tuning)
| name | rule | role |
|---|---|---|
| **B_base** | `PREREG_2026-11-22_v2-1-playbook-B_v1.md` BASE. At the close: cumulative RSI(2) (today + yesterday, on forward total-return-adjusted closes) < 35 AND adjusted close > SMA(200). Buy at the official close (MOC); exit at the close of the first day the close is above SMA(5). No stop. Long only, one position at a time. | primary |
| **E_base** | `PREREG_2026-11-22_v2-1-playbook-E_v1.md` BASE. At 15:59: if the 15:50 -> 15:59 move \|r10\| > 1.5 x its SD over the previous 60 sessions, take the opposite side at the official close (MOC); exit at the next 09:30 open (MOO). | comparison |
| **E_highVIX** | E_base, taken ONLY when the previous session's VIX close is >= 25 (`L4_vix_prev` >= 25). The threshold was fixed at 25 on purpose: the most generous of the clearly elevated levels, and NOT 30, which looked best on 2016-23. | hypothesis under test |

**Where E_highVIX came from.** The hypothesis was formed on 24 Nov AFTER looking at E's 2016-23 trades by prior-day VIX:

| prior-day VIX | trades | win rate | mean per trade | share of E's total |
|---|---|---|---|---|
| 25-30 | 28 | 57% | +0.27% | 17% |
| >= 30 | 32 | 69% | +1.11% | 77% |
| < 20 | 133 | 45-46% | about zero or negative | -- |

Most of the >= 25 trades (28 of 60) and most of their gain (+35.4% of +46%) come from 2020; 2022's 20 trades were about flat.
So 2016-23 is DESCRIPTION ONLY for E_highVIX. The lockbox and forward paper are its only tests.

## 2. Costs, account and data (unchanged from v2.1)
**Costs:**
- Fills at the official close / the 1-minute 09:30 open.
- $0.009 a share round trip; no slippage on auction legs.
- Borrow 0.30% a year per calendar night on shorts.
- Real dividends: SSGA 2024-26 file, fetched 22 Nov (`spy_dividends_2024_20260709_v1.csv`).

**$100k account rails:**
- vol target 10% (36-day EWMA);
- 6% open risk;
- 2% daily-loss stop;
- at a 15% drawdown, sizes x 0.5 until <= 10%.

**Indicator history:** every indicator (RSI, SMAs, the 60-session SD, VIX) continues causally from the 2016-23 history. Nothing is
refitted on the lockbox.

**Data:**
- `spy_1m_lockbox.parquet` (2024-01-02 .. 2025-10-31, same vendor as 2016-23);
- `ext\spy_daily.csv`;
- `spy_bt\ctx\VIX_History.csv`.

All are read only after the owner opens the lockbox.

## 3. Scoring (once)
**Pass rule per candidate** (same as `PREREG_2026-11-22_a100-search-v1.md`): mean net per trade > 0 on the lockbox.

**Reported as it falls, for each candidate:**
- trades;
- win rate;
- mean and median per trade;
- unit and $100k account totals;
- the result without the 2 best trades;
- trades by year;
- the first 10 trades.

For E_highVIX, also the number of qualifying nights. It may be small, and that count is reported, not hidden.

**Trial ledger:** +1, for E_highVIX; B_base and E_base were already counted in v2.1. Strict N becomes 428,555, plus whatever
Stage 2 adds.

**Afterwards:** the Massive holdout (2025-11-03 .. 2026-07-09) is scored the same way only on a separate owner word.

## 4. Not decided here
Forward paper tracking of these three from now on (a daily script on train2, no AI) is offered and needs its own go.

## RESULT - lockbox 2024-01-02 .. 2025-10-31, scored ONCE (24 Nov 2026; owner: "Yes, open it once now")
**Run details:**
- Scorer: `lockbox_BE_scorer_v1.py`, sha256 aae842a65f50d502b3d433959acef88f23c5047b428cbc6710ab8dc34fd629bd (self-test PASS, exact
  on 2023).
- Input: the combined panel built by the L5-O session (`panel_lockbox_2024_25.parquet`). Its lockbox rows were rebuilt with volume
  from the export's own source; 2023 equals the frozen panel exactly, and the lockbox prices equal the zip's at float32 precision.
  The self-test ran on float64 prices, as this run did.
- Output: `lockbox_BE_out_v1\`.

| candidate | trades | win rate | mean net / trade | median | unit total | mean without 2 best | 2024 / 2025 | $100k account end | rule (mean > 0) |
|---|---|---|---|---|---|---|---|---|---|
| **B_base** | 16 | 75% | **+0.88%** | +0.99% | **+15.0%** | +0.68% | +10.3% / +3.8% | $110,519 | **PASS** |
| E_base | 54 | 54% | +0.15% | +0.07% | +8.1% | +0.05% | +9.8% / -1.8% | $106,223 | PASS (marginal) |
| E_highVIX | 8 | 62% | +0.03% | +0.45% | +0.2% | -0.34% | +1.8% / -1.5% | $100,729 | PASS (by the rule; no real evidence) |

**Reading, as it fell:**
- **B_base confirms.** It is positive in both years, positive without its 2 best trades, and a 75% win rate as in 2016-23.
- **E_base is barely positive.** That is 2024 alone; 2025 lost.
- **E_highVIX technically passes** but with 8 nights and a negative result without its 2 best. One long into the April 2025 crash
  (2025-04-04 -> 04-07) lost 3.2%. The VIX >= 25 idea is NOT supported on new data.

Nothing is re-chosen after this result. The Massive holdout (2025-11-03 .. 2026-07-09) stays sealed until a separate owner word.

## RESULT 2 - Massive holdout 2025-11-03 .. 2026-07-09, scored ONCE (24 Nov 2026; owner: "Score Massive holdout once, then track")
**Run details:**
- Wrapper: `massive_BE_scorer_v1.py`, sha256 037bf0a3...2c29. Before reading the Massive data it reproduced the lockbox result
  exactly (parity PASS). Scorer underneath: aae842a6....
- Input: `panel_massive_2025_26.parquet` = the frozen 2016-23 panel + the lockbox with volume + the Massive regular-hours bars. The
  Massive file's sha256 9b2dc039... matches the one recorded at fetch; 170 sessions, 65,942 RTH rows.
- Daily / VIX / dividends cut at 2026-07-09.
- Output: `massive_BE_out_v1\`.

| candidate | trades | win rate | mean net / trade | median | unit total | mean without 2 best | 2025 / 2026 | $100k end | rule |
|---|---|---|---|---|---|---|---|---|---|
| **B_base** | 8 | 75% | **+0.55%** | +0.65% | **+4.4%** | +0.34% | +0.9% / +3.4% | $103,654 | **PASS** |
| E_base | 16 | 50% | -0.10% | -0.04% | -1.7% | -0.23% | +0.7% / -2.3% | $98,718 | FAIL |
| E_highVIX | 2 | 50% | -0.03% | -0.03% | -0.1% | -- | +0.6% / -0.6% | $99,939 | FAIL |

**Reading:**
- **B_base passes its second clean test:** the same 75% win rate, positive without its 2 best, both part-years positive.
- **E_base and E_highVIX fail.**

Across both holdouts: B 24 trades, all periods positive. E is positive only in 2024.
