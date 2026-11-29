# Digest: SPY direction driver 3 - mega-cap stocks and earnings (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 3). Claim status is MINE.

## Headline
Mega-caps EXPLAIN a lot (top 10 ~40% of the S&P 500 by mid-2025; Mag 7 roughly half of SPY's daily variance, an
analytical estimate, not a measured table). They PREDICT little: ES/SPY lead single stocks, not the reverse (milliseconds);
1-minute cross-stock prediction fails inside large caps (Wang 2022, OOS R2 negative); after-hours earnings are priced in
seconds (no net edge since 2016) and fully by the 09:30 open; post-earnings drift is gone outside microcaps.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| Top 10 ~40% of S&P 500 (Jun 2025), Mag 7 ~33% | S&P DJI; media | Descriptive; accept (includes 2024-25: context only) |
| Mag 7 ~48-54% of SPY daily variance, same sign 85-89% of days | Gemini's own calculation | ANALYTICAL ESTIMATE, not measured. We could measure it from univ178 daily data if needed |
| Large-cap earnings add +0.48 bps non-mechanical ES volatility in the 45-min window; 0 drift over next 7 h | Ogneva-Xia-Ye 2024 WP, 2004-22 | Not checked; plausible. Explains only |
| After-hours earnings jumps: 72 bps at 0 s, 41 bps at 5 s delay, insignificant net after 2016 | Christensen-Timmermann-Veliyev 2025 JFE | Not checked; consistent with everything known. Accept direction |
| Quarterly aggregate earnings surprises correlate NEGATIVELY with market returns | Kothari-Lewellen-Warner 2006 | Known result; accept. Explains |
| PEAD gone for all-but-microcaps | Martineau 2022 CFR | Known; accept |
| **Pre-announcement PM earnings cluster: market +34 bps close-to-close (t 4.0) on the 3 days/quarter with the most prominent after-close S&P 500 reports, 1999-2018; AM clusters 0; ~30 bps reverses over 3 days** | Chen-Cohen-Wang 2021 WP | Paper not checked. Never tested by us. Post-2018 unknown. CANDIDATE |
| Intraday momentum (first half hour -> last half hour), robust through COVID | Gao-Han-Li-Zhou 2018; PBFJ 2023 | **We tested it (D1, PREREG_2026-11-19_layer1-direction-batch.md): FAIL on 2018-23.** The report's Rule 2 (only on mega-cap earnings days, \|r1\| >= 0.5%) is a variant of a failed test: not allowed on 2018-23; forward only |
| Overnight 2-3 am drift (Boyarchenko-Larsen-Whelan 2023): Sharpe 1.1 gross, -0.5 net; "Disappearing Overnight Drift" (NY Fed 2026) | RFS 2023; NY Fed | Accept as dead (driver 5 overlap) |
| SPY noise-band breakout (SSRN 4824172, Zarattini et al.) | 2007-2024 | **We tested the MES version: holdout 2024-25 FAILED (-$4.82/trade), forward record disabled 19 Nov** |

## Testability on OUR data
- Our 2024-25 SPY lock is spent (19 Nov); judge on 2019-23 (after the paper's sample) or forward.
- **Rule 1 (PM cluster, long SPY close t-1 -> close t, 12 a year) is cheap to test:** SPY daily closes (from
  `two_tier/ml/spy_stock_to2023.parquet`), after-close report dates from SEC 8-K item 2.02 (`mag7/data/earnings_8k.csv`
  2016-23 for the Mag 7; `earnings_broad.csv` 2021-23 for 178 stocks), weights from prices x shares
  (`mag7/data/univ178_daily_2015_2023.parquet` has prices). Must use dates announced in advance (true for these firms).
- Power: 2019-23 = ~60 trades. At the paper's effect (per-trade SR 0.26) expected **t ~2.0**; at half the effect **t ~1.0**.
  Borderline: worth running only with the expected t stated in the pre-registration (power rule of 19 Nov).
- Rule 2: forward only (variant of failed D1).
