# HANDOVER 9 Dec 2026 evening: trend reads, research queue, gamma state (v1)

Owner standing instruction (9 Dec evening): "All approved keep on trying those remaining list items on queue ... Test one by one ...
No need to ask from me." Still in force: rules written and committed before any number; one run per test; result read-only; result,
mechanism and next test appended to the prereg; one line in `CYCLE_LOG_0dte_v1.md`. No paid pull without the owner's yes to a dollar
figure (friend2 key only). 2021 and 20 Nov 2025 onward closed (`holdout_2021.py`); 2024-25 opened only after a PASS. Never suggest giving up.

## Tests run this evening (all in `D:\0dte\ibkr_analysis\anatomy`, scripts `*_train2_v1.py` on train2 `~/mm/ag_work`)
- `btr` / `btk` better trend read (next hour / to 15:55): FAIL. Best 54.8%; to the close every read below always-up.
- `wht` who trades at the turn (paid ±2-strike volume, US$34.63 friend2): SAME (+2.5 points).
- `dxn` DIX two-session call (US$0.18): FAIL; DIX closed as an entry.
- `lbq` owner chart-state labels: closed, not run (owner declined).
- `rb1` 15M-NB-PATH, 5M-META-STEADY: FAIL; clean 5-15 minute pushes step back slightly.
- **`rb2` 1H-GEX-GTBR**: FAIL only on the 2017 year floor. Low dealer gamma (yesterday's GEX / ADV20$ at or below its 126-day median)
  and a move past 0.75 x sqrt(f) x sigma_hyb: next hour right 55.9% vs always-up 51.8% (+4.1), train the same (+4.1), down calls work.
- `fs1` factor search, 25 free factors x 30m/1h x up/down/side x gamma, 200 shuffles: FAIL. Factors add nothing inside a state.
  State base rates (both halves): low gamma, moves continue 54-57%; high gamma, falls continue only ~46% (bounced). Seen, not tested.
- `gmt` money test of `rb2` with real same-day option quotes: FAIL. ATM -5.7%/trade judged (always-call -6.7%), ITM1 -2.0%; edge
  ~1-7 points of premium vs an hourly option cost of ~6-7%; 11:30 decisions best, afternoons worst.
- `rb3` eight reads (LETF-ROD, last half hour by gamma, 1M-OPEN-RUN, IB C-period, small gap fade, daily IBS, Monday, 15M-GEX): all FAIL.
- `rb4` 5M-GEX loop, jump fade, drift-burst and high-volume reversal: all FAIL.
- `rb5` morning VWAP hold, prior-day sweep/reclaim, round numbers, 80% rule: all FAIL.
- `wbp` who BUYS puts at the turn (buyer-started share): SAME (+1.3).

## Research on file
`RESEARCH_2026-12-09_trend-continuation-tests-1m-5m-15m-1h_v1.md`, `RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md`
(both verbatim), `dr_trend_factors_v1/` (five Model Studio answers + `MERGED_v1.md`, 98 factors, source check).
Prompts: `PROMPT_2026-12-09_trend-prediction-1m-5m-15m-1h_v1/v2.md`, `PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md`.

## Free data found on train2 (use before paying)
- `~/mm/in/opra_0dte/` same-day SPY option cbbo-1m, 16 strikes, 1,204 expiry days 2016-2023 (2021 files present: always filter).
- `~/mm/in/lockbox_build/flow_spy_qqq_iwm_2016_2025.parquet` 5-minute option volume / premium split at ask vs bid, SPY / QQQ / IWM.
- `~/mm/in/squeezemetrics_dix_gex.csv` daily DIX and GEX 2011-2026; `ag_work/a16_inputs/VIX9D_History.csv`; FOMC days from 2018-12
  in `ag_work/a16_inputs/fomc_decision_days.txt`; `~/mm/in/es/` ES 1-minute; `hf_spy_options` 2022-2025 option bars.

## Next concrete tests
1. The gamma state is the only input with a lean on both halves of the open years, and the open years are now all seen for it.
   A clean check needs new data: a forward paper record from now (daily GEX from SqueezeMetrics + SPY minute bars + same-day option
   quotes from the moomoo recorder), with the `rb2` rule and a cheaper money form written first (in-the-money strike, decisions
   10:30-12:30 only). Or the 2024-25 read, which the rules allow only after a PASS.
2. The high-gamma bounce (falls continue ~46%) as its own rule, also on new data only.
3. Tonight's checks still open from the morning handover: moomoo pcv recorder output after the NY session
   (`D:\0dte\gex_live\rec\pcv\`), chain recorder 7-8 Dec pulls, first stored forward put; owner to run the schtasks command for
   nightly recording.
