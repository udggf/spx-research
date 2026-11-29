# Digest: SPY direction driver 7 - calendar effects (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 7). Claim status is MINE.

## Headline
Calendar dummies explain < 1% of SPY's daily variance and most famous ones are dead or reversed in SPY after publication /
after 2018: Monday effect (Monday was SPY's BEST weekday 2016-26), January effect (never in value-weighted SPY), pre-FOMC
drift and FOMC even weeks (gone, as in driver 1), Halloween / Sell in May (reversed in the US 2016-25), Santa rally (negative
2023-25). Nothing at 1 min - 1 hour without option-flow data. What survives is mechanical settlement flow.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| **3rd Friday a.m. SPX settlement spike: SOQ +18.5 bp above Thursday close; long Thu close -> short Fri open -> flat Fri close earned +27.5 bp gross / +24.2 bp net in ES (t 3.47), 16 of 19 years, Feb 2003-Dec 2021; mechanism = dealer charm hedging overnight; 2026 revision reports a smaller +10 bp spike** | Baltussen-Terstegge-Whelan 2023 WP / 2026 rev ("Third Friday Price Spike", R&R RFS) | Not checked; mechanism plausible; publicised late 2023. CANDIDATE; 2022 onward is out of sample |
| 0DTE SPXW expiring-delta unwind 12.5-17 bp at the close | Amaya et al. 2026 | Needs PAID market-maker flow (drivers 4, 8) |
| **"Dash for cash" (turn of month under settlement rules): forced selling T-8..T-4, reversal T-3..T-1 +25 bp abnormal / +36 bp raw; worst selling-pressure decile +98 bp (t 3.76), July 1995-Dec 2013; cutoff moves one day later when settlement shortens** | Etula-Rinne-Suominen-Vaittinen 2020 RFS | Known RFS paper; numbers not checked. CANDIDATE; 2014 onward out of sample |
| Classic turn-of-month [-1,+3] faded in SPY 2012-26 (Sharpe 0.30 vs buy-and-hold 0.81) | practitioner blogs (include 2024-25) | SECONDARY |
| Pre-holiday +15 bp/day on SPY 2016-26 (~9 a year) | FinLab blog (includes 2024-25) | SECONDARY; t = 2 needs 19-27 years |
| Monday effect reversed (Monday +9.5 bp, best weekday 2016-26) | Optinod (includes 2024-25) | SECONDARY; no edge |
| January effect: small caps only, decayed after 1982 | Keim 1986; Ritter 1988; Pomorski | Known; nothing for SPY |
| Presidential cycle year 3 > year 2: not significant 1872-2022 (t 1.37) | Shiller data via Trade8 | Annual; irrelevant for us |
| Halloween: +4.5 pt winter-summer globally (t 11.4, 1693-2011) but reversed in US SPY 2016-25 | Zhang-Jacobsen; ThinkMarkets/FinLab | Accept "not in SPY now" |

## Testability on OUR data
- Rule 1 (3rd Friday spike + reversal, 12 a year): out of sample for the paper from 2022. Our SPY 1-minute data cover
  2016-01 .. 2025-10 (2024-25 used once for the direction rebuild, not for this rule). 2022-01 .. 2025-10 = ~46 events;
  at +24 bp net, sd ~105 bp -> expected t ~1.5 (lower if the 2026 revision's +10 bp is the new size). Quarterly 3rd Fridays
  are SPY ex-dividend days: add the dividend back.
- Rule 2 (settlement-adjusted conditional pre-month-end reversal, ~6 a year; cutoff T-4 under T+3 to 2017-09-05, T-3 under
  T+2, T-2 under T+1 from 2024-05-28): out of sample for Etula et al. from 2014. SPY daily adjusted closes 2002-2023 already on
  train2 (+ 2024-25 from the 1-minute file): 2014-2025 ~70 conditional trades at +45 bp, sd ~193 bp -> expected t ~1.9;
  unconditional excess ~+22 bp, ~140 trades -> t ~1.4.
- Both are borderline-powered: a FAIL would not disprove them.
