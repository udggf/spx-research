# Book #9 Standalone Extraction Inbox — Toby Crabel (*Day Trading with Short Term Price Patterns and Opening Range Breakout*, 1990)

> **Status:** Standalone parallel extraction inbox (`_INBOX_book9_crabel.md`). Do NOT edit `BOOKS_L*.md` or `BOOKS_INDEX.md` directly — ready for review and clean sequential merge into `BOOKS_L2`, `BOOKS_L3`, `BOOKS_L4`, `BOOKS_L6`, `BOOKS_L8`, and `BOOKS_INDEX.md`.
> **Source PDF:** `C:\Users\ZheZheng Xin\Downloads\Day Trading With Short Term Price Patterns and Opening Range Breakout (Toby Crabel) (z-library.sk, 1lib.sk, z-lib.sk) (1).pdf` (Traders Press, Inc., 1990, ISBN 0-934380-17-1; 298-page PDF with full embedded OCR text layer + visual verification of 11 key S&P 500 quantitative table pages via `sp_tables.pdf`).
> **Audit Scope:** Full read of Introduction, all 5 Sections / 35 Chapters (`pdf pp. 1–290`), and Appendix "Concepts and Definitions" (`pdf pp. 291–297`), PLUS visual verification of every core S&P 500 futures (`1982–1988`) table (`pdf pp. 32, 87, 110, 114, 120, 121, 174, 181, 182, 198, 248`).
> **Extracted Methods:** **11 methods** across Layers `L2` (`1`), `L3` (`4`), `L4` (`4`), `L6` (`1`), `L8` (`1`). *(L1 is FROZEN; no L5 option structures, L7 execution algos, or L9 journaling covered.)*
> **Target System Fit:** Provides the canonical pure-price, zero-discretion **intraday S&P 500 Opening Range Breakout (`ORB`), `Stretch`, Contraction/Expansion (`NR4`/`NR7`/`2BarNR`/`3BarNR` vs `WS4`/`WS7` fade), S&P Gap-ORB, Hook Day, and `5–10 min` S&P Getaway/Time-Stop** framework — directly complementing our volume-heavy Books #2–#5 and options-focused Book #8.

---

## Ready-to-Merge `BOOKS_INDEX.md` Row

```markdown
| 9 | *Day Trading with Short Term Price Patterns and Opening Range Breakout* | Toby Crabel | 1st ed., Traders Press, Inc. (1990), ISBN 0-934380-17-1 (298-page PDF; direct S&P 500 futures tables `1982–1988`) | Full read of Intro, all 5 Sections / 35 Chapters & Glossary (`pdf pp. 1–297`) + visual verification of 11 core S&P 500 tables: **10-Day `Stretch` & `ORB`/`ORBP`**, `Moves-Away-From-Open` (`0%/50%/100%` close-beyond probabilities), **Contraction/Expansion Principle** (`NR4`/`NR7`/`ID`/`ID-NR4`/`2BarNR`/`3BarNR`/`4BarNR`/`8BarNR` vs **`WS4`/`WS7` Expansion Fade** — `$710k vs $102k` `7×` gross-profit proof), **Early Entry (`EE` Type 1 & 2) + `EE Failure`** + Trend Day classifier, **Doji (`<= 20%` range) / `Doji+NR4` / `3 & 5-Segment`** prior-bar filters, **Multi-Day `(+/-)` Close-Open Matrix + `5-of-6` Daily Bias + Counter-Move Balance**, Contraction-Filtered ORB & `3/8–1/2` pullback / `5m` climax entries, **S&P 500 Opening Gap + ORB Continuation** (proving S&P continues gaps while Bonds/Commodities fade them) + `2-Tick` Gap-Re-Entry Reversal, **Bear Hook & Bull Hook** ORB setups, **4-Rule Upthrust/Spring** (with S&P `73%` short-trap warning), Intraday Elapsed-Time Size Decay, and **S&P `5–10m` Breakeven / Getaway Clock & Overnight-Hold Exit Rules**. (**11 methods**) | L2, L3, L4, L6, L8 | **Gold-standard pure-price intraday S&P 500 mechanical framework**, massively expanding Weis's partial borrow (`Method 3.19`) with exact `Stretch`, `ORBP`, `WS4`/`WS7` fade, S&P Gaps, Hooks, and intraday timing/exit rules. **CRITICAL CAVEATS:** (1) **1982–1988 Bull-Market & Fixed-Point Scaling Trap:** Crabel's S&P futures traded around `150–300` index pts (`80` Crabel pts = `0.80` index pts ≈ `0.3%–0.4%`; `160` pts = `1.60` index pts ≈ `0.6%–0.8%`), AND `1982–1988` had a massive upward drift (making downside ORB control `49%` and daily Upthrust shorts fail `73%`!). Every fixed-point threshold MUST be converted to **% of spot, `Stretch`, or `ATR(10)`** and tested separately in `2022` (bear) vs `2023` (bull); (2) **Gross Profits Only:** ALL book tables exclude slippage, commissions, and stop-losses (author explicitly warns breakout stop-orders incur heavy momentum slippage and instructs readers to compare every pattern against Ch. 3's Control table and never run raw tables blindly); (3) **Pre-Globex RTH Open:** Tested strictly on pit day-session opens (author notes T-Bond night session reduced trendiness, `pdf p. 136`) -> use `09:30 ET` RTH open on `SPY`/`MES`, testing Globex overnight range as an explicit conditioning variable. |
```

---

## Layer 2 — Intraday Opening-Range & Volatility-Expansion Levels

### Method B9.L2.1 — Crabel `Stretch` Formula, `ORB` / `ORBP` Levels, `Pioneer Range` & `Moves-Away-From-Open` Reference Tiers

```text
Layer: 2 (cross-ref L0 09:30 ET RTH open, L3 Methods B9.L3.1–B9.L3.2, L4 Methods B9.L4.1–B9.L4.3)
Method name: 10-Day `Stretch` Calculation, `ORB`/`ORBP` Trigger Levels, `Pioneer Range` & `Moves-Away-From-Open` (`0% / 50% / 100%`) Reference Grid
Source: Crabel (1990), Ch. 1 "Opening Range Breakout I" (pdf pp. 13–14, 18), Ch. 3 "Moves Away From the Open — Critical Points" (pdf pp. 27–38, visually verified S&P table on pdf p. 32 / printed p. 20), Ch. 4 (pdf pp. 39–46), & Appendix (pdf pp. 295–296)
What it claims to identify or do: Establishes the exact dynamic intraday breakout distance (`Stretch`) above/below the `09:30 ET` RTH open (or 30-second Opening Range) where opening noise ends and directional intraday trend begins, plus three critical intraday reference levels (`Open`, `50%` midpoint of initial move, and `100%` breakout level) that anchor bias and pullback entries for the next `2–3` hours.
Exact rule:
  1. **10-Day `Stretch` Formula (`pdf pp. 13, 296`):**
     - For each of the previous `10` trading days `i = t-10 .. t-1`, compute the smaller distance from that day's RTH open to its nearest daily extreme (measuring typical "head-fake" noise off the open):
       `d_i = min(High_i - Open_i, Open_i - Low_i)`.
     - `Stretch_t = (1 / 10) * sum_{i=t-10}^{t-1} d_i`.
  2. **Opening Range (`OR`) & Breakout Levels (`pdf pp. 13, 295`):**
     - `OR` = High and Low of the first `30 seconds` of RTH trade (`09:30:00–09:30:30 ET`; in Crabel's later tables he simplifies to exact `Open_t` for uniform comparison, `pdf p. 6`).
     - **Symmetric `ORB` Levels:**
       * `ORB_Long  = OR_High + k * Stretch_t` (default `k = 1.0`, or `Open_t + k * Stretch_t`).
       * `ORB_Short = OR_Low  - k * Stretch_t` (default `k = 1.0`, or `Open_t - k * Stretch_t`).
       * First stop hit establishes position; opposite `ORB` level is initial protective stop.
     - **Directional `ORBP` (ORB Preference) Nullification Rule (`pdf pp. 13, 294`):** When higher-TF trend / Daily Bias (`B9.L3.4`) favors only ONE side, rest ONLY the bias-side entry stop — **if price hits the opposite `ORB` level FIRST, the `ORBP` is nullified and the resting stop order is immediately cancelled.**
  3. **Intraday Session Bias & `0% / 50% / 100%` Critical Reference Tiers (`pdf pp. 18, 27–32`):**
     - Whichever side of `Open +/- Stretch` trades first defines directional intraday bias for the next **`2–3 hours`** (`pdf p. 18`).
     - Once price moves `M` points off the open, track three critical pullback/close reference levels: `(1) Open`, `(2) Open +/- 0.50 * M`, and `(3) Open +/- M`.
     - Visually verified **S&P 500 `1982–1988` Control Table (`pdf p. 32`)** for moves of `80 / 160 / 300 / 600` pts (`~0.3% / 0.6% / 1.2% / 2.4%`):
       * **Moves Above Open:** Close > Open = `76% / 88% / 93% / 92%`; Close > `50%` = `68% / 79% / 86% / 88%`; Close > Indicated `100%` = `55% / 58% / 63% / 65%`.
       * **Moves Below Open:** Close < Open = `73% / 84% / 91% / 98%`; Close < `50%` = `64% / 72% / 76% / 89%`; Close < Indicated `100%` = `49% / 49% / 49% / 55%`.
  4. **Pioneer Range (Initial Balance — `pdf p. 295`):** First `60 minutes` of RTH trade (`09:30–10:30 ET`; author notes Stock Indexes historically used `open` to `1:30` CT in pit Market Profile) — range extension beyond Pioneer Range signals Other-Time-Frame (`OTF`) initiating flow.
Timeframes it applies to: Daily RTH open (`09:30 ET`) projected onto `1m` and `5m` intraday charts of `SPY` and `MES`.
Inputs needed: Trailing `10` RTH daily `(Open, High, Low)` bars and live `1m` / `30s` RTH open price.
Parameters the author leaves open:
  - Stretch multiplier `k` (`k = 1.0` default in Ch. 1, while later chapters test fixed `80` and `160` S&P pts ≈ `0.5×` to `1.2×` Stretch: "not specified" -> [Suggestion: test `k in {0.5, 0.75, 1.0, 1.25}` × `Stretch_10` AND `ATR(10)`-normalized fixed tiers `{0.25, 0.50, 0.75, 1.0} * ATR_10` on `2022` and `2023` SPY/MES separately]).
  - Exact `OR` window on modern 1m bar data (`30s` vs exact `09:30` Open vs `1m` bar H/L -> [Suggestion: use exact `09:30:00` RTH Open as baseline matching Ch. 3–35 tables, and ablate against `1m` and `5m` opening-range H/L]).
How the author says to confirm it: Use the `Moves-Away-From-Open` empirical probability table as the **mandatory control group** against which every contraction/expansion/pattern filter in the book is benchmarked (`pdf p. 6`).
Author's claimed result, if any: Visually verified S&P 500 `1982–1988` (`pdf p. 32`): after a `+160` pt (`~0.6%`) move above open, S&P closed above open `88%` of the time and above `+80` pts (`50%`) `79%` of the time; after `-160` pts below open, closed below open `84%` and below `-80` pts `72%` (author's historical study, gross / unverified on 2022–2023).
How it could be measured: Replicate Crabel's exact `Moves-Away-From-Open` control table on `2022` (bear) and `2023` (bull) `SPY`/`MES` RTH sessions at `k * Stretch_10` (`k = 0.5, 1.0, 1.5, 2.0`), measuring close-beyond-Open, close-beyond-`50%`, and close-beyond-`100%` hit rates.
Conflicts: Complements Book #5 (`Method 2.7` RTH Open AVWAP & Overnight ES AVWAP) and Book #1 (`Method 2.1` Floor Pivots): `Open +/- Stretch` gives a volatility-adaptive breakout boundary right from `09:30 ET` before intraday AVWAP has separated from spot.
```

---

## Layer 3 — Contraction/Expansion, Intraday Momentum & Short-Term Pattern Primaries

### Method B9.L3.1 — Contraction/Expansion Principle (`NR / NR4 / NR7 / 2BarNR / 3BarNR / 4BarNR / 8BarNR` vs `WS / WS4 / WS7`) & Expansion-Fade Inversion

```text
Layer: 3 (cross-ref L3 Method 3.19 Weis partial borrow, L2 Method B9.L2.1 Stretch/ORB, L4 Method B9.L4.1)
Method name: Full Contraction/Expansion Range-State Classifier (`NR7`–`8BarNR` vs `WS4`/`WS7`) & Post-Expansion ORB Fade Regime
Source: Crabel (1990), Ch. 10–11 "Range Expansion" (pdf pp. 71–79), Ch. 15 "The Principle of Contraction/Expansion" (pdf pp. 117–121, visually verified Tables A & C on pdf pp. 120–121), Ch. 20 `NR4` (pdf pp. 155–160), Ch. 23 `NR7` (pdf pp. 171–174), Ch. 24–25 `2BarNR`/`3BarNR` (pdf pp. 175–201), & Appendix (pdf p. 295)
What it claims to identify or do: Quantifies the alternating market cycle of rest (contraction) and movement (expansion) using scale-free relative daily ranges — proving across 32 cross-market tests that **ORB continuation works `7×` better after contractions (`NR4`, `NR7`, `2BarNR`, `3BarNR`) and FAILS / INVERTS into a fade regime after wide-spread expansions (`WS4`, `WS7`)**.
Exact rule:
  1. **Exact Contraction States (On Completed Day `t-1`, where `R_i = High_i - Low_i`):**
     - `NR`:     `R_{t-1} < R_{t-2}`.
     - `NR4`:    `R_{t-1} < min(R_{t-2}, R_{t-3}, R_{t-4})` (narrowest daily range of 4 days).
     - `NR7`:    `R_{t-1} < min(R_{t-2}, ..., R_{t-7})` (narrowest daily range of 7 days).
     - `ID`:     `High_{t-1} < High_{t-2}` AND `Low_{t-1} > Low_{t-2}` (Inside Day).
     - `ID/NR4`: `ID` AND `NR4` simultaneously.
     - `2BarNR`: Let `R2(j) = max(High_j, High_{j-1}) - min(Low_j, Low_{j-1})`; `R2(t-1)` is the narrowest 2-day cumulative span of any consecutive 2-day pair within the previous **`20` trading days** (`pdf pp. 175, 295`).
     - `3BarNR`: 3-day cumulative span `max(H_{t-1..t-3}) - min(L_{t-1..t-3})` is the narrowest of any 3-day window within the previous **`20` trading days** (`pdf pp. 189, 192, 295`).
     - `4BarNR` / `8BarNR` (`Appendix, pdf p. 295`): Narrowest 4-day span in **`30`** trading days; narrowest 8-day span in **`40`** trading days.
  2. **Exact Expansion States (On Completed Day `t-1`):**
     - `WS` (or `RE`):  `R_{t-1} > R_{t-2}`.
     - `WS4` (`RE4`):   `R_{t-1} > max(R_{t-2}, R_{t-3}, R_{t-4})` (widest daily range of 4 days).
     - `WS7` (`RE7`):   `R_{t-1} > max(R_{t-2}, ..., R_{t-7})` (widest daily range of 7 days).
  3. **Regime Switching Rule (`pdf pp. 118, 120–121`):**
     - **After Contraction (`NR4`, `NR7`, `ID/NR4`, `2BarNR`, `3BarNR`):** **Go WITH** an ORB (`B9.L4.1`). Visually verified S&P `1982–1988` ORB win rates (`pdf pp. 120, 174, 198`):
       * Control: `+160 B 58%`, `+80 B 55%`, `-80 S 49%`, `-160 S 49%`.
       * `NR4`: `+160 B 62%`, `+80 B 57%`, `-80 S 59%`, `-160 S 61%`.
       * `NR7`: `+160 B 67%`, `+80 B 61%`, `-80 S 62%`, `-160 S 60%`.
       * `2BarNR`: `+160 B 75%`, `+80 B 59%`, `-80 S 58%`, `-160 S 62%`.
       * `3BarNR`: `+160 B 74%`, `+80 B 62%`, `-80 S 58%`, `-160 S 67%`.
     - **After Expansion (`WS4`, `WS7`) — DO NOT CHASE ORB!** On S&P `1982–1988` (`pdf pp. 120–121`), BOTH `Open + 160` and `Open + 80` after `WS4`/`WS7` **flipped from buys to profitable FADES (Sales!)** (`WS4`: `Open+160 S 46%`, `$1,247/$859`, `+$13,425`; `WS7`: `Open+160 S 44%`). Contraction profits totaled `$710,000` (7,313 trades) vs Expansion `$102,000` (7,524 trades) — **`7×` higher**; contractions beat control `30/32` times while expansions lost to control `29/32` times!
  4. **Post-Expansion Day-2 Reversal Trigger (`Ch. 11, pdf p. 79`):**
     - After a down-closing Range Expansion day, **exceeding its high** on Day `t` signals acute strength (climax exhaustion); after an up-closing Range Expansion day, **breaking its low** on Day `t` signals acute weakness. If neither occurs, expansion momentum can resurface later (and after `RE3`, most continuation occurs overnight Close-to-Open, `pdf pp. 76–77`!).
Timeframes it applies to: Daily bars classifying intraday RTH regime (fractal across `1h`/`4h` bars too, `pdf p. 117`).
Inputs needed: Daily RTH `(High, Low, Close)` history (`>= 40` days for `8BarNR`, `>= 20` days for `2BarNR`/`3BarNR`).
Parameters the author leaves open:
  - Combining daily `NR`/`WS` state with intraday volatility (`VIX1D` / L1 TOD vol) or using True Range `TR` vs `H - L` ("not specified" — Crabel uses raw `H - L` -> [Suggestion: test both raw RTH `H - L` and gap-inclusive `TR` on `2022–2023` SPY/MES]).
How the author says to confirm it: Check whether `NR` contraction beats unconditioned control AND whether `WS4`/`WS7` suppresses ORB continuation separately in each market regime (`2022` bear vs `2023` bull).
Author's claimed result, if any: Across 32 tests (Bonds, S&P, Beans, Cattle): average ORB continuation win rate `NR7 64%`, `NR4 64%` > `Control 57%` > `WS4 54%`, `WS7 52%`; cumulative gross profit `$710k` contractions vs `$102k` expansions (`7×` lift) (`pdf p. 118`, author's historical gross result, unverified on 2022–2023).
How it could be measured: Compute conditional intraday `ORB` Sharpe, win rate, and `mean(|Close - Open| / Stretch)` on `2022` and `2023` `SPY`/`MES` stratified by `{NR7, NR4, ID/NR4, 2BarNR, 3BarNR, Control, WS4, WS7}` — and test flipping `WS4`/`WS7` days to mean-reversion/fade or short-vol!
Conflicts: Directly expands Book #3 (`Method 3.19`, where Weis borrowed only Crabel's `NR` half and omitted `WS4`/`WS7` expansion fades, `4BarNR`/`8BarNR`, and all S&P quantitative tables). Also aligns with Sinclair (`Book #8`, `B8.L3.2`–`B8.L5.3`): **post-`WS4`/`WS7` chop/exhaustion days are prime candidates for intraday mean-reversion or short-vol option structures, whereas post-`NR7`/`2BarNR`/`3BarNR` days are lethal traps for short-vol straddles/condors!**
```

---

### Method B9.L3.2 — Early Entry (`EE` Type 1 & Type 2), Intraday `5m` Momentum Shifts (`EE Failure`) & Trend Day vs Non-Trend Day Classifier

```text
Layer: 3 (cross-ref L2 Method B9.L2.1, L3 Method B9.L3.1, L4 Method B9.L4.1, L8 Method B9.L8.1)
Method name: Early Entry (`EE1`/`EE2`) Intraday Thrust Classifier, `5m` Counter-Range `EE Failure` Detector & Trend-Day Structure Filter
Source: Crabel (1990), Ch. 2 "Opening Range Breakout II — Early Entry" (pdf pp. 21–26), Ch. 15 (pdf p. 117), Ch. 17 (pdf p. 136), & Appendix (pdf pp. 291–293)
What it claims to identify or do: Separates the `~10%` of sessions exhibiting urgent, one-directional Other-Time-Frame (`OTF`) trend flow within the first `5–15` minutes from the `70%–80%` choppy/rotational sessions, and detects real-time breakout failure via `5m` counter-bar range expansion.
Exact rule:
  1. **Early Entry (`EE`) Definitions (`pdf pp. 21, 293`):**
     - **Type 1 Early Entry (`EE1`):**
       * First `5m` bar (`09:30–09:35 ET`) range `R_{5m,1} > mean(R_{5m,1}` over previous `10` trading days`).
       * RTH `Open` sits at/near one extreme of the first `5m` bar, and the `09:35` close sits at/near the opposite extreme.
       * Second `5m` bar (`09:35–09:40 ET`) produces an **equal or expanding thrust** in the same direction.
     - **Type 2 Early Entry (`EE2` — Extreme Impulse):**
       * First `5m` bar range `R_{5m,1} > max(R_{5m,1}` over previous `20` trading days`), with open at one extreme and close at opposite extreme.
       * Expect drift + accumulation in the `EE2` direction followed by secondary acceleration (equal thrust on bar 2 is not required).
     - **Regime Base Rate (`pdf p. 26`):** True `EE` directional days occur only **`~10%`** of sessions; **`70%–80%`** of sessions are sluggish/rotational in the first `5–10` minutes and call for mean-reversion/range fading rather than breakout chasing!
  2. **Early Entry Failure (`EEF`) — Real-Time Momentum Shift Detector (`pdf pp. 21–22, 26, 293`):**
     - Momentum is measured by the range of the `5m` (or `15m`/`30m`) bar relative to prior bars.
     - **Hard Invalidation Rule:** After a valid `EE`, **NO counter-move `5m` bar should have a range larger than the first `5m` bar** (or noticeably larger than prior confirming `5m` bars). Healthy pullbacks MUST print **narrow-range `5m` bars**.
     - If a wide-range counter `5m` bar appears AND penetrates the `EE` extreme -> **`EE Failure`** (exit breakout trade immediately; in `Chart 6, pdf p. 26`, penetrating the `EE` extreme on expanded range triggers a reverse fade entry with a `1-tick` stop beyond the failure bar extreme!).
  3. **Intraday Trend Day vs Non-Trend Day Structural Rules (`pdf pp. 117, 136, 292`):**
     - **Trend Day (`TD`):** First hour (`Pioneer Range`) is `< 10%` of total daily range (or no overlapping value area), open near one extreme, close near opposite extreme; **in a clean live Trend Day, the prior `30m` bar's low is NOT violated in an uptrend (prior `30m` high not violated in a downtrend) AND new session highs (lows) print at least once every `60` minutes (`pdf p. 136`)!**
     - **Non-Trend Day (`NTD`):** First hour comprises `100%` of the day's range with subsequent bars rotating inside initial balance -> prime setup for next-day contraction ORB (`B9.L3.1`).
Timeframes it applies to: `5m`, `15m`, `30m`, and `60m` intraday bars on `SPY` / `MES` (critical in `09:30–10:30 ET`).
Inputs needed: `5m` and `30m` RTH OHLC bars (`>= 20` prior sessions of first-`5m` ranges).
Parameters the author leaves open:
  - Exact "open/close near extreme" proximity cutoff on the first `5m` bar ("not specified" -> [Suggestion: bullish `EE`: `(Open - Low) / Range <= 0.15` AND `(High - Close) / Range <= 0.20`, i.e., `IBS >= 0.80`; bearish mirror `IBS <= 0.20`]).
  - Exact ratio for `EE1` second-bar "equal thrust" and `EEF` "relatively large" counter-bar ("not specified" -> [Suggestion: `EE1` bar 2 net advance `>= 0.75 * Body_1`; `EEF` trigger when counter-bar range `>= 1.0 * R_{5m,1}` OR `>= 1.5 * mean(last 3 confirming 5m bars)`]).
How the author says to confirm it: Never fade a confirmed `EE1`/`EE2` + `ORB`; only shift to rotational range-fading when the first `5–10` minutes are sluggish with no getaway (`pdf p. 26`).
Author's claimed result, if any: Appendix (`pdf p. 293`) claims `90%` continuation probability for true `EE` occurring in the first `15` minutes with open as extreme (author's claim, unverified; no formal statistical table printed for `EE`).
How it could be measured: Tag every RTH session in `2022` and `2023` `SPY`/`MES` as `{EE1, EE2, EEF, Sluggish}` at `09:40 ET`; measure subsequent `09:40 -> 16:00 ET` directional continuation rate, `|Close - Open| / ATR`, and whether `EEF` reverses profitably.
Conflicts: Directly resolves Book #5 (`Method 5.7`, Shannon's `5–10m` open wait rule): Shannon waits `5–10m` before trading to avoid open noise, whereas Crabel's `EE1`/`EE2` turns that exact `09:30–09:40 ET` window into a quantitative **Trend-Day vs Chop-Day classifier** (and if `EE` triggers, tells you whether to ride momentum via `3/8–1/2` pullback or stand down on `EEF`)!
```

---

### Method B9.L3.3 — Doji Line (`|C - O| <= 20%` Range), `Doji + NR4` & `3/5-Segment` Prior-Bar Open/Close Position Filter

```text
Layer: 3 (cross-ref L3 Method 3.1 Book #1 IBS, L3 Method B9.L3.1 Contraction/Expansion, L4 Method B9.L4.1)
Method name: Quantitative Doji Line (`<= 1/5` Range), `Doji + NR4` Contraction Booster & `3/5-Segment` Prior-Bar Mean-Reversion Filter
Source: Crabel (1990), Ch. 18 "Doji Lines and NR" (pdf pp. 143–149), Ch. 19 "Doji and ORB" (pdf pp. 151–153), Ch. 21 "Doji and NR4 with ORB" (pdf pp. 161–163), Ch. 29 "5 Segment Study and ORB" (pdf pp. 237–245), & Ch. 30 "3 Segment Study and ORB" (pdf pp. 246–251, visually verified S&P table on pdf p. 248)
What it claims to identify or do: Quantifies daily indecision (`Doji`) as an independent contraction precursor to Trend-Day ORBs — especially boosting **downside** S&P ORBs — and uses the prior day's `(Open, Close)` segment location to detect 1-day overbought/oversold exhaustion (`C > O` -> next-day sell bias; `C < O` -> next-day buy bias).
Exact rule:
  1. **Quantitative Doji Line Definition (`pdf pp. 143–153`):**
     - Scale-free definition (`pdf p. 153`): `|Close_{t-1} - Open_{t-1}| <= (1/5) * (High_{t-1} - Low_{t-1})` (`<= 20%` of daily range).
     - Fixed-threshold S&P study (`pdf pp. 145–147, 152`): `|C - O| <= 50` S&P pts (`~0.2%` of spot), optionally paired with defined narrow range `R_{t-1} < 200` pts (`~0.8%`) or relative `NR4` (`Doji/NR4`).
     - **S&P 500 `1982–1988` Impact (`pdf pp. 120, 145, 147, 152`):**
       * `Doji` alone lifts S&P `Open - 80 / -160` short ORB from `49%/49%` to **`58% / 60%`** and `+80 / +160` long ORB from `55%/58%` to **`60% / 62%`**.
       * `Doji + NR4` (`pdf p. 120`) lifts S&P `Open + 160` to **`65%`**, `Open - 80` to **`63%`**, and `Open - 160` to **`67%`**!
     - **Trend-Alignment Application (`pdf pp. 151, 161`):** If post-Doji ORB aligns with intermediate trend -> enter systematically; if counter-trend -> wait for a pullback before entering; do NOT aggressively fade the open after a Doji.
  2. **5-Segment & 3-Segment Prior-Bar `(O_seg, C_seg)` Filter (`pdf pp. 237–251`):**
     - Divide Day `t-1`'s range `[Low_{t-1}, High_{t-1}]` into `5` equal quintiles (`1` = bottom, `5` = top) or `3` equal thirds (`1` = bottom, `2` = middle, `3` = top), recording `(O_seg, C_seg)`.
     - **General Mean-Reversion Law (`pdf p. 238`):** Closing in a **higher** segment than the open (`C_seg > O_seg`, especially `O/1 -> C/5` or `O/2 -> C/5`) creates short-term overbought pressure favoring next-day downside/fades; closing in a **lower** segment (`C_seg < O_seg`, e.g., `O/5 -> C/2` or `O/3 -> C/1`) favors next-day rallies.
     - Visually verified **S&P 500 Tri-Segment (`pdf p. 248`)**: when `O/3, C/3` (both open & close in top third), BOTH `Open+80` and `Open-80` tested as **Sales** (`S 49%` `W/L 1.41:1` and `S 61%` `W/L 1.87:1`, `$19,350` gross); when `O/1, C/1` (both in bottom third), BOTH tested as **Buys** (`B 74%` on `Open+80`, `B 58%` on `Open-80`)!
Timeframes it applies to: Daily bars conditioning next-day `SPY`/`MES` RTH `ORB` direction and sizing.
Inputs needed: Completed RTH daily `(Open, High, Low, Close)` bar `t-1` (plus `t-4..t-2` ranges for `Doji/NR4`).
Parameters the author leaves open:
  - Converting Crabel's fixed `50`-pt Doji and `200`-pt `R1` S&P cutoffs to modern scale ("not specified" -> [Suggestion: use Crabel's own scale-free `|C - O| <= 0.20 * (H - L)` for Doji and `NR4` or `R_{t-1} < 0.70 * ATR(10)` for narrow range]).
How the author says to confirm it: Compare `Doji` and `Doji/NR4` ORB win rates directly against the unconditioned `Control` table; use `3-Segment` (`9` states, higher sample size than `25`-state `5-Segment`) to dampen post-trend-day euphoria.
Author's claimed result, if any: S&P `1982–1988`: `Doji/NR4` lifts downside `-160` ORB from `49% -> 67%` and upside `+160` from `58% -> 65%` (`pdf p. 120`); S&P Tri-Segment `O/3, C/3` `Open-80` sells `61%` (`W/L 1.87:1`) while `O/1, C/1` `Open+80` buys `74%` (`pdf p. 248`) (author's gross historical results, unverified on 2022–2023).
How it could be measured: Test `Doji (<= 0.20*R)`, `Doji/NR4`, and the `9` Tri-Segment `(O_seg, C_seg)` states as L3 conditioning features on `2022` and `2023` `SPY`/`MES` RTH `ORB` returns.
Conflicts: Directly enriches Book #1 (`Method 3.1` `IBS = (C-L)/(H-L)`): `IBS` tracks only close position `C_seg`, whereas Crabel's Tri-Segment shows the **joint `(O_seg, C_seg)`** state matters (`O/3, C/3` top-third hold = bearish next-day ORB; `O/1, C/1` bottom-third hold = `74%` bullish next-day ORB!).
```

---

### Method B9.L3.4 — Multi-Day `(+/-)` Close-Open Pattern Matrix, `5-of-6` Daily Bias Engine & Intraday Counter-Move "Balance" Symmetry

```text
Layer: 3 (cross-ref L1 frozen swing trend, L3 Method B9.L3.1 range states, L4 setups)
Method name: `2–5` Day Close-Open Sign Patterns, `5-of-6` Unanimous Daily Bias Engine & Counter-Move "Balance" Trend-Health Gauge
Source: Crabel (1990), Ch. 5–9 (pdf pp. 47–69), Ch. 13–14 (pdf pp. 109–116), Ch. 26–28 "Integration & Daily Bias" (pdf pp. 203–235), & visually verified S&P tables (`pdf pp. 110, 114`)
What it claims to identify or do: Combines Crabel's three Market Primaries — **Direction** (sequence of prior daily closes + today's opening gap sign `+/-`), **Momentum** (yesterday's range state `NR7..WS7`), and **Price Action** (`ORB` direction) — into a unified pre-open **Daily Bias** vote, plus a scale-free intraday **Counter-Move Balance** detector for trend exhaustion.
Exact rule:
  1. **Close-to-Open Sign Encoding (`pdf pp. 47–48, 109, 113`):**
     - Represent prior closes relative to the day before as `+` (`C_i > C_{i-1}`) or `-` (`C_i < C_{i-1}`), and the rightmost sign as today's RTH open relative to yesterday's close (`O_t > C_{t-1}` = `+`, `O_t < C_{t-1}` = `-`).
     - Key empirical finding (`Ch. 6, pdf p. 53`): **Open-to-Close (`O/C`) biases are far stronger than Close-to-Close (`C/C`) biases** — directional edge decays rapidly when held across multiple nights; furthermore, markets have a natural short-term mean-reversion tendency against prior closes (`pdf p. 179`), so **ability to buck that bias signals strong underlying trend**.
     - Visually verified **S&P 3-Day ORB (`pdf p. 114`)**: `---` (two down closes + lower open) shows strong short continuation on `Open - 80` (`S 51%`, `W/L 2.54:1`, `+$43,225`) AND `Open + 80` also fades (`S 36%`, `W/L 3.35:1`, `+$22,799`); `+-+` (`Open+80 B 62%`, `W/L 1.64:1`, `+$38,525`) and `+--` (`Open+80 B 59%`, `W/L 1.31:1`, `+$34,600`) show strong long bias.
  2. **`5-of-6` Pre-Open Daily Bias Rule (`Ch. 26 & 28, pdf pp. 206–209, 230`):**
     - Prior to RTH open (without knowing today's open sign yet), check the historical sign-table lookup for:
       * (a) The two 5-day Open-to-Close patterns matching the last 4 closes + `{higher open, lower open}` (`2` votes), and
       * (b) The four 2-day (or 3-day) patterns × yesterday's range state `{NR7, NR4, NR, Control, WS, WS4, WS7}` × `{higher open, lower open}` × `{ORB up, ORB down}` (`4` votes).
     - **Daily Bias Trigger:** If **`>= 5 of 6`** cells (or all `4` of `4` in the 3-day Gold table, `pdf p. 230`) vote the **same direction** (all Buys or all Sales regardless of open/ORB direction), a strong **Daily Bias** exists!
  3. **Trend × Daily Bias 4-Quadrant Tactical Matrix (`Ch. 26, pdf pp. 206–208`):**
     - Define Trend via 1-day swing breakouts (or our frozen Layer 1 swing regime).
     - **Trend UP + Bias UP (or Trend DOWN + Bias DOWN):** Aggressive entry on/off the open (`ORB` / `ORBP` with trend); open should remain near session extreme.
     - **Trend UP + Bias DOWN:** Do NOT chase strength; **buy pullbacks into support** or into a recurring counter-move size.
     - **Trend DOWN + Bias UP:** **Sell rallies into resistance** or into a recurring counter-move size.
  4. **Measuring Counter-Moves ("Balance" Symmetry — `Ch. 26, pdf p. 208`):**
     - Measure the magnitude of successive counter-trend pullbacks on `1h` charts within an active trend (e.g., recurring pullbacks of size `delta_pullback`).
     - An intact trend maintains pullback magnitude `<= delta_pullback` (offering high-probability pullback entries with tight stops of `~0.5 * delta_pullback`).
     - **Change of Character (`CHoCH`):** Any counter-move noticeably exceeding the largest prior pullback in the trend (e.g., `> 1.5× delta_pullback`, illustrated as `> 12` ticks vs `7–8` ticks in Bonds) signals a **trend character change**.
Timeframes it applies to: Daily bars for `Daily Bias` lookup; `1h` (and `15m`) charts for Counter-Move Balance.
Inputs needed: Causal expanding historical lookup table of `2-day` / `3-day` sign × range-state O/C returns (fit strictly on pre-test years to avoid lookahead!), plus `1h` swing pullback amplitudes (directly computable from frozen Layer 1 swings!).
Parameters the author leaves open:
  - Minimum sample size per pattern cell to prevent overfitting when splitting `2^5 × 7` cells ("not specified" -> [Suggestion: restrict automated Daily Bias voting to compact `2-day` (`4` sign states) × `3` range buckets (`Contraction / Neutral / Expansion` = `12` cells) or `3-day` (`8` states) fit strictly causally on multi-year prior history (`2010–2021`) with shrinkage / `BH FDR` (`Method 9.4`) — do NOT fit `32`–`60` sparse 5-day cells on 1–2 years of data!]).
  - Exact multiplier over prior pullbacks triggering Counter-Move Balance `CHoCH` ("not specified" -> [Suggestion: `current_pullback > 1.25 * max(last 3 counter-swings)` or `> 1.5 * median(last 5 counter-swings)` on frozen L1 `15m`/`1h` swings]).
How the author says to confirm it: Check whether `Daily Bias` aligns with intermediate trend; treat `Daily Bias` as a pre-open regime filter rather than a blind mechanical trade on every cell (`pdf pp. 7, 206`).
Author's claimed result, if any: S&P `1982–1988` 3-day ORB (`pdf p. 114`): `+-+` `Open+80` wins `62%` (`W/L 1.64:1`, `+$38,525`), `---` `Open-80` wins `51%` (`W/L 2.54:1`, `+$43,225`) (author's gross in-sample result, unverified OOS).
How it could be measured: Fit the compact `2-day/3-day × {NR, Neutral, WS}` bias table causally on `2005–2021` `SPY`/`ES` data, then evaluate out-of-sample on `2022` and `2023` separately whether `>= 5/6` agreement + Trend alignment lifts intraday ORB Sharpe; separately measure Counter-Move Balance `CHoCH` precision on frozen L1 `1h` swings.
Conflicts: Directly echoes Weis (`Book #3`, `Method 3.18` `CHoCH` & `Method 3.21` `SOT`): Crabel's `1h` Counter-Move Balance is the exact price-only twin of Wyckoff's Change of Behavior, and his warning against `5-day` sparse cells echoes Sinclair's (`Book #8`, `B8.L9.1`) overfitting warning — keep the pattern table low-dimensional and strictly causal!
```

---

## Layer 4 — Mechanical Intraday S&P 500 Opening-Range & Reversal Setups

### Method B9.L4.1 — Contraction-Filtered `ORB` / `ORBP`, Missed-`EE` (`3/8–1/2` Pullback) & `5m` Counter-Move Climax Entry Suite

```text
Layer: 4 (cross-ref L2 Method B9.L2.1 Stretch, L3 Methods B9.L3.1–B9.L3.3, L6 Method B9.L6.1, L8 Method B9.L8.1)
Method name: Contraction-Filtered `ORB`/`ORBP` Breakout, `3/8–1/2` Missed-`EE` Pullback & `5m` Tick-Volume Climax Continuation Setup
Source: Crabel (1990), Ch. 1–3 (pdf pp. 13–14, 18, 21–22, 28–31), Ch. 16–25 (pdf pp. 134–201, visually verified S&P tables on pdf pp. 120, 174, 198)
What it claims to identify or do: Executes intraday trend-day breakouts ONLY on sessions primed by prior-day contraction (`ID`, `NR4`, `ID/NR4`, `NR7`, `Doji/NR4`, `2BarNR`, `3BarNR`), offering three complementary entry tactics: (1) direct `ORB`/`ORBP` stop entry, (2) `3/8–1/2` (or `1/3`) pullback entry after `Early Entry`, and (3) `5m` counter-move volume-climax reversal back into the opening move.
Exact rule:
  1. **Setup Prerequisite (Contraction Gate — `B9.L3.1` / `B9.L3.3`):**
     - Completed Day `t-1` satisfies at least one contraction state: `NR4`, `NR7`, `ID/NR4`, `Doji/NR4`, `2BarNR`, or `3BarNR` (or `ID` strictly on upside/trend-aligned `ORBP`; note bare `ID` downside ORB was weak on S&P `48%/45%`, `pdf p. 137`).
     - **Hard Exclusion:** Do NOT take breakout `ORB` entries after `WS4` or `WS7` expansion days (`B9.L3.1`).
  2. **Entry Tactic A — Direct `ORB` / `ORBP` Stop (`pdf pp. 13–14`):**
     - Place stop order at `Open_t + k * Stretch_t` (long) and/or `Open_t - k * Stretch_t` (short).
     - In a defined trend / clear Daily Bias (`B9.L3.4`), use **`ORBP`** (bias side only; cancel resting order if opposite `Stretch` trades first).
     - **Pure `EE` Filter (`pdf p. 21`):** Optionally cancel resting ORB orders if no breakout/Early Entry occurs within the first `5–10` minutes of RTH (`09:30–09:40 ET`).
  3. **Entry Tactic B — Missed-`EE` Retracement Entry (`pdf pp. 18, 21–22, 174`):**
     - If `Early Entry` (`EE1`/`EE2`) or initial post-`NR7` thrust occurs and you missed the initial breakout:
       * Enter on a **low-momentum (narrow `5m` bars) retracement of `3/8` to `1/2` (`37.5%–50%`)** of the established intraday range (or `1/3` retracement of the `80/160`-pt S&P move after `NR7`, `pdf p. 174`).
       * Place stop just beyond the **`5/8` (`62.5%`)** retracement level.
       * **Maximum Retest Limit (`pdf p. 18`):** Valid ONLY on the **1st and 2nd** pullback — **DO NOT take the 3rd retracement** ("becomes treacherous on the third retracement").
  4. **Entry Tactic C — `5m` Counter-Move Tick-Volume Climax Entry (`Ch. 3, pdf pp. 28–31`, S&P 5m example):**
     - After a strong initial move off the open (e.g., `>= 1.0 * Stretch` / `+160` S&P pts, establishing high close-above-open odds `88%`):
     - Wait for an extended counter-move lasting at least **`25–35 minutes`** (`5–7` five-minute bars).
     - Identify a **`5m` spike bar with the highest tick/bar volume in the preceding `7–10` periods** (panic liquidation of chased breakout entries).
     - **Strict Confirmation (`pdf p. 29`):** Enter ONLY when the next `5m` bar breaks above the spike bar's high (in an up-open day; below low on a down-open day) **AND price holds above that spike high without making a new low for `10–15 minutes`** (negate signal immediately if a new counter-move extreme prints before breaking the spike bar!).
Timeframes it applies to: `1m` / `5m` intraday execution on `SPY` and `MES` (exited at RTH close `16:00 ET` or held `1–5` days only per `B9.L8.1`).
Inputs needed: Daily contraction flags (`B9.L3.1`), `Stretch_10` (`B9.L2.1`), `5m` RTH OHLCV bars, and intraday running session high/low.
Parameters the author leaves open:
  - Exact `k * Stretch` entry trigger (`k = 1.0` default vs `80`/`160` fixed S&P pts) and exact `5m` pullback narrow-bar cutoff ("not specified" -> [Suggestion: benchmark `k in {0.5, 0.75, 1.0}` × `Stretch_10`; for Tactic B require pullback `5m` bars to have range `< 0.75 * R_{5m,1}` and no `EEF` bar]).
How the author says to confirm it: Compare contraction-filtered ORB performance directly against unconditioned Control ORB; require immediate getaway (`B9.L8.1`) and alignment with higher-TF trend (`pdf p. 176`: "the primary is the trend and overrides all other particulars").
Author's claimed result, if any: Visually verified S&P `1982–1988` same-day close (`0`-day) ORB win rates (`pdf pp. 120, 174, 185, 198`): `2BarNR` `Open+160`: `75%` (`$721/$460`); `3BarNR` `Open+160`: `74%` (`$914/$727`), `Open-160`: `67%` (`$637/$585`); `NR7` `Open+160`: `67%`, `Open-80`: `62%`; `ID/NR4` `Open+160`: `66%`; `Doji/NR4` `Open-160`: `67%` (all gross before slippage/commissions, unverified on 2022–2023).
How it could be measured: Backtest Tactics A, B, and C separately on `2022` and `2023` `SPY`/`MES` after realistic stop-order slippage (`1–2` ticks MES / `1–2¢` SPY + commissions), comparing contraction-gated vs unconditioned ORB and `WS4`/`WS7`-excluded ORB.
Conflicts: **Major nuance vs Coulling (`Book #2`, `3.14`) and Shannon (`Book #5`, `4.20`):** Crabel explicitly points out (`pdf p. 28`) that while `30m` pullbacks should be **low-volume**, on a **`5m` chart**, a **HIGH-volume spike climax** after a `25–35m` counter-move marks trapped late-chaser liquidation and signals trend resumption — reconciling low-vol pullback (higher TF) with capitulation volume spike (5m trigger)! Also note Tactic B's "max 2 pullbacks, never 3rd" mirrors Shannon's (`Book #5`, `Method 2.8`) AVWAP touch-count decay!
```

---

### Method B9.L4.2 — S&P 500 Opening Gap + `ORB` Continuation vs `2-Tick` Gap-Re-Entry Reversal Setup

```text
Layer: 4 (cross-ref L4 Method 4.24 Book #5 AVWAP Gap Trading Suite, L2 Method B9.L2.1, L8 Method B9.L8.1)
Method name: S&P 500 Large-Gap Continuation `ORB` & `2-Tick` Gap-Back-Into-Prior-Range Reversal
Source: Crabel (1990), Ch. 2 (pdf p. 21), Ch. 31 "S&P Gaps and Opening Range Breakout (ORB)" (pdf pp. 253–258), & Ch. 32 "Gaps and ORB" (pdf pp. 259–265)
What it claims to identify or do: Exploits an **S&P-500-specific anomaly** discovered across 9 futures markets: while Bonds, Eurodollars, Gold, Cattle, and Beans systematically *fade* opening gaps, **S&P 500 increasingly CONTINUES in the direction of the gap as gap size grows** — paired with a precise early-reversal rule when a gap outside yesterday's range immediately fails back inside by `2 ticks`.
Exact rule:
  1. **Gap Definition (`pdf pp. 253, 260, 293`):**
     - `Gap_t = Open_t - Close_{t-1}` (open-to-prior-close gap; "traditional" gap = `Open_t > High_{t-1}` or `Open_t < Low_{t-1}`).
  2. **S&P 500 Gap-Continuation Rule (`Ch. 31, pdf pp. 253–258`):**
     - Across tested S&P gaps (`20, 40, 60, 80, 100, 150, 200, 300, 400` pts ≈ `0.08%` to `1.6%` of spot):
       * **The larger the gap, the higher the probability of continuation in the gap's direction AND the higher intraday volatility.**
       * Counter-gap ORBs become progressively less profitable and then **lose money** as gap size increases:
         - On **Gap Down `>= 100` pts (`~0.4%`)**: ALL four ORB triggers (`+160, +80, -80, -160`) tested as **Sales** (`pdf p. 256`) — fading rallies after large S&P gap-downs beat buying upside breakouts!
         - On **Gap Up `>= 200` pts (`~0.8%`)**: ALL four ORB triggers (`+160, +80, -80, -160`) tested as **Buys** (`pdf pp. 257–258`, e.g., Gap Up `250`: `Open-160` Buy `69%`, `Open+160` Buy `64%`; Gap Up `300`: `Open-160` Buy `71%`, `Open+160` Buy `60%`) — buying dips after large S&P gap-ups dominated shorting downside breakouts!
     - **Mid-Session Continuation Filter (`pdf p. 253`):** If a gap has NOT filled (or cannot re-enter Day `t-1`'s range) by mid-session (`~12:30 ET`), continuation odds into the close are high.
     - **Counter-Gap Exception (`pdf p. 253`):** On a large S&P gap, **IGNORE any ORB against the gap UNLESS it triggers within the first `5–7 minutes` (`09:30–09:37 ET`)**, AND if taken, **profits MUST be visible within `30 minutes` of entry** (otherwise exit!).
  3. **Intraday Gap-Outside-Range Re-Entry Reversal (`Ch. 2, pdf p. 21`):**
     - When `Open_t` is strictly **outside** Day `t-1`'s full range (`Open_t > High_{t-1}` or `Open_t < Low_{t-1}`), this sets up an intraday Upthrust (gap up) or Spring (gap down).
     - **Exact Trigger:** If price moves **`2 ticks`** back inside Day `t-1`'s range (`<= High_{t-1} - 2 ticks` on gap up; `>= Low_{t-1} + 2 ticks` on gap down) — especially coinciding with an `Early Entry` extreme — the market has a **`67%`** historical probability of closing beyond that penetration point (`pdf p. 21`)!
Timeframes it applies to: `1m` / `5m` RTH open on `SPY` and `MES` gap sessions.
Inputs needed: `Open_t`, prior day `(High_{t-1}, Low_{t-1}, Close_{t-1})`, `ATR(10)` (for scale-free gap normalization), and `Stretch_10`.
Parameters the author leaves open:
  - Scale-free modern gap-size cutoff corresponding to Crabel's `100–200` S&P pts (`1982–1988`) ("not specified" -> [Suggestion: bucket `|Gap_t| / ATR(10)` into `{<0.25, 0.25–0.50, 0.50–1.00, >1.00}` and test `%` gap buckets `{0.3%, 0.5%, 0.8%, 1.2%}` on `2022` and `2023` SPY/MES separately]).
  - Converting `2 ticks` re-entry inside prior day's range to modern `SPY` / `MES` tick size ("not specified" -> [Suggestion: `2` MES ticks (`0.50` ES pts) or `0.05%` of spot / `$0.05` SPY]).
How the author says to confirm it: Combine gap size with `Early Entry` (`B9.L3.2`) and check whether the gap holds past mid-session; never apply Bond/Gold gap-fade instincts blindly to the S&P 500 (`pdf p. 260`).
Author's claimed result, if any: S&P `1982–1988` (`pdf pp. 256–258`): Gap Down `>= 100` pts -> 100% of ORB cells (`+160` to `-160`) profitable as Sales; Gap Up `>= 200` pts -> 100% of ORB cells profitable as Buys (`60%–71%` on `250–300` pt gaps); `2-tick` re-entry back inside prior day's range -> `67%` close-beyond probability (`pdf p. 21`) (author's historical gross results, unverified on 2022–2023).
How it could be measured: Replicate Crabel's S&P Gap × ORB grid using `|Gap| / ATR(10)` buckets + test the `5–7 min` counter-gap exception and `2-tick` prior-range re-entry trigger on `2022` and `2023` `SPY`/`MES` separately.
Conflicts: **Remarkable independent confirmation of Brian Shannon (`Book #5`, `Method 4.24` "Wait for VWAP" Gap Suite)!** Both Shannon (`2023`) and Crabel (`1990`) independently reject "all gaps fill" retail lore on S&P/equities, showing that large S&P gaps strongly favor **continuation** and that counter-gap fades should only be touched on an immediate opening failure (`5–7 min` / `2 ticks` back inside range / failed VWAP reclaim)!
```

---

### Method B9.L4.3 — Bear Hook & Bull Hook Narrow-Range Reversal-ORB Setups

```text
Layer: 4 (cross-ref L2 Method B9.L2.1, L3 Method B9.L3.1 contraction, L4 Method B9.L4.1)
Method name: Bear Hook & Bull Hook One-Directional `ORBP` Setups
Source: Crabel (1990), Ch. 1 (pdf p. 13), Ch. 34 "Bull and Bear Hook Days" (pdf pp. 281–285), Ch. 35 "Bull Hook Days" (pdf pp. 287–289), & Appendix (pdf p. 294)
What it claims to identify or do: Isolates rare, high-conviction asymmetric contraction days ("Hook Days") that — unlike standard symmetric contractions — carry a strong **one-directional** next-day bias (`Bear Hook` -> downside; `Bull Hook` -> upside), explicitly warning traders NOT to take bi-directional ORBs after a Bear Hook.
Exact rule:
  1. **Bear Hook Day Definition (On Day `t-1` — `pdf pp. 281, 294`):**
     - `Open_{t-1} < Low_{t-2}` (opens strictly below previous day's low),
     - `Close_{t-1} > Close_{t-2}` (closes strictly above previous day's close), AND
     - `Range_{t-1} < Range_{t-2}` (narrowing daily range relative to previous day).
     - *(Note: `pdf p. 285` also notes "modified Bear Hooks" where `O_{t-1}` is not below `L_{t-2}` — stick to strict definition first.)*
     - **Next-Day Execution Rule (`pdf pp. 281–282`):** Trade **ONLY to the downside (`ORBP` Short)** on Day `t` (in `13/16` cross-market tests, even upside ORBs were profitable Sales!). On S&P `1982–1988` (`pdf p. 284`): `Open - 80` Short won **`75%`** (`n=16`), `Open - 160` Short won **`80%`** (`n=10`), though note `W/L` ratios were skewed (`0.55:1` / `0.24:1` due to 1980s bull-market outlier days!).
     - **Invalidation Exception (`pdf p. 281`):** Nullify Bear Hook bearishness ONLY if Day `t` gaps **above** the Bear Hook high, breaks above its open, AND holds the gap through mid-session.
  2. **Bull Hook Day Definition (On Day `t-1` — `pdf pp. 287, 294`):**
     - `Open_{t-1} > High_{t-2}` (opens strictly above previous day's high),
     - `Close_{t-1} < Close_{t-2}` (closes strictly below previous day's close), AND
     - `Range_{t-1} < Range_{t-2}` (narrowing daily range relative to previous day).
     - **Next-Day Execution Rule (`pdf pp. 287–289`):** Trade **preferentially to the upside (`ORBP` Long)** on Day `t` (cumulative cross-market gross profits `$30,051` buys vs `$7,854` sells).
     - **S&P 500 `1982–1988` (`pdf p. 289`):** `Open + 160` Buy **`64%`** (`W/L 2.14:1`, `n=14`), `Open + 80` Buy `55%` (**`W/L 3.00:1`**, `n=20`), and `Open - 80` flipped to Buy **`63%`** (`n=16`)!
     - **Enhancement Filter (`pdf pp. 287–288`):** Highest-probability Bull Hook occurs when trend is up, Day `t` **opens lower** than `Close_{t-1}`, Early Entry buying appears, and price reclaims `Close_{t-1}` (closing the gap).
Timeframes it applies to: Daily bars setting next-day `1m`/`5m` `ORBP` directional bias on `SPY` and `MES`.
Inputs needed: Daily RTH `(Open, High, Low, Close)` for Days `t-2` and `t-1`, plus Day `t` RTH `Open` and `Stretch_10`.
Parameters the author leaves open:
  - Sample size is small per single asset (`~10–20` occurrences per `6` years on S&P!) — whether to relax `Open < Low_{t-2}` to `Open < Close_{t-2}` ("modified Hook", `pdf p. 285`) ("not specified" -> [Suggestion: test strict Hook first on `2005–2023` multi-decade SPY/ES history to gather statistically adequate `n >= 50`, and log `n` strictly before promoting in `2022–2023`]).
How the author says to confirm it: Require Early Entry in the Hook's directional bias and intermediate trend alignment; never rely on small-`n` gross table alone (`pdf pp. 282, 287`).
Author's claimed result, if any: Bear Hook: `13/16` cross-market cells sell (`$41,768` sell vs `$13,728` buy; excluding S&P, only `$480` buy profit); S&P `Open - 160` `80%` win (`W/L 0.24:1` caveat!). Bull Hook: `$30,051` buy vs `$7,854` sell; S&P `Open + 80` `W/L 3.00:1`, `Open + 160` `64%` (`W/L 2.14:1`) (`pdf pp. 284, 287, 289`, author's historical gross results, small `n`, unverified).
How it could be measured: Backtest strict Bear Hook and Bull Hook `ORBP` entries (with `B9.L8.1` stops to fix the Bear Hook tail-loss `W/L 0.24:1` drag!) across `2005–2021` (for statistical power) and separately on `2022` and `2023` `SPY`/`MES`.
Conflicts: Note an important **small-`n` warning** (`Book #8`, `B8.L6.2` & `B8.L9.1`): on S&P `1982–1988`, Bear Hook had only `n = 10–16` trades and huge average losses (`$2,912` vs `$721` avg win on `Open-160` without stops!) — proving you MUST pair Bear Hook with an explicit stop (`B9.L8.1`) and verify on a larger multi-year sample before sizing up.
```

---

### Method B9.L4.4 — Strict 4-Criterion Quantitative Upthrust & Spring Reversal Filter (With S&P 500 Bear-Trap Inversion Warning)

```text
Layer: 4 (cross-ref L4 Methods 4.15–4.16 Book #3 Weis Springs/Upthrusts, L8 Method B9.L8.1 mid-range stop)
Method name: 4-Rule Quantitative Upthrust / Spring Reversal (`Day 3–6` Pivot Window) & Intraday Pullback Retest
Source: Crabel (1990), Ch. 33 "Upthrust and Spring Reversals" (pdf pp. 271–280) & Appendix (pdf pp. 296–297)
What it claims to identify or do: Translates Wyckoff's discretionary Upthrust and Spring concepts into four exact, unambiguous price criteria with a strict pivot-age limit (`<= 6` days) — while explicitly warning that **blind systematic daily-close entries FAIL on S&P 500 Upthrusts (`73%` loss rate for shorts!) and require intraday `30m`/`1h` retest execution + mid-range stops**.
Exact rule:
  1. **Exact 4-Rule Upthrust (`UP`) on Day `t` (`pdf pp. 271, 275, 297`):**
     - Price trades strictly above a prior **Pivot Top** (`High_p > High_{p-1}` and `High_p > High_{p+1}`) located **`2` to `5` days back** (`Day 3` to `Day 6` inclusive — **EXPLICIT CUTOFF:** pivots on `Day 7` or older REVERSED in testing, turning `64%` profitable as *buys*, `pdf p. 272`!), followed by a wide-spread downside reversal satisfying ALL 4 rules:
       1. `Close_t < min(Close_{t-1}, Close_{t-2})` (closes below both of the two prior closes);
       2. `Close_t < High_p` (closes back below the pivot top);
       3. `Close_t < Open_t` AND `Close_t < 0.5 * (High_t + Low_t)` (closes below open and daily mid-range);
       4. `Range_t > Range_{t-1}` (wide spread expansion vs prior day).
  2. **Exact 4-Rule Spring (`SP`) on Day `t` (`pdf pp. 276–279, 296`):**
     - Exact bullish mirror: price trades strictly below a prior **Pivot Bottom** located on `Day 3` to `Day 6`, AND:
       1. `Close_t > max(Close_{t-1}, Close_{t-2})`;
       2. `Close_t > Low_p`;
       3. `Close_t > Open_t` AND `Close_t > 0.5 * (High_t + Low_t)`;
       4. `Range_t > Range_{t-1}`.
  3. **CRITICAL S&P 500 WARNING & Mandatory Execution Filter (`pdf pp. 276–280`):**
     - **DO NOT trade daily-bar Upthrusts or Springs systematically on the close!** On **S&P 500 `1982–1988`**, selling the close of daily Upthrusts lost overwhelmingly (**buying** the close won **`73%`** of the time!, `pdf p. 276`), and Bonds Springs won only `49%` on close entry (`pdf p. 280`).
     - **Proper Usage:**
       * Use daily `UP`/`SP` as a **contextual bias / `ORBP` trigger** for the next `1–2` days ONLY if aligned with intermediate trend (`Ch. 1, pdf p. 14`), OR apply the exact 4 rules on **`30m` / `1h` intraday charts** (`pdf p. 276`).
       * Enter on the **low-momentum retest/pullback** in the bar(s) following the `UP`/`SP` rather than chasing the close (`pdf p. 276`).
       * **Hard Mid-Range Stop (`pdf pp. 276–277`):** Price must **NEVER close or rally back through the mid-range `0.5*(H+L)`** of the Upthrust (or drop below the mid-range of the Spring). Placing a stop `1 tick` beyond the Spring mid-range on Bonds Pattern 9 slashed average loss by `58%` (`$1,280 -> $539`) and quadrupled net profit (`+$682 -> +$2,747`)!
Timeframes it applies to: `30m` / `1h` intraday bars (recommended for systematic entry) and Daily bars (context/ORBP filter only) on `SPY` and `MES`.
Inputs needed: `30m`/`1h` or daily OHLC bars + pivot highs/lows (`N = 1` per Crabel Appendix `pdf p. 294`, or frozen L1 pivots).
Parameters the author leaves open:
  - Exact pullback entry fraction inside the `UP`/`SP` bar on `30m`/`1h` charts ("not specified" -> [Suggestion: limit entry at `25%–33%` retracement into the `UP`/`SP` bar, hard stop `1 tick` beyond `50%` mid-range, cancelled if bar breaks `50%` first]).
How the author says to confirm it: Validate pivot age (`<= 5` bars back, NOT `>= 6–7` bars), require mid-range to hold, and verify separately on S&P 500 in bear (`2022`) vs bull (`2023`) trends given the massive `73%` bull-market Upthrust short-trap risk!
Author's claimed result, if any: T-Bonds (`1978–1987`, 3-day hold): `Day 3–6` Upthrusts `68%` win (`56` trades, `+$18,690`), `Day 7` inverted to `64%` buy; Springs `49%` unstopped -> mid-range stop quadrupled Pattern 9 profit (`+$682 -> +$2,747`); **S&P 500 (`1982–1988`): daily Upthrusts inverted to `73%` BUY!** (`pdf pp. 272, 276–277`, author's historical results, unverified on 2022–2023).
How it could be measured: Test Crabel's exact 4-rule `UP`/`SP` (`pivot age 2..5 bars`) on `30m` and `1h` `SPY`/`MES` bars in `2022` and `2023` separately (both close entry vs pullback entry + `50%` mid-range stop), AND test whether daily Upthrusts still trap shorts in `2023` (bull) while working in `2022` (bear).
Conflicts: **Major empirical reality check on Book #3 (`Method 4.16` Weis Upthrusts)!** Weis already warned against shorting Upthrusts in uptrends (`4.16`), and Crabel provides hard S&P 500 data proving WHY (`73%` short-failure rate on daily S&P Upthrusts in a bull trend!), while giving Weis's `4.15`/`4.16` exact 4-criterion coding rules, a `Day 3–6` pivot-freshness bound, and the `50%` mid-range stop!
```

---

## Layer 6 — Intraday Time-Decay Position Sizing

### Method B9.L6.1 — Intraday Elapsed-Time Size Decay & Early-Entry Urgency Scaling

```text
Layer: 6 (cross-ref L4 Method B9.L4.1 ORB/EE, L6 Methods 6.6–6.8, L8 Method B9.L8.1)
Method name: Intraday Elapsed-Time Position-Size Decay Rule for Opening Range Breakouts
Source: Crabel (1990), Ch. 1 "Opening Range Breakout I" (pdf pp. 14, 18) & Ch. 2 "Early Entry" (pdf p. 21)
What it claims to identify or do: Scales breakout position size monotonically downward as elapsed time from the `09:30 ET` RTH open increases — reflecting the empirical decay in breakout continuation probability and remaining session profit runway.
Exact rule:
  1. **Urgency Gradient (`pdf pp. 14, 18, 21`):**
     - **Peak Probability Window (`09:30–09:40 ET`, first `5–10 minutes`):** Highest continuation odds -> allocate **`1.0×`** base risk/size (and ideal for pure `EE` trading).
     - **Mid-Morning to Mid-Session (`09:40–12:30 ET`):** Probability of clean getaway drops with every passing minute -> **scale position size downward** proportionally to elapsed time from open.
     - **Late-Session Cutoff (approaching close):** Worst risk-reward ("time is running out and it is difficult to realize a profit") -> **halt new ORB entries (`0.0×` size)** unless a high-conviction late `5m` volume-climax reversal gets immediate gratification (`pdf p. 29`).
  2. **Pure Early-Entry Hard Cutoff (`pdf p. 21`):** If running the pure Early Entry ORB variant, **cancel all unfilled ORB stop orders at `09:40 ET`** (`10 minutes` post-open).
Timeframes it applies to: Intraday `09:30–16:00 ET` RTH sessions on `SPY`, `MES`, and `0DTE`/`1DTE` `SPX` options.
Inputs needed: Exact entry timestamp `t_entry` (minutes elapsed since `09:30 ET` RTH open) and base L6 position size `Size_0`.
Parameters the author leaves open:
  - Exact decay curve `w(t_entry)` after `09:40 ET` and exact afternoon entry cutoff time ("adjust the size of your position downward as the day goes on" — "not specified" -> [Suggestion: test piecewise step decay `w = 1.0` (`09:30–09:45`), `0.75` (`09:45–10:30`), `0.50` (`10:30–12:00`), `0.0` (`> 12:00 ET`) AND linear time-remaining decay `w(t) = sqrt(T_rem / 390)` on `2022` and `2023` separately]).
How the author says to confirm it: Bucket historical ORB trades by entry minute (`0–10m`, `10–30m`, `30–60m`, `60–180m`, `> 180m`) and verify monotonic decay in win rate and `W/L` ratio.
Author's claimed result, if any: Qualitative practitioner observation across all 1982–1989 futures studies ("the earlier in the session the entry is taken the better the chances for success; ideal is within the first ten minutes", `pdf p. 14`, unverified quantitatively).
How it could be measured: Stratify all `2022` and `2023` `SPY`/`MES` ORB triggers by entry time bucket (`5m`, `15m`, `30m`, `60m`, `120m+`) and test whether elapsed-time size decay improves Sharpe and `CDaR_95` via the L6 5-step ablation harness.
Conflicts: Complements Book #5 (`Method 5.7` `5–10m` open wait): test head-to-head on `2022–2023` whether `09:30–09:40 ET` is the *best* ORB window (Crabel) or a *noise trap* to wait out (Shannon, Coulling `3.16`) — this exact 10-minute test resolves a major 3-book disagreement!
```

---

## Layer 8 — Intraday Time-Stop ("Clock Starts Ticking"), Breakeven Ratchet & Overnight Hold Rules

### Method B9.L8.1 — S&P `5–10 Minute` Breakeven / Getaway Clock, Counter-Momentum Exit, Open-Revisit Invalidation & Overnight Hold Gate

```text
Layer: 8 (cross-ref L3 Method B9.L3.2 EE Failure, L4 Methods B9.L4.1–B9.L4.4, L8 Method B8.L8.2 Sinclair autocorrelation stop gate)
Method name: Crabel Intraday Getaway Time-Stop (`5–10m` S&P Breakeven), Open-Revisit / `61.8%` Invalidation, Counter-Momentum Trim & Overnight-Carry Gate
Source: Crabel (1990), Ch. 1 (pdf pp. 14, 18), Ch. 2 (pdf pp. 21–22), Ch. 10 (pdf p. 77), Ch. 24–25 (pdf pp. 179, 190), & Ch. 33 (pdf pp. 276–277)
What it claims to identify or do: Manages intraday momentum/breakout positions after entry via strict time-to-profit clocks, structural price-action invalidation, and clear rules separating same-day RTH exits from multi-day (`2–5 day`) trend-run holds.
Exact rule:
  1. **"The Clock Starts Ticking" — S&P `5–10 Minute` Getaway & Breakeven Rule (`Ch. 1, pdf pp. 14, 18`):**
     - An ideal ORB trade shows profit almost immediately. The longer price stalls at entry, the higher the failure probability.
     - **S&P 500 Rule (`pdf p. 18`):** The S&P normally requires **no more than `5 to 10 minutes`** after entry for a clear getaway (`<= 60 minutes` in slower commodities). Move the protective stop to **breakeven** quickly once getaway occurs (within `5–10 min` on S&P if in profit, or exit/tighten if stalled).
     - Multiple contracts: take partial profit as the move extends so a pullback to the breakeven stop still guarantees net profit; trail stop on runner (`pdf p. 18`).
  2. **Structural Intraday Exit & Invalidation Rules (`pdf pp. 22, 179, 190, 276–277`):**
     - **Counter-Momentum `5m` Exit (`pdf p. 22`, Chart 3):** Take profits / tighten stop when a recognizable counter-move `5m` bar expands in range against the ORB (`B9.L3.2`).
     - **Post-`2BarNR` / `3BarNR` Open-Revisit & `61.8%` Invalidation (`pdf pp. 179, 190`):** After breaking away from the open out of a `2BarNR`/`3BarNR` contraction, **price should NOT return to the opening price** (disqualifies Trend Day -> place stop at the Open after initial getaway, then trail behind Wave-2 pivot or low-volume acceleration point; suspect move if Wave-2 retraces `> 61.8%` of initial impulse!).
     - **Upthrust/Spring Mid-Range Stop (`pdf pp. 276–277`):** Hard stop `1 tick` beyond the `50%` mid-range of the Upthrust/Spring bar.
     - **Large Counter-Gap `30-Minute` Profit Clock (`pdf p. 253`):** If fading a large S&P gap in the first `5–7 min`, **profits MUST be visible within `30 minutes`** or exit immediately.
  3. **Same-Day Close vs `2–5 Day` Multi-Day Hold Gate (`pdf pp. 14, 77, 176, 190, 198`):**
     - **Default:** Exit at RTH close (`16:00 ET`) — in Crabel's `2BarNR` study across `128` tests, same-day `0-day` close exits accounted for `56%` of the highest-win-rate trades (`pdf p. 176`).
     - **Multi-Day Hold Exception (`2–3` to `5` days, `pdf pp. 14, 179, 190`):** Hold an `ORB` position overnight ONLY IF a **substantial profit is already visible at RTH close** AND Day `t+1` confirms (ideal = gap + open breakout in trade direction; never let price return back into the contraction pattern). Notice on S&P `2BarNR`/`3BarNR` (`pdf pp. 185, 198`): **longs** expanded gross profit over `1–5` days (`3BarNR Open+80`: `0d $17.6k -> 2d $37.7k`), whereas **shorts** peaked on Day `0` close (`3BarNR Open-160`: `0d S 67%` -> `2d/5d` flipped to *Buys*!) -> **never blindly hold short S&P ORBs multi-day in a bull trend!**
     - **Post-`RE3` Expansion Profit-Taking (`pdf p. 77`):** After a 3-day Range Expansion (`RE3`) momentum surge, most remaining impulse finishes by the next morning's open -> take profits on Day `t+1` RTH open rather than holding through the next session.
Timeframes it applies to: `1m` / `5m` intraday management on `SPY` and `MES` (plus Day `0` -> Day `1–5` carry gate).
Inputs needed: Entry price & timestamp, running unrealized P&L, `5m` bar ranges, RTH `Open_t`, Wave-1/Wave-2 pivots, and EOD P&L in ATR/R multiples.
Parameters the author leaves open:
  - Exact numeric definition of "substantial profit at RTH close" to qualify for overnight hold and exact breakeven trigger distance before moving stop to entry ("not specified" -> [Suggestion: trigger breakeven stop when `MFE >= 0.5 * Stretch` or after `10–15 min` if `unrealized_P&L >= +0.25 * Stretch`; allow overnight hold ONLY when EOD close `P&L >= +1.0 * ATR(10)` AND close is in top/bottom `25%` of daily range]).
How the author says to confirm it: Compare unstopped hold-to-close baseline against (a) `5–10m` S&P breakeven/time-stop, (b) Open-level stop after getaway, and (c) `5m` counter-momentum exit on historical intraday bars.
Author's claimed result, if any: S&P `3BarNR` (`pdf p. 198`): `0-day` close `Open+160` `74%` (`+$18.3k`) vs `2-day` `61%` (`+$27.0k`); `Open-160` `0-day` Short `67%` (`+$9.6k`) while `2-day` flipped against shorts; Bonds Spring Pattern 9 mid-range stop cut avg loss `$1,280 -> $539` and raised net `+$682 -> +$2,747` (`pdf p. 277`) (author's historical results, unverified on 2022–2023).
How it could be measured: Run MAE/MFE time-to-profit curves (`Source #7 Method 9.1`) on `2022` and `2023` `SPY`/`MES` ORB trades at `5m, 10m, 15m, 30m, 60m` to empirically validate whether stalled S&P ORBs at `10 min` have negative forward expectancy (Sinclair's `B8.L8.2` autocorrelation test!).
Conflicts: **Clean synthesis with Sinclair (`Book #8`, `B8.L8.2`):** Sinclair warns that stops hurt mean-reverting trades and ONLY help momentum trades with positive autocorrelation — Crabel's `5–10m` S&P getaway clock and Open-revisit invalidation apply *strictly* to momentum `ORB` breakouts (and explicitly NOT to rotational range fades!), making it an exact empirical test of whether S&P opening breakouts exhibit positive short-horizon autocorrelation in `2022` and `2023`!
```

---

## Cross-Book Conflicts, Modern Scaling Fixes & Integration Notes (Book #9 vs Sources #1–#8)

1. **CRITICAL — 1982–1988 S&P Fixed-Point Scaling & Bull-Bias Trap:**
   - Crabel's `80` / `160` / `200` / `50` S&P "points" were measured on a `~150–300` S&P 500 index (`80 pts = 0.80` index pts ≈ `0.3%–0.4%`; `160 pts = 1.60` index pts ≈ `0.6%–0.8%`), during a relentless 1982–1988 bull market (causing S&P downside ORB control to sit at `49%` and daily Upthrust shorts to lose `73%`). Always replace fixed point values with **`k * Stretch_10`** or **`ATR(10)` fractions** and validate `2022` (bear) and `2023` (bull) separately!
2. **Contraction/Expansion Bridge to Sinclair (`Book #8`) `0DTE`/`1DTE` Options:**
   - Crabel's single biggest empirical discovery (`$710k` contraction ORBs vs `$102k` expansion ORBs, `7×` spread, `WS4`/`WS7` flipping S&P breakouts into fades!) gives our **Layer 5 Options Selector (`Book #8`, `B8.L5.2–B8.L5.3`)** an extraordinary regime switch:
     * **Day after `NR7` / `ID/NR4` / `2BarNR` / `3BarNR` / `Doji+NR4`:** High trend-day / breakout-expansion risk -> **PAUSE short-vol straddles/condors** and deploy directional momentum / debit spreads / hedged risk reversals on `ORB`!
     * **Day after `WS4` / `WS7` wide-spread expansion:** Post-expansion chop / mean-reversion (`S&P Open+160/+80` flips to fades!) -> **FAVOR mean-reversion fades and short-vol `SPX` iron flies / max-dollar-skew strangles**!
3. **First `5–10` Minutes Debate (`Book #9` Crabel vs `Book #5` Shannon & `Book #2` Coulling):**
   - Coulling (`Method 3.16`) and Shannon (`Method 5.7`) warn to **wait out the first `5–10` minutes** of RTH open noise, whereas Crabel (`B9.L3.2`, `B9.L6.1`, `B9.L8.1`) calls the first `5–10` minutes the **highest-probability Early Entry window** (`EE1`/`EE2`) and decays size thereafter! Benchmarking `09:30–09:40` vs `09:40+` on `2022` and `2023` `SPY`/`MES` cleanly settles this 3-book conflict with data.
4. **S&P Opening Gaps — Independent Convergence (`Book #9` Crabel vs `Book #5` Shannon):**
   - Both Crabel (`B9.L4.2`, `1990`) and Shannon (`Method 4.24`, `2023`) prove that **large S&P 500 opening gaps favor continuation, NOT blind gap-fading** — and only permit fading a large gap if reversal occurs immediately off the open (`5–7 min` / `2 ticks` inside prior range / failed VWAP reclaim).
5. **5m Climax Volume vs 30m Low-Volume Pullbacks (`Book #9` vs `Book #2` Coulling & `Book #3` Weis):**
   - Crabel reconciles a common multi-TF volume paradox (`pdf p. 28`): pullbacks on `30m` charts should be low-volume (`Coulling 3.14` / `Weis 4.18`), whereas on a **`5m` chart**, a **7–10 bar volume climax spike** after a `25–35m` counter-move signals trapped late-chaser liquidation and marks the exact resumption trigger!
6. **Gross-Profit & Slippage Warning (`Book #9` vs `Book #8` `B8.L7.1` & `Source #7` `9.3`):**
   - Crabel explicitly warns (`pdf pp. 144, 156`) that breakout stop orders incur heavy momentum slippage and that NONE of his tables include slippage, commissions, or stops. Every Crabel rule must pass `Source #7` (`Method 9.3`) slippage-adjusted Implementation Shortfall and `Method 9.5` `DSR`/`PBO` before promotion.
