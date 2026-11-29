# Gemini report 4 digest: short-horizon SPY direction for 0-5 DTE buyers (pasted by the owner, 19 Nov 2026)

Status: Gemini's labels kept; nothing checked by us unless stated. Several sources are practitioner blogs / vendor notes.

| Rank | Signal | Gemini's claim | Our view |
|---|---|---|---|
| 1 | 60/40 rebalancing (Harvey et al.) | Same as report 3 | Batch 3 E2 / E3: right-signed, underpowered. Owner decision pending (layer 2 on published evidence, or forward record). |
| 2 | **Expiry-Friday spike, leg A: long Thu 15:55 -> Fri open** (Baltussen, Terstegge & Whelan, AFA 2024 WP) | +18.5 bp raw to the SOQ (t > 4.5; 24-h equivalent +25.4 bp, t 4.65), 64% up, 225 expiries 2003-2021; triple witching +26.4 bp. Leg B (Fri open -> close) -16.9 bp (t -3.0) | **New and testable.** Leg B = our E4 (failed, t 1.7). Leg A untested. Expected t on our 96 expiries if the paper holds: 4.65 x sqrt(96/225) = about 3.0. 2022-2023 is after the paper's sample. |
| 3 | Multi-day oversold: RSI(2) < 5 hold 5 days; IBS < 0.10 + RSI(2) < 35 | Practitioner tests: 67% win, PF 1.6; 11 of 11 years positive (2016-2026) | Low prior: practitioner only; Harvey Table D.10 says index 5-day reversal is 1.1 bp per SD and not significant after rebalancing; entries come at high IV. Not tested now. |
| 4 | VIX/VIX3M crosses back below 1.0 -> long 5 days | 88% up over 5 days, 43 episodes 2009-2026 (blog); missed 2022 | Low N (about 15-20 episodes in our years), blog source. Not tested now. |
| 5 | Pre-NFP / ISM / GDP overnight drift (Hu, Pan, Wang & Zhu) | About +10 bp overnight | Skip: event option prices already inflated. |
| 6 | Overnight drift after sell-offs | Reversed to -13.7 bp in 2023-2026 (pre-registered audit) | Skip. |
| 7 | Dash for cash (Etula et al.) | Turn of month decayed (Sharpe 0.30, 2012-2026) | Skip. |
| 8 | Dealer gamma as a filter | Negative gamma days hold most short-strangle losses | Consistent with our GEX layer-1 PASS: **use short-gamma days as a layer-2 filter for option buying.** |
| 9-13 | 0DTE upside VRP; earnings attention; put/call and skew (Boucher 2026: fails after costs); VIX spike z-score (fails non-overlapping); FOMC even weeks (failed 2017-2023) | | Skip. |

Other points:
- Gemini's hurdle arithmetic (e.g. a 2-day option "needs 34 bp") uses the loss on a flat close, which is the worst case,
  not the expected loss. Our measured hurdle (`ml/decay_1to5.log`): about 3-4 bp of expected SPY move in the signal's
  direction at every expiry 0-5 days.
- Suggestions for layer 2: slightly in-the-money options (delta 0.60-0.70); debit spreads (Beckmeyer et al.: retail
  multi-leg spreads did better than single legs); longer expiries 15-30 days (Dew-Becker 2026: one-month option
  overpricing largely gone after 2012). Our option files only hold 0-5 days to expiry.
