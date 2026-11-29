# Books & Papers Research Index — Round 2 (Layers 4, 5 & 8)

**Output directory:** `D:\0dte\ibkr_analysis\anatomy\research\books2\`
**Created:** 2026-11-22
**Isolation Verified:** Zero edits made to `research\books\`, `research\papers\`, or any project code/test files; zero overlap with Claude's parallel helper papers (Zarattini/Aziz/Barbon, Gao et al., Baltussen et al., Lucca & Moench, Lou/Polk/Skouras, Heston/Korajczyk/Sadka, Vilkov, Beckmeyer/Branger/Gayda, Bandi/Fusari/Reno, Muravyev & Ni, Dim/Eraker/Vilkov, CBOE 0DTE notes, and Colin Bennett *Trading Volatility*).

---

## Context: Why Round 2 Exists (Reconciliation with Round 1 Failures)

From `LAYER4_RESULTS_FOR_OWNER.md` & `SPEC_2026-11-21_trade-anatomy-v1.md`:
- **Frozen layers:** `0` (Data), `1` (Market Structure + TOD 60m RV), `2` (Levels), `3` (Momentum/Volume context), `6` (Risk Governor — 6 rules), `9` (Journal).
- **What ALREADY FAILED on SPY 2016–2023 (pre-registered 2016–19 design -> 2020–23 confirm):**
  1. Nison candle patterns in context (`15m/1h/4h/daily`) — FAIL (`-7 pts` confirmed on `15m`).
  2. Volume sequences (`SV/TV/ST/DT/WV/SOT`) with caution checks — FAIL (`-3.5` to `-4.2 pts`).
  3. Shannon AVWAP cross purchase/short sale — FAIL (`1h` leaned `+3.1 pts`, `t = 1.24`, not significant).
  4. Crabel ORB & strict 4-rule upthrust/spring — FAIL (`2016–19` passed, `2020–23` failed `+2.1 pts, t = 0.67`).
  5. Pivot-point setups — FAIL.
  6. Generic gap fade (`layer4_batch_report.txt`), unconditional late-day momentum (`layer3_report.txt`), VWAP trend, vol-surprise momentum — FAIL.
  7. Owner's 15m reversal rule on SPY shares / MES — directional lean `+1.5..+3.0 pts`, **LOST money after costs** (`-0.38 bp/trade` on 2016–19; 2020–23 carried solely by 2020).
  8. Always-long 0DTE ATM options — lost `\$5–\$6/trade` across every setup (small `5–9 bp` moves cannot clear 0DTE theta + spread).
- **The ONLY Round 1 Pass:** `E2` FOMC pre-announcement drift (`close t-2 -> 14:00` decision day: `+44.1 bp` vs `+7.8 bp`, `t = 2.14`, 5/6 yrs positive, fragile, 2-day hold).

**Round 2 Strategic Shift:**
- **Layer 4 (`BOOKS2_L4_setups.md`):** Drops intraday chart/candle/volume/AVWAP/ORB/pivot patterns completely in favor of **10 structural, calendar, institutional-flow, closing-auction, VIX/VRP, and daily mean-reversion empirical setups** from open-access peer-reviewed/working papers — each with exact reported statistics AND explicit replication/decay warnings!
- **Layer 5 (`BOOKS2_L5_trade_plan.md`) & Layer 8 (`BOOKS2_L8_exits.md`):** Extracts **12 exact mathematical & structural rules** from the owner's copy of **Sheldon Natenberg's *Option Volatility and Pricing* (2nd ed.)** explaining *mathematically* why 0DTE ATM options eat small moves, when to stay in `SPY`/`MES` vs switching to IV-anchored vertical credit/debit spreads, exact time-decay curves, skew-adjusted Greeks, early-exercise/pin-risk protection (`SPY` vs `SPX`), and anti-martingale option management.

---

## Sources Extracted in Round 2 (1 Core Book + 18 Primary Open-Access Papers — 22 Methods Total)

| # | Source | Author(s) | Edition / Venue | Layers Populated | Key Contributions & Decay / Errata Notes |
|---|---|---|---|---|---|
| 1 | *Option Volatility and Pricing: Advanced Trading Strategies and Techniques* (Owner's PDF) | Sheldon Natenberg | 2nd ed., McGraw-Hill Education (2014/2015), `842` PDF pp. | **L5 (`7`), L8 (`5`)** (**12 methods**) | Underlying-first directional gate, 40% ATM rule (`0.399*F*sigma*sqrt(t)`), 1-SD Gamma Rent breakeven move, exact discrete ATM decay `TV*[1 - sqrt((t-1)/t)]`, ATM vs ITM/OTM `t -> 0` decay divergence, non-inverting Vertical Spread ATM-anchor rule (low IV buy ATM; high IV sell ATM), Volga & `|Gamma/Theta|` efficiency (**verified `pdf p. 375` print typo fixed!**), `Lambda` & SPX liquidity frontier, skew-adjusted delta & butterfly-implied distributions, expiration straddles (`S&P 500` excess kurtosis `10.415`), 4 adjustment policies + anti-martingale size-freeze, term-structure whippiness-weighted vega, American SPY early-exercise rules & dividend blackout, and physical SPY pin-risk vs cash-settled SPX. |
| 2 | Macro Announcement Risk Premium & FOMC Cycle | Savor & Wilson (2013, *JFQA*); Cieslak, Morse & Vissing-Jorgensen (2019, *JF*) | Open working papers (Penn / NYU / CBS) | **L4 (`4B.1`)** | Directly extends the sole Round 1 pass (FOMC) to **CPI, PPI, NFP & FOMC** (`+11.4 bp/day` vs `+1.1 bp/day`, `>60%` of ERP 1958–2009); explicitly flags Cieslak even-week FOMC cycle **post-2014 decay**. |
| 3 | Turn-of-the-Month & Institutional "Dash for Cash" | McConnell & Xu (2008, *FAJ*); Etula, Rinne, Suominen & Vaittinen (2020, *RFS*) | Open working papers (Purdue / Aalto) | **L4 (`4B.2`)** | Canonical 4-day ToM (`T-1` close -> `T+3` close: `+15 bp/day`, `t = 7.81` 1926–2005, persisted 1987–2005) + Etula et al. two-leg institutional cash-raising (`T-8..T-4`, `>2 bp` below VWAP) vs redeployment (`T..T+3`, `+4 bp` above VWAP). |
| 4 | Option-Expiration (`OpEx`) Week Drift & Pinning | Stivers & Sun (2013, *JBF*); Ni, Pearson & Poteshman (2005, *JFE*); Ni, Pearson, Poteshman & White (2021, *RFS*) | Open working papers (RePEc / Illinois) | **L4 (`4B.3`)** | Monthly 3rd-Friday OpEx-week positive drift, expiration-day strike pinning (`>=16.5 bp` stock distortion), post-OpEx hedge unwind reversal, plus explicit test of whether daily 0DTE options (2022–2023) diluted monthly OpEx. |
| 5 | Closing-Auction Price Pressure & Overnight Reversion | Bogousslavsky & Muravyev (2023, *JFM*); Cushing & Madhavan (2000, *JFM*) | Open SSRN / RePEc | **L4 (`4B.4`)** | Large ETF (`SPY`/`QQQ`) MOC closing-auction deviations average `3.63 bp` (`99th pct 16.32 bp`) and revert overnight; `15:55–16:00 ET` concentrates immediacy pressure. |
| 6 | Short-Term SPY Daily Mean Reversion & VIX Reversal | Connors & Alvarez (2008, public SPY replications 2016–2023); Nagel (2012, *RFS* / NBER 17653) | Public benchmarks + Open NBER | **L4 (`4B.5`)** | Exact daily `RSI(2) < 5` (`< 10`) above `SMA(200)`, exit `Close > SMA(5)` (2016–2023 OOS win rate `75%–82%`, PF `1.4–2.2`, low exposure `5%–15%`, open drawdown hazard in Mar 2020) + Nagel VIX-conditioned liquidity-provision scaling. |
| 7 | Opening-Gap Continuation vs Attention Gap-Up Reversal | Caporale, Plastun et al. (2020, *NAJEF*); Berkman, Koch, Tuttle & Zhang (2012, *JFQA*) | Open working papers (SSRN / RePEc) | **L4 (`4B.6`)** | Tests gap continuation + gap-up vs gap-down asymmetry (contrasting with Round 1 symmetric gap-fade FAIL), while explicitly flagging Caporale et al.'s finding that raw S&P 500 gap trading **fails after costs**. |
| 8 | Contrarian VIX Extremes & Variance Risk Premium | Giot (2005, *JPM*); Bollerslev, Tauchen & Zhou (2009, *RFS*) | Open Fed / Duke / RePEc | **L4 (`4B.7`)** | Rolling 20-percentile VIX extremes (`5d` & `20d` contrarian longs) + high-frequency 5m `RV` quarterly `VRP = VIX^2 - RV` predictability (`R^2 ~ 15%`, `t ~ 2.8–3.5`, noting attenuation at 1-month & post-2008). |
| 9 | Volatility-Managed SPY Scaling & Real-Time OOS Audit | Moreira & Muir (2017, *JF*); Cederburg, O'Doherty, Wang & Yan (2020, *JFE*) | Open working papers | **L4 (`4B.8`)** | Exact monthly `c_t / RV_t^2` inverse-variance scaling AND Cederburg et al.'s refutation proving recursive real-time `c_t` estimation error degrades OOS `CER` on SPY. |
| 10 | Intraday / Overnight Clock Seasonality & Pre-Holiday | Boyarchenko, Larsen & Whelan (2023, *RFS* / NY Fed 917); Bogousslavsky (2021, *JFE*); Ariel (1990, *JF*) | Open NY Fed / SSRN | **L4 (`4B.9`)** | `02:00–03:00 ET` European-open ES drift (`+1.48 bp/day`, requires Globex futures), `15:30–16:00 ET` arbitrage unwind, and Ariel pre-holiday (`9x–14x` 1963–1982) with **post-1990 large-cap decay warning**. |
| 11 | Leveraged-ETF EOD Rebalancing & Attenuation Refutation | Cheng & Madhavan (2009); Tuzun (2014, *Fed FEDS*); Shum et al. (2016, *RF*); Ivanov & Lenkey (2018, *JFM* / SEC DERA) | Open Fed / SEC DERA | **L4 (`4B.10`)** | Mechanical `A_0*(beta^2 - beta)*r_day` flow in `15:45–16:00 ET` on extreme-move days (`|r_day| >= 1.5%–2.0%`), paired with Ivanov & Lenkey's SEC finding that ETF capital flows shrink S&P 500 impact to **`< 1 bp`**. |

*(Note on recommended books from `BOOK_RECOMMENDATIONS_2026-11-22_layers4-5.md`: Grimes, Chan, Bulkowski, Raschke & Connors, Connors & Alvarez, Kaufman, Sinclair *Volatility Trading*, Tharp, and Davey were NOT present in the owner's local folder and were strictly NOT downloaded from any shadow library — ready to extract immediately if the owner supplies copies!)*

---

## Files Generated in `D:\0dte\ibkr_analysis\anatomy\research\books2\` (22 Methods Total)

- [BOOKS2_L4_setups.md](BOOKS2_L4_setups.md) — **10 methods** (`4B.1–4B.10`): Macro Announcement Days (`CPI/PPI/NFP/FOMC`), Turn-of-the-Month + Dash-for-Cash (`T-8..T-4` vs `T-1..T+3`), OpEx Week Drift/Pinning/Post-OpEx Unwind, Closing-Auction Imbalance Reversal (`15:55–16:00 -> 09:30`), Connors `RSI(2)` + Nagel VIX Reversal, Asymmetric Opening Gaps, Contrarian VIX Percentiles & `VRP`, Volatility-Managed SPY (`Moreira–Muir` vs `Cederburg`), Clock Seasonality (`02:00–03:00` ES, `15:30–16:00` unwind, Pre-Holiday), and Leveraged-ETF Rebalancing (`Tuzun/Shum` vs `Ivanov–Lenkey`).
- [BOOKS2_L5_trade_plan.md](BOOKS2_L5_trade_plan.md) — **7 methods** (`5B.1–5B.7` from Natenberg 2nd ed.): Underlying-First Directional Gate + 40% Rule + 1-SD Gamma Rent Breakeven, Exact Discrete/Continuous Time Decay by Expiry (`t -> 0` ATM explosion vs ITM/OTM decay), Non-Inverting Vertical Spread ATM-Anchor Rule (`IV < RV` buy ATM; `IV > RV` sell ATM), Volatility Spread Matrix + Volga + `|Gamma/Theta|` Efficiency, `Lambda` + SPX/SPY Liquidity Frontier + Underlying Bid/Ask Anchor, Skew-Adjusted Delta + Equity Straddle Delta Bias + Butterfly-Implied Density, and Long Expiration Straddles (`S&P 500` kurtosis `10.415`).
- [BOOKS2_L8_exits.md](BOOKS2_L8_exits.md) — **5 methods** (`8B.1–8B.5` from Natenberg 2nd ed.): Four Delta-Adjustment Policies + Anti-Martingale Size-Freeze + Gamma-Style Alignment, Negative-Edge Mandatory Exit + Term-Structure Whippiness-Weighted Vega, American SPY Early-Exercise & Dividend Blackout Defense, Expiration Pin-Risk Elimination (`SPY` vs Cash-Settled `SPX`/`XSP`), and Dynamic-Hedging Friction Limit + Illiquidity Exit Trap + Margin-for-Error Sizing.

---

## Verified Equation Erratum Caught in Natenberg (2nd ed., 2014)

- **Ch. 13 "Efficiency" (`pdf p. 375` vs `p. 376`, Method `5B.4`):** Visually verified — on `pdf p. 375`, the text prints a typo stating a negative-gamma / positive-theta trader wants `|gamma/theta|` *"to be as large as possible"*, contradicting the very next page (`pdf p. 376`) and numerical table (`Spread 3 butterfly = 925 < Spread 1 straddle = 959 < Spread 2 ratio = 1,212 -> Spread 3 is best`). **Exact rule:** LONG gamma maximizes `|Gamma / Theta|`; SHORT gamma MINIMIZES `|Gamma / Theta|` (maximizes `|Theta / Gamma|`).

---

## Recommended Testing Priority for Claude (Pre-Registered `2016–2019` Design -> `2020–2023` Confirm)

1. **Tier 1 — Highest OOS / Structural Survival Odds on SPY (Multi-Day & Auction Microstructure, Zero Chart Patterns):**
   - `4B.1` (Savor & Wilson scheduled **CPI / PPI / NFP** announcement days — directly expanding the only Round 1 pass, FOMC!),
   - `4B.2` (McConnell & Xu **Turn-of-the-Month `T-1..T+3`** + Etula et al. `T-8..T-4` selling pressure — 12 trades/yr, ultra-low friction),
   - `4B.5` (Connors **`RSI(2) < 5` above `SMA_200` -> `Close > SMA_5`** + Nagel VIX stratification — large 50–150+ bp moves easily clearing SPY/MES costs),
   - `4B.4` (Bogousslavsky & Muravyev **`15:55–16:00 ET` Closing-Auction Imbalance Overnight Reversion** — directly testable using our verified Layer 0 official-close vs 15:59 bar diff!).
2. **Tier 2 — Calendar & Regime Tests (Explicitly Check Modern 0DTE / Post-2014 Decay):**
   - `4B.3` (**Monthly OpEx Week & Post-OpEx Unwind** — compare 2016–19 pre-daily-0DTE vs 2020–23 daily-0DTE!),
   - `4B.7` (**Giot Extreme VIX `>=90th/95th` 5d/20d Contrarian** + **Bollerslev–Tauchen–Zhou 5m-RV `VRP`**),
   - `4B.9` (**`15:30–16:00 ET` RTH Clock Bucket Profile**; optional `02:00–03:00 ET` Boyarchenko ES drift if Globex bars are pulled).
3. **Tier 3 — Expected-Fail / Cost-Erosion Audits (Pre-Register Primarily to Confirm Null / Avoidance):**
   - `4B.6` (Asymmetric opening gaps — Caporale et al. warn net-of-cost fail on broad indices),
   - `4B.8` (Moreira–Muir inverse-variance scaling — Cederburg et al. warn real-time OOS CER failure),
   - `4B.10` (LETF `15:45–16:00` rebalancing on `>=1.5%` move days — Ivanov & Lenkey warn `< 1 bp` actual impact),
   - `4B.1b` (Cieslak even-week FOMC cycle — documented post-2014 decay) & `4B.9c` (Ariel pre-holiday — documented post-1990 large-cap decay).
4. **Layer 5 & 8 Execution Rule for ANY Passing Layer 4 Setup:**
   - Default to linear **`SPY` / `MES`** first (`5B.1`); ONLY test options if expected move clears Natenberg's exact delta-gamma-theta hurdle (`5B.1–5B.2`) OR when harvesting VRP via Natenberg's IV-anchored vertical spreads (`5B.3`: `IV > RV_hat -> Sell ATM credit spread`; `IV <= RV_hat -> Buy ATM debit spread`) in cash-settled European `SPX`/`XSP` (`8B.3–8B.4`)!
