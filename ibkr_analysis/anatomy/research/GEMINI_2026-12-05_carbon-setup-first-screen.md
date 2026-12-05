### 1. Overall View of the New Plan

Moving from "score every minute with a fixed hold" to "rare setups with a trade plan" is the right design change `(b) practitioner convention`. Scoring every minute mixes 5% signal with 95% noise `(c) your inference`. Fixed 60-minute holds also bleed time value because SPY options are priced 11% above the realized move `(a) measured`, `(c) your inference`.

However, the blueprint as written fails to test the owner's stated edge in two major ways `(c) your inference`:

*   **Biggest conceptual weakness — It misses the open and the quick re-entry:** The owner's record says his edge is the first 5 minutes (09:30–09:35) and a quick re-entry after a failed call `(a) measured`. Your trigger needs two sequential 5-minute candles: a touch-and-wick candle (Reading 3), followed by a momentum candle (Reading 4) `(c) your inference`. Today's first two 5-minute candles do not finish until **09:40**, putting your earliest buy at **09:41** `(c) your inference`. Opening-range touches cannot trigger until **09:55** `(c) your inference`. Likewise, requiring a brand-new two-bar 5-minute setup within 15 minutes of a stop takes at least 10 minutes and will almost never fire `(c) your inference`.
*   **Biggest mechanical weakness — Broken strike math (1% ITM vs. +5% pass bar):** At SPY $500, a 1% in-the-money (ITM) option is $5 ITM `(c) your inference`. For a same-day (0DTE) option, $5 ITM carries ~0.85 delta and costs roughly **$5.10 to $5.30** `(b) practitioner convention`. Making +5% net after a 3-cent cost on a $5.20 option requires **$0.29 of option gain**, or **+34 cents of average SPY profit per trade across winners and losers combined** `(c) your inference`. Earlier scorecards only found +12 cents of SPY edge `(a) measured`. This strike choice will cause a false failure even if the directional read works `(c) your inference`.

---

### 2. Scorecard S4 vs. Setup-First vs. Learned Models (Order and Why)

**Drop Scorecard S4 completely** `(c) your inference`. Do not build it, and do not let it feed the setup test `(c) your inference`.

**Why S4 is the wrong step:**
1. It repeats the failed method: scoring every 5-minute bar with a fixed 60-minute SPY move `(c) your inference`.
2. Earlier scorecards showed that 5-minute vote sums stall at +12 cents on two votes and do not grow with more agreement `(a) measured`. Requiring means to rise monotonically with vote count will likely fail S4's gate and block the setup test `(c) your inference`.
3. S4 double-counts signals: vote `WM` is built directly out of `N`, `L`, and `M`, giving three votes to one event `(c) your inference`.
4. Vote `A` only exists in 2023–2025, which breaks vote-sum comparisons across your 2018–2023 build period `(c) your inference`.
5. Using S4 (built on 2022–2023) to pick rules for the setup test (run on 2022–2025) leaks two years of outcomes into your setup rules `(b) practitioner convention`.

**Why learned models should wait:**
A setup filter will only yield 150 to 400 trades over four years `(c) your inference`. Training a tree or exit model on ~200 noisy option trades will overfit `(b) practitioner convention`. Earlier level models only hit 0.54–0.62 AUC and scored nearly the same on fake levels `(a) measured`.

**The right order:**
1. **Owner-log metadata check (no market P&L touched):** Check his median strike distance, exact entry minute, hold time, and re-entry delay so your plan matches his real trades `(c) your inference`.
2. **Setup-first plan test (fixed rules, split into 2022–2023 design and 2024–2025 validation):** Test clean rules on real option prices first `(b) practitioner convention`.
3. **Simple learned filter (only if Step 2 shows raw edge and 300+ setups):** Fit a heavily regularized logistic filter (2–3 weights max) on 2022–2023 only after fixed rules beat random entries `(b) practitioner convention`, `(c) your inference`.

---

### 3. Concrete Refinements and Enhancements

*   **Setup definition:**
    *   *Pin exact bar indices:* Reading 3 says "in the last 15 minutes" while Reading 4 says "the candle after the touch" `(c) your inference`. Fix this to: bar `t-1` touches the level and closes with >=40% wick; bar `t` closes in the trade direction with >=50% body `(c) your inference`.
    *   *Fix the trend-vs-level collision:* When SPY drops to a prior-day or weekly low, the 1-hour trend (`tr_h1`) is usually down and the 5-minute 20 EMA is far overhead `(c) your inference`. Requiring 2 of (Trend, HTF Wick, EMA) will block almost every bounce at multi-day lows `(c) your inference`. Change confluence to: **at least 1 of (Trend + EMA pullback) OR (HTF rejection wick > 70th trailing percentile)** `(c) your inference`.
*   **The open (09:30–09:45) and spreads:**
    *   *Use 1-minute bars for 09:30–09:40:* Allow the same touch-wick (`t-1`) + momentum (`t`) pattern on **1-minute candles** between 09:31 and 09:40 (earliest entry 09:32), then switch to 5-minute candles from 09:40 to 14:30 `(c) your inference`.
    *   *Charge realistic open costs:* Option spreads in the first 15 minutes are 2x to 3x wider than mid-day `(b) practitioner convention`. Use real NBBO bid/ask quotes if available `(b) practitioner convention`. If using trade prices, deduct **6 cents** round-trip before 09:45 and **3 cents** after 09:45 `(c) your inference`.
*   **Plan exits (stop, target, time stop, re-entry):**
    *   *Stop:* Waiting for a 1-minute close beyond the wick plus a 1-minute fill lag invites huge slippage on fast breaks `(c) your inference`. Exit immediately when SPY trades **3 cents beyond the wick tip**, and clamp initial stop risk between **$0.25 and $1.50 of SPY** `(b) practitioner convention`, `(c) your inference`.
    *   *Target & Time stop:* The option-money tree picked **5-minute holds 96% of the time** `(a) measured`, and options overprice moves by 11% `(a) measured`. A 60-minute hold bleeds too much theta `(b) practitioner convention`. Cut the time stop to **15 or 20 minutes**, keeping the 1.5x SPY target `(c) your inference`.
    *   *Re-entry:* Replace "new full setup within 15m" with a stop-hunt rule: if stopped out, and within **10 minutes** a **1-minute candle** closes back inside the original level with >=50% body, re-enter once with stop at the new wick extreme `(c) your inference`.
*   **Option choice:**
    *   *Switch from 1% ITM to ATM / ~0.2% ITM (0.50–0.55 delta, nearest strike or 1 strike ITM):* ATM SPY 0DTE options cost ~$1.20 to $2.00 and have 1-to-2 cent spreads `(b) practitioner convention`. Deep 1% ITM options ($5 ITM) have 5-to-10 cent spreads `(b) practitioner convention` and bloat the denominator `(c) your inference`.
    *   *Fix 2022 expiries:* Daily Tue/Thu SPY options did not exist until **mid-November 2022** `(b) practitioner convention`. Explicitly buy **1DTE** on Tuesdays and Thursdays before 16 Nov 2022, and buy 1DTE after **14:00** across all years `(b) practitioner convention`, `(c) your inference`.
*   **Controls:**
    *   *Boost Placebo draws from 5 to 500:* Five random draws have huge luck variance; 500 draws makes the baseline exact `(b) practitioner convention`.
    *   *Add a Fake-Level control:* Earlier models scored the same on fake levels `(a) measured`. Shift every level by +$2.30 (away from $5 numbers and real highs/lows) and run the exact same plan `(c) your inference`. This tests if levels add anything beyond wick + momentum `(c) your inference`.
    *   *Keep Trigger-only and Fixed-Hold (test both 15m and 60m fixed holds)* `(c) your inference`.
*   **Pass rules:**
    *   With 0.50–0.55 delta options, **+5% of premium** after 3c/6c costs and **+5 points over 500-draw placebo** is realistic (~15–18 cents SPY edge) `(c) your inference`.
    *   Also report **fixed-dollar-risk P&L** (e.g., risking 2% of $5,000 = $100 per stop) `(b) practitioner convention`. Raw % premium return weights a cheap $0.70 afternoon option 3x more than a $2.10 morning option `(c) your inference`, and bet size is the owner's known leak `(a) measured`.

---

### 4. What Makes the Test Unfair vs. Too Kind

**Unfair to the idea (Too Strict — False Fail Risk):**
1. **1% ITM denominator trap:** Demanding +5% on a ~$5.20 option requires ~34 cents of average SPY gain `(c) your inference`.
2. **1-minute entry lag:** Buying "the minute after the signal candle closes" (e.g., 09:41:00 instead of 09:40:02) misses the initial momentum burst `(c) your inference`.
3. **Missing 09:30–09:40:** Five-minute two-bar triggers blind the test during the owner's best window `(a) measured`, `(c) your inference`.
4. **60-minute hold:** Bleeds 0DTE theta and opening implied-volatility crush on stalled trades `(b) practitioner convention`.

**Too kind to the idea (Too Optimistic — Leakage / False Pass Risk):**
1. **Feature-peeking on 2022–2025:** You chose `tr_h1`, `tr_w`, `rj_w`, `rj_h4`, and round numbers *because* they were top tree inputs or near-misses on 2022–2025 `(a) measured`, `(c) your inference`.
2. **Full-sample percentile look-ahead:** Computing the 70th percentile of `rj_w` and `rj_h4` across all four years leaks future volatility `(b) practitioner convention`. Use a strictly trailing 252-day window `(b) practitioner convention`.
3. **Stale option trade prices & flat 3c cost:** Option trade prints can lag SPY by seconds or sit at the mid-price `(b) practitioner convention`. Using trade prints with 3c cost at 09:35 or on 1% ITM strikes understates real slippage `(b) practitioner convention`, `(c) your inference`.
4. **Same-minute stop look-ahead:** Triggering a SPY stop on a 1-minute bar and filling the option using an earlier trade inside that same minute creates look-ahead `(b) practitioner convention`. Fill strictly *after* the trigger second `(b) practitioner convention`.
5. **Only 5 placebo draws:** Easy to beat by luck if the 5 draws land on bad days `(c) your inference`.

---

### 5. Step-by-Step Guideline (12 Steps)

1. **Lock the Vault:** Seal Calendar 2021 and 20 Nov 2025 – Dec 2026 untouched `(b) practitioner convention`. Split your working window into **Design (Jan 2022 – Dec 2023)** and **Validation (Jan 2024 – 19 Nov 2025)** `(b) practitioner convention`.
2. **Audit Owner Metadata Only:** From his local IBKR log, read *only* entry clock times, strike % distance, hold minutes, and re-entry gap—do not inspect SPY chart setups `(c) your inference`. Set strike delta (~0.50–0.55) and time stop (15–20m) to match his real habits `(c) your inference`.
3. **Freeze Exact Math (Skip S4):** Code exact bar indices (1m bars for 09:31–09:40; 5m bars for 09:40–14:30), 252-day trailing wick percentiles, and 1DTE fallback on Tue/Thu pre-Nov 2022 `(c) your inference`.
4. **Run Bug & Look-Ahead Checks:** Run your price-spoiler test (corrupt prices after minute `T`; verify identical trades before `T`), shuffled-day test, and timestamp check ensuring option fills occur strictly after SPY trigger timestamps `(b) practitioner convention`.
5. **Count-Only Dry Run on Design (2022–2023):** Check setup counts per reading without computing P&L `(c) your inference`. **Branch rule:** If 2-year setups are `< 75` (under 150 pace for 4 years), loosen the confluence clash *now* before seeing any returns `(c) your inference`.
6. **Run Design Split (2022–2023) Once:** Run Full Setup, Trigger-Only, Fake-Levels (+$2.30 shift), 500-draw Placebo, and Fixed 15m/60m Holds `(c) your inference`.
7. **Design Gate & Stop Rules:**
    *   *Pass to Step 9:* Full Setup nets `> +2%` after costs and beats Placebo by `>= +4 points` and Fake-Levels by `>= +2 points` `(c) your inference`.
    *   *Simplify:* If Trigger-Only or Fake-Levels matches Full Setup (within 1 point) and beats Placebo by `>= +4 points`, drop the levels/HTF filters and take pure wick + momentum + plan to Step 9 `(c) your inference`.
    *   *Stop candle-long-option branch:* If all variants lose money after costs and fail to beat Placebo by `+3 points` (even in 09:30–09:45), **stop**—do not tune parameters; go to Step 8 `(c) your inference`.
8. **Fallback Pivot (Only if Step 7 Fails):** Because options are 11% overpriced `(a) measured`, test two alternatives on 2022–2023: (a) **tight vertical spreads** (buying ATM, selling 2–3 strikes OTM to cut theta/IV bleed) on the exact same setup, or (b) **pure 1-minute opening-range failed-breakout re-entries (09:30–09:45 only)** `(b) practitioner convention`, `(c) your inference`. If both fail on 2022–2023, stop alpha search and build a hard bet-size cap tool for the owner's discretionary trading `(c) your inference`.
9. **Run Validation Split (Jan 2024 – 19 Nov 2025) Once:** Freeze all code from Step 7 `(b) practitioner convention`. Check full 2022–2025 pass rules (+5% at 3c/6c, >0% at 5c, 5% block-bootstrap lower bound >0, 150+ trades, positive in 3/4 years, +5 points over 500-draw placebo) `(c) your inference`. **Stop rule:** If 2024–2025 alone is `<= 0%` net, stop—2022–2023 was selection bias `(b) practitioner convention`.
10. **Size-Leak Simulation:** Apply a fixed-risk rule (max $100 loss at stop per trade on $5,000; max 2 trades/day) to both the model and the owner's local IBKR log `(b) practitioner convention`, `(c) your inference`.
11. **One-Shot Vault Run (20 Nov 2025 – Dec 2026):** Unlock the untouched daily-0DTE vault and run once `(b) practitioner convention`. Report 2021 separately since 2021 lacked Tue/Thu 0DTE options `(c) your inference`.
12. **Micro-Live Slippage Check:** If Step 11 passes (>0% net and beats placebo), trade 1 contract live for 25 setups to verify real fill slippage before deploying the full $5,000 account `(b) practitioner convention`.