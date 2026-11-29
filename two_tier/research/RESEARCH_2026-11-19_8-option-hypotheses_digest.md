# Digest: "Top 8 empirical options hypotheses" (pasted by the owner, 19 Nov 2026; agent web sweep of SSRN / journals /
practitioner blogs / Reddit / X; author tool not stated)

Claim status: [P] published paper, name and journal as cited, findings NOT checked against the paper by me;
[V] vendor / practitioner, unverified; [T] already tested by us; [X] cannot test with our data or rules.

| # | Hypothesis | Source | Status for us |
|---|---|---|---|
| 1 | Forward-factor long calendars (front IV >> forward IV, no earnings inside), 20-30 / 50-60 DTE | Predicting Alpha, Sinclair [V] | Testable on the 178-stock files if they hold 50-60 DTE expiries (checking); 4 legs, wide single-stock spreads |
| 2 | Cross-section RV - IV (Goyal & Saretto 2009, JFE): low RV vs IV -> sell straddles, high -> buy | [P] | Testable, data in hand (178 stocks 2021-10..2023-06 train); RV can come from the option-implied forward (no download) |
| 3 | IV term-structure slope (Vasquez 2017, JFQA): steep upward slope -> higher short-dated straddle returns | [P] | Testable if longer expiries exist in the files (checking) |
| 4 | Lottery-stock OTM calls overpriced (Cao & Han 2013 JFE; Byun & Kim 2016 JFE): defined-risk bear call spreads | [P] | Testable; OTM single-stock call spreads are the costliest to cross |
| 5 | Sell inflated earnings vol through the release (de Silva, Smith & So; ORATS implied/historical move filter) | [P] + [V] filter | Testable on the run-up events (hold E close -> E+1 morning, defined risk); different window from the failed run-up test |
| 6 | VIX/VIX3M < 0.95 gate on 14-45 DTE index put spreads / condors | [V]; "Dew-Becker & Giglio (2026)" not checked | SPY only (no SPX data); ~monthly overlapping holds, ~100 independent trades 2016-23 -> no power; it is a drawdown claim |
| 7A | Long-gamma days: sell 0DTE defined-risk after 10:00 | Dim-Eraker-Vilkov; Baltussen et al. 2021 [P] | [T] GEX layer 2: $3 iron fly on long-gamma days +$0.12, FAIL |
| 7B | Short-gamma days: last-hour momentum | Baltussen et al. 2021 [P] | [T] direction batch D3, FAIL |
| 8 | Asian autocallable vega / OPEX pinning | Kozhan et al.; Ni-Pearson-Poteshman [P] | [X] Nikkei / KOSPI parked (no option data); [T] US expiry-Friday E4 t 1.7 and expiry-overnight FAIL |

"Ideas that usually fail" in the report match our results (fixed 0DTE sells, time-of-day sweeps, buying pre-event
straddles). Agent-cited figures not checked: FlashAlpha 2018-2026 OOS audits, Byun-Kim "10-20% a month", de Silva
"5-9% retail losses", Beckmeyer-Branger-Gayda "~$350k/day".
