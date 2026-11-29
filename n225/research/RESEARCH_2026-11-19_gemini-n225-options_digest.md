# Gemini report digest: Nikkei 225 mini option signals (pasted by the owner, 19 Nov 2026)

Status: Gemini's labels kept; **nothing checked by us** unless stated.

## Facts that shape the project (all NOT CHECKED by us)
- Nikkei 225 mini options: listed 29 May 2023; multiplier JPY 100 (1/10 of the regular option); European, cash-settled
  to the opening SQ; strikes every JPY 125; tick JPY 1 up to 300, JPY 5 above; weekly Friday expiries, and **Wednesday
  weeklies from 26 May 2025** (inside our locked period).
- 5 Nov 2024: TSE cash close to 15:30 with a 15:25-15:30 closing auction; OSE derivatives day session 08:45-15:45,
  night 17:00-06:00 JST.
- **Data: the free J-Quants plan has a 12-week delay and EXCLUDES index option prices and investor-type flows** (they
  need paid Standard / Premium plans). Free JPX web files (daily open interest and theoretical prices, about 20:00 JST;
  weekly investor flows, Thursday 15:00-15:30 JST) may cover recent days only: history depth unknown. Owner rule: no paid
  data. **Whether a free historical option record exists decides whether this project is feasible.**
- Historical OSE Nikkei option spreads 2006-2017 averaged 15% (puts) / 17% (calls) of mid (Andersen, Todorov & Ubukata).
- Gemini's buyer hurdle for a weekly ATM mini option: about +23 bp of Nikkei move per day held (illustrative, flat-close
  style arithmetic like its SPY numbers; our SPY measurement found a smaller expected-value hurdle).

## Candidates (Gemini's ranking)
| # | Signal | Type | Gemini's evidence | Our view |
|---|---|---|---|---|
| 1 | Positive variance risk premium: defined-risk selling when Nikkei VI exceeds expected realised vol | Size (sell) | Positive average VRP verified in older studies; Aug 2024 tail loss; no mini-option net backtest | The premium is on the SELLING side, as in our SPY work; owner allows defined-risk selling only. Needs option data. |
| 2 | Nikkei SKEW as an early warning (JPX Working Paper Vol. 46, Wakiya & Oya 2025, 2019-2023) | Size / filter | SKEW rises before big drops (VAR evidence); not tested on 2024 | Worth reading the paper; needs full strike chains. |
| 3 | FOMC days in Japan (Brusa, Savor & Wilson) | Direction | +29 to +49 bp gross, pre-2014; BOJ days +7 bp, t 0.77 | Old sample; our US pre-FOMC drift failed. Low prior. |
| 4 | Last half-hour momentum on negative dealer gamma (Baltussen et al.) | Direction | Global futures 1974-2020 | Failed on SPY (our D3); needs intraday Japan data we do not have. |
| 5 | Dealer gamma from OSE open interest | Size | Practitioner only | Our SPY GEX passed layer 1 for size but not as an option trade. |
| 6 | BOJ meeting implied-volatility crush | Size (sell) | Pre-2021 VI futures | Needs intraday data; regime changed in 2024. |
| 7 | March / September dividend reinvestment flows | Direction | Brokerage estimates only, 2 events a year | Too few events. |
| 8 | US overnight move -> Tokyo day session | Direction | Night session already prices it | Skip. |
| 9 | SQ-week effects | Size / direction | No modern evidence | Skip. |
| 10 | USD/JPY lead-lag | Direction / size | Contemporaneous only | Skip. |
| 11 | Weekly foreign investor flows | Direction | No edge over 563 weeks (p 0.72) | Skip. |
| 12 | Index rebalancing | Direction | No net index flow | Skip. |

## What we take from it
- Same picture as SPY: no direction signal with verified net profit for buying Nikkei options; the premium sits with
  defined-risk sellers, who must survive events like 5 Aug 2024.
- The project hinges on free historical Nikkei option prices; Antigravity's data job (prompt A) must answer that first.
