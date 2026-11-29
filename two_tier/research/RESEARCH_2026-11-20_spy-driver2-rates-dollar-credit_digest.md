# Digest: SPY direction driver 2 - rates, the dollar and credit (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 2). Claim status is MINE.

## Headline
Rates, the dollar and credit spreads EXPLAIN a lot of SPY's moves at the same time but show almost no robust lead at 1
minute to 5 days. Treasury cash-futures and equity cash-futures links are now ~4 ms (microwave latency). Credit does NOT
lead equities: equities lead CDS and corporate bonds by 1-10 days, never the reverse. The post-2021 stock-bond correlation
flip reversed the SAME-TIME sign (yields up = SPY down since 2022), not the direction of causality. The only lasting
predictive evidence is monthly (T-bill rate in Goyal-Welch-Zafirov), not 1-5 days.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| Cash-futures activity concentrated at +-4 ms; independence not rejected beyond | GWU WP 2026-011 (2010-Aug 2024); OFR WP 19-04 | Not checked; consistent with everything known (driver 5 had ES-SPY 7 ms). Accept |
| Futures led cash by 20-45 min in the 1980s | Kawaller-Koch-Koch 1987 | Known; history only |
| Equities lead single-name CDS 1-10 days; lagged CDS does not predict equities (783 firms, 2001-07) | Hilscher-Pollet-Wilson 2015 JFQA | Known paper; accept |
| Stocks Granger-cause corporate bond indices, not the reverse | Tolikas 2017 | Not checked; same direction as HPW. Accept |
| Stock-bond correlation +0.35 (1970-99), -0.29 (2000-23), ~+0.5-0.7 by 2023; real-yield betas drove it | Campbell-Pflueger-Viceira 2025 (includes 2024-25); AQR; asset managers | Accept as explains-only |
| Post-GFC "dollar reconnect": VIX-USD t 4.3 (2010-20), ~0 before | ECB WP 2628 | Plausible; explains only |
| DXY Granger-causes S&P 500 daily (2016-23) | ResearchGate paper, no OOS/costs | UNCERTAIN; GWZ say FX fails OOS |
| Pre-FOMC drift faded (+1.6 bp 2015-19); even-week cycle gone 2017-22 | various | Same as driver 1 |
| T-bill rate still works MONTHLY out of sample (to 2021-23) | Goyal-Welch-Zafirov 2024 RFS | Monthly only |
| HY spreads predict future VOLATILITY (+0.49), not direction (sign flipped) | practitioner blogs | UNCERTAIN; fits our size-not-direction finding |

## What we already measured
Our 364-input direction ensemble and the 91-input rebuild (19 Nov) already included TLT, HYG, GLD, VIXY 1-minute bars and
daily rates/flow inputs: best result 15-min IC +0.024 on 2024-25, below costs. So rates/credit inputs at 15 min-1 day were
in effect already tested (jointly, not as the exact rules below).

## Testability on OUR data
- Rule 1 (correlation-gated Treasury shock -> next-day SPY, 1 day): invented by the report, not published; the report
  itself puts the prior at 0 bp. Data free (SPY, IEF daily). 2016-2023 gives ~350-450 gated trades; at the literature
  effect (0) the expected t is ~0; it would only detect a >= ~12 bp net effect. Low prior.
- Rule 2 (HYG/LQD stress filter, 5 days): ~40-80 non-overlapping triggers in 2016-23 -> expected t far below 2. Not runnable
  as pass/fail.
