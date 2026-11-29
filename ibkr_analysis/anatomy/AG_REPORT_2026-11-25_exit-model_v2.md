# Dip-Buy Calls v2.0 — Real-Quote Intraday Exit Model Report (v2)

*Pre-registered: 25 Nov 2026 15:18 AEST (`PREREG_2026-11-25_antigravity-exit-model_v2.md`) | Completed: 25 Nov 2026 15:22 AEST (clock-read)*
*Files: `ag_exit_model_v2.py`, `ag_exit_trades_v2.csv` (85 trades, 0 NaNs), `ag_exit_summary_v2.json`*

---

## 1. Verdict

**Keep the simple exits (A: close of day 5; B & C: first close above the 5-day average)** — on real 1-minute OPRA option quotes (`2016–2025`, leave-one-year-out), all three intraday exit model families earned less money a year than the simple exits in **both** halves (`2016–2019` and `2020–2025`) and failed the 300-run shuffled-holding-time placebo test.

---

## 2. Step 0 Checks (All Passed)

**0.1 Part BE unchanged:** exact match (`A+B n=45: +45.8% -> +50.3%, winners 67% -> 38%, money/yr +11.50 -> +4.69 / +17.75 -> +15.12`; `C n=55: +10.1% -> +25.7%, winners 62% -> 49%, -10.65 -> -4.62 / +17.72 -> +22.66`).

**0.2 Real OPRA quote file (`235,459` rows, `599` days, `85` contracts) vs EOD Kaggle file:**
- Holding days (`490` contract-days with Kaggle bid > 0): signed median `-0.48%`, **median absolute `3.61%`** (PASS, `<= 5%`), 90th pct `14.49%`, worst `2021-09-27` (`$0.01` vs `$0.07`, `+600%`, near-expiry cheap call).
- Entry 15:59 ask vs price paid (`n=85`): signed median `0.00%`, median absolute `3.70%` (range `-10.2%` to `+15.1%`).

**0.3 Baseline exits on REAL 15:59 intraday bids (`2016–2025`, line to beat) & 0.4 Best intraday bid before baseline exit:**

| Group | Trades (`16–19` / `20–25`) | Baseline Win | Baseline Mean | Baseline Money/yr (`16–19` ; `20–25` ; All) | Best Bid Before Base (med / mean) | Hit `>=+50%` / Giveback Med |
|---|---:|---:|---:|---|---:|---:|
| **A+B (Primary)** | **39** (11 / 28) | **64.1%** | **+48.6%** | **+16.08 ; +16.43 ; +16.29** | +98.5% / +120.5% | 74% / +66.9 pp |
| A (Fear) | 18 (1 / 17) | 66.7% | +44.9% | +1.58 ; +11.13 ; +7.31 | +97.7% / +100.9% | 72% / +51.9 pp |
| B (Deep) | 21 (10 / 11) | 61.9% | +51.7% | +14.50 ; +5.29 ; +8.97 | +118.0% / +137.3% | 76% / +85.0 pp |
| C (Ordinary) | 46 (17 / 29) | 63.0% | +15.8% | -9.81 ; +16.79 ; +6.15 | +53.9% / +52.4% | 52% / +18.4 pp |

*(In A+B, `6/14` losing trades were up `>= +25%` intraday first. On the `2021-09-30` trade paid \$1.70, the real bid hit **\$3.32 (`+94.5%`)** on 1 Oct at `15:16 ET`, then closed baseline day 3 at \$1.09 (`-36.7%`) — `+131.2 pp` given back.)*

---

## 3. Model Results — Primary Line `A+B` (`n = 39`, Real OPRA Quotes, LOYO `2016–2025`)

Every decision ran every 5 minutes (`38,740` valid checkpoints) and filled at the first real OPRA `bid > 0` strictly `>= T + 1` minute later.

| Family (`A+B`, `n=39`) | Winners | Mean / Trade | Money/yr `16–19` / `20–25` / All | 1-Min Late Fill (`all`) | Mins Held (Days) | Largest Drop 10% | Ex-2-Best Money/yr | Placebo (300 runs) | Verdict |
|---|---:|---:|---|---:|---|---:|---:|---:|---|
| **Baseline (simple)** | **64.1%** | **+48.6%** | **+16.08 / +16.43 / +16.29** | — | **1,445m (3.72d)** | **22.3%** | **+10.23** | — | **KEEP** |
| **F1: Optimal stopping** | 46.2% | +22.3% | -2.49 / +12.64 / +6.59 | +6.92 | 1,175m (3.64d) | 43.1% | +2.25 | 38.0% (114/300) | NOT CONFIRMED |
| **F2: Logistic classifier** | 43.6% | +20.1% | +3.80 / +7.83 / +6.22 | +6.76 | 1,183m (3.74d) | 31.9% | +1.25 | 19.0% (57/300) | NOT CONFIRMED |
| **F3: Profit + giveback rule** | 66.7% | +37.3% | +11.25 / +14.33 / +13.10 | +12.91 | 904m (2.62d) | 20.9% | +9.24 | 76.3% (229/300) | NOT CONFIRMED |

*Single-trigger / C breakdowns (money/yr `16–19` / `20–25`, no verdict):*
- **A (`n=18`, base +1.58 / +11.13):** F1 +2.79 / +7.86 (win 56%); F2 +4.02 / +3.32 (win 39%); F3 +1.58 / +8.31 (win 67%).
- **B (`n=21`, base +14.50 / +5.29):** F1 -5.28 / +4.78 (win 38%); F2 -0.21 / +4.51 (win 48%); F3 +9.67 / +6.02 (win 67%).
- **C (`n=46`, base -9.81 / +16.79):** F1 -3.40 / +12.58 (win 52%); F2 -10.04 / +15.62 (win 37%); F3 -9.81 / +16.56 (win 63%).

---

## 4. What Each Model Learned (in Plain Words)

- **F1 (Optimal stopping, ridge):** Exited intraday on `85%` of trades (`18/33` in the morning `09:30–11:00 ET`, median exit `11:06 ET`; `10` on day 1, `20` on days 3–5, `6` on days 6+). Top 3 inputs: current call profit (`+0.104`), SPY vs entry (`+0.006`), SPY vs 5-day average (`-0.009`) — profit dominated the intraday inputs 12-to-1. On the **1 Oct 2021** trade, it held too long and sold day 4 at `10:06 ET` for \$0.33 (`-81.4%`).
- **F2 (Logistic "bounce is over"):** Exited intraday on `87%` of trades (`23/34` in `09:30–11:00 ET`, median `10:06 ET`, mostly day 2–5). Top 3 inputs: call giveback from peak (`+0.455`), SPY giveback from peak (`+0.293`), SPY vs 5-day average (`+0.278`). Selling into morning pullbacks dropped winners to `44%` and beat only `19%` of shuffled-holding-time placebos. On **1 Oct 2021**, it sold day 2 at `09:36 ET` for \$1.78 (`+3.9%`).
- **F3 (Intraday profit-lock on SPY giveback):** In 8/10 folds training picked "sell intraday when call is up `>= +60%` and SPY gives back `>= 0.2%–0.4%` from its peak" (in 2021–22 folds: `+40%` and `0.2%`). It exited early on `54%` of A+B trades (`9` morning, `5` midday, `7` afternoon; holding time fell `37%` from `1,445` to `904` minutes).
  - **On 1 Oct 2021, F3 worked cleanly:** sold day 1 at `15:31 ET` for **\$2.66 (`+55.6%`)** vs baseline's day 3 \$1.09 (`-36.7%`) — saving `+92.4 pp`!
  - **Why it still lost money overall (`+13.10` vs `+16.29`, placebo `76.3%`):** locking in `+40%–60%` intraday saved reversals like 1 Oct 2021, `2020-06-12` (`+100%` vs `+21%`), and `2024-12-19` (`+119%` vs `+49%`), **but cut short the giant multi-day call rallies that pay for the losers** — e.g. `2020-03-23` (`+65%` vs `+296%`, `-231 pp`), `2019-10-02` (`+107%` vs `+295%`, `-189 pp`), and `2021-07-19` (`+233%` vs `+414%`, `-181 pp`). Filling 1 minute later changed returns by less than `0.2%/yr`, confirming this is structural convexity, not execution lag.

---

## 5. What Could Not Be Checked and Why

- **Years before 2016 and 2026:** 1-minute OPRA quotes cover the 85 trades entered `2016–2025` (`39` in A+B). With only 11 A+B trades in `2016–2019`, statistical power is inherently tight.
- **Sub-minute / live order-book depth and partial fills:** Quotes are 1-minute top-of-book OPRA bids (`09:31–15:59 ET`); exact 16:00 closing-bell auction prints and market impact for larger contract counts are not in the file.
- **Intraday partial scaling (selling half on a spike, holding half for the runner):** Not part of the three pre-registered full-exit families; kept out per §4.8 so nothing is rescued after seeing results.

*Historical research diagnostics only — not proven future results and not financial advice.*
