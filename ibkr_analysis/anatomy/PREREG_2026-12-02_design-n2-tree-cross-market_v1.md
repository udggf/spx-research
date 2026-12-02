# PREREG design N2: the honestly scored tree with cross-market inputs added. One change to N1, same gate

**Status:** plan, committed before any fit. Claude, 2 Dec 2026, 23:13 AEST by the server clock (13:13 UTC read). train2 CPU only.
**Owner (going to sleep):** "Sure all approved ... leave you to do the refit new frozen tree adjustment enhancements etc." Read as: go on fitting an improved tree overnight, without asking each step. **Not read as:** a go on reading a reserved year; that stays his decision in the morning.

## Why this and not a re-tune of N1
N1 (the tree on real cents, the exit shortcut removed) failed its gate: the trees stop after a few rounds, the predicted move is close to zero, 13 trades in four test years. The honest reading is that the 68 inputs hold no edge of that size. Changing N1's entry bar or loss until it trades would be tuning on the years it was just tested on. **The only enhancement with any earlier support is new information:** the 42 cross-market columns of cycle A15 (returns of 14 instruments over three windows: QQQ, IWM, DIA, VXX, TLT, HYG, GLD, SMH, XLF, XLE, NVDA, AAPL, MSFT and SPY itself). In A15 (a network, the old exits and scoring) they added +16 cents a day on 2022 to Oct 2025 (t 2.2) and took away 21 on the newest months, so they were NOT confirmed. Here they are tried once with the honest target, exits and gate.

## What N2 is
- **N1 exactly** (`PREREG_2026-12-02_design-n1-tree-real-cents_v1.md` with its section 12: dataset `ag_n1_dataset.npz`, eight actions, real cents in volatility units, squared error, cap at the 99.8th percentile, 68 inputs with day-level bands, settings fixed, leaf audit of 30 days, entry bar top 2% and above 9 cents, one position at a time) **plus the 42 cross-market columns** of `ag_a15_dataset.npz`, joined by date and minute, the same for all four training symbols. 110 inputs. Allowed rows only; the join is asserted complete and the added columns finite.
- Nothing else changes: same script (`n1_fit_train2_v1.py` with one switch), same folds, same null run, same gate G (30 trades in each test year; mean above the 9-cent cost; 3 of 4 years positive; t at least 1.5).

## Stages and what follows
1. Null run (shuffled outcomes): must find nothing.
2. Gate G on 2022 / 2023 / 2024 / 2025.
3. **If G passes:** final models are fitted and frozen (train to 12 May 2025, stop block to 19 Nov 2025), hashed and logged. **The reserved-year read is NOT run:** it waits for the owner. No forward book is started.
4. **If G fails:** no final models. The result is logged and the night's tree work stops there; no further variants of the 5-minute tree are tried.

## What I expect, said first
- **G most likely fails (about one chance in seven of a pass).** The cross-market columns did not survive the newest months in A15, and N1 shows that with honest scoring the trees find little to predict. If it passes it will be on few trades.
- **Goal case:** a pass alone could not reach the goal; it would earn the one read of the remaining reserved year.
- Cost: about 20 minutes of train2 CPU.

## RESULT (3 Dec 2026, 00:01 AEST by the server clock): null run PASS, gate G NO PASS. No final models; no reserved year read
`N1_XMKT=1 n1_fit_train2_v1.py null / gate`; logs and numbers on train2 `~/mm/ag_work/n2_out/`.
- **Null run:** with the 9-cent bar 47 trades, +32.8 cents, t 1.78 (inside two standard errors); without it 94 trades, +2.0 cents, t 0.16. PASS. (A reminder of the noise: shuffled outcomes gave +33 cents on 47 trades.)
- **Gate, SPY trades, real cents:**

| Test year | Trades | Mean a trade | t |
|---|---|---|---|
| 2022 | 24 | +29.5 cents | 1.08 |
| 2023 | 2 | +53.5 | 0.73 |
| 2024 | 21 | +38.8 | 1.01 |
| 2025 to 19 Nov | 115 | -64.0 | -1.47 |
| All four | **162** | **-35.4 cents** | -1.08 |

- **Gate G: NO PASS** (30 trades in each year: no, 2023 has 2; mean above the 9-cent cost: no; 3 of 4 years positive: yes; t at least 1.5: no).
- **Against N1 (no cross-market inputs: 13 trades, -103 cents):** the cross-market inputs make the tree trade twelve times as often and three of the four years are positive, but the one year with many trades (2025, 115 of the 162) loses 64 cents a trade and decides the total. This is the same shape cycle A15 showed with a network: the cross-market columns helped in the earlier years and hurt in the newest.
- Leaf audit: every fit needed one raise of the row minimum (to 2,250) to reach 30 days a leaf.
- By the plan: no final models, no forward book, and the 5-minute tree gets no further variant. The one-minute version (N3, same inputs) is the only run left, on the owner's instruction.
