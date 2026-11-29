# Stop-Loss & Profit-Taking Playbook: SPX 0DTE Intraday & Dip-Buy Calls v2.0

*Research only — not financial advice. Pre-registered before running: [PREREG_2026-11-27_ag-stops-and-profit-taking_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-11-27_ag-stops-and-profit-taking_v1.md). Any candidate rule is for forward paper only.*

## Verdict (Two Sentences)
For **Dip-buy calls v2.0**, **0 of 6 stop or half-sale rules beat the baseline**: every hard stop (`S50`, `S70`, `SL`) lost money in both halves (`-2.8%` to `-11.7%/yr` on `A+B`), and minute-level half-sales (`H50`) chopped the huge winners (`+181%` to `+414%`) and lost `-2.9%/yr`, so **position size (`15% / 10% / 5%`) is your stop** and the normal time/SMA exits stay. For **SPX 0DTE intraday** (once an entry edge exists), **tight stops/targets (`E1`/`E2`: `+8%/-11%`) destroy even a 65% hit rate (`-1.3%` to `-1.5%`/trade)**, while a **60-minute time cap with a wide `-50%` stop (`S50+T60`) or `+100% / -50% / 60m` (`P100+S50+T60`)** kept the most edge consistently across both halves (`Spearman rho = 0.979`) and replicated cleanly on 2024–2025 SPXW quotes.

---

## Part 1: Broker & Exchange Execution Facts

- **IBKR US options stop types & triggers:** Supports Stop, Stop-Limit, Trailing Stop, Bracket, and OCO/OCA — **broker-simulated**, NOT resting at the exchange (`SOURCE`: [IBKR Stop](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=stopModal), [Stop-Limit](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=stopLimitModal), [Trailing](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=trailingModal), [Bracket](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=bracketModal), [OCA](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=oneCancelsAllModal)). Default US option trigger is **Double Bid/Ask** (two consecutive *Ask* ticks `<=` stop trigger a sell stop — not Bid or Last; changeable in TWS presets; `SOURCE`: IBKR Trigger Method docs via search, direct guide URL `UNVERIFIED` after redirect).
- **IBKR outside RTH:** Plain **Market and Stop-Market orders are blocked outside RTH** (including Cboe Global Trading Hours `20:15–09:15 ET`); only Limit / Stop-Limit work outside RTH (`SOURCE`: [IBKR Order Types](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=stopLimitModal)).
- **moomoo US options & SPX:** Equity/ETF options support Stop, Stop-Limit, Trailing, OCO, and Bracket; **US index options (SPX/SPXW) do NOT support attached Bracket orders** — you must place standalone OCO/Stop-Limit after filling (`SOURCE`: [moomoo Support](https://www.moomoo.com/us/support/topic4_355)). Exact default quote feed (Bid vs Last) on every moomoo region/app version: `UNVERIFIED` — check ticket before sending.
- **Stop-market risk in wide 0DTE quotes:** Once triggered, a stop-market sells at whatever bid exists; Cboe's Wide Market Protection pauses extreme drill-throughs during RTH (disabled in the final 30s), but wide/fast 0DTE quotes still cause heavy slippage (`SOURCE`: [Cboe SPXW Specs](https://www.cboe.com/tradable_products/sp_500/spx_weekly_options/specifications/)).
- **SPXW (0DTE) settlement:** Expiring SPXW stops trading at **4:00 PM ET** (1:00 PM half-days), is **European-style** (no early assignment), and **PM cash-settled automatically** to the 4:00 PM S&P 500 close (`SOURCE`: [Cboe SPXW Specs](https://www.cboe.com/tradable_products/sp_500/spx_weekly_options/specifications/)).
- **SPY expiry auto-exercise danger (no margin):** OCC Rule 805 auto-exercises any equity/ETF option **`$0.01+` ITM** at expiry (`SOURCE`: OCC Rule 805 / `theocc.com`). One SPY call requires **`~$60,000–$72,000` cash** for 100 shares. Without cash/margin, **IBKR auto-liquidates expiring SPY options at market on expiry afternoon (~14:00–15:00 ET)** (`SOURCE`: [IBKR Delivery & Exercise](https://www.interactivebrokers.com/en/trading/delivery-exercise-actions.php)); **moomoo also forcibly liquidates underfunded expiring options** (`SOURCE`: [moomoo Support](https://www.moomoo.com/us/support); exact minute cutoff for AU/US accounts: `UNVERIFIED`).
- **Overnight gaps on Dip-Buy v2.0 (85 trades, `2016–2025`):** Stops do NOT protect overnight. On Night 1 (`entry close -> day-1 open`), SPY gapped as bad as **`-3.23%`** (`A+B` 10th percentile `-1.86%`; `C` worst `-1.21%`), dropping day-1 opening call bids up to **`-68.7%`** (`A+B` 10th pct `-51.5%`). Worst overnight SPY gap during any hold was **`-10.98%`** (Mar 2020 `A` trade).

---

## Part 2: Dip-Buy Calls v2.0 — Minute Stops & Half-Sales (`ag_stops_dipbuy_v1.py`)

Step 0 reproduced `ag_exit_trades_v2.csv` **100% identically** across all `85` trades (`A+B`: `+16.08%/yr` 2016–19, `+16.43%/yr` 2020–25, `+16.29%/yr` all 10y, MaxDD10 `22.3%`; `C`: `-9.81%/yr`, `+16.79%/yr`, `+6.15%/yr`, MaxDD10 `36.9%`). Testing 6 arms adds multiple-testing risk — and **0 of 6 passed `CONFIRMED` (`>0` in both halves AND 90% CI `>0`)**.

| Group | Arm | Trig (Better/Worse) | `Δ` 16–19 | `Δ` 20–25 | `Δ` All 10y | 90% Boot CI | Ex-Top-2 (`Δ`) | Worst Trade | MaxDD10 | Stopped (Recovered >0) | Verdict |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| **A+B** *(39)* | `BASE` | — | `+16.08%` | `+16.43%` | `+16.29%` | — | `+10.23%` | `-103.8%` | `22.3%` | — | Baseline |
| **A+B** | `S50` | 21 (6/15) | `-10.41%` | `-10.66%` | `-10.56%` | `[-18.4, -3.8]` | `-0.33%` (`-10.6`) | `-65.9%` | `39.5%` | 21 (**9**) | **FAIL** |
| **A+B** | `S70` | 12 (5/6) | `-3.37%` | `-2.37%` | `-2.77%` | `[-6.8, +0.6]` | `+7.46%` (`-2.8`) | `-103.6%` | `22.3%` | 12 (**3**) | **FAIL** |
| **A+B** | `SL` | 24 (10/14) | `-11.05%` | `-12.05%` | `-11.65%` | `[-20.3, -3.8]` | `-1.42%` (`-11.7`) | `-87.1%` | `32.6%` | 24 (**13**) | **FAIL** |
| **A+B** | `H50` | 29 (14/15) | `-4.53%` | `-1.78%` | `-2.88%` | `[-7.3, +1.4]` | `+9.66%` (`-0.6`) | `-103.8%` | `15.3%` | — | **FAIL** |
| **A+B** | `H100` | 21 (9/12) | `+0.67%` | `-1.87%` | `-0.85%` | `[-4.5, +2.8]` | `+11.30%` (`+1.1`) | `-103.8%` | `22.3%` | — | **FAIL** |
| **A+B** | `H50+S70` | 35 (15/20) | `-7.38%` | `-3.79%` | `-5.23%` | `[-10.8, +0.1]` | `+7.32%` (`-2.9`) | `-77.6%` | `15.9%` | 12 (**3**) | **FAIL** |
| **C** *(46)* | `BASE` | — | `-9.81%` | `+16.79%` | `+6.15%` | — | `+3.68%` | `-100.9%` | `36.9%` | — | Baseline |
| **C** | `S50` | 21 (9/12) | `+0.14%` | `-6.27%` | `-3.70%` | `[-8.8, +1.3]` | `-0.02%` (`-3.7`) | `-73.1%` | `33.3%` | 21 (**6**) | **FAIL** |
| **C** | `S70` | 12 (9/3) | `+4.56%` | `-1.58%` | `+0.87%` | `[-1.2, +2.8]` | `+4.56%` (`+0.9`) | `-82.8%` | `28.4%` | 12 (**1**) | **FAIL** |
| **C** | `SL` | 26 (10/16) | `+3.73%` | `-6.80%` | `-2.58%` | `[-7.4, +2.0]` | `+1.10%` (`-2.6`) | `-82.8%` | `29.8%` | 26 (**9**) | **FAIL** |
| **C** | `H50` | 24 (9/15) | `+0.17%` | `-2.70%` | `-1.55%` | `[-2.9, -0.3]` | `+2.79%` (`-0.8`) | `-100.9%` | `35.8%` | — | **FAIL** |
| **C** | `H100` | 7 (3/4) | `+0.00%` | `+0.15%` | `+0.09%` | `[-0.5, +0.7]` | `+4.04%` (`+0.4`) | `-100.9%` | `36.9%` | — | **FAIL** |
| **C** | `H50+S70` | 36 (18/18) | `+4.72%` | `-4.28%` | `-0.68%` | `[-3.2, +1.7]` | `+3.67%` (`+0.1`) | `-82.8%` | `26.1%` | 12 (**1**) | **FAIL** |

*Why stops & half-sales fail here:* `S50` and `SL` stopped out `43%–54%` of winners before they bounced (e.g., `2019-10-02 B`: stopped at `-55%`/`-59%`, went on to `+295%`). `H50` cut drawdown (`22.3% -> 15.3%` on `A+B`) but shaved every giant winner (`+414% -> +235%`, `+296% -> +177%`), costing `-2.88%/yr` on `A+B` and `-1.55%/yr` on `C`.

---

## Part 3: Intraday 0DTE Exits on a Planted Edge (`ag_stops_intraday_v1.py`)

Simulated `4,946` random 0DTE SPY ATM entries across `249` days (Build `Nov 25–Apr 26` [123d] vs Check `May–Oct 26` [126d]; median entry spread `1.03%`, plus `$0.014` RT commission). Exit ranks held almost identically across halves (**Spearman `rho = 0.979`, `p < 0.0001`**).

| Exit | Build `50%` | Build `60%` | Build `EK60` | Check `50%` | Check `60%` | Check `65%` | Check `EK60` (90% CI) | Med `60%` | Win `60%` | 5th Pct | Worst Day |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| **`T60`** | `-3.86%` | `+3.54%` | **`+7.40%`** | `-6.03%` | `+1.01%` | `+4.54%` | **`+7.05%`** `[+6.5,+7.6]` | `-14.6%` | `40.9%` | `-80.0%` | `-32.4%` |
| **`S50+T60`** | `-3.26%` | `+3.71%` | **`+6.97%`** | `-6.02%` | `+0.60%` | `+3.91%` | **`+6.62%`** `[+6.1,+7.1]` | `-18.6%` | `39.4%` | **`-60.9%`** | `-41.2%` |
| **`P100+S50+T60`** | `-4.81%` | `+1.73%` | **`+6.54%`** | `-4.91%` | **`+1.70%`** | **`+5.00%`** | **`+6.60%`** `[+6.2,+7.0]` | `-16.6%` | `40.8%` | **`-60.8%`** | `-38.5%` |
| `TC` *(15:55)* | `-13.34%` | `-6.32%` | `+7.02%` | `-12.95%` | `-6.42%` | `-3.16%` | `+6.53%` `[+5.6,+7.6]` | `-47.4%` | `34.0%` | `-100.3%` | `-67.3%` |
| `T30` | `-3.31%` | `+2.36%` | `+5.67%` | `-4.69%` | `+0.80%` | `+3.54%` | `+5.49%` `[+5.2,+5.8]` | `-7.2%` | `42.4%` | `-63.2%` | `-31.6%` |
| `U+T30` | `-3.63%` | `+1.71%` | `+5.34%` | `-4.75%` | `+0.51%` | `+3.15%` | `+5.26%` `[+4.9,+5.6]` | `-9.1%` | `41.4%` | `-56.9%` | `-28.0%` |
| `G` *(+20/30% gb)* | `-4.45%` | `+0.75%` | `+5.20%` | `-4.17%` | `+1.07%` | `+3.68%` | `+5.23%` `[+4.9,+5.6]` | `+9.0%` | `61.3%` | `-77.2%` | `-30.5%` |
| `S35+T30` | `-3.73%` | `+1.29%` | `+5.02%` | `-4.24%` | `+0.76%` | `+3.25%` | `+5.00%` `[+4.7,+5.3]` | `-10.8%` | `40.6%` | `-47.0%` | `-27.2%` |
| `P50+S35+T30` | `-3.70%` | `+0.84%` | `+4.54%` | `-4.07%` | `+0.69%` | `+3.07%` | `+4.76%` `[+4.5,+5.0]` | `-9.1%` | `42.8%` | `-46.9%` | `-20.4%` |
| `T15` | `-2.77%` | `+0.96%` | `+3.74%` | `-2.95%` | `+0.51%` | `+2.24%` | `+3.46%` `[+3.2,+3.7]` | `-3.9%` | `45.2%` | `-48.2%` | `-25.0%` |
| **`E2`** *(+8/-11/15m)* | `-2.85%` | `-1.61%` | `1.23%` | `-3.15%` | **`-1.88%`** | **`-1.25%`** | `1.27%` `[+1.1,+1.4]` | `-2.5%` | `46.6%` | `-27.7%` | `-13.8%` |
| **`E1`** *(+8/-11/5m)* | `-3.05%` | `-2.06%` | `0.98%` | `-2.94%` | **`-1.97%`** | **`-1.48%`** | `0.97%` `[+0.9,+1.1]` | `-2.8%` | `44.1%` | `-26.1%` | `-14.9%` |

- **Per-horizon check (no horizon-matching trap):** Even when the planted edge lasts only `H = 10m`, `P100+S50+T60` (`+4.69%`), `T60` (`+4.43%`), and `S50+T60` (`+4.35%`) still beat `T15` (`+3.95%`), `E2` (`+1.91%`), and `E1` (`+1.44%`). At `H = 30m/45m/60m`, `T60`, `S50+T60`, and `P100+S50+T60` lead every other rule (`+6.9%` to `+8.9%`). Holding to `15:55` (`TC`) dies from end-of-day theta (`-12.95%` at 50%; still `-3.16%` at 65%!).
- **SPXW real-quote replication (`9,173` entries, `461` days `2024–2025`, strictly `|K - F_syn| <= 10` pts, median spread `1.79%`):**
  - `T60`: 2024 net `60% = +3.55%` (`EK60 +7.42%`) | 2025 `+2.82%` (`EK60 +7.22%`)
  - `S50+T60`: 2024 net `60% = +3.85%` (`EK60 +6.84%`) | 2025 `+2.62%` (`EK60 +6.60%`)
  - `TC`: 2024 `+0.92%` | 2025 **`-3.22%`** (theta cliff confirmed!)
  - `E1` / `E2`: negative in BOTH 2024 (`-1.26% / -1.21%`) and 2025 (`-1.02% / -0.67%`).

---

## Part 4A: Playbook — SPX Intraday 0DTE *(For Future Live Use Once an Entry Edge Exists)*

- **Max loss per trade (sizing IS the stop):** Spend **`2%–5%` of account** on premium per trade (`TESTED`: prior sizing work; `BOOK RULE`: McMillan 5th ed. pp. 407–410 — treat every bought option as a possible `100%` loss).
- **Stop-loss:** Wide **`-50%` on option bid** (`S50+T60` or `P100+S50+T60`) — cuts 5th-percentile loss from `-80%` to `-61%` while keeping `94%` of `T60`'s edge (`TESTED`: Check `EK60 +6.62%`, SPXW `+3.85%/+2.62%`). Never use tight `-11%` stops (`TESTED`: `E1`/`E2` lose even at 65% hit rate).
- **Take-profit:** Either **none inside 60m** (`S50+T60`) or **wide `+100%` limit** (`P100+S50+T60`, highest Check net return `+1.70%` at 60% / `+5.00%` at 65%; `TESTED`). Never cap winners at `+8%` (`TESTED`).
- **Time stop:** **Exit at 60 minutes** (30–60m max), and **flat by 15:55 ET** — never hold 0DTE to the 15:55 theta cliff (`TESTED`: `TC` loses `-3.2%` even at 65% hit rate; `BOOK RULE`: Passarelli pp. 85–86 — leave before final decay acceleration).
- **Daily / weekly loss limits:** Stop trading for the day at **`-6%` of account** (2–3 max-sized losers) and for the week at **`-12%`** (`OPERATIONAL CHOICE`: prevents tilt streaks on choppy days).
- **Order types:** Enter with **Limit near mid** (never Market; `BOOK RULE`: McMillan p. 24). Exit with **Limit** or **Stop-Limit** (with reasonable offset, or manual watchful limit on underlying alert; `BOOK RULE`: McMillan pp. 29, 97; `SOURCE`: [IBKR Stop-Limit](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=stopLimitModal)). On **moomoo**, remember **no attached Bracket on SPX** — place standalone OCO after fill (`SOURCE`: [moomoo Support](https://www.moomoo.com/us/support/topic4_355)). On **IBKR**, check trigger method (default is *Double Bid/Ask* on Ask, not Bid; `SOURCE`: IBKR). **Avoid Stop-Market** in wide/fast 0DTE quotes.
- **Operational edge cases:** *Partial fill:* keep unfilled remainder cancelled after 60s and scale OCO to filled qty only (`OPERATIONAL CHOICE`). *Gap open:* no intraday trade in first 15–30m (`OPERATIONAL CHOICE`). *Expiry:* SPXW stops at 4:00 PM ET and cash-settles automatically (`SOURCE`: [Cboe](https://www.cboe.com/tradable_products/sp_500/spx_weekly_options/specifications/)), but still close by `15:55 ET` to avoid final-minute spread spikes. *Wide/halted market:* skip entry if `(ask - bid)/mid > 10%`; if holding during a halt/wide spread, use Limit orders only (`OPERATIONAL CHOICE`).
- **Never list:** Never trade without a proven entry edge; never use `+8%/-11%` scalp exits; never use Stop-Market on wide 0DTE; never average down a losing 0DTE; never hold past `15:55 ET`.

---

## Part 4B: Playbook — Dip-Buy Calls v2.0 *(SPY Calls — On Forward Paper Since 20 Nov 2026)*

- **Max loss per trade (sizing IS the stop):** Spend **`15%` (Trigger A), `10%` (Trigger B), `5%` (Trigger C)** of account on premium (`TESTED`: v2.0 sizing; `BOOK RULE`: McMillan p. 86 — max `15%` in call buying).
- **Stop-loss:** **NONE.** Every tested minute stop (`S50`, `S70`, `SL`) lost `-2.8%` to `-11.7%/yr` on `A+B` and stopped out `43%–54%` of eventual winners (`TESTED`: Part 2). Gaps up to `-11%` overnight jump past any stop anyway (`TESTED`: Part 1 #4).
- **Take-profit:** **NONE (no intraday half-sale).** `H50` lost `-2.88%/yr` on `A+B` and `-1.55%/yr` on `C` because the book lives on `+180%` to `+414%` winners (`TESTED`: Part 2; `BOOK RULE`: Augen p. 126 — no evidence half-sales help; Passarelli pp. 77–81 — OTM calls need full tail winners).
- **Time / rule exit:** Keep exact v2.0 baseline exits — **Trigger A:** sell at Day 5 close; **Triggers B & C:** sell at first daily close `> 5-SMA` (max Day 10 close) (`TESTED`: v2.0 baseline `+16.29%/yr` on `A+B`).
- **Order types:** Buy and sell with **Limit orders near mid** during the last 10–15 minutes of RTH (avoid opening-minute and Market orders; `BOOK RULE`: McMillan pp. 23–24). Do not attach option Stop-Market orders.
- **Operational edge cases:** *Gap open against you:* do nothing at the open — dip-buy calls frequently gap down (`-3.2%` SPY / `-69%` call) and still finish profitable (`TESTED`: Part 1 #4 & Part 2). *Expiry-day position (CRITICAL):* **Sell every SPY call by 15:45 ET the day BEFORE expiry** (or by 12:00 ET expiry day at absolute latest) — never hold into expiry afternoon where `$0.01` ITM triggers `$60,000+` OCC auto-exercise or broker forced market liquidation (`SOURCE`: [IBKR Delivery](https://www.interactivebrokers.com/en/trading/delivery-exercise-actions.php), OCC Rule 805; `BOOK RULE`: McMillan pp. 18, 97). *Partial fill / wide market:* walk Limit by `$0.01–$0.02` toward bid/ask; never chase wide spreads (`OPERATIONAL CHOICE`).
- **Never list:** Never add a `-50%` or dip-low stop; never sell half on a `+50%` spike; never hold a SPY call into expiry afternoon in a no-margin account; never average down or exceed `15% / 10% / 5%` sizing.

---

## What Could Not Be Checked
- Exact auto-liquidation cutoff minute on **moomoo** for AU vs US cash accounts (`UNVERIFIED` publicly — verify in-app before holding any SPY option into expiry week).
- Live fill slippage of broker-simulated stop-market orders during a real flash crash or exchange halt (quote data captures 1-minute snapshots, not millisecond queue depletion).
- Intraday 0DTE exits on a *real* profitable intraday entry signal (none exists yet; Part 3 tests exit efficiency on a planted edge only).
