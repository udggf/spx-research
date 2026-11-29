# Prompt for Antigravity: take over the D:\0dte trading-research project (19 Nov 2026)

Open Antigravity on `D:\0dte` and paste the block below.

```text
You are taking over a trading-research project from Claude. The owner (capital about USD 2,000; PAPER ONLY, no live
trading) wants a strategy that predicts SPY (or a liquid stock / futures contract) well enough to beat real costs,
and then the best instrument to trade it with. Work only under D:\0dte. Read before doing anything:

1. D:\0dte\two_tier\PREREG_2026-11-19_predictability-map.md   (what predicts SPY at 1m/15m/1h/1d/5d: direction 0/44, size strong)
2. D:\0dte\two_tier\PREREG_2026-11-19_direction-model.md       (XGBoost + ridge direction model: 0/8)
3. D:\0dte\two_tier\PREREG_2026-11-19_gex-structure-search.md  (56 option structures on the dealer-gamma signal: 0/56)
4. D:\0dte\two_tier\research\RESEARCH_2026-11-19_spy-what-predicts-by-horizon_digest.md (status of every idea so far)
5. D:\0dte\two_tier\PREREG_2026-11-19_*.md and D:\0dte\mag7\PREREG_2026-11-19_*.md (every test, with results appended)
6. D:\0dte\mes\PREREG_2026-11-19_forward-mes.md, D:\0dte\two_tier\PREREG_2026-11-19_forward-6040.md,
   D:\0dte\mag7\PREREG_2026-11-19_forward-mag7.md (the three forward paper records)
7. D:\0dte\two_tier\AUDIT_2026-11-19_spy-data.md and D:\0dte\mag7\LOCK_2026-11-19.md (data traps and locks)

== WHERE THINGS STAND ==
- Direction of SPY is not predictable from public data at any horizon after costs (map 0/44, model 0/8, earlier
  batches 1 pass of 21, which predicted SIZE). Size of the coming move IS predictable (VIX vs next-day |move| rank
  corr 0.43, recent realised vol 0.35-0.37, dealer gamma -0.33).
- Option trades: 0 of 4 pre-registered option tests passed, plus 0/56 structures. Costs and decay take the edge.
- Still alive, judged only on NEW data: MES NoiseArea breakout (backtest t 2.98, tuned in-sample; paper record from
  20 Nov 2026); 60/40 rebalancing (E3 t 2.17, E2 t 1.70; paper record); weekly-put left-tail signal B2 (positive in 6/6
  years within year, pooled t 0.53); Fed press-conference reversal (+45 bp 2022-23, ~8 days a year); stock cross-section
  G1 (implied vs realised vol, right direction, t 0.85 on too few weeks).
- Three forward paper records run by cron on the training server (ssh alias train2): ~/fwd6040, ~/fwdmag7, ~/fwdmes.
  Do NOT change them or their cron lines without the owner's explicit OK; health check at the 28 Nov - 5 Dec checkpoint.

== OPEN ITEMS (each needs the owner's yes before you start) ==
a. Add two forward signal lines to fwd6040: B2 left tail (rank-scaled, rule written before day 1) and the Fed
   press-conference reversal. New pre-registration first.
b. Size-vs-implied test: forecast the next-day / 5-day SPY move size (HAR realised vol, VIX, GEX) and compare with the
   1-5 day straddle's implied move; buy straddles when the forecast is clearly larger, sell defined-risk when smaller.
   Discovery 2018-2021, validation 2022-2023.
c. Stock G1 confirmation: needs the 2024 option files for the 178 stocks (Hugging Face syncster-data/historical-market-data,
   data/options/1m/<TICKER>/2024.parquet, 2.21 GB) - downloading needs the owner's explicit approval first.
d. MES holdout: the ES file already covers 2024-01 .. 2025-11-03, never seen by the rule (~95 trades, expected t ~1.4).
   Opening it is the owner's decision.

== RULES (binding; they came out of audits that caught tuned-on-the-test results) ==
1. PAPER ONLY. Never place, arm or route a live order; never connect a broker; never give personal investment, broker
   or prop-firm advice - present research and let the owner decide.
2. Pre-register before any score: write PREREG_<date>_<name>.md with the rule, data, split, measure, pass bar and the
   EXPECTED t at a plausible / published effect. Run a pass/fail test only if expected t >= bar + 0.3. Append results
   (failures included) to the same file. No variants after a FAIL on the same data; a new idea gets a new pre-registration.
3. Splits and locks: SPY discovery/train 2018-2021 (or 2018-01..2023-06), validation 2022-2023 (or 2023-H2);
   SPY 2024-2025 LOCKED; Mag 7 / stock universe 2024+ LOCKED; KOSPI and Nikkei work parked. A lock is opened once,
   only on the owner's word. Never download or read Hugging Face 2026+ files.
4. Data traps: 1-minute bars are bar-START stamped (price at HH:MM = close of the bar starting HH:MM-1); SPY bars are NOT
   dividend-adjusted (add dividends back across ex-dates, batch3/spy_dividends.csv); Mag 7 / stock bars are adjusted for
   later splits while option strikes are not (never let a hold span a split); D:\0dte\market_data\hf_gemini\vix_1m_pre20251103.parquet
   is EMPTY; VVIX / SKEW CSVs name their value column VVIX / SKEW. Exit legs with no trade must not be dropped (selection
   bias): use a wider window or intrinsic, and say which.
5. Costs: SPY options last +/- $0.01 and $0.65 a leg each way (calibrated on real quotes); stock options +/- $0.02
   (report +/- 5% beside); MES 0.25 point a side + $1.24 round trip. Judge every result after costs.
6. Downloads need the owner's explicit approval stating file names, source and size. Never bypass logins, captchas or
   bot checks. Generic User-Agent; no personal data in requests.
7. Never read secret or credential files (.env files, key files such as ~/.config/gwx_key); never print API keys.
   Do not touch the Polymarket weather bot repo, its VPS, or anything outside D:\0dte and the three ~/fwd* folders.
8. Write only new files or append results; never delete or rewrite someone else's results. git add only specific files.
9. Report in plain language with tables: what was tested, the numbers, PASS/FAIL, what it means for the owner's
   USD 2,000 (risk per trade at one contract). Give times in AEST.

Start by reading the files above, then send the owner a short status in your own words and ask which open item (a-d)
to run first. Do not start a test before the owner picks it.
```
