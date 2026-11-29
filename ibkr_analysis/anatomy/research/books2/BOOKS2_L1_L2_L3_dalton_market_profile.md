# Round 2 Literature Extraction — Top-Down Layers 1, 2 & 3: Market Direction, Structural Profile Locations & Auction Participation (12 Methods: `1B.1–1B.4`, `2B.1–2B.4`, `3B.1–3B.4`)

**Source Extracted (Top-Down Market Profile & Auction Market Theory Reference):**
- **Book #12:** James F. Dalton, Eric T. Jones & Robert B. Dalton — *Mind Over Markets: Power Trading with Market Generated Information, Updated Edition* (2nd Ed., John Wiley & Sons, 2013, ISBN 978-1-118-53173-0, `350` book pp. / `370` PDF pp.).

**Architectural Mandate (Strict Top-Down Sequence `L1 → L2 → L3 → L4 → L5 → L8`):**
A human trader and a causal intraday/daily engine must evaluate **conditions before strategies**:
1. **Layer 1 (`1B.1–1B.4` — Market Direction, Regime, Day Type & Conviction):** Is the market in a multi-day **One-Timeframe (`1-TF`) Trend** or a **Two-Timeframe (`2-TF`) Bracket** (`70%–80%` of sessions)? What is the **Attempted Direction** (`Up`, `Down`, `Neutral`) and **Directional Performance** (`Table 4.1` 30-row Volume $\times$ Value-Area Placement matrix)? Where did today open relative to yesterday's Value Area and Range (`3 × 2` balance matrix), and what is the first-hour **Opening Conviction Type** (`Open-Drive`, `Open-Test-Drive`, `Open-Rejection-Reverse`, `Open-Auction In/Out of Range`)?
2. **Layer 2 (`2B.1–2B.4` — Structural Reference Locations):** Where are the causal price boundaries—**POC (`Fairest Price`)**, **70% Value Area (`[VAL, VAH]`)**, **Single-Print Buying/Selling Tails (`>= 2` TPOs)** vs **Poor/Unsecured Highs & Lows (`0–1` TPO)**, **High-Volume Areas (`HVA`) vs Low-Volume Areas (`LVA`)**, **Intraday Ledges**, **Late-Day Spikes**, and **Day-Timeframe Mechanical Anchors (`Open`, `Halfback`, `Unched/Settle`, `ONH/ONL`) vs OTF Visual Destinations (`Bracket H/L`, `Unfilled RTH Gaps`, `200-DMA`)**?
3. **Layer 3 (`3B.1–3B.4` — Participation, Tempo, Time Acceptance, TPO Imbalance & Overnight Inventory):** Is time validating or exhausting the move (`Price × Time = Value`)? Is the body-of-profile **TPO Count Imbalance (`Selling TPOs Above POC / Buying TPOs Below POC`)** warning that day-timeframe traders are **"selling short-in-the-hole"** or **"buying long-at-the-top"**? What is the running **Rotation Factor (`RF`)**, and is **Overnight Inventory (`Net Long / Net Short / Neutral` vs Prior Settle)** primed for an opening liquidation adjustment or a non-adjustment breakout?

Only **after** Layers 1, 2, and 3 classify the session state do Layer 4 setups (`4B.50–4B.53`), Layer 5 stand-aside/trade-location/risk rules (`5B.34–5B.36`), and Layer 8 structural invalidation exits (`8B.24–8B.25`) execute.

---

## Part I — Layer 1: Market Direction, Regime, Day-Type & Opening-Conviction Classifiers (`1B.1–1B.4`)

### Method 1B.1 — Dalton Six Day-Timeframe Structural Archetypes, Ascending Directional Conviction Continuum & `P`/`b` Short-Covering / Long-Liquidation Profiles

```
Layer:
  1 (Market Direction, Intraday Regime & Structural Day-Type Classification)

Method name:
  Dalton Six Day-Timeframe Structural Archetypes (Nontrend, Normal, Neutral-Center, Normal Variation, Neutral-Extreme, Double-Distribution Trend & Standard Trend Day) + P-Shape Short-Covering & b-Shape Long-Liquidation Profiles

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 2 ("Novice"), pp. 11–31 (pdf pp. 31–51), Figures 2.2–2.10; Ch. 4 ("Competent"), pp. 122–129 (pdf pp. 142–149), Figures 4.35–4.38, and pp. 214–225 (pdf pp. 234–245), Figures 4.93–4.95.

What it claims to identify or do:
  Classifies every trading session by the degree of Other Timeframe (OTF) directional control relative to the Initial Balance (IB = first two 30-minute RTH periods A+B, 09:30–10:30 ET). Orders the six core Day Types along a continuous Directional Conviction spectrum (Figure 2.10, p. 30 / pdf p. 50) from lowest conviction (Nontrend Day, 100% Day-Timeframe control) to highest conviction (Standard Trend Day, 100% One-Timeframe OTF control), while distinguishing genuine new-initiative Trend / Normal-Variation days from counter-trend "old business" P-shape short-covering rallies and b-shape long-liquidation breaks (pp. 123–129).

Exact rule:
  Let RTH (09:30–16:00 ET for SPY, 13 thirty-minute TPO periods k in {A, B, C, D, E, F, G, H, I, J, K, L, M}) have 30-minute highs H_k and lows L_k:
  1. Initial Balance (IB, p. 12 / pdf p. 32):
     - IB_High = max(H_A, H_B), IB_Low = min(L_A, L_B), IB_Width = IB_High - IB_Low.
     - (Author notes p. 12: "roughly the first hour... slightly longer in the S&P.")
     - Buyer Range Extension (RE_up) = max(0, max_{k >= C}(H_k) - IB_High).
     - Seller Range Extension (RE_dn) = max(0, IB_Low - min_{k >= C}(L_k)).
     - Session Range R_t = High_t - Low_t; IB_Share = IB_Width / R_t.
     - Relative IB Width: compare IB_Width against trailing 20-day median IB_Width (IB_Rel = IB_Width / Median20(IB_Width)).
  2. Six Structural Day Types Ordered by Ascending Directional Conviction (Figure 2.10, p. 30 / pdf p. 50):
     a. Nontrend Day (p. 27, Fig. 2.8; p. 266, Fig. 4.116) — Lowest Conviction:
        - Narrow IB (IB_Rel <= 0.65), zero range extension (RE_up == 0 and RE_dn == 0, or R_t <= 0.60 * ATR_20), low volume, 100% Two-Timeframe (2-TF) local rotation inside A+B range (often pre-news or pre-holiday).
     b. Normal Day (pp. 19–21, Fig. 2.4) — Low Directional Conviction / Balanced:
        - Wide IB established by swift early OTF entry in A+B (IB_Share >= 0.80–0.85, IB_Rel >= 1.15), capped by opposing buying and selling tails, with minimal or zero subsequent range extension (RE_up + RE_dn <= 0.20 * IB_Width); 2-TF rotation between IB_High and IB_Low for the remainder of the session.
     c. Neutral-Center Day (pp. 27–29, Fig. 2.9 left) — Balanced Dual-OTF Conflict:
        - Moderate IB followed by BOTH Buyer and Seller Range Extensions on opposite sides of the IB (RE_up > 0 AND RE_dn > 0), with the session close returning near the middle third of the day's range:
          0.30 <= (Close_t - Low_t) / R_t <= 0.70.
     d. Normal Variation of a Normal Day (pp. 21–23, Fig. 2.5) — Moderate Directional Conviction:
        - Moderate IB (smaller than Normal Day), followed by range extension on ONE side only (typically beginning in C, D, or E period) that shifts value comfortably in the extension direction (`1.25 <= R_t / IB_Width <= 2.0`), after which 2-TF balance resumes for the afternoon.
     e. Neutral-Extreme Day (pp. 28–31, 241–244, Fig. 2.9 right) — High Late-Session Directional Conviction:
        - Dual-sided range extension (RE_up > 0 AND RE_dn > 0), but the second extending side wins the intraday OTF battle and closes on the day's upper or lower extreme:
          (Close_t - Low_t) / R_t >= 0.85 (Bullish Neutral-Extreme) or <= 0.15 (Bearish Neutral-Extreme).
     f. Double-Distribution Trend Day (pp. 25–27, Fig. 2.7) — High Breakout Conviction:
        - Narrow IB (IB_Rel <= 0.75) and quiet morning balance across multiple periods, followed by an aggressive mid-session OTF breakout that forms a SECOND multi-TPO value distribution separated from the morning distribution by a belt of single-print TPOs (>= 1 period single-print stem, Mid_Single_Prints > 0).
        - Invalidation rule (p. 26): if a later period rotates back into the mid-profile single-print stem and forms double TPO prints, the single-print support/resistance and second-distribution trend structure are broken.
     g. Standard Trend Day (pp. 23–25, Fig. 2.6) — Maximum Directional Conviction:
        - OTF controls the auction from opening bell to close (often starting with an Open-Drive where the open forms the day's extreme); One-Timeframing (1-TF) persists across periods (`L_k >= L_{k-1}` in uptrend or `H_k <= H_{k-1}` in downtrend); profile is elongated and thin (maximum horizontal width typically <= 4–5 TPOs at any single price level, p. 25), and closes near the directional extreme (`>= 0.85` or `<= 0.15` of R_t).
  3. Counter-Trend Liquidation Archetypes — P-Shape Short Covering & b-Shape Long Liquidation (Ch. 4, pp. 123–129, Figs. 4.35–4.38; pp. 214–225, Figs. 4.93–4.95):
     - P-Shape Short-Covering Rally (Figs. 4.35–4.37): Occurs after a sustained downtrend; opens or gaps up with an aggressive early A/B/C buying drive (forced short covering, "old business"), then stalls near the morning high (`each successive 30m high <= prior high`, Fig. 4.37) and rotates horizontally in the upper half of the range, creating a narrow lower stem and fat upper belly ("P"). Without new OTF initiative buying to extend highs on rising volume, the market either drops back to fill in the lower half of the profile or forms a flat bottom Ledge.
     - b-Shape Long-Liquidation Break (Fig. 4.38, pp. 128–129, 214–225): Mirror image after an uptrend or poor lows; sharp early selling drive stalls near the low (`each successive 30m low >= prior low`) and builds a fat lower belly ("b") below a thin upper stem as mechanical stop-loss selling exhausts and responsive buyers step in.

Timeframes it applies to:
  Intraday 30-minute TPO periods (09:30–16:00 ET) aggregated to Daily Day-Type classification (`t`), used both dynamically intraday (`10:30 ET` post-IB and `12:00 ET` midday) and at `16:00 ET` close to condition Day `t+1`.

Inputs needed:
  1-minute SPY OHLCV bars (`spy_1m_2016_2023_panel.parquet`) aggregated into thirteen 30-minute RTH TPO periods (`A` through `M`) over a discrete price grid (e.g., `$0.05` or `0.02%` tick bins, or `0.10 * ATR_20 / 20`).

Parameters the author leaves open:
  - Exact IB ratio thresholds separating Normal (`IB_Share >= 0.80`), Normal Variation (`0.50 <= IB_Share < 0.80`), and Trend/Double-Distribution (`IB_Share < 0.50`).
  - Exact close-location percentile for Neutral-Extreme vs Neutral-Center (`0.85 / 0.15` vs top/bottom quarter `0.75 / 0.25`).
  - Price tick size for equity ETFs (`SPY`) vs fixed CBOT futures ticks (`1/32` in Treasury bonds, `$0.05` in S&P futures).

How the author says to confirm it:
  - Confirm Trend / Double-Distribution conviction via narrow profile width (`<= 4–5` TPOs wide on Standard Trend day, p. 25), intact single-print tails/mid-stems, and rising daily volume.
  - Distinguish a genuine bullish initiative drive from a `P`-shape short-covering rally by checking whether successive 30-minute periods continue extending the high (`1-TF`) with migrating value and rising volume, or whether highs cap out by `C/D/E` period while TPOs pile up laterally (`pp. 124–127, Fig. 4.37`).

Author's claimed result, if any:
  - Qualitative structural taxonomy (`Figure 2.10`, p. 30); Neutral-Extreme days are empirically tested in the CBOT Treasury Bond study (`p. 243`, see Method `4B.50`), where **64%** traded above/better than the prior day's Value Area in the first 90 minutes of the next session (`92%` within or better) and **45%** closed better (`73%` within or better) (`author's claim, unverified`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` trading days, `2016–2023`):
  1. Compute the empirical frequency, intraday range multiplier (`R_t / IB_Width`), close-to-open return, and next-day (`t+1`) continuation vs reversal return for all 7 day types + `P`/`b` profiles.
  2. Test the real-time `10:30 ET` (`IB_Rel`) and `11:30 ET` (`C/D` range extension + single-print stem) transition matrix predicting end-of-day Day Type.

Conflicts:
  - **Erratum #54 (`Ch. 2, p. 24 / pdf p. 44`, prose vs `Figure 2.6`):** The text describing the `Figure 2.6` Selling Trend Day prints `"H lower than G, J lower than L, and so on"` — an alphabetical typo for `"J lower than I (or H), K lower than J, L lower than K"`.
  - **Erratum #57 (`Ch. 4, p. 126 / pdf p. 146`, prose vs `Figures 4.36–4.37`):** The prose under `Figure 4.37` refers to `"In Figure 4.36, the P formation is evident through E period in the S&P market... B-E Auctions, B-E, B-H, B-P"`, swapping `Figure 4.36` (Japanese Yen, p. 125) with `Figure 4.37` (S&P 500, p. 126).
```

---

### Method 1B.2 — Dalton Four Opening-Conviction Archetypes (`OD`, `OTD`, `ORR`, `OAIR/OAOR`), Pre-Opening Hidden Tail & `3 × 2` Opening-vs-Prior-Day Balance Matrix

```
Layer:
  1 (Opening Directional Conviction, Balance/Out-of-Balance State & Daily Range Estimator)

Method name:
  Dalton Four Opening-Conviction Archetypes (Open-Drive, Open-Test-Drive, Open-Rejection-Reverse, Open-Auction In Range vs Out of Range), Pre-Opening Call Hidden Tail & 3x2 Opening-to-Previous-Day Value/Range Relationship Matrix

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent — Section I: Evaluating Other Timeframe Control"), pp. 61–95 (pdf pp. 81–115), Figures 4.1–4.20; Ch. 7 ("Master"), pp. 319–320, 329 (pdf pp. 339–340, 349).

What it claims to identify or do:
  Evaluates the first 30 to 60 minutes of RTH trading (`A` and `B` periods, `09:30–10:30 ET`) along two orthogonal structural axes:
  1. **Opening Type (`Fig. 4.6`, p. 74):** Ranks early OTF directional conviction from highest (`Open-Drive`) to lowest (`Open-Auction In Range`), predicting whether the early morning high/low will hold all day (`> 50%` vs `< 50%`) and what Day Type (`1B.1`) will develop.
  2. **Opening's Relationship to the Previous Day (`3 × 2` Matrix, `pp. 74–86, Figs. 4.7–4.14`):** Classifies where `Open_t` lands relative to prior-day Value Area `[VAL_{t-1}, VAH_{t-1}]` and prior-day Range `[Low_{t-1}, High_{t-1}]`, paired with early **Acceptance vs Rejection**, yielding both the directional bias and a quantitative daily range estimate ($\widehat{R}_t = R_{t-1} \pm 10\%$ vs unlimited breakout range).

Exact rule:
  Part A — Pre-Opening Call "Hidden Tail" (pp. 61–62 / pdf pp. 81–82):
  1. Compare pre-open indication / overnight price `P_pre` (e.g., `08:30–09:15 ET` pre-market anchor) against the actual `09:30 ET` RTH open `Open_t`:
     - If `Open_t - P_pre` represents a swift late pre-open rally into a higher RTH open that holds above `P_pre`, treat `[P_pre, Open_t]` as a **Hidden Buying Tail**.
     - If `P_pre - Open_t` represents a swift late pre-open drop into a lower RTH open that holds below `P_pre`, treat `[Open_t, P_pre]` as a **Hidden Selling Tail**.

  Part B — Four Opening-Conviction Archetypes (Ordered High -> Low Conviction per Figure 4.6, p. 74):
  1. Open-Drive (`OD`, pp. 63–65, Fig. 4.1) — Highest Directional Conviction:
     - Market opens and drives aggressively in one direction from the opening bell (`A` period).
     - Price never returns through the opening tick/first-5m range (`Low_A == Open_t` within `<= 1–2` ticks for Bullish OD; `High_A == Open_t` within `<= 1–2` ticks for Bearish OD).
     - Leaves a `>= 2`-TPO single-print tail at the open extreme confirmed in `B` period.
     - Structural Expectation: Initial extreme holds in the large majority of cases; expect **Standard Trend Day** or **Normal Variation Day**.
     - Immediate Invalidation (p. 65): If price returns through the opening range and erases the single-print tail, OTF conviction has reversed — exit immediately.
  2. Open-Test-Drive (`OTD`, pp. 65–68, Fig. 4.2) — Second-Highest Conviction ("Break to Rally / Rally to Break"):
     - Market opens near a known reference level (`PDH/PDL`, `VAH/VAL`, `Bracket H/L`, `ONH/ONL`), probes briefly in one direction to test for business beyond that reference, fails to attract activity, and swiftly reverses back **through the opening range** within `A` (or early `B`) period to leave a `>= 2`-TPO single-print tail at the tested extreme.
     - Structural Expectation: Second most reliable morning extreme after Open-Drive; expect **Normal Variation** or **Trend Day** in the drive direction.
     - Immediate Invalidation (p. 67): Subsequent return through the opening range and test extreme invalidates the OTD.
  3. Open-Rejection-Reverse (`ORR`, pp. 68–69, Fig. 4.3) — Lower Directional Conviction:
     - Market opens, trades in one direction, meets opposite activity subtle enough to slow price and gradually return it back through the opening range (slower tempo and wider early overlap than OTD).
     - Critical Empirical Distinction (p. 68): Because early conviction is lower, the initial `A`-period extreme holds **less than 50 percent of the time**!
     - Structural Expectation: Expect **2-TF Normal** or **Normal Variation Day** (Trend day seldom follows an ORR; wait for rotational pullback rather than chasing).
  4. Open-Auction (`OA`, pp. 69–73, Figs. 4.4–4.5) — Conviction Determined strictly by Location Relative to Prior Day:
     - Market opens and auctions randomly back and forth above and below the opening price in `A` and `B` periods (no directional drive).
     - Sub-Type 4a — Open-Auction In Range (`OAIR` / In Value `OAIV`, p. 70, Fig. 4.4): Opens inside `[Low_{t-1}, High_{t-1}]` and rotates randomly -> market is in balance, low OTF conviction -> expect **Nontrend**, **Normal**, or **Neutral Day** (fade VA edges or stand aside per `5B.34`).
     - Sub-Type 4b — Open-Auction Out of Range (`OAOR`, pp. 71–73, Fig. 4.5): Opens **outside** `[Low_{t-1}, High_{t-1}]` (gap open) and auctions rotationally -> despite early rotational appearance, the market is **out of balance**, carrying **high potential for a dramatic directional move / Double-Distribution Trend Day** once the morning balance breaks!

  Part C — 3 x 2 Opening's Relationship to Previous Day & Daily Range Estimator (pp. 74–86, Figs. 4.7–4.14):
  Let Acceptance = `>= 2` consecutive 30m periods printing double TPOs inside a region (`>= 60` minutes), and Rejection = driving out of the region in the first 30m (`A` period) leaving single prints:
  1. Case 1 — Open Within Value (`VAL_{t-1} <= Open_t <= VAH_{t-1}`, pp. 75–79):
     - 1A. Acceptance (`Figs. 4.7–4.8`): Balances inside `VA_{t-1}`; Low Risk / Low Opportunity; **Expected Daily Range** $\widehat{R}_t = R_{t-1} \pm 10\%$, projected from whichever morning extreme holds with a tail (`p. 76`).
     - 1B. Rejection (`Fig. 4.9`): Drives straight out of `VA_{t-1}` and breaks `Range_{t-1}` in `A` period without building double TPOs in `VA_{t-1}` -> High Risk / High Opportunity; **Unlimited Range** in drive direction.
  2. Case 2 — Open Outside Value, Inside Range (`Low_{t-1} <= Open_t < VAL_{t-1}` or `VAH_{t-1} < Open_t <= High_{t-1}`, pp. 79–84):
     - 2A. Acceptance (`Fig. 4.11` "Ball Bouncing Off the Curb"): Accepts outside `VA_{t-1}` or re-enters `VA_{t-1}` with double TPOs (triggering Value-Area Rule `4B.51`); Moderate Opportunity; **Expected Daily Range** $\widehat{R}_t = R_{t-1} \pm 10\%$ superimposed from the holding morning extreme (`p. 80`), with value overlapping to the open side.
     - 2B. Rejection (`Fig. 4.12`): Drives away from `VA_{t-1}` and breaks beyond `High_{t-1}` or `Low_{t-1}` -> **Unlimited Range** in breakout direction.
  3. Case 3 — Open Outside of Range (`Open_t > High_{t-1}` or `Open_t < Low_{t-1}` — RTH Gap / Out of Balance, pp. 84–86):
     - 3A. Acceptance (`Fig. 4.13`): Holds outside `Range_{t-1}` (`Gap Hold`) -> either drives immediately (`OD` Trend Day, **Unlimited Range**) or forms `OAOR` morning balance (trade IB breakout).
     - 3B. Rejection (`Fig. 4.14`): Fails to hold gap, re-enters `Range_{t-1}` and `VA_{t-1}` within the first hour -> **Unlimited Range** in the **opposite** direction across the prior day's range.

Timeframes it applies to:
  Evaluated at `09:30 ET` (Opening Location), `10:00 ET` (end of `A` period), and `10:30 ET` (end of `B` period / Initial Balance) to govern intraday directional bias and range projection for the rest of session `t`.

Inputs needed:
  Prior day's RTH `[Low_{t-1}, VAL_{t-1}, POC_{t-1}, VAH_{t-1}, High_{t-1}]` (`R_{t-1} = High_{t-1} - Low_{t-1}`), pre-market anchor `P_pre`, and current day's `09:30–10:30 ET` 1-minute / 30-minute bars (`A` and `B` periods).

Parameters the author leaves open:
  - Exact tolerance around `Open_t` for `Open-Drive` (`0–2` ticks vs `<= 0.15 * IB_Width`).
  - Exact probe distance and reversal speed distinguishing `Open-Test-Drive` from `Open-Rejection-Reverse` (`A`-period reversal vs `B`-period reversal).

How the author says to confirm it:
  - Confirm `OD` and `OTD` by verifying that a `>= 2`-TPO single-print buying or selling tail remains intact at the `A`-period extreme during `B` and `C` periods (`pp. 65, 67`).
  - Confirm the `R_{t-1} +/- 10%` range projection (`Cases 1A & 2A`) by monitoring for opposing responsive activity as price approaches `Low_A + R_{t-1}` (in an up-rotation) or `High_A - R_{t-1}` (in a down-rotation, `pp. 76–82`).

Author's claimed result, if any:
  - `Open-Drive` initial extreme holds in the **"large majority of cases"** (`p. 65`); `Open-Test-Drive` provides the **"second most reliable extreme"** (`p. 67`); `Open-Rejection-Reverse` initial extreme holds **"less than 50 percent of the time"** (`p. 68`); `Cases 1A & 2A` daily range matches **$R_{t-1} \pm 10\%$** (`pp. 76, 80`) (`author's claim, unverified`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days):
  1. Classify every day at `10:00 ET` (`A` period) and `10:30 ET` (`A+B` periods) into `(OD, OTD, ORR, OAIR, OAOR) x (Open Within VA, Outside VA In Range, Outside Range)`.
  2. Measure: (a) empirical probability that the `A`-period high/low holds through `16:00 ET` across `OD` vs `OTD` vs `ORR` vs `OA`; (b) accuracy of the $\widehat{R}_t = R_{t-1} \pm 10\%$ range estimator in `1A/2A` vs `1B/2B/3A/3B`; and (c) post-`10:00/10:30 ET` directional drift to close.

Conflicts:
  - **Erratum #55 (`Ch. 4, p. 73 / pdf p. 93`, Unnumbered Table Header vs `Figure 4.4`):** The comparison table contrasting `OAIR` (`Fig. 4.4`) and `OAOR` (`Fig. 4.5`) prints **`March 30—Figure 4.4`** in the left column header, contradicting both `Figure 4.4` (`p. 71`) and the prose directly below the table on `p. 73` (*"while **June 30** resulted in a narrow Normal Variation day"*).
```

---

### Method 1B.3 — Dalton Initiative vs Responsive 4-Quadrant Activity Classification & Multi-Timeframe One-Timeframing (`1-TF`) vs Two-Timeframing (`2-TF`) State Machine

```
Layer:
  1 (Multi-Timeframe Trend vs Bracket State Machine & Initiative vs Responsive Activity Classifier)

Method name:
  Dalton Initiative vs Responsive 4-Quadrant Activity Classifier (Anchored to Prior Day's Value Area), Multi-Timeframe One-Timeframing (1-TF) vs Two-Timeframing (2-TF) State Machine & 3-Step Timeframe-Transition Protocol

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 2, pp. 23–24; Ch. 3 ("Advanced Beginner"), pp. 45–57 (pdf pp. 65–77), Figures 3.3–3.8; Ch. 4 ("Competent"), pp. 96–105 (pdf pp. 116–125), Figures 4.21–4.23; Ch. 7 ("Master"), pp. 301–304, 317–324 (pdf pp. 321–324, 337–344), Figures 7.1–7.4, 7.10–7.11.

What it claims to identify or do:
  1. Classifies every directional action (Range Extension, Tail, and TPO print) as **Initiative** (trend-seeking / value-shifting) or **Responsive** (mean-reverting / value-defending) using the **previous day's Value Area `[VAL_{t-1}, VAH_{t-1}]`** as the causal reference anchor (`pp. 45–49, Figs. 3.3–3.6`).
  2. Tracks whether each timeframe (**Monthly, Weekly, Daily, and Intraday 30-minute TPO periods**) is in **One-Timeframing (`1-TF`, trend control, `~20%–30%` of time)** or **Two-Timeframing (`2-TF`, bracket/rotational balance, `~70%–80%` of time, `pp. 51, 183, 201`)**, and detects exact intraday `1-TF <-> 2-TF` transitions via a 3-step `Time -> Test -> Double-TPO Confirmation` protocol (`pp. 102–105, Fig. 4.23`).

Exact rule:
  Part A — Initiative vs Responsive 4-Quadrant Activity Matrix (pp. 45–49, Figs. 3.3–3.6):
  Using Prior Day's Value Area `[VAL_{t-1}, VAH_{t-1}]` (and/or Multi-Day Bracket Value Area) as the reference anchor for Day `t`:
  1. Price Above `VAH_{t-1}` (`P > VAH_{t-1}`):
     - Buying activity (upward Range Extension, buying tail, net buying TPOs) = **Initiative Buying** (high conviction; buyers willing to transact above recent perceived value).
     - Selling activity (downward Range Extension, selling tail, net selling TPOs) = **Responsive Selling** (sellers responding to price perceived as overpriced above value).
  2. Price Below `VAL_{t-1}` (`P < VAL_{t-1}`):
     - Selling activity (downward Range Extension, selling tail, net selling TPOs) = **Initiative Selling** (high conviction; sellers driving price below recent value).
     - Buying activity (upward Range Extension, buying tail, net buying TPOs) = **Responsive Buying** (buyers responding to price perceived as cheap below value).
  3. Price Inside Prior Value Area (`VAL_{t-1} <= P <= VAH_{t-1}`, pp. 46–48):
     - All range extensions, tails, and TPOs occurring **within** `[VAL_{t-1}, VAH_{t-1}]` are classified as **Initiative** (participants freely choosing to initiate new divergence from inside fair value, though carrying lower directional force than initiative activity outside `VA_{t-1}`).
  4. Intraday Rejected-Extension Identity (p. 46):
     - An intraday **Initiative Selling Range Extension** below `VAL_{t-1}` that is swiftly rejected within the same or next 30m period automatically becomes a **Responsive Buying Tail** (and an initiative buying extension above `VAH_{t-1}` that is swiftly rejected becomes a **Responsive Selling Tail**).

  Part B — Multi-Timeframe One-Timeframing (1-TF) vs Two-Timeframing (2-TF) State Machine (pp. 23–24, 96–105, 301–304):
  For any sequence of bars $b \in \{1, 2, \dots, n\}$ on timeframe $\tau \in \{\text{Monthly}, \text{Weekly}, \text{Daily}, \text{30m TPO}\}$:
  1. Upward One-Timeframing (`1-TF Bullish`):
     $$\text{Low}_b \ge \text{Low}_{b-1} \quad \text{and} \quad \text{High}_b \ge \text{High}_{b-1} \quad (\text{strictly } \text{Low}_b \ge \text{Low}_{b-1} \text{ without violating prior bar's low for } \ge 2 \text{ consecutive bars}).$$
     - Rule while `1-TF Bullish` holds: Never fade/short the timeframe; buy pullbacks that hold above $\text{Low}_{b-1}$.
  2. Downward One-Timeframing (`1-TF Bearish`):
     $$\text{High}_b \le \text{High}_{b-1} \quad \text{and} \quad \text{Low}_b \le \text{Low}_{b-1} \quad (\text{strictly } \text{High}_b \le \text{High}_{b-1} \text{ without violating prior bar's high for } \ge 2 \text{ consecutive bars}).$$
     - Rule while `1-TF Bearish` holds: Never buy/fade the timeframe; sell bounces that hold below $\text{High}_{b-1}$.
  3. Two-Timeframing (`2-TF Rotational / Bracket`):
     - Triggered when bar $b$ violates the `1-TF` stop criterion ($\text{Low}_b < \text{Low}_{b-1}$ during upward `1-TF`, or $\text{High}_b > \text{High}_{b-1}$ during downward `1-TF`), or when successive bars alternate/overlap inside a bracket range.

  Part C — Four Intraday Timeframe Transition States & 3-Step Confirmation Protocol (pp. 102–105, Fig. 4.23):
  1. Four Daily Transition Archetypes (`p. 102`):
     - State 1: No transition (`1-TF` all day = Trend Day; `2-TF` all day = Normal / Nontrend Day).
     - State 2: `1-TF -> 2-TF` (morning OTF drive reaches reference level, stalls, and transitions to afternoon balance = Normal Variation Day).
     - State 3: `2-TF -> 1-TF` (morning rotational balance breaks out into afternoon OTF drive = Double-Distribution / Late Breakout Day).
     - State 4: `1-TF -> Opposite 1-TF` (morning OTF drive fails and reverses into opposite OTF drive = Neutral-Center or Neutral-Extreme Day).
  2. Three-Step `1-TF -> 2-TF / Opposite 1-TF` Confirmation Protocol (`pp. 104–105, Fig. 4.23`):
     - Step 1 (Time Signal): Market spends **too much time** at the current extreme (`> 1` full 30m period rotating near the high/low without generating further range extension).
     - Step 2 (Auction Test): Opposite rotation breaches the previous 30m period's low (ending upward `1-TF`) or high (ending downward `1-TF`).
     - Step 3 (Structural Confirmation): Market builds **double TPO prints** (`>= 2` consecutive 30m periods printing at the same price level) beyond the breached 30m extreme (visible immediately via a running split profile, `p. 104, 115`).

  Part D — Top-Down Multi-Timeframe Preparation Cascade (Ch. 7, pp. 301–304, Figs. 7.1–7.4):
  Before every session, evaluate in top-down order:
  1. `Monthly Bar` (`1-TF` vs `2-TF` bracket position) ->
  2. `Weekly Bar` (`1-TF` status + where Friday settled relative to the weekly high/low; e.g., settling on the weekly low inside a multi-week upward `1-TF` warns of Monday gap/inflection, `p. 302–304, Fig. 7.2`) ->
  3. `Daily Bar` (`1-TF` vs `2-TF` balance, Excess vs Poor Highs/Lows, Inside Days, Unfilled Gaps, `Fig. 7.3`) ->
  4. `Daily Market Profile` (`POC` location, Value-Area placement, TPO imbalance, `Fig. 7.4`).

Timeframes it applies to:
  Cascades from Monthly $\to$ Weekly $\to$ Daily $\to$ Intraday 30-minute TPO periods (`A` through `M`).

Inputs needed:
  Monthly, Weekly, Daily OHLCV bars, Prior Day's Value Area `[VAL_{t-1}, VAH_{t-1}]`, and Intraday 30-minute TPO periods.

Parameters the author leaves open:
  - Minimum tick penetration required to declare a `1-TF` breach (`>= 1` tick vs `>= 2–3` ticks / double-TPO confirmation beyond the prior bar's extreme).

How the author says to confirm it:
  - Confirm a `1-TF` breach via **double TPO prints** (`>= 2` 30-minute periods) beyond the breached 30-minute period high/low (`p. 104, Fig. 4.23`).
  - Confirm whether a `Daily 1-TF` move counter to the `Weekly 1-TF` trend is merely a corrective liquidation or a major reversal by checking whether Friday's profile shows sellers selling "short-in-the-hole" below the daily POC (`pp. 303–304, 309–310, Figs. 7.4, 7.7`).

Author's claimed result, if any:
  - Markets spend approximately **`70%–80%` of the time in `2-TF` brackets/balance** and only **`20%–30%` of the time in `1-TF` trends** (`pp. 51, 183, 201`) (`author's claim, unverified`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2016–2023`):
  1. Compute the exact proportion of Monthly, Weekly, Daily, and Intraday 30m bars in `1-TF Bullish`, `1-TF Bearish`, and `2-TF Rotational` states.
  2. Measure forward returns and win rates of trend-following vs mean-reversion setups conditioned on the `(Weekly 1-TF/2-TF) x (Daily 1-TF/2-TF) x (Initiative vs Responsive Activity)` state tensor.

Conflicts:
  - **Erratum #54 (`Ch. 2, p. 24 / pdf p. 44`):** Alphabetical typo `"J lower than L"` in the textbook explanation of downward One-Timeframing on `Figure 2.6`.
```

---

### Method 1B.4 — Dalton Long-Term Activity Record (`LTAR`): 4 Attempted-Direction Metrics + 30-Row (`Table 4.1`) Directional-Performance Matrix & Day-Timeframe Mirage Filter

```
Layer:
  1 (Multi-Day Directional Conviction, Trend Health & Disguised Counter-Trend Mirage Filter)

Method name:
  Dalton Long-Term Activity Record (LTAR) Two-Question Framework: (1) Four Attempted-Direction Metrics (Rotation Factor, Range Extension, Tails/Long-Term Excess, Buying/Selling Composite Day) & (2) 30-Row (Table 4.1) Directional-Performance Matrix (Volume x Value-Area Placement x Value-Area Width)

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 3, p. 57 (pdf p. 77); Ch. 4 ("Competent — Section II: Long-Term Trading"), pp. 145–182, 196, 225–228 (pdf pp. 165–202, 216, 245–248), Tables 4.1–4.2, Figures 4.48–4.74, 4.96.

What it claims to identify or do:
  Evaluates every completed trading day by separating **Question 1: Attempted Direction** (*"Which way was the market trying to go during the session?"*) from **Question 2: Directional Performance** (*"How effectively did it facilitate trade and shift value in that attempted direction?"*, `p. 57, 146`). Detects **Day-Timeframe Mirages** (`pp. 38, 145, 159, 225–228, Figs. 4.55 & 4.96`)—sessions that appear strongly bearish on an intraday bar chart (e.g., gapping up and selling off all day) yet actually settle with **Higher Value on Lower Volume (`Table 4.1` Row 26 = Strong Buyer Performance)**, signaling a healthy higher-timeframe uptrend pause rather than a bearish reversal.

Exact rule:
  Step 1 — Question 1: Attempted Direction ("Which way was the market trying to go?", pp. 146–157, Fig. 4.65 LTAR Worksheet p. 173):
  Score each session `t` across four observable intraday directional components:
  1. Rotation Factor (`RF_t`, pp. 112–114, 147, Figs. 4.28–4.29; see Method `3B.3` for exact formula):
     - `RF_t > 0` (+1 Up), `RF_t < 0` (-1 Down), `RF_t == 0` (0 Neutral).
  2. Range Extension (`RE_t`, pp. 147–149, Fig. 4.48):
     - `RE_up > 0` and `RE_dn == 0` (+1 Up, weight doubled if Initiative above `VAH_{t-1}`);
     - `RE_dn > 0` and `RE_up == 0` (-1 Down, weight doubled if Initiative below `VAL_{t-1}`);
     - Both or neither (tie-break by Neutral-Extreme close or 0 Neutral).
  3. Tails & Long-Term Excess (`Tail_t`, pp. 150–155, Figs. 4.49–4.52):
     - Intraday single-print buying tail (`>= 2` TPOs at low, excluding final period `M`, `p. 14, 179`) vs selling tail (`>= 2` TPOs at high, excluding final period `M`).
     - Long-Term Excess (`pp. 152–155`): (a) **Island Day** (gap away + entire day isolated by subsequent opposite gap = strongest excess), (b) **Long-Term Daily Tail** (opens beyond prior range and reverses to close near opposite extreme, `Figs. 4.50–4.51`), (c) **RTH Gap** ("invisible tail", stronger than a visible intraday tail, `p. 155, Fig. 4.52`).
  4. Buying / Selling Composite Day (`Comp_t`, pp. 155–157, Fig. 4.53):
     - Partition day `t`'s range `[Low_t, High_t]` into four equal quarters via Opening Position:
       $$\text{OpenPos}_t = \frac{\text{Open}_t - \text{Low}_t}{\text{High}_t - \text{Low}_t}$$
     - If $\text{OpenPos}_t \le 0.25$ (opens in bottom quarter of day's range) $\implies$ **Buying Composite Day (`+1 Up`)**.
     - If $\text{OpenPos}_t \ge 0.75$ (opens in top quarter of day's range) $\implies$ **Selling Composite Day (`-1 Down`)**.
     - If $0.25 < \text{OpenPos}_t < 0.75$ (opens in middle half) $\implies$ **Non-Composite Day (`0 Neutral`)**.
  5. Aggregate Attempted Direction (`Attempted_Dir_t in {Up, Down, Neutral}`):
     - Consensus of `(RF_t, RE_t, Tail_t, Comp_t)` (plus net TPO count `3B.2`); if factors conflict equally or zero directional conviction exists, `Attempted_Dir_t = Neutral`.

  Step 2 — Question 2: Directional Performance ("How well did the market perform?", pp. 157–182, Tables 4.1–4.2):
  Evaluate three structural performance metrics:
  1. Volume Comparison (`Vol_State_t in {Higher, Lower, Unchanged}`, pp. 158–159):
     - Compare `Vol_t` against `Vol_{t-1}` (and trailing 20-day Auction Average volume):
       `Higher` if `Vol_t > 1.05 * Vol_{t-1}`; `Lower` if `Vol_t < 0.95 * Vol_{t-1}`; `Unchanged` if within `+/- 5%`.
     - **Trend-Continuation Directional Volume Differential (`p. 196`):** In an uptrend, rolling mean volume on `Attempted_Dir == Up` days must exceed mean volume on `Attempted_Dir == Down` days (`MeanVol(Up) > MeanVol(Down)`). When volume begins drying up on trend days and expanding on counter-trend days, the trend is aging into a bracket.
  2. Value-Area Placement (`VA_Place_t`, 6 categories relative to `[VAL_{t-1}, VAH_{t-1}]`, pp. 159–160, Fig. 4.54):
     - `Higher`: $\text{VAL}_t \ge \text{VAH}_{t-1}$ (or clear upward separation).
     - `OL/Higher` (Overlapping-to-Higher): $\text{VAH}_t > \text{VAH}_{t-1}$ and $\text{VAL}_{t-1} \le \text{VAL}_t < \text{VAH}_{t-1}$.
     - `Lower`: $\text{VAH}_t \le \text{VAL}_{t-1}$.
     - `OL/Lower` (Overlapping-to-Lower): $\text{VAL}_t < \text{VAL}_{t-1}$ and $\text{VAL}_{t-1} < \text{VAH}_t \le \text{VAH}_{t-1}$.
     - `Inside` (Unchanged): $\text{VAL}_t \ge \text{VAL}_{t-1}$ and $\text{VAH}_t \le \text{VAH}_{t-1}$.
     - `Outside` (Unchanged/Wide): $\text{VAL}_t < \text{VAL}_{t-1}$ and $\text{VAH}_t > \text{VAH}_{t-1}$.
  3. Value-Area Width as Real-Time Volume Proxy (`VA_Width_t = VAH_t - VAL_t`, pp. 169–172, Table 4.2, Fig. 4.64):
     - Wider Value Area correlates monotonically with higher trade facilitation / volume before official exchange volume is published (`Table 4.2`).

  Step 3 — Complete 30-Row Directional Performance Lookup Matrix (Table 4.1, p. 163 / pdf p. 183):
  Map `(Attempted_Dir_t, Vol_State_t, VA_Place_t)` to Directional Performance Rating:
  - **Attempted Direction = UP (`Rows 1–15`):**
    1. `Up + Higher Vol + Higher VA` -> **Very Strong** (Bullish continuation; actual `Fig. 4.57`)
    2. `Up + Lower Vol + Higher VA` -> **Slowing** (Buyers shifting value higher but losing volume facilitation; actual `Fig. 4.58`)
    3. `Up + Unchanged Vol + Higher VA` -> **Strong**
    4. `Up + Higher Vol + OL/Higher VA` -> **Strong to Moderately Strong**
    5. `Up + Lower Vol + OL/Higher VA` -> **Slowing, Balancing** (`Fig. 4.56`)
    6. `Up + Unchanged Vol + OL/Higher VA` -> **Moderately Strong**
    7. `Up + Higher Vol + Unchanged (Inside/Outside) VA` -> **Balancing**
    8. `Up + Lower Vol + Unchanged VA` -> **Slowing, Weak**
    9. `Up + Unchanged Vol + Unchanged VA` -> **Neutral**
    10. `Up + Higher Vol + Lower VA` -> **Very Weak** (Gap down -> rally attempt failed to lift value despite high volume)
    11. `Up + Lower Vol + Lower VA` -> **Weak** (`Fig. 4.60`)
    12. `Up + Unchanged Vol + Lower VA` -> **Weak**
    13. `Up + Higher Vol + OL/Lower VA` -> **Weak, Balancing**
    14. `Up + Lower Vol + OL/Lower VA` -> **Moderately Weak** (actual `Fig. 4.59`)
    15. `Up + Unchanged Vol + OL/Lower VA` -> **Moderately Weak**
  - **Attempted Direction = DOWN (`Rows 16–30`):**
    16. `Down + Higher Vol + Lower VA` -> **Very Weak** (Strong Bearish seller performance / downtrend continuation)
    17. `Down + Lower Vol + Lower VA` -> **Slowing** (Sellers shifting value lower on declining volume)
    18. `Down + Unchanged Vol + Lower VA` -> **Weak**
    19. `Down + Higher Vol + OL/Lower VA` -> **Weak to Moderately Weak**
    20. `Down + Lower Vol + OL/Lower VA` -> **Slowing, Balancing** (actual `Fig. 4.61` header)
    21. `Down + Unchanged Vol + OL/Lower VA` -> **Moderately Weak** (actual `Fig. 4.61`)
    22. `Down + Higher Vol + Unchanged VA` -> **Balancing**
    23. `Down + Lower Vol + Unchanged VA` -> **Slowing, Strong**
    24. `Down + Unchanged Vol + Unchanged VA` -> **Neutral**
    25. `Down + Higher Vol + Higher VA` -> **Very Strong** (Gap up -> intraday sell-off failed to push value down despite high volume; buyers absorbed all supply above prior value!)
    26. `Down + Lower Vol + Higher VA` -> **Strong** (**Classic Day-Timeframe Mirage**, actual `Fig. 4.55` p. 161 & `Fig. 4.96` p. 226: market gaps higher and sells off all day (`Attempted_Dir = Down`), tricking bar-chart traders into shorting, yet Value is Higher and Volume is Lower — disguised corrective pause inside a strong uptrend!)
    27. `Down + Unchanged Vol + Higher VA` -> **Strong**
    28. `Down + Higher Vol + OL/Higher VA` -> **Strong, Balancing**
    29. `Down + Lower Vol + OL/Higher VA` -> **Moderately Strong**
    30. `Down + Unchanged Vol + OL/Higher VA` -> **Moderately Strong**

Timeframes it applies to:
  Computed at every RTH close (`16:00 ET`) across rolling multi-day LTAR logs (`t-5 ... t`) to set the Layer 1 directional bias for Day `t+1` and multi-day swings.

Inputs needed:
  Daily RTH Market Profile metrics (`[VAL_t, POC_t, VAH_t]`, `RF_t`, `RE_up/dn`, `Tails`, `OpenPos_t`) and daily RTH volume `Vol_t`.

Parameters the author leaves open:
  - Exact percentage band for `Unchanged` vs `Higher/Lower` volume (`+/- 5%` vs `+/- 10%`).
  - Relative weights when `RF_t`, `RE_t`, `Tail_t`, and `Comp_t` disagree on `Attempted_Dir_t`.

How the author says to confirm it:
  - Maintain a continuous sequential LTAR log (`Figures 4.65–4.74`, Soybeans May 10–22, 1989 walkthrough, `pp. 172–182`) so each day's `Table 4.1` cell is evaluated in the context of the preceding 3–10 days of excess, balance, and value migration.

Author's claimed result, if any:
  - `Table 4.2` (`p. 170 / pdf p. 190`, 6-month CBOT Treasury Bond study, Dec 14, 1988–June 22, 1989) reports a strict monotonic increase in average daily volume across Value-Area Width buckets: `1–5` ticks = `127,000` contracts; `6–10` = `188,000`; `11–15` = `284,000`; `16–20` = `310,000`; `21–25` = `313,000`; `26–30` = `417,000*`; `31–35` = `417,000*` (`*` contains 1 day only) (`author's claim, unverified`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days):
  1. Assign every trading day `t` to its exact `Table 4.1` row (`1..30`, plus `Neutral` rows).
  2. Measure `t+1` and `t+1..t+5` forward SPY drift, win rate, and volatility across all 30 rows, specifically testing the **Day-Timeframe Mirage prediction (`Rows 25–30`: `Attempted_Dir = Down` + `Higher / OL-Higher Value` predicts positive `t+1` continuation vs negative `Rows 10–15`: `Attempted_Dir = Up` + `Lower / OL-Lower Value`)**.

Conflicts:
  - **Erratum #58 (`Ch. 4, p. 163 / pdf p. 183`, `Table 4.1` Figure Pointers Shifted by `+11` + `Figure 4.58` Graphic Header Typo):** Every figure cross-reference printed inside `Table 4.1` is shifted by `+11` figure numbers: Row 1 prints `(see Figure 4.68)` instead of **`Figure 4.57`**; Row 2 prints `(see Figure 4.69)` instead of **`Figure 4.58`**; Row 14 prints `(see Figure 4.70)` instead of **`Figure 4.59`**; Row 21 prints `(see Figure 4.72)` instead of **`Figure 4.61`**; Row 26 prints `(see Figure 4.66)` instead of **`Figure 4.55`**. In addition, `Figure 4.58`'s own graphic header on `p. 165` misprints **`Directional Performance: Strong`** instead of **`Slowing`**.
```

---

## Part II — Layer 2: Structural Market Profile Reference Locations (`2B.1–2B.4`)

### Method 2B.1 — Dalton Dual-Price Stepwise 70% Value-Area Algorithm (Volume & TPO Value Area) & Point of Control (`POC` / Fairest Price)

```
Layer:
  2 (Primary Fair-Value Structural Reference Locations: POC, VAH & VAL)

Method name:
  CBOT / Dalton Dual-Price Stepwise 70% (~1 Standard Deviation) Value-Area Algorithm (Volume Value Area & TPO Value Area) and Center-Tie-Broken Point of Control (POC / Fairest Price)

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 2, pp. 13–15 (pdf pp. 33–35), Figure 2.2; Ch. 3, p. 42 (pdf p. 62); Ch. 4, pp. 115–120 (pdf pp. 135–140); Ch. 7, pp. 304, 309–310 (pdf pp. 324, 329–330); Appendix 1 ("Value-Area Calculation"), pp. 331–333 (pdf pp. 351–353), Figure A1.1 & TPO Table.

What it claims to identify or do:
  Computes the daily (and running intraday or multi-day composite) **Point of Control (`POC`, the fairest price where the longest time/highest volume was transacted)** and the **70% Value Area `[VAL, VAH]`** (approximating one standard deviation of the Gaussian price $\times$ time/volume bell curve, `p. 13, 15, 331`) using the official CBOT **Dual-Price Stepwise Comparison Algorithm**.

Exact rule:
  Let $\{p_1 < p_2 < \dots < p_M\}$ be the discrete price grid spanned by session `t`'s range `[Low_t, High_t]`, with either Volume $w(p_i) = V(p_i)$ (Volume Value Area, `pp. 331–332`) or TPO letter count $w(p_i) = N_{\text{TPO}}(p_i)$ across 30m periods `A..M` (TPO Value Area, `p. 333`):
  1. Point of Control (`POC_t`, Fairest Price, pp. 14, 42, 115, 331–333):
     - Find all price levels attaining the maximum weight:
       $$\mathcal{P}_{\max} = \arg\max_{p_i} w(p_i)$$
     - **Mandatory Center-of-Range Tie-Breaker (`p. 14, 42, 115`):** If multiple price levels tie for the longest TPO line (or highest volume), select the level closest to the midpoint of the day's total range $P_{\text{mid}} = (\text{High}_t + \text{Low}_t)/2$:
       $$\text{POC}_t = \arg\min_{p \in \mathcal{P}_{\max}} \left|p - \frac{\text{High}_t + \text{Low}_t}{2}\right|$$
       *(Note: On `p. 333*` footnote, if two adjacent max-TPO prices straddle the center closely, the lower of the two is chosen in the CBOT example).*
  2. Target 70% Threshold (`pp. 331–333`):
     - Total weight $W_{\text{tot}} = \sum_{i=1}^{M} w(p_i)$ (including single prints); Target $W_{70} = 0.70 \times W_{\text{tot}}$ (rounded to nearest integer for TPOs).
  3. Dual-Price Stepwise Expansion Loop (`pp. 331–333, Fig. A1.1`):
     - Initialize Value-Area index interval $[i_{\text{low}}, i_{\text{high}}] = [i_{\text{POC}}, i_{\text{POC}}]$ and cumulative weight $W_{\text{cum}} = w(\text{POC}_t)$.
     - While $W_{\text{cum}} < W_{70}$:
       a. Form the **Upper Dual-Price Pair** immediately above $i_{\text{high}}$:
          $$U = \{i_{\text{high}}+1, i_{\text{high}}+2\} \cap \{1, \dots, M\}, \quad S_{\text{up}} = \sum_{j \in U} w(p_j)$$
       b. Form the **Lower Dual-Price Pair** immediately below $i_{\text{low}}$:
          $$D = \{i_{\text{low}}-1, i_{\text{low}}-2\} \cap \{1, \dots, M\}, \quad S_{\text{dn}} = \sum_{j \in D} w(p_j)$$
       c. Compare $S_{\text{up}}$ vs $S_{\text{dn}}$:
          - If $S_{\text{up}} > S_{\text{dn}}$ (or $S_{\text{up}} == S_{\text{dn}}$ and upper pair is closer to $P_{\text{mid}}$): annex $U$ by advancing $i_{\text{high}}$ and adding to $W_{\text{cum}}$ (preserving $S_{\text{dn}}$ for the next iteration).
          - Else: annex $D$ by decrementing $i_{\text{low}}$ and adding to $W_{\text{cum}}$ (preserving $S_{\text{up}}$ for the next iteration).
       d. **Final Boundary Clip Option (`p. 333†` vs `p. 332 Fig. A1.1`):**
          - If `single_price_final_clip == True` (per `p. 333†` TPO footnote: *"Only the closest price is used since it fulfilled the 70 percent or better volume requirement"*): when the winning dual pair crosses $W_{70}$, check if adding only the first (inner/adjacent) price of that pair already satisfies $W_{\text{cum}} + w(p_{\text{inner}}) \ge W_{70}$; if so, annex only $p_{\text{inner}}$ and terminate.
          - If `single_price_final_clip == False` (per `p. 332 Fig. A1.1` Volume Order 8): annex the full dual pair and terminate.
  4. Output Structural Boundaries:
     - $\text{VAL}_t = p_{i_{\text{low}}}$, $\text{POC}_t = p_{i_{\text{POC}}}$, $\text{VAH}_t = p_{i_{\text{high}}}$, $\text{VA\_Width}_t = \text{VAH}_t - \text{VAL}_t$.

Timeframes it applies to:
  Daily RTH session (`09:30–16:00 ET`), Running Intraday Profile (`09:30 -> current 30m period`), Running Split Profile (restarted at an intraday structural inflection, `p. 104, 115`), and Multi-Day Composite Bracket Profile (`3–10` overlapping days).

Inputs needed:
  1-minute SPY OHLCV bars (`spy_1m_2016_2023_panel.parquet`) mapped onto a discrete price grid (`$0.05` or `0.02%` tick bins) to construct both the 30-minute TPO matrix and the Volume-at-Price histogram.

Parameters the author leaves open:
  - Price bin width $\Delta p$ for high-priced ETFs (`SPY` at `\$200–\$480`: `$0.05` vs `$0.10` vs adaptive `0.025%` of price).
  - `single_price_final_clip` (`True` per `p. 333†` vs `False` per `p. 332 Fig. A1.1`).

How the author says to confirm it:
  - Compare the **TPO Value Area** against the **Volume Value Area** (`Appendix 1 & Appendix 2, pp. 331–339`): when volume and time agree, `[VAL, POC, VAH]` are structurally solid; when a single-price volume spike (e.g., at the opening bell or at `Halfback`) pulls the Volume POC away from the center of the time distribution, trust the **TPO Profile (`Time × Price`)** (`p. xiv, 336–337`).

Author's claimed result, if any:
  - Foundational structural boundary used across all `Table 4.1` Directional Performance rows (`1B.4`), the Value-Area Rule (`4B.51`), and the `3 to I / 2I to 1R / Neutral-Extreme` continuation tests (`4B.50`).

How it could be measured:
  Compute both `TPO_VA` and `Volume_VA` for all `2,012` trading days in `spy_1m_2016_2023_panel.parquet` (`2016–2023`) and test their empirical rejection/support/traversal accuracy on Day `t+1`.

Conflicts:
  - **Erratum #56 (`Ch. 4, p. 116 / pdf p. 136`, `Figure 4.30`):** `Figure 4.30` is header-labeled `9:30 a.m.` even though it already displays three 30-minute periods (`A, B, C`), and places the POC marker `<` at `99 0/32` rather than `98 31/32`, which is closer to the true range midpoint `98 31.5/32`.
  - **Erratum #59 (`Appendix 1, pp. 331–333 / pdf pp. 351–353`, `Figure A1.1` vs `p. 333†`):** In `Figure A1.1` (`p. 332`), the 22 printed rows sum to `278,773` contracts rather than the printed `Total Volume: 327,000`, and Selection Order `8` annexes both prices of the dual pair (`73.68%`) even though the single closest price (`96–19`) already reaches `70.90%` — conflicting with the facing TPO table (`p. 333†`), which clips to the single closest price.
```

---

### Method 2B.2 — Dalton Single-Print Tails (`>= 2` TPOs), Mid-Profile Single Prints, Poor/Unsecured Highs & Lows (`0–1` TPO) & Profile Anomalies

```
Layer:
  2 (Structural Excess Support/Resistance vs Uncompleted-Auction Vulnerability Locations)

Method name:
  Dalton Single-Print Buying/Selling Tails (>= 2 TPOs Confirmed by Subsequent Rejection), Mid-Profile Single-Print Stems, Poor/Unsecured Highs & Lows (0–1 Single-Print TPOs / Multi-Day Exponential Risk Law) & Time-Profile Anomalies

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Preface, pp. xiii–xiv (pdf pp. 15–16); Ch. 2, pp. 14, 25–26; Ch. 3, p. 40; Ch. 4, pp. 110–112, 150–155, 179 (pdf pp. 130–132, 170–175, 199), Figure 4.71; Ch. 7 ("Master"), pp. 312–313, 323–328 (pdf pp. 332–333, 343–348), Figures 7.12–7.14; Appendix 2 ("Volume vs. Time"), pp. 335–339 (pdf pp. 355–359), Figures A2.1–A2.2.

What it claims to identify or do:
  Separates **completed auctions backed by structural excess (`>= 2` single-print TPO tails)**—which act as durable support/resistance because an aggressive OTF participant swiftly rejected an unfair price extreme—from **uncompleted/suspended auctions (`Poor / Unsecured Highs and Lows` with `0–1` single-print TPO)**, which Dalton explicitly highlights in Chapter 7 (`p. 324`) as **"The Most Important Omission from the First Printing in 1990"**. Poor highs/lows occur when day-timeframe inventory becomes "too long" or "too short" and runs out of momentum without OTF counter-rejection, making them high-probability targets for subsequent revisit and stop-run liquidation (with **`>= 2–3` successive poor lows creating exponential downside liquidation risk**, `p. 327, Figs. 7.13–7.14`).

Exact rule:
  Let $n_{\text{TPO}}(p)$ be the count of 30-minute RTH periods (`A..M`) printing at price bin $p \in [\text{Low}_t, \text{High}_t]$:
  1. Valid Single-Print Buying Tail (`Buying_Tail_t`, p. 14, 40, 150, 179):
     - Count contiguous price bins starting from $\text{Low}_t$ upward where $n_{\text{TPO}}(p) == 1$:
       $$L_{\text{bot}} = \max\left\{m \ge 0 : n_{\text{TPO}}(p_i) = 1 \text{ for all } 1 \le i \le m\right\}$$
     - **Mandatory Subsequent-Period Rejection Rule (`p. 14, Fig. 4.71 p. 179`):** A single-print extension occurring in the **final closing period (`M`)** does **NOT** qualify as a tail because there was no subsequent time period to confirm rejection (it is a Late-Day Spike, `2B.3` / `4B.51`)!
     - If $L_{\text{bot}} \ge 2$ ticks/bins AND the period that printed $\text{Low}_t$ is strictly earlier than the final period (`k < M`), then `[Low_t, Low_t + L_bot * dp]` is a **Valid Buying Tail** (Excess Low).
  2. Valid Single-Print Selling Tail (`Selling_Tail_t`):
     - Count contiguous price bins starting from $\text{High}_t$ downward where $n_{\text{TPO}}(p) == 1$ (`L_top`).
     - If $L_{\text{top}} \ge 2$ ticks/bins AND the period that printed $\text{High}_t$ is `< M`, then `[High_t - L_top * dp, High_t]` is a **Valid Selling Tail** (Excess High).
  3. Poor / Unsecured High (`Poor_High_t`, Ch. 7, pp. 312–313, 324–327, Figs. 7.12–7.14):
     - Triggered when $L_{\text{top}} \le 1$ (either `0` single prints = `>= 2` TPO letters flat at $\text{High}_t$, or only `1` single print at $\text{High}_t$, or the extreme was printed on slow tempo / exhaustion after `>= 10` TPOs accumulated just below the high, `Fig. 7.12`).
     - Structural Meaning: Uptrend stalled because day-timeframe buyers got **"too long"** rather than meeting aggressive OTF responsive selling excess -> high probability that price will revisit/repair $\text{High}_t$.
  4. Poor / Unsecured Low & Multi-Day Exponential Risk Law (`Poor_Low_t`, pp. 324–327, Figs. 7.13–7.14):
     - Triggered when $L_{\text{bot}} \le 1$ (`>= 2` TPO letters flat at $\text{Low}_t$, or `1` single print).
     - Structural Meaning: Downward rotation stopped because day-timeframe sellers got **"too short"** rather than meeting aggressive OTF responsive buying excess.
     - **Multi-Day Poor-Low Cluster Filter (`p. 327, Figs. 7.13–7.14`):** Track the trailing count of unvisited poor lows within a local price zone over the last `5` sessions ($C_{\text{poor\_low}, 5}$). While $C_{\text{poor\_low}, 5} = 1$ is a single warning point, **$C_{\text{poor\_low}, 5} \ge 2\text{--}3$ clustered poor lows signals exponential long-liquidation risk** (forbid unprotected long swing exposure; prepare for violent liquidation break through the clustered poor lows, as in the Dec 18–20, 2012 S&P 500 crash, `Fig. 7.14`).
  5. Mid-Profile Single-Print Stem (`Mid_Singles_t`, pp. 25–26, 138–143, Fig. 2.7):
     - Any contiguous interior price zone $p \in (\text{Low}_t + L_{\text{bot}}\Delta p, \text{High}_t - L_{\text{top}}\Delta p)$ where $n_{\text{TPO}}(p) == 1$ separating a lower and upper multi-TPO distribution. Acts as a primary support/resistance shelf until violated by double TPO prints.
  6. Time-Profile Anomalies (`Single-Price Anomaly` & `Price-Level Anomaly`, Ch. 7, pp. 326–327, Fig. 7.13; Appendix 2, pp. 337–338, Fig. A2.2):
     - **Single-Price Anomaly:** An isolated interior price bin with $n_{\text{TPO}}(p_i) = 1$ (or deep indentation $n_{\text{TPO}}(p_i) \le 0.4 \min(n_{\text{TPO}}(p_{i-1}), n_{\text{TPO}}(p_{i+1}))$) sandwiched between wide multi-TPO rows.
     - **Price-Level Anomaly:** A blunt asymmetric step/cliff in the profile bell curve lacking smooth Gaussian tapering.
     - Both represent structural weakness that attracts price back to "fill in / repair" the profile during the current or next session.

Timeframes it applies to:
  Intraday 30-minute TPO periods (`A..M`) and Daily / Multi-Day rolling reference maps (`t-5 ... t`).

Inputs needed:
  30-minute RTH TPO letter matrix across discrete price bins for each session `t`.

Parameters the author leaves open:
  - Minimum single-print tick count for a tail in high-priced equities (`>= 2` bins at `$0.05–$0.10` bin size vs `>= 0.10 * IB_Width`).

How the author says to confirm it:
  - Confirm a tail's validity by checking that it occurred in period `A..L` (never final period `M`, `p. 14, 179`) and was accompanied by swift tempo departure (Low-Volume Area, `2B.3`).
  - Confirm a Poor High/Low by checking for "too much time" (`>= 8–10` TPOs wide) immediately adjacent to the truncated extreme (`Fig. 7.12, p. 325`).

Author's claimed result, if any:
  - Qualitative structural law (`Ch. 7, pp. 324–328`, illustrated via S&P 500 case studies `Figs. 7.12–7.14` and `Fig. A2.2`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days):
  1. Classify every daily RTH High and Low into **Excess Tail (`>= 2` single-print TPOs, period `< M`)**, **Late Spike (`period == M`)**, or **Poor/Unsecured Extreme (`0–1` single-print TPO)**.
  2. Measure the `t+1` and `t+1..t+5` probability that `High_t` / `Low_t` is breached when it is a **Poor Extreme (`0–1` TPO)** vs an **Excess Tail (`>= 2` TPOs)**, and test whether clustered Poor Lows (`>= 2–3` in 5 days) predict elevated left-tail drawdown.

Conflicts:
  - None; explicitly corrects the 1990 1st edition's sole focus on excess tails by adding the symmetric treatment of Poor/Unsecured Highs and Lows (`Ch. 7, p. 324`).
```

---

### Method 2B.3 — Dalton High-Volume Areas (`HVA`), Low-Volume Areas (`LVA` / "Balloon Surface"), Intraday Ledges & Late-Day Spike Reference Points

```
Layer:
  2 (Volume-Attraction vs Volume-Rejection Zones, Intraday Ledge Shelves & Late-Day Spike Boundaries)

Method name:
  Dalton High-Volume Area (HVA Slowing/Attraction Nodes) vs Low-Volume Area (LVA "Balloon Surface" Rejection/Acceleration Zones), Multi-Period Flat Ledges & Late-Day Spike Reference Points

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent"), pp. 129–144, 247–252 (pdf pp. 149–164, 267–272), Figures 4.39–4.47, 4.105–4.110; Appendix 2, pp. 335–339.

What it claims to identify or do:
  Distinguishes how price behaves at **High-Volume Areas (`HVA`)** versus **Low-Volume Areas (`LVA`)**, defines **Ledges** (`>= 3–4` consecutive 30m periods halting at the exact same price level), and establishes **Late-Day Spike Boundaries (`[Spike_Bottom, Spike_Top]`)** from final-period breakouts.

Exact rule:
  1. High-Volume Areas (`HVA`, pp. 131–137, 143–144, Figs. 4.40–4.43):
     - Definition: Contiguous price cluster inside the session's Volume/TPO profile containing the highest concentration of `%Vol` (e.g., `3–6` price bins holding `>= 35%–55%` of total session volume in `Figs. 4.40, 4.42`, centered around VPOC/POC).
     - Structural Property: High volume represents past fair-value acceptance by multiple participants; therefore **HVAs attract price and slow down directional movement** (`p. 132, 134`).
     - Order-Placement Rule (`p. 134, 143–144`): Because HVAs slow price and allow time to transact, place resting entry or profit-taking limit orders **within** the HVA (never in front of it if seeking maximum fill location).
  2. Low-Volume Areas (`LVA` / "Surface of a Balloon", pp. 137–144, Figs. 4.44–4.47):
     - Definition: Contiguous price zone with minimal `%Vol` (`<= 1%–3%` per bin, corresponding to single-print tails, mid-profile single-print stems, or prior gap zones).
     - Structural Dual-Regime Property ("Surface of a Balloon", `p. 138`):
       a. **Initial Probe (Rejection):** Like a finger poking the surface of an inflated balloon, the first probe into an LVA meets resilient resistance/support and bounces swiftly away -> place resting limit orders **in front of** the LVA (`p. 138, 143–144`).
       b. **Penetration & Double-TPO Acceptance (Acceleration):** If aggressive OTF activity **pierces the LVA and builds double TPO prints (acceptance) inside/beyond it**, the balloon bursts and price **accelerates swiftly all the way through the remainder of the LVA** to the next HVA (`pp. 138–143, Fig. 4.47`).
  3. Intraday & Multi-Day Ledges (`Ledge_Level`, pp. 129–130, Fig. 4.39):
     - Definition: A flat horizontal shelf where **`>= 3` (typically `3–4+`) consecutive 30-minute TPO periods** stop at the exact same High price (Upper Ledge) or Low price (Lower Ledge) within `<= 1` tick, leaving an anomalous half-chopped profile (frequently formed when a `P`-shape short-covering rally or `b`-shape long-liquidation break stalls).
     - Two Structural Resolutions (`p. 130`):
       - **Breakout:** If price breaks `"more than a few ticks off the ledge"` in the direction of the prior impulse, enter initiatively with the breakout.
       - **Hold & Fill:** If the ledge holds against repeated tests and rotates away, trade the rotation back through the stem to "fill in" the missing half of the distribution.
  4. Late-Day Spike Reference Points (`[Spike_Bottom, Spike_Top]`, pp. 247–252, Figs. 4.105–4.110):
     - Definition: When the market breaks sharply away from the established Value Area during the final 30–60 minutes of RTH (`L/M` periods, `15:00–16:00 ET`), preventing confirmation of a tail (`p. 14, 247`):
       - **Buying Spike (Upward):** `Spike_Bottom` = High of the pre-breakout balanced profile (or base of the breakout period `L/M` where single prints begin); `Spike_Top` = Session High (`High_t`).
       - **Selling Spike (Downward):** `Spike_Top` = Low of the pre-breakout balanced profile; `Spike_Bottom` = Session Low (`Low_t`).
     - **First-Probe-Only Validity Rule (`p. 252, Fig. 4.110`):** On Day `t+1`, `Spike_Top` and `Spike_Bottom` act as valid support/resistance **ONLY on the first price probe**. Multiple probes within the same 30-minute period or **double TPO prints** building beyond the spike extreme immediately cancel the spike reference level!

Timeframes it applies to:
  Intraday 30-minute TPO periods (`A..M`) and Day `t` $\to$ Day `t+1` level transfer.

Inputs needed:
  Volume-at-Price (`%Vol`) and 30-minute TPO matrix from 1-minute SPY OHLCV bars (`spy_1m_2016_2023_panel.parquet`).

Parameters the author leaves open:
  - Exact `%Vol` quantile thresholds defining HVA (`top 25%` of price bins) vs LVA (`bottom 20%` of price bins or `n_TPO == 1`).
  - Minimum late-day extension size in `L/M` periods to classify as a Late-Day Spike (`>= 0.25 * IB_Width` or `>= 3` single-print bins in `L/M`).

How the author says to confirm it:
  - Cross-check LVA zones against TPO single-print stems (`Appendix 2, pp. 336–339`): require both low `%Vol` and low TPO count (`1–2` TPOs) so opening-bell volume spikes do not create false HVAs.

Author's claimed result, if any:
  - Empirical illustrations on Treasury Bonds, Gold, and S&P 500 (`Figures 4.39–4.47, 4.105–4.110`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2016–2023`):
  1. Test whether first probes into prior-day LVAs reverse faster than probes into HVAs, and whether double-TPO penetration of an LVA accelerates traversal speed across the remaining LVA ticks ("Balloon Surface" hypothesis).
  2. Test the 6 Late-Day Spike next-day opening scenarios (`Method 4B.51`) and the First-Probe-Only rule.

Conflicts:
  - None.
```

---

### Method 2B.4 — Dalton Multi-Day Bracket Extremes (4 Rules of Bracket Trade Location) & Regime-Conditional Anchor Hierarchy (Day-Timeframe Mechanical References vs OTF Visual Destinations)

```
Layer:
  2 (Multi-Day Bracket Boundaries & Regime-Conditional Reference Hierarchy)

Method name:
  Dalton Multi-Day Bracket Identification (4 Rules of Bracket Trade Location) & Regime-Conditional Reference Hierarchy (Day-Timeframe Mechanical Anchors: Open, Halfback, Unched/Settle, ONH/ONL vs OTF Visual Destinations: Bracket H/L, Unfilled Gaps, 200-DMA)

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent — Section II: Long-Term Trading"), pp. 183–214 (pdf pp. 203–234), Figures 4.75–4.92; Ch. 7 ("Master"), pp. 305, 317–321 (pdf pp. 325, 337–341), Figures 7.6, 7.10.

What it claims to identify or do:
  1. Defines **Multi-Day Brackets (Balance Areas)** once `>= 3–6` consecutive sessions exhibit overlapping Value Areas (`pp. 184, 193, 202, Figs. 4.76–4.81`) and enforces the **Four Rules of Bracket Trade Location** (`pp. 189–192, Fig. 4.81`), including the empirical observation that markets retest a bracket extreme **an average of `3 to 5 times`** before breaking out with confidence (`p. 190`).
  2. Resolves a critical structural error made by intraday traders (`Ch. 7, pp. 317–321`): **which reference levels matter depends strictly on whether Day-Timeframe (2-TF) or Other-Timeframe (OTF 1-TF) participants control the session**. When Day-Timeframe rotation dominates, mechanical anchors (**`Open_t`**, **`Halfback`**, **`Unched / Prior Settle`**, **`ONH/ONL`**, **`PDH/PDL`**) govern turns; when OTF directional conviction dominates, OTF algorithms/institutions **completely ignore `Halfback`, `Unched`, and `ONH/ONL`** and drive directly toward **Visual Bar-Chart Destinations (`Multi-Day Bracket High/Low`, `Weekly/Monthly Extremes`, `Unfilled RTH Gaps`, `200-DMA`)**.

Exact rule:
  Part A — Multi-Day Bracket Identification & 4 Rules of Bracket Trade Location (pp. 183–192, Figs. 4.76–4.81):
  1. Bracket Detection (`>= 3–6` Overlapping Value Days, `pp. 184, 193, 202`):
     - When `N_bal >= 3` consecutive sessions rotate back and forth with overlapping Value Areas (no net directional value migration):
       - `Bracket_VAH` = upper cluster of recurring daily `VAH`s (`Fig. 4.79`).
       - `Bracket_VAL` = lower cluster of recurring daily `VAL`s (`Fig. 4.79`).
       - `Bracket_Top` = recurring excess price highs $\max_{j \in \text{bracket}} \text{High}_j$ (`Fig. 4.80`).
       - `Bracket_Bottom` = recurring excess price lows $\min_{j \in \text{bracket}} \text{Low}_j$ (`Fig. 4.80`).
       - `Bracket_Mid` = $(\text{Bracket\_Top} + \text{Bracket\_Bottom}) / 2$.
  2. The Four Rules of Bracket Trade Location (`pp. 189–192, Fig. 4.81`):
     - **Rule 1 (Ban Middle-of-Bracket Entries):** Responsive entries are permitted ONLY in the upper extreme zone `[Bracket_VAH, Bracket_Top]` (Short) or lower extreme zone `[Bracket_Bottom, Bracket_VAL]` (Long), verified by OTF rejection (tail / lack of range extension). **Strictly forbid entries near `Bracket_Mid`** (where upside and downside distance are 1:1, destroying reward-to-risk, `p. 190`).
     - **Rule 2 (`3 to 5` Retests Law — Never Chase a Missed Turn):** If you miss a responsive turn at a bracket extreme, do not chase into the middle; wait for the retest. *"Over a large sample size, a market stops and tests a bracket extreme an average of three to five times before breaking out with confidence."* (`p. 190`)
     - **Rule 3 (Oscillating Traversal Path):** Markets rarely travel in a straight line from `Bracket_Top` to `Bracket_Bottom`; expect internal rotation (`Top -> Middle -> Top -> Middle -> Bottom`, `p. 190`).
     - **Rule 4 (Never Pre-Emptively Fade a Breakout Without Rejection):** Never short at `Bracket_Bottom` or buy at `Bracket_Top` hoping it breaks out; wait for confirmed acceptance (`double TPOs` + volume) outside the bracket (`p. 192`).

  Part B — Regime-Conditional Reference Level Hierarchy (Ch. 7, pp. 317–321, Figs. 7.6, 7.10):
  Condition reference selection on Layer 1 Conviction State (`1B.1–1B.3`):
  1. **When Day-Timeframe / 2-TF Rotational Control Dominates (`OAIR`, `ORR`, `Normal`, `Nontrend`, `Neutral-Center`):**
     Activate **Day-Timeframe Mechanical Reference Levels (`pp. 317–319`)**:
     - `Open_t`: The `09:30 ET` opening print (gauge of intraday bull/bear control).
     - `Halfback_t(m)` = $(\text{High}_t(m) + \text{Low}_t(m)) / 2$: Exact running 50% midpoint of the current day's RTH range up to minute $m$ (or morning IB range).
     - `Unched` (`Prior Pit Settle` = $\text{Close}_{t-1}$): Prior day's `16:00 ET` closing price.
     - `ONH_t` / `ONL_t`: Overnight (`16:00–09:29 ET`) High and Low.
     - `PDH` / `PDL` and `[VAL_{t-1}, POC_{t-1}, VAH_{t-1}]`.
  2. **When Other-Timeframe (OTF / 1-TF) Directional Control Dominates (`Open-Drive`, `Open-Test-Drive`, `Balance Breakout`, `Trend / Double-Distribution Day`):**
     - **Suppress Responsive Fades at `Halfback`, `Unched`, and `ONH/ONL`** (*"When the longer timeframe shows dominance, the trader must look beyond the short-term mechanical benchmarks... stepping in front of a train"*, `pp. 317–318`).
     - Activate **OTF Visual Bar-Chart Destination Levels (`pp. 318–321, Figs. 7.6, 7.10`)**:
       a. `Multi-Day Bracket High / Low` (`Bracket_Top`, `Bracket_Bottom`) and `Weekly / Monthly Highs & Lows`.
       b. `Unfilled RTH Gaps` ($\text{Open}_\tau > \text{High}_{\tau-1}$ or $\text{Open}_\tau < \text{Low}_{\tau-1}$ from prior days/weeks, `p. 318, Fig. 7.6`).
       c. `Common-Knowledge Moving Averages` (specifically the **`200-Day Simple Moving Average (SMA200)`**, `p. 319`).

Timeframes it applies to:
  Intraday 1-minute / 30-minute execution conditioned on Daily and Multi-Day (`3–20` day) bracket structure.

Inputs needed:
  Rolling daily `[Low_t, VAL_t, POC_t, VAH_t, High_t, Close_t]`, `SMA200`, unfilled RTH gap ledger, overnight `[ONL_t, ONH_t]`, and running intraday `Halfback_t(m)`.

Parameters the author leaves open:
  - Exact overlap threshold to declare `>= 3` days a Bracket (e.g., `Overlap(VA_t, VA_{t-1}) >= 30%–50%` or `|POC_t - Mean_POC| <= 0.5 * ATR_20`).

How the author says to confirm it:
  - Confirm whether `Halfback` / `ONH/ONL` will hold by checking Layer 1 Opening Conviction (`1B.2`) and One-Timeframing (`1B.3`): if the market is One-Timeframing after an `Open-Drive` or multi-day bracket breakout, expect `Halfback` and `ONH/ONL` to be sliced through without pause (`pp. 317–318`).

Author's claimed result, if any:
  - Markets test a bracket extreme an average of **`3 to 5 times`** before breaking out with confidence (`p. 190`) (`author's claim, unverified`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2016–2023`):
  1. Identify all multi-day brackets (`>= 3` overlapping VA days) and count the empirical distribution of extreme tests before breakout.
  2. Compare the intraday reaction/reversal probability at `Halfback`, `Unched`, and `ONH/ONL` on `2-TF Rotational Days` vs `1-TF OTF Drive Days` (`Ch. 7, pp. 317–319` hypothesis).

Conflicts:
  - None.
```

---

## Part III — Layer 3: Participation, Tempo, Time Acceptance, TPO Imbalance & Overnight Inventory (`3B.1–3B.4`)

### Method 3B.1 — Dalton Fundamental Auction Equation ($\text{Price} \times \text{Time} = \text{Value / Volume}$), Time as Regulator ("Enough Time vs Too Much Time") & Climax Elongation Filter

```
Layer:
  3 (Time Acceptance vs Time Exhaustion, Auction Tempo & Single-Price Volume Distortion Filter)

Method name:
  Dalton Fundamental Auction Equation (Price x Time = Value/Volume), "Logic -> Time -> Structure" Information Hierarchy, Time-Exhaustion Stall Filter (> 1 Period / >= 10 TPO Pile-Up at Extreme) & Climax Profile Elongation Filter

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Preface, p. xiv; Ch. 3 ("Advanced Beginner"), pp. 34–38, 40–45 (pdf pp. 54–58, 60–65); Ch. 4 ("Competent"), pp. 101–105, 115–121 (pdf pp. 121–125, 135–141), Figure 4.23; Ch. 7 ("Master"), pp. 313, 324–325 (pdf pp. 333, 344–345), Figures 7.9, 7.12; Appendix 2 ("Volume vs. Time"), pp. 335–339 (pdf pp. 355–359), Figures A2.1–A2.2.

What it claims to identify or do:
  Formalizes **Time** as the market's structural regulator (`Price × Time = Value`, `pp. 34–38, 101`) inside a three-tier leading-to-lagging hierarchy:
  $$\textbf{Trading Logic (Impetus)} \longrightarrow \textbf{Time (Signal)} \longrightarrow \textbf{Structure (Confirmation)}$$
  Specifically quantifies the threshold between **Fast Rejection (`1` TPO)**, **Healthy Trend Elongation (`<= 4–6` TPOs wide)**, **Time Exhaustion / Acceptance Stall at a Reference Level (`> 1` full 30m period near an extreme with zero range extension, or `>= 10` TPO letters piling up at a single price while attempting to trend, `p. 104, 325 Fig. 7.12`)**, and **Too-Elongated Climax Profiles (`p. 313, Fig. 7.9`)**, while using TPO time-weighting to filter out false single-price volume spikes (`Appendix 2, pp. 336–337`).

Exact rule:
  1. Three-Regime Time-at-Price Regulator (`pp. 35–38, 101–105, 324–325`):
     Let $n_{\text{TPO}}(p)$ be the number of 30m periods transacting at price bin $p$, and $W_{\max}(k) = \max_p n_{\text{TPO}, 1..k}(p)$ be the maximum horizontal TPO width through period $k$:
     - **Regime A — Swift Rejection (`n_TPO(p) == 1` at extreme or interior stem):** Price advertised an opportunity that was immediately rejected (excess tail or LVA); strong support/resistance.
     - **Regime B — Healthy Trend Elongation (`2 <= W_max(k) <= 5` TPOs wide with progressive range extension, `p. 25, 313`):** Price is trending efficiently; value is being pulled consistently in the direction of price without stalling.
     - **Regime C — "Too Much Time" Directional Exhaustion (`p. 101, 104, 325 Fig. 7.12`):**
       Triggered during an attempted directional move or at a resistance/support level when EITHER:
       a. **30-Minute Stall Rule (`p. 104`):** Price rotates near the current directional extreme or reference level for **`> 1` full 30-minute period (`>= 2` periods)** without generating any new range extension; OR
       b. **10-TPO Pile-Up Rule (`p. 325, Fig. 7.12`):** Horizontal TPO count at a single price near the directional extreme accumulates to **`>= 10` TPOs** (and closes near that congested row with a poor/unsecured extreme, `0–1` single print).
       - *Action:* Time is signaling that OTF directional conviction has stalled and opposite inventory is accumulating — tighten stops or exit before structural double-TPO reversal confirms (`p. 38, 101`).
  2. "Too Elongated" Emotional Climax Filter (`Ch. 7, p. 313, Fig. 7.9`):
     - If a market has already been trending for multiple sessions and then experiences an unusually wide, hyper-elongated vertical range within a single emotional session (`R_t >= 2.0 * ATR_20` with thin TPO width across the entire vertical span), classify as **Too Elongated (Laggard Exhaustion Climax)** -> anticipate an imminent counter-trend liquidation/short-covering reversal rather than trend continuation (`p. 313`).
  3. Time-Filtered Volume Profile Normalization (`Appendix 2, pp. 336–339, Figs. A2.1–A2.2`):
     - When evaluating Volume-at-Price nodes (`2B.1`, `2B.3`), discount single-price volume spikes that occur during only `1` 30-minute TPO period (`n_TPO(p) == 1`, typically at `Open_t`, `Halfback`, `PDH/PDL`, or `ONH/ONL`, `p. 336`); require a valid HVA / VPOC to be supported by multi-period time residence (`n_TPO(p) >= 3`).

Timeframes it applies to:
  Intraday 30-minute TPO periods (`A..M`) and Daily End-of-Day Profile structure.

Inputs needed:
  30-minute TPO matrix, Volume-at-Price histogram, and trailing `ATR_20` from `spy_1m_2016_2023_panel.parquet`.

Parameters the author leaves open:
  - Exact range multiplier for a `"Too Elongated"` climax profile (`R_t / ATR_20 >= 2.0` vs top `5%` of range/TPO-width ratio).

How the author says to confirm it:
  - *"Logic creates the impetus, time generates the signal, and structure provides the confirmation."* (`p. 38, 101`). Confirm the time-stall signal (`> 1` period without RE or `>= 10` TPO pile-up) via Step 2 (`1-TF` breach of prior 30m high/low) and Step 3 (opposite double TPO prints, `1B.3`).

Author's claimed result, if any:
  - Illustrated on S&P 500 Dec 12, 2012 (`Figure 7.12, p. 325`: `10` TPOs wide at `1429.50` with poor top `1430.00` directly preceded a sharp multi-day sell-off).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2016–2023`), test whether intraday drives that stall for `>= 2` thirty-minute periods near an extreme (or accumulate `>= 10` TPOs at one price near the high/low) exhibit significantly higher reversal probability over the next `2–6` periods and on Day `t+1`.

Conflicts:
  - None.
```

---

### Method 3B.2 — Dalton Body-of-Profile TPO Count Imbalance (`Selling TPOs Above POC / Buying TPOs Below POC`) & "Selling Short-in-the-Hole / Buying Long-at-the-Top" Inventory Trap Detector

```
Layer:
  3 (Order-Flow / Time-at-Price Inventory Imbalance & Local Trap Detector)

Method name:
  Dalton Body-of-Profile TPO Count Ratio (Selling TPOs Above POC vs Buying TPOs Below POC, Excluding Single-Print Tails) and Counter-Intuitive "Selling Short-in-the-Hole / Buying Long-at-the-Top" Inventory Trap Detector

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 3 ("Advanced Beginner"), pp. 40–45 (pdf pp. 60–65), Figures 3.1–3.2; Ch. 4 ("Competent"), pp. 115–121 (pdf pp. 135–141), Figures 4.30–4.34; Ch. 7 ("Master"), pp. 304, 309–310 (pdf pp. 324, 329–330), Figures 7.4, 7.7–7.8.

What it claims to identify or do:
  Measures the balance of OTF buying versus OTF selling inside the **body of the Market Profile** (after stripping out single-print buying and selling tails at the extremes) by counting all TPO prints strictly **above** the Point of Control (`POC`) versus strictly **below** the `POC` (`pp. 42–44, Fig. 3.1`). Explains a profound, counter-intuitive auction mechanism (`pp. 43–45, Fig. 3.2`; `pp. 115–120`; `pp. 304, 309–310, Figs. 7.4, 7.7–7.8`):
  - **TPOs below the POC represent OTF Buying (`Buying TPOs`)**, and **TPOs above the POC represent OTF Selling (`Selling TPOs`)**!
  - Why? Because the POC is the **fairest price**. When price spends heavy time *below* the POC ($N_{\text{TPO, below}} > N_{\text{TPO, above}}$) **without** pulling the POC lower via downside range extension, day-timeframe locals are repeatedly **"selling short-in-the-hole"** (selling below fair value) while longer-term OTF buyers quietly absorb their supply at bargain prices (`p. 120, 304, 310`). Once local inventory gets "too short", price snaps upward (`Figs. 3.2, 7.8`). Conversely, heavy TPO count *above* the POC ($N_{\text{TPO, above}} > N_{\text{TPO, below}}$) without upside range extension means day traders are buying above fair value ("too long") while OTF sellers distribute supply, predicting a downward liquidation break!

Exact rule:
  At any intraday 30m checkpoint $K \in \{C, D, \dots, M\}$ or at session close (`K = M`):
  1. Locate the Point of Control $\text{POC}_K$ (`Method 2B.1`: longest horizontal TPO row closest to the current range midpoint $(\text{High}_K + \text{Low}_K)/2$).
  2. Strip Valid Single-Print Extremes (`p. 42, Fig. 3.1`):
     - Exclude all contiguous single-print buying tail bins at the bottom of the profile ($p \in \text{Buying\_Tail}_K$) and all contiguous single-print selling tail bins at the top of the profile ($p \in \text{Selling\_Tail}_K$).
     - *(Rule from `Figure 3.1*` footnote, `p. 43`: Single prints at the top/bottom that occurred in the final period $K$—lack of subsequent-period rejection—or single prints that are bridged/enclosed by multi-TPO rows above/below them are **included** in the TPO count).*
  3. Sum Body TPOs Above and Below $\text{POC}_K$ (`p. 42, Fig. 3.1`):
     - **Selling TPOs (Above POC):**
       $$N_{\text{sell, above}}(K) = \sum_{p > \text{POC}_K,\; p \notin \text{Selling\_Tail}_K} n_{\text{TPO}, 1..K}(p)$$
       *(Note: The TPO letters sitting directly ON the $\text{POC}_K$ line itself are excluded from both sums, `Fig. 3.1`).*
     - **Buying TPOs (Below POC):**
       $$N_{\text{buy, below}}(K) = \sum_{p < \text{POC}_K,\; p \notin \text{Buying\_Tail}_K} n_{\text{TPO}, 1..K}(p)$$
  4. Compute TPO Count Ratio & Net TPO Imbalance:
     - Standard Dalton Notation: $\text{TPO\_Ratio}_K = N_{\text{sell, above}}(K) \; / \; N_{\text{buy, below}}(K)$ (e.g., `30/47` in `Fig. 3.1`).
     - Normalized Net TPO Imbalance:
       $$\text{TPO\_Imb}_K = \frac{N_{\text{buy, below}}(K) - N_{\text{sell, above}}(K)}{N_{\text{buy, below}}(K) + N_{\text{sell, above}}(K)} \in [-1, +1]$$
       where $\text{TPO\_Imb}_K > 0$ indicates **Net Buying TPO dominance** (more time/TPOs below POC supported by OTF buyers) and $\text{TPO\_Imb}_K < 0$ indicates **Net Selling TPO dominance** (more time/TPOs above POC capped by OTF sellers).
  5. "Selling Short-in-the-Hole" vs "Buying Long-at-the-Top" Trap Signal (`pp. 43–45, 118–120, 304, 309–310, Figs. 3.2, 4.30–4.34, 7.4, 7.7–7.8`):
     - **Bullish "Short-in-the-Hole" Squeeze Signal:**
       - Market rotates in the lower half of the profile below $\text{POC}_K$, causing $N_{\text{buy, below}}(K) > N_{\text{sell, above}}(K)$ ($\text{TPO\_Imb}_K > +0.10$) while $\text{POC}_K$ refuses to migrate lower (and/or closes back near/above $\text{POC}_K$ with a Poor Low or Buying Tail).
       - Interpretation: Sellers are selling below the fairest price ("short in the hole") while OTF buyers accumulate -> predict upward rally / next-day bullish continuation (`Fig. 3.2` `13/21 -> 21/22 -> 30/47` rally; `Fig. 7.7–7.8` Friday short-in-the-hole -> Monday gap-up rally).
     - **Bearish "Long-at-the-Top" Liquidation Signal:**
       - Market rotates in the upper half of the profile above $\text{POC}_K$, causing $N_{\text{sell, above}}(K) > N_{\text{buy, below}}(K)$ ($\text{TPO\_Imb}_K < -0.10$) while $\text{POC}_K$ refuses to migrate higher (and/or leaves a Poor High or Selling Tail).
       - Interpretation: Day traders are buying above the fairest price ("too long") while OTF sellers distribute -> predict downward liquidation break (`Figs. 4.30–4.34` `13/23 -> 24/13 -> 52/39 -> 84/54` collapse).

Timeframes it applies to:
  Intraday 30-minute checkpoints (`K = C..M`, tracking running shifts like `13/21 -> 21/22 -> 30/47` in `Fig. 3.2` or `13/23 -> 24/13 -> 52/39` in `Figs. 4.30–4.32`) and End-of-Day (`16:00 ET`) to predict `t+1` opening gap and direction.

Inputs needed:
  30-minute RTH TPO matrix, $\text{POC}_K$, and single-print tail boundaries (`2B.2`).

Parameters the author leaves open:
  - Minimum imbalance threshold $|\text{TPO\_Imb}_K|$ to declare a significant TPO edge (e.g., `|N_buy - N_sell| >= 5` TPOs or `|\text{TPO\_Imb}_K| >= 0.10`).

How the author says to confirm it:
  - Track the **intraday trajectory** of `(POC_K, TPO_Ratio_K)` across successive 30m periods (`pp. 43–45, Fig. 3.2`, `pp. 115–120, Figs. 4.30–4.34`): if $\text{POC}_K$ holds steady or steps higher while $N_{\text{buy, below}}$ swells, OTF buyers are absorbing all below-value supply.
  - Combine with Tail and Range Extension direction to form the `3 to I` and `2I to 1R` Special Situations (`Method 4B.50`).

Author's claimed result, if any:
  - Core component of the `3 to I` (`94%` next-morning continuation, `0%` worse than prior VA) and `2I to 1R` (`71%` next-morning continuation, `0%` worse) CBOT Treasury Bond study (`p. 243`, see `Method 4B.50`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days):
  1. Compute exact EOD `TPO_Ratio_M` (`Selling_TPOs_Above_POC / Buying_TPOs_Below_POC`) and intraday `TPO_Ratio_K` at `11:00, 12:00, 14:00, 15:30 ET` for every session.
  2. Test whether days with heavy below-POC buying TPOs (`TPO_Imb > +0.10`, "short-in-the-hole" without downward POC collapse) outperform days with heavy above-POC selling TPOs (`TPO_Imb < -0.10`, "long-at-the-top") over the final hour and on Day `t+1`.

Conflicts:
  - **Erratum #56 (`Ch. 4, pp. 116–118 / pdf pp. 136–138`, `Figures 4.30–4.32`):** `Figure 4.30` is mislabeled `9:30 a.m.` after three 30-minute periods (`A, B, C`) and places the `<` POC marker at `99 0/32` instead of `98 31/32` (closest to the true range center `98 31.5/32`), which shifts the printed `13/23` TPO count ratio in `Figure 4.30`.
```

---

### Method 3B.3 — Dalton Additive 30-Minute Rotation Factor (`RF`), Running Split-Profile POC Migration & 45-Degree Close Line

```
Layer:
  3 (Intraday Rotational Momentum, Value-Migration Velocity & Auction Turning-Point Verification)

Method name:
  Dalton Additive 30-Minute Rotation Factor (RF), Running Split-Profile POC Migration Diagnostic & 45-Degree Period-Close Trajectory

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent"), pp. 104, 112–121, 147 (pdf pp. 124, 132–141, 167), Figures 4.23, 4.28–4.34; Ch. 7 ("Master"), p. 309 (pdf p. 329), Figure 7.7; Appendix 2, p. 338 (pdf p. 358).

What it claims to identify or do:
  1. Quantifies cumulative intraday rotational direction across 30-minute TPO periods via the **Rotation Factor (`RF`, `pp. 112–114, Figs. 4.28–4.29`)**, scoring both the period-over-period High trajectory and Low trajectory in `{-1, 0, +1}`.
  2. Diagnoses mid-session regime shifts in real time via a **Running Split Profile (`pp. 104, 115, 338`)**—splitting the Market Profile into a fresh sub-profile at any structural inflection (tail, range-extension breakout, or `1-TF` breach) to track whether the post-inflection `POC` is migrating up or down—and the **45-Degree Period-Close Line (`Ch. 7, p. 309, Fig. 7.7`)**.

Exact rule:
  1. Exact Additive Rotation Factor Algorithm (`RF_K`, pp. 112–114, Figs. 4.28–4.29):
     For each completed 30-minute RTH period $k \in \{2, 3, \dots, K\}$ (`B` through current period `K`, up to `M = 13`):
     - **Period Top Score ($r_{\text{top}, k} \in \{-1, 0, +1\}$):**
       $$r_{\text{top}, k} = \begin{cases} +1 & \text{if } H_k > H_{k-1} \text{ (higher high)} \\ 0 & \text{if } H_k = H_{k-1} \text{ (equal high)} \\ -1 & \text{if } H_k < H_{k-1} \text{ (lower high)} \end{cases}$$
     - **Period Bottom Score ($r_{\text{bot}, k} \in \{-1, 0, +1\}$):**
       $$r_{\text{bot}, k} = \begin{cases} +1 & \text{if } L_k > L_{k-1} \text{ (higher low)} \\ 0 & \text{if } L_k = L_{k-1} \text{ (equal low)} \\ -1 & \text{if } L_k < L_{k-1} \text{ (lower low)} \end{cases}$$
     - **Single-Period Rotation Score ($r_k \in \{-2, -1, 0, +1, +2\}$):**
       $$r_k = r_{\text{top}, k} + r_{\text{bot}, k}$$
       *(Note: $r_k = +2$ on a strict `1-TF Bullish` higher-high & higher-low bar; $r_k = -2$ on a strict `1-TF Bearish` lower-high & lower-low bar; $r_k = 0$ on an Inside Bar $[r_{\text{top}}=-1, r_{\text{bot}}=+1]$ or Outside Bar $[r_{\text{top}}=+1, r_{\text{bot}}=-1]$).*
     - **Cumulative Rotation Factor through Period $K$:**
       $$\text{RF}_K = \sum_{k=2}^{K} r_k \in [-2(K-1), +2(K-1)]$$
       (For a 13-period RTH session `A..M`, $\text{RF}_{13} \in [-24, +24]$).
  2. Running Split-Profile POC Migration Diagnostic (`pp. 104, 115–120, 338, Figs. 4.30–4.34`):
     - Whenever an intraday structural event occurs at period $k^*$ (a `1-TF` breach per `1B.3`, a Range Extension breakout, or an Afternoon auction turn), compute two separate profiles:
       - Pre-inflection profile $\mathcal{P}_{1..k^*} \implies \text{POC}_{\text{pre}}$
       - Post-inflection running split profile $\mathcal{P}_{k^*..K} \implies \text{POC}_{\text{post}}(K)$
     - Compare $\Delta \text{POC}(K) = \text{POC}_{\text{post}}(K) - \text{POC}_{\text{pre}}$:
       - If $\Delta \text{POC}(K) < 0$ while cumulative $\text{POC}_{1..K}$ resets lower (`Figs. 4.30–4.34`), OTF sellers are successfully migrating value downward.
       - If price drops below $\text{POC}_{\text{pre}}$ in periods $k^*..K$ (`r_k < 0`) yet $\text{POC}_{1..K}$ refuses to drop and $N_{\text{buy, below}}$ expands (`3B.2`), sellers are failing to migrate value ("selling short-in-the-hole").
  3. 45-Degree Period-Close Trajectory (`Ch. 7, p. 309, Fig. 7.7`):
     - Track the 30-minute closing prints $\{C_A, C_B, \dots, C_M\}$ across the split/unsplit TPO chart:
       - Compute the linear regression slope $\beta_{\text{close}}$ of $C_k$ on period index $k \in \{1 \dots K\}$ normalized by $\text{IB\_Width}/K$.
       - When $C_k$ marches upward along a steady $\sim +45^\circ$ diagonal ($C_k \ge C_{k-1}$ for majority of periods, as in `Fig. 7.7` periods `C` through `N`) even inside a two-sided day, intraday buying pressure is steadily absorbing supply into the close.

Timeframes it applies to:
  Intraday 30-minute periods (`B..M`) and Daily End-of-Day LTAR aggregation (`1B.4`).

Inputs needed:
  30-minute RTH Highs, Lows, Closes (`H_k, L_k, C_k` for `k = A..M`) and 30-minute TPO matrix.

Parameters the author leaves open:
  - Minimum `|RF_13|` magnitude to classify as strongly directional vs neutral (e.g., `RF >= +4` Bullish, `RF <= -4` Bearish, `|RF| <= 3` Balanced).

How the author says to confirm it:
  - Never use `RF` in isolation (`p. 147`): weight `RF` alongside Range Extension, Tails, and Value-Area Placement (`1B.4`), because a day that gaps sharply and rotates sideways can have `RF == 0` despite strong value migration, while a choppy day can have `RF > 0` inside a lower Value Area.

Author's claimed result, if any:
  - Standard CBOT LTAR metric (`Figures 4.28–4.29, 4.65–4.74, 7.7`).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days), compute intraday $\text{RF}_K$, $\Delta\text{POC}(K)$, and $\beta_{\text{close}}$ at every 30-minute bar and evaluate their incremental predictive power for afternoon and `t+1` returns.

Conflicts:
  - None.
```

---

### Method 3B.4 — Dalton Overnight Inventory Imbalance (`Net Long / Net Short / Neutral` vs Prior Pit Settle) & Gladwell 5-Stage Participant Diffusion Cascade

```
Layer:
  3 (Overnight Inventory Positioning, Opening Liquidation-vs-Breakout Dynamics & Participant Lifecycle Stage)

Method name:
  Dalton Overnight Inventory Classifier (Net Long / Net Short / Neutral Relative to Prior RTH Pit Settle -> Opening Adjustment vs Non-Adjustment Strength Signal) & Gladwell 5-Stage Participant Diffusion Model (Innovators -> Early Adopters -> Early Majority -> Late Majority -> Laggards)

Source:
  James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 7 ("Master"), pp. 298–301, 305–307, 311–313, 321 (pdf pp. 318–321, 325–327, 331–333, 341), Figure 7.5 (citing Malcolm Gladwell, The Tipping Point, 2000).

What it claims to identify or do:
  1. Classifies **Overnight (`16:00–09:29 ET`) Inventory** as **Net Long**, **Net Short**, or **Neutral** using the **prior day's `16:00 ET` RTH Settle/Close ($\text{Settle}_{t-1}$)** as the mechanical anchor (`pp. 305–307, Fig. 7.5`). Because overnight electronic volume is typically `<= 25%` of RTH pit volume and is dominated by shorter-term/weaker-hand traders (`p. 305`), an extreme Net Long or Net Short overnight inventory predicts **two testable opening regimes at `09:30 ET`**:
     - **Regime 1 (Standard Inventory Adjustment):** Shortly after the `09:30 ET` open, RTH counter-auctions back toward $\text{Settle}_{t-1}$ / $\text{POC}_{t-1}$ as weaker-hand overnight inventory liquidates (`pp. 305–306, Fig. 7.5`).
     - **Regime 2 (Non-Adjustment Extreme Strength Signal, `p. 307`):** If overnight inventory is heavily Net Long (`> Settle_{t-1}`) and the RTH market **refuses to adjust lower** after the open (`Open-Drive` or `OAOR` acceptance higher), that refusal to liquidate proves **exceptionally strong OTF conviction** -> trade with the breakout!
  2. Maps auction participants across a **5-Stage Diffusion Cascade (`Innovators -> Early Adopters -> Early Majority -> Late Majority -> Laggards`, `pp. 299–301, 311–312, 321`)**, warning that once the **Laggards** (late momentum chasers + final forced short-coverers / long-liquidators) enter at an over-elongated extreme or visual target, nobody remains to push price further and the auction reverses.

Exact rule:
  Part A — Overnight Inventory Score & Opening Adjustment / Non-Adjustment Logic (pp. 305–307, Fig. 7.5):
  Let $\text{Settle}_{t-1} = \text{Close}_{t-1}$ (`16:00 ET` RTH close on Day `t-1`).
  1. Compute Overnight Inventory Position (`ON_Inv_t`):
     - Using overnight/pre-market bars (`16:00 ET` Day `t-1` to `09:29 ET` Day `t`) when available:
       $$\text{ON\_LongShare}_t = \frac{\sum_{m \in \text{ON}} V_m \cdot \mathbb{I}(P_m > \text{Settle}_{t-1})}{\sum_{m \in \text{ON}} V_m} \in [0, 1]$$
       $$\text{ON\_Imb}_t = 2 \cdot \text{ON\_LongShare}_t - 1 \in [-1, +1]$$
     - Using RTH-only bars (`09:30 ET` open relative to $\text{Settle}_{t-1}$ and $\text{ATR}_{20}$):
       $$\text{ON\_GapSettle}_t = \frac{\text{Open}_t - \text{Settle}_{t-1}}{\text{ATR}_{20, t-1}}$$
     - Classification:
       - **Net Long Overnight Inventory:** $\text{ON\_LongShare}_t \ge 0.70$ (or $\text{ON\_GapSettle}_t \ge +0.20$).
       - **Net Short Overnight Inventory:** $\text{ON\_LongShare}_t \le 0.30$ (or $\text{ON\_GapSettle}_t \le -0.20$).
       - **Neutral Overnight Inventory:** $0.30 < \text{ON\_LongShare}_t < 0.70$ (or $|\text{ON\_GapSettle}_t| < 0.20$).
  2. Two Testable `09:30–10:00 ET` Execution Branches (`pp. 305–307, Fig. 7.5`):
     - **Branch 1 — Standard Overnight Inventory Adjustment (Liquidation Fade):**
       - If `ON_Inv_t == Net Long` (or `Net Short`), AND `Open_t` is inside or near `Range_{t-1}` (not an `Open-Drive` breakout), AND the first `5–15` minutes (`09:30–09:45 ET`) fail to extend beyond `ONH_t` (`ONL_t`) and rotate back through `Open_t`:
       - Enter counter to the overnight move targeting an inventory adjustment back to $\text{Settle}_{t-1}$ and/or $\text{POC}_{t-1}$.
     - **Branch 2 — Non-Adjustment OTF Strength Signal (`p. 307`):**
       - If `ON_Inv_t == Net Long` (or `Net Short`) AND during the first `15–30` minutes (`A` period) price **refuses to adjust back toward $\text{Settle}_{t-1}$** (holds above `Open_t` / `High_{t-1}` via `Open-Drive` or `Open-Test-Drive` off `High_{t-1}` / `VAH_{t-1}`):
       - Cancel all fade attempts immediately; classify as **Extreme OTF Directional Conviction** and enter in the direction of the overnight move.

  Part B — 5-Stage Participant Diffusion Lifecycle Classifier (pp. 299–301, 311–313, 321):
  Map the current stage of a directional auction along the 5 Gladwell diffusion tiers:
  1. **Tier 1 — Innovators (`p. 299, 311`):** Act immediately at value extremes against the crowd, creating the initial `>= 2`-TPO single-print buying/selling tail (`2B.2`) or early `Open-Drive` (`1B.2`). Best trade location, lowest structural confirmation (`p. 37`).
  2. **Tier 2 — Early Adopters (`p. 300, 311`):** Enter on the initial Range Extension (`C/D` period breakout beyond `IB`) or multi-day Balance/Ledge Breakout (`4B.52`). High reward-to-risk before value completes its shift.
  3. **Tier 3 — Early Majority (`p. 300, 312`):** Enter during the middle `1-TF` body of a developing trend or after `double TPO` value acceptance (`4B.51`).
  4. **Tier 4 — Late Majority (`p. 300, 312`):** Enter after multiple days/periods of obvious trend once value has already migrated far from the origin.
  5. **Tier 5 — Laggards (`p. 300, 312–313, 321`):** Final momentum chasers + stubborn trapped shorts/longs forced to cover/liquidate at visual destinations (`Bracket H/L`, `Unfilled Gaps`), producing either a **Too-Elongated Climax Profile (`3B.1`)**, a **`P`/`b` stall (`1B.1`)**, or a **Poor/Unsecured High/Low (`2B.2`)**.
     - *Rule:* Never initiate new trend positions in Tier 5 (Laggard stage); liquidate existing trend positions into Tier 5 laggard buying/selling (`8B.24`, `8B.25`).

Timeframes it applies to:
  Overnight (`16:00–09:29 ET`) $\to$ First Hour of RTH (`09:30–10:30 ET`), plus multi-period/multi-day trend maturity (`Tier 1..5`).

Inputs needed:
  Prior RTH Close $\text{Settle}_{t-1}$, Prior POC $\text{POC}_{t-1}$, `09:30 ET` $\text{Open}_t$, `09:30–10:00 ET` 1-minute bars (and overnight bars if available).

Parameters the author leaves open:
  - Exact threshold separating moderate vs extreme overnight inventory imbalance (`|\text{ON\_GapSettle}_t| >= 0.20` vs `0.35 * ATR_20`).
  - Exact hold duration (`15m` vs `30m` `A` period) to declare "Non-Adjustment" at the open.

How the author says to confirm it:
  - Confirm an Overnight Inventory Adjustment (`Branch 1`) by checking whether the opening type is `Open-Rejection-Reverse` (`ORR`) or `Open-Test-Drive` (`OTD`) rejecting an overnight extreme (`pp. 65–69, 305–306`).
  - Confirm Non-Adjustment (`Branch 2`) by checking for an `Open-Drive` (`OD`) or `Gap Hold` (`1B.2`, `4B.53`) during `A` and `B` periods (`p. 307`).

Author's claimed result, if any:
  - Illustrated via `Figure 7.5` (`p. 306 / pdf p. 326`, two back-to-back Net Short overnight inventory days that both rallied immediately after the `09:30` pit open to liquidate overnight shorts back through prior settle).

How it could be measured:
  On `spy_1m_2016_2023_panel.parquet` (`2,012` days):
  1. Classify every morning at `09:30 ET` by `ON_GapSettle_t = (Open_t - Close_{t-1}) / ATR_{20, t-1}` (`Net Long`, `Net Short`, `Neutral`) and Opening Location (`Inside VA`, `Outside VA In Range`, `Outside Range`).
  2. Measure: (a) the baseline probability that `Settle_{t-1}` or `POC_{t-1}` is touched during `09:30–11:00 ET` (`Branch 1` inventory adjustment); and (b) the rest-of-day trend continuation return when `ON_Inv_t` is `Net Long` (`Net Short`) and the first 30 minutes (`A` period) **refuse to retrace** toward `Settle_{t-1}` (`Branch 2` non-adjustment strength signal).

Conflicts:
  - None.
```

---

## Part IV — Direct Top-Down Implementation Specification for Claude (`2016–2023` Condition Map on `spy_1m_2016_2023_panel.parquet`)

To execute Step 1 (**The Top-Down Condition Map: Layers 1 → 2 → 3**) before any strategy or option replay is chosen, build a single causal daily + intraday Market Profile state table over `D:\0dte\market_data\spy_1m_2016_2023_panel.parquet` (`783,264` 1-minute bars, `2,012` trading days, `2016-01-04` to `2023-12-29`):

1. **Daily RTH Market Profile Engine (`09:30–16:00 ET`, 13 thirty-minute periods `A..M` per day):**
   - Discretize each session onto a `$0.05` price grid (and verify robustness at `0.02%` relative tick width).
   - Compute exact **Layer 2 (`2B.1–2B.4`)** structural references at `10:00 ET` (`A`), `10:30 ET` (`A+B = IB`), `12:00 ET` (`A..E`), and `16:00 ET` (`A..M`):
     - `POC_t` (longest TPO row closest to `(High_t + Low_t)/2`), `VAL_t`, `VAH_t`, `VA_Width_t` via the exact **Dual-Price Stepwise 70% Algorithm (`2B.1`)** (both TPO and Volume versions).
     - `Buying_Tail_t` and `Selling_Tail_t` (`>= 2` single-print TPOs in periods `A..L`, excluding final period `M`, `2B.2`) vs **`Poor_High_t` and `Poor_Low_t` (`0–1` single-print TPO, `2B.2`)** and trailing 5-day poor-low/high cluster count (`C_poor_low_5`, `C_poor_high_5`).
     - `Mid_Single_Prints_t`, `Ledge_t` (`>= 3` consecutive 30m periods at equal H or L within 1 tick, `2B.3`), and `Late_Spike_t` (`L/M` period breakout away from value, `2B.3`).
     - Multi-Day Bracket status (`>= 3` overlapping VA days, `Bracket_Top`, `Bracket_Bottom`, `Bracket_VAH`, `Bracket_VAL`, `2B.4`), `Halfback_t(m)`, `Unched` (`Close_{t-1}`), `SMA200`, and Unfilled RTH Gaps.
2. **Layer 3 (`3B.1–3B.4`) Participation, Time, TPO Imbalance & Overnight Inventory Features:**
   - `TPO_Sell_Above_POC`, `TPO_Buy_Below_POC`, `TPO_Ratio`, and `TPO_Imb` (`3B.2`, excluding single-print tails), plus the **"Short-in-the-Hole"** (`TPO_Imb > +0.10` with non-falling POC) and **"Long-at-the-Top"** (`TPO_Imb < -0.10` with non-rising POC) flags.
   - Additive 30-minute **Rotation Factor (`RF_K`, `3B.3`)**, **Running Split-Profile POC Migration (`3B.3`)**, and **45-Degree Period-Close Slope (`3B.3`)**.
   - **Time-Exhaustion Stall Flag (`3B.1`):** `> 1` full 30m period near extreme without RE, or `>= 10` TPO letters at a single price near the extreme, plus **Too-Elongated Climax Flag** (`R_t >= 2.0 * ATR_20` after multi-day trend).
   - **Overnight Inventory (`ON_GapSettle_t = (Open_t - Close_{t-1}) / ATR_{20, t-1}`, `3B.4`)** classified into `Net Long`, `Net Short`, `Neutral`, and split at `10:00 ET` into `Branch 1 (Opening Adjustment)` vs `Branch 2 (Non-Adjustment Strength)`.
3. **Layer 1 (`1B.1–1B.4`) Top-Down Regime, Direction & Conviction State Labels:**
   - Multi-timeframe **One-Timeframing (`1-TF Bullish`, `1-TF Bearish`) vs Two-Timeframing (`2-TF Bracket`)** on **Weekly, Daily, and Intraday 30m bars (`1B.3`)**.
   - Prior-day **LTAR Attempted Direction (`Up`, `Down`, `Neutral`)** and **`Table 4.1` 30-Row Directional Performance cell (`1B.4`)**, explicitly flagging **Day-Timeframe Mirages (`Row 26`: `Attempted Down + Lower Vol + Higher VA`)**.
   - Morning **`3 × 2` Opening-vs-Prior-Day Matrix (`Open Within VA`, `Outside VA In Range`, `Outside Range` $\times$ `Acceptance vs Rejection`, `1B.2`)** and **4 Opening-Conviction Archetypes (`OD`, `OTD`, `ORR`, `OAIR`, `OAOR`, `1B.2`)** at `10:00 ET` and `10:30 ET`.
   - End-of-day **7 Structural Day Types (`Nontrend`, `Normal`, `Neutral-Center`, `Normal Variation`, `Neutral-Extreme`, `Double-Distribution Trend`, `Standard Trend`) + `P`/`b` Short-Covering/Long-Liquidation profiles (`1B.1`)**.
4. **Condition-Map Reporting Outputs (Before Any Strategy Selection):**
   - For each Layer 1 → 2 → 3 condition cell (`2016–2019` vs `2020–2023`, keeping `2024–2025` lockbox and `2025–2026` Massive holdout 100% sealed): report sample size $N$, empirical transition probabilities, intraday range multiplier (`R_t / IB_Width`), `A`-period extreme survival rate, rest-of-day (`10:00/10:30 -> 16:00 ET`) directional drift & MAE/MFE, and next-day (`t+1` first 90m and close) continuation vs mean-reversion distribution.
