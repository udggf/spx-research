# Gemini brainstorm: 15 defined-risk ideas (received 18 Nov 2026) — digest and claim status

Source: Gemini, in answer to the ideas prompt (owner pasted the full text in chat). Ideas, not evidence.

## Claim status
| Claim | Status |
|---|---|
| Papers I can place: Muravyev & Ni 2020 (overnight option returns), Beckmeyer/Branger/Gayda (retail 0DTE losses), Bandi/Fusari/Reno (0DTE pricing), Almeida/Freire/Hizmeri (0DTE asset pricing), Dubinsky et al. 2019, Gao/Xing/Zhang 2018, Ni/Pearson/Poteshman 2005, Bryzgalova et al. 2023, de Silva et al. "Losing is Optional", Etula et al. "Dash for Cash" | Exist; the specific numbers quoted are NOT checked |
| Papers dated 2026 (Song pre-FOMC, Da et al. intraday option predictability, Adams et al. inherited gamma, O'Donovan, Singh, Kam, Orlowski et al.), Fu et al. "market-turning orders" (62% fill) | UNVERIFIED: could not confirm they exist or say what is quoted |
| "Survival odds" 42% ... 8% | Gemini's guesses, no basis |
| Our model's low-move picks will rescue short-volatility spreads | UNTESTED properly (see below) |
| Sources OptionsDX (paid shop) | Not free: excluded (no paid data). DoltHub options = end-of-day only, free |

## Tested the same evening (blind, 2018-2023 trade bars, `ml/gem_ideas.py`, results `ml/gem_ideas.txt`)
| Idea | n | mean $ | median $ | after May 2022 mean | verdict |
|---|---|---|---|---|---|
| 1 overnight call credit spread ($2 wide, to expiry) | 983 | -10.5 (t -4.6) | +23.9 | -9.6 | blind: FAIL, negative every year |
| 1 mirror, put credit spread | 1008 | -4.5 | +24.9 | -2.5 | blind: FAIL |
| 2 0DTE/2DTE put calendar 10:00 | 782 | -6.6 (t -3.3) | -3.1 | -6.9 | blind: FAIL |
| 8 0DTE iron fly 10:30, $5 wings, to settlement | 788 | -5.0 | +14.3 | +4.4 (t 0.6) | blind: about break-even after May 2022 |

Iron fly by ACTUAL rest-of-day move (hindsight): smallest fifth +$125, largest fifth -$193. A move-size filter is worth a lot IF it works.
Quick filter with the existing 45-minute straddle score at 10:30 (clean5 models): too few trades (14-40) and no consistent direction. Not a test.

## Queue for the new server
1. Purpose-built model: target = iron-fly result / rest-of-day absolute move, entries 10:00-14:00, wings $3/$5, forward folds; judge after May 2022.
2. Idea 1 with the VRP+ filter and the model filter (blind version fails, so the filter must do all the work).
3. Idea 3 (FOMC 13:55 calendar): ~8 decisions + 8 minutes a year: small sample, cheap to check.
4. Ideas 4, 5 (earnings): need single-stock option data (DoltHub end-of-day) — Gemini download job.
Not testable with what we have: 6, 12 (need inherited dealer positions), 7, 13 (need quotes), 9-11, 14, 15 (other tickers).
