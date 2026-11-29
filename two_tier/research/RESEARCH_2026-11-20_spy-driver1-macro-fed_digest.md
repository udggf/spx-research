# Digest: SPY direction driver 1 - macro news and the Fed (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 1). Claim status below is MINE after checking
against what we know and our data; Gemini's own VERIFIED tags are not taken at face value.

## Headline
Macro releases and the Fed EXPLAIN a lot of SPY's moves (CPI the dominant shock since 2021; press conference now outweighs
the statement), but PREDICT little after costs. Release-second momentum is gone (sub-second absorption). The famous
predictive anomalies have faded: pre-FOMC drift (Lucca-Moench +49 bps 1994-2011 -> +4.7 bps, t 0.8, 2011-2019) and the
CMVJ even-week cycle (gone 2017-2023). What is left: a small pre-release overnight premium and post-FOMC reversals.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| Pre-FOMC drift +49.2 bps/24h 1994-2011, gone after (+4.7 bps t 0.78, 2011-19) | Lucca-Moench 2015 JF; Kurov-Wolfe-Gilbert 2021 FRL | Papers exist, numbers plausible; consistent with our own nil FOMC-drift findings. Accept. |
| CMVJ even-week FOMC cycle vanished 2017-2023 | Uppal 2025 WP; SSE thesis | Papers not checked; direction plausible. SECONDARY. |
| Pre-macro overnight premium: NFP +10.1, GDP +9.6, ISM +9.1 bps (E-mini, 1997-2018) | Hu-Pan-Wang-Zhu 2022 JFE | Paper exists (heightened-uncertainty premium). Numbers not checked. Must be compared against ordinary overnight returns (driver 5) or it is just the overnight premium. |
| Post-FOMC next-day reversal -31 bps (t 2.26), 2005-2022, pre/post annual corr -0.83 after 2011 | Bondarenko-Muravyev 2023 | Paper exists (JFQA, returns around the clock). Figures not checked. SECONDARY. |
| 13:50-15:50 FOMC reversal +17.9 bps net, 1997-2020 | unrefereed ResearchGate WP | Weak source. UNCERTAIN. Same sign as our press-conference reversal (t 1.4, 2018-23). |
| Statement vs press-conference surprises negatively correlated since Mar 2022 | Acosta et al., FRBSF WP 2025-30 (includes 2024) | Not checked. Fits our reversal sign. UNCERTAIN. |
| SPY absorbs CPI surprises in ~120 ms (2023-24), spreads +3-5 bps at release | Karichalil 2026, Cogent Econ & Fin | Journal/paper not checked; direction fits everything known. UNCERTAIN on numbers. |
| Event risk premia 2.5-7.9 bps per FOMC/CPI/NFP release, ~22.5% of expected equity return | Knox et al. (FEDS) | Not checked. SECONDARY. |
| Regime dependence: good news is bad news above trend / tightening | Elenev-Law-Song-Yaron 2024 JFE; Boyd-Hu-Jagannathan 2005 | Well-known; accept. Explains, does not predict. |

## Testability on OUR data (the report's holdout advice is out of date)
- **Our SPY 2024-25 lock is already SPENT for direction work (19 Nov).** So the report's "keep 2024-25 as holdout" does not
  apply: these rules can be judged on 2018-23 (seen data, but these rules were never tested on it) or forward only.
- Our SPY 1-minute file (`two_tier/ml/spy_stock_to2023.parquet`, 2016-2023) is REGULAR HOURS ONLY. NFP and GDP (08:30 ET)
  pre-release exits are impossible without pre-market or ES data; close-to-open includes the release shock (more variance).
- Power at the report's own effect sizes (expected t, no decay):
  - Rule 1, pre-macro overnight basket (~36/yr): 2018-06..2023 ~200 events, per-trade SR ~0.13 -> **t ~1.8** (and HPWZ
    end May 2018, so this would be a genuine out-of-sample period for the paper). ISM only (regular hours, exit 09:55):
    ~66 events -> t ~1.2, under-powered.
  - Rule 2, post-FOMC next-day short (8/yr): 2018-23 ~48 events, per-trade SR ~0.19 -> **t ~1.3**: cannot pass/fail;
    forward record only (fwd6040 already pulls daily SPY data after the close).
- Rule 1 needs a control: event overnights minus ordinary overnights (otherwise it measures the generic overnight premium).
