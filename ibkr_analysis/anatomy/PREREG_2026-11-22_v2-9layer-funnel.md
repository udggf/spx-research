# v2 - the 9-layer human-trader decision funnel (DRAFT for the owner's confirmation; written 22 Nov 2026; NOTHING RUN)
Owner's pasted brief (Antigravity): every trade walks layers 0 -> 9 in order, and the report shows what each layer adds (ablation).
- v1 stays archived.
- The 2024-25 lockbox and the 2025-26 Massive holdout stay SEALED.
- The 2020-23 confirm does not run until the owner confirms this file.

## Read first: what is already known (honesty)
- The v2 structural sleeves (v2_structural_v1_report.txt) already scored the base signals of playbooks B, C and D on 2016-23:
  Connors cumulative RSI(2), EWMAC, FOMC / macro days. None passed. So 2020-23 is NOT a fresh test for B, C, D, only for what the funnel
  adds (layers 1-3, 5-8) and for playbook A.
- Recommendation: treat 2020-23 as the ablation / selection test. The decisive test of the final funnel is the lockbox, then the Massive
  holdout: once each, on the owner's approval.
- Numbers marked [OWNER] are not in any book. They need the owner's OK, or become A100 ranges.

## Layer 0 - data and clock
- SPY 1-minute panel 2016-23 and SPY daily, forward total-return adjusted (dividends known on the day).
- VIX and VIX3M; events 2018-23: FOMC, CPI, NFP. No PPI, so macro playbooks have a 2018-19 design.
- SPY 1-minute OPTION trade bars 2016-23 (train2 ~/spy_opts + local 2022-23).
  - Trades only, no bid / ask.
  - Expiries <= 2023-12-29; positions opened after 2023-11-24 use expiries <= 2023-12-29 only (no 2024 file).
- Holds may be multi-day (owner: the engine has its own risk rules; the intraday Layer 6 stays frozen for the intraday bot).

## Layer 1 - regime routing (known at the prior close)
- Calm: VIX < 35 and VIX < EWMA(0.95). Playbooks A and B allowed.
- Trend: daily frozen Layer 1 state = +/-2. Playbook C allowed, in that direction.
- Crisis: VIX >= 35. Only B (the defensive mean-reversion long) allowed; A is closed.
- D (scheduled events) is allowed in any regime.

## Layer 2 - location (frozen Layer 2 levels)
- B: the signal close is within 0.5 ATR(14) [OWNER] above an active support: daily swing low, prior-day low, prior-week low or SMA200.
- C: a daily close beyond the prior-week high / low, the first touch since that level formed (the frozen Layer 2 break finding).
- A and D: no location rule.

## Layer 3 - participation and microstructure (compact, from 2016-19 medians)
- B and C: relative volume of the signal day >= 1.0x its 20-day median [OWNER]; Corwin-Schultz spread below its 2016-19 median.
- A: VPIN below its 2016-19 median; Kontoyiannis entropy (v2 form) above its 2016-19 median, i.e. no strong pattern.

## Layer 4 - playbooks (one canonical signal each; no grid)
- **A, VRP (4B.27 / 4B.29)**, on SPY options:
  - Each eligible day at 15:45, sell a 30-DTE put credit spread (nearest expiry 25-45 DTE). The short strike is about 1 standard
    deviation out (S x (1 - VIX/100 x sqrt(DTE/365))), the long strike 5% below it.
  - Price = the last trade within 15 minutes of 15:45 for each leg; skip if either leg is staler.
  - One spread open at a time.
- **B, mean reversion (4B.5):** cumulative RSI(2) over 2 days < 35 with close > SMA200 -> buy SPY at the close (market-on-close).
- **C, trend (Layer 2 break + 4B.46):** a first-touch daily close beyond the prior-week high (low) with the EWMAC 16/64-64/256 forecast
  in the same direction -> SPY long (short) at the close.
- **D, events (4B.1 + FOMC):** long SPY from the close before a CPI / NFP day to that day's close, and from the close of t-2 to 14:00 on
  FOMC days.

## Layer 5 - instrument, entry, stop, size
- A: options. B-D: SPY shares, entry at the close (market-on-close; D's 14:00 exit is a market order).
- Stops: B = signal-day low - 1 ATR [OWNER]; C = 3 ATR(10) trailing (Tharp 8B.17); A = defined risk (the spread width); D = none (fixed
  window).
- Size:
  - shares are volatility-targeted to 10% a year [OWNER], 36-day EWMA volatility, capped at 1.0x equity per playbook;
  - A risks <= 2% of equity per spread [OWNER], about Quarter-Kelly for a negative-skew payoff (5B.27).
- Stage 2 meta-labeler (optional layer): the L2 logit / bagged trees of v2 structural, trained only on 2016-19 un-optimised playbook
  trades. Kept only if it beats the raw playbook on 2020-23, with the same 3 conditions as before.

## Layer 6 - the engine's own risk governor [OWNER: all numbers]
- At most one position per playbook.
- Total open risk <= 6% of equity (stop distance x size, plus A's maximum loss).
- Daily loss limit 2%: no new entries that day.
- Drawdown >= 15% from the peak: no new entries until it recovers to 10%.
- VRP (A) is halted whenever VIX >= 35.

## Layer 7 - execution and friction
- Shares: $0.009 a share commission; $0.01 for market legs; limits fill only on a 1-cent trade-through.
- Options: commission $0.65 a contract a side, plus a spread haircut SWEEP of $1 / $2 / $4 per contract round trip. Reported for all
  three; the gate uses $2.
- Carver 10% position inertia on the vol-targeted sizes; cost-speed flag > 0.13 SR / yr.

## Layer 8 - exits (one canonical exit per playbook + one alternative where the brief names one)
- A: (a) close at 21 DTE, or (b) 50% of the maximum profit, whichever first. Both close at once if VIX >= 35 (vol-spike exit).
- B: (a) first close > SMA5, or (b) AFML OU optimal trading rule (8B.22: phi and sigma fitted on 2016-19 B trades; 20 x 20 profit / stop
  grid on SYNTHETIC paths only, so no real-data search).
- C: (a) forecast sign flip, or (b) 3 ATR(10) trail only.
- D: fixed window, no alternative.

## Layer 9 - journal, ablation and gauntlet
**Ablation, per playbook, design and confirm side by side:**
1. L4 alone;
2. L1 + L4;
3. L1 + L2 + L4;
4. L1 + L2 + L3 + L4;
5. full L1-L8;
6. + meta-labeler.

**Trial ledger** (every row counted in N):

| Group | Count |
|---|---|
| Ablation steps: 5 for each of A, B, C x 2 exits | 30 |
| Ablation steps: 5 for D | 5 |
| Meta-labelers | 2 |
| Portfolio (equal / Carver / HRP) | 3 |
| **Total N** | **40** |

The option-spread sweep ($1 / $4) is reported, not counted. DSR uses N = 40 and a strict N = 40 + v2 structural 29 + v1 428,291.

**Choice (2016-19 only):** per playbook, the exit with the higher design t of the FULL stack. Nothing else is chosen.

**Gates, all must pass, for each playbook's full stack:**
1. Confirm 2020-23:
   - >= 20 trades;
   - mean excess > 0;
   - >= 3 of 4 years up;
   - Holm at 5% across the 4 playbooks.
2. Random-entry benchmark >= 90% (8,000 runs, matched hold and direction; A: random entry days with the same rules).
3. Bootstrap P(total < 0) < 5%.

Reported: PSR, DSR (N 40 and strict), PBO (on the 30 ablation x exit rows), HHI, total without the 2 best days, cost speed,
P[p < p*] (target annual SR 1.0), Tharp E_R, and the look-ahead check (data cut 2020-12-31: 0 differences required).

**Portfolio:** only if >= 2 playbooks pass; weights from 2016-19.

**Afterwards (owner's approval each time):** the frozen funnel goes ONCE on the 2024-25 lockbox, then ONCE on the Massive holdout.
The Massive holdout has SPY shares only, so A cannot be checked there.

## Owner decisions needed before running
1. The [OWNER] numbers: 0.5 ATR location band; relative volume >= 1.0x; B stop 1 ATR; 10% vol target; A risk 2% a spread; the
   governor's 6% / 2% / 15% / 10%. Accept them, or give your own numbers, or let them be A100 ranges (more trials).
2. Agree that 2020-23 is the ablation / selection test here and the lockbox the decisive one.
3. Playbook A's option-price model (last trade within 15 min, spread sweep $1 / $2 / $4, gate at $2).

## OWNER CONFIRMATION (22 Nov 2026, before any run) - these override the draft above; all FIXED (no A100 ranges)
1. Settings:
   - B location band 1.0 ATR (was 0.5); B catastrophe stop 3.0 ATR below the signal-day low (was 1);
   - relative volume >= 1.0x; vol target 10% / yr (36-day EWMA); A risk 2% a spread; total open risk 6%; daily loss limit 2%.
   - Drawdown rule (deadlock fixed): at >= 15% drawdown all NEW position sizes are cut by 50% until the drawdown is <= 10%.
2. Playbook A has two sub-rows, each a separate playbook in Holm (0DTE spread not run: keeps the trial count small):
   - A30: 25-45 DTE (nearest 30), exit at 21 DTE or 50% of the maximum profit;
   - A7: 5-10 DTE (nearest 7), exit at 1 DTE or 50%.

   VIX >= 35: new entries halted (primary). Variant "force-close open spreads when VIX >= 35" is reported and counted.
3. Playbook E = v2 structural T12 (15:50 -> 15:59 move beyond 1.5 sd, fade from the close to the next open). Its layers, fixed by Claude
   before running (the brief gave none):
   - L1: calm regime only;
   - L2: the 15:59 price in the top (bottom) 10% of the day's range for an up (down) move;
   - L3: 15:50-15:59 volume >= 1.0x its 20-day median for the same window.
4. Agreed: 2020-23 is the ablation / selection period. The 2024-25 lockbox and the 2025-26 Massive holdout stay sealed (once each, on
   the owner's go-ahead).
5. Option costs:
   - commission $0.65 per contract per side ($2.60 per 2-leg spread round trip);
   - spread haircut per CONTRACT round trip $1 / $2 / $4, i.e. $2 / $4 / $8 per 2-leg spread;
   - GATE AT $2 PER CONTRACT = $4 PER SPREAD. Prices: last trade 15:30-15:45 for each leg.

## Implementation details fixed before running
- **VIX:** VIX for A strikes and all gates = the PRIOR close (known at 15:45).
- **A strikes:**
  - short = nearest traded strike <= S x (1 - VIX/100 x sqrt(DTE/365)); long = nearest traded strike <= 0.95 x short.
  - S = SPY at 15:45 (unadjusted, as strikes are).
  - Daily marks at 15:45. A leg with no trade that day: exit delayed to the next day; at expiry use intrinsic value.
- **A excess:** net P&L as % of equity (no drift baseline). Its random benchmark = the same spread rules entered on random days.
- **Trial rows (distinct only):**

  | Playbook | Rows | Count |
  |---|---|---|
  | A30, A7 | L4; +L1; +L3; full; full force-close | 5 each = 10 |
  | B, C | L4; +L1; +L2; +L3; full exit a; full exit b | 6 each = 12 |
  | D | L4; full | 2 |
  | E | L4; +L1; +L2; +L3; full | 5 |
  | Meta-labelers (on the L1-L4 trades of B-E) | | 2 |
  | Portfolios (if >= 2 playbooks pass) | | 3 |
  | **Total N** | | **34** |

- **Steps:**
  - Steps L4 .. +L3: unit size, canonical exit (a), costs on.
  - "Full": + L5 sizing / stop + L6 governor (that playbook alone) + L8 exit (B, C: both exits; the design-t winner is the choice).
- **D / E risk for the 6% cap:** 2 x ATR(14) of the position (no stop).
- **A P&L in the governor:** recognised on the exit day; shares are marked daily.
- **B exit (b), AFML OU rule:**
  - x = log(close / SMA5); phi and sigma fitted by OLS on 2016-19 daily x;
  - 10,000 synthetic paths from the median design entry x, 20 days maximum;
  - 20 profit x 20 stop levels in sigma units (0.5 .. 10);
  - choose the pair with the best synthetic Sharpe, then apply it to real B trades (3 ATR catastrophe stop kept).

## OWNER REVISION 2 (22 Nov 2026, before any run) - SUPERSEDES the [OWNER] values of confirmation 1
**FIXED safety rails (Layers 5-6, never searched):**
- vol target 10% / yr (36-day EWMA);
- A max loss 2% of equity a spread;
- total open risk 6%; daily loss limit 2%;
- drawdown >= 15% -> all new sizes x 0.5 until the drawdown is <= 10%;
- VIX >= 35: no new A entries.

**Small searched menus, chosen on 2016-19 only, every combination counted in N.**
- Choice = the highest PLATEAU score: the median design t of the configuration and its one-step neighbours along each dimension.
- Configurations need >= 20 design trades.
- A searched choice that is "OFF" drops that layer.

| Playbook | Rows | Trials |
|---|---|---|
| A30 and A7 (each) | (1) L4 alone at 1.0 SD / 50% profit-take, no layer gates. (2) L1 on, search short strike {0.75, 1.0, 1.5} SD x profit-take {25, 50, 75}% x L3 VPIN / entropy {OFF, ON} = 18. (3) The full stack at the chosen setting, VIX variant hold vs force-close at VIX >= 35 = 2 | 21 each = 42 |
| B | (1) L4 alone. (2) L1 on, search L2 band {OFF, 0.5, 1.0, 2.0} ATR x L3 relative volume {OFF, 0.8, 1.0, 1.25}x x Corwin-Schultz {OFF, < 2016-19 median} = 32. (3) Full stack with L1-L3 fixed at the choice, search stop {none, 3.0, 2.0, 1.0} ATR below the signal-day low x exit {SMA5, AFML OU} = 8 | 41 |
| C | (1) L4 alone. (2) L1 on, search relative volume x Corwin-Schultz = 8. (3) Full stack, exit {forecast flip + 3 ATR(10) trail, trail only} = 2 | 11 |
| D | L4 alone; full | 2 |
| E | L1 {OFF, ON} x L2 {OFF, ON} x L3 {OFF, ON} = 8 (all OFF = L4 alone) + full at the choice = 1 | 9 |
| Meta-labelers (bagged trees, L2 logit), on the chosen L1-L3 trades of B-E | | 2 |
| Portfolios (equal / Carver / HRP; only if >= 2 playbooks pass) | | 3 |
| **FINAL TRIAL COUNT** | | **N = 110** |

DSR uses N = 110 and a strict N = 110 + v2 structural 29 + v1 428,291. 0DTE spread not run.

**Ablation table, per playbook:** L4 alone -> + L1 (all searched filters OFF) -> + L1 + L2 (the chosen L2, L3 OFF) -> + L1 + L2 + L3 (the
chosen configuration) -> full L1-L8 -> + meta-labeler.

**Gates, unchanged:** the chosen full stack of each playbook (A30, A7, B, C, D, E: Holm across 6), random-entry benchmark >= 90%,
bootstrap P(total < 0) < 5%. Option costs gate at $2 per contract = $4 per spread round trip, plus $2.60 commission per spread.
