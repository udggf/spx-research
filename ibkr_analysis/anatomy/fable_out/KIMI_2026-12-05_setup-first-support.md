Labels: **(a)** measured/direct data fact, **(b)** convention or assumption, **(c)** inference. Reviewers’ old-study numbers are reported, not independently recomputed here.

1. **S4 — use A’s shrunken step.** Choosing only the confluence count at trigger events on 2018–2020 makes one necessary design choice without touching 2022–2025 outcomes; it is not a gate and must not reuse fixed holds or unavailable votes. **(c)**

2. **Option — ATM primary, 1% ITM secondary.** At SPY $500, B’s assumed $5.20 ITM premium makes the original +5%/3¢ hurdle about $0.29 of option gain, or roughly **34¢ of SPY movement** at 0.85 delta **(b inputs, c arithmetic)**. Use the nearest strike to SPY as ATM; the files cannot establish 0.50–0.55 delta. **(a)**

3. **Time stop — both, declared now:** **20 minutes primary, 60 minutes secondary**. Do not test 15, 20 and 60 and keep the winner; the old tree and theta arguments do not identify the best exit for this setup. **(b,c)**

4. **Pass bar — A’s +3% package.** Require net mean ≥3%, clustered lower bound >0, ≥150 trades, above the placebo’s 95th percentile, above fake levels, and positive in 3/4 years. A true +5% edge would clear a “sample mean ≥+5%” rule only about half the time even before the other gates. **(b,c)**

5. **Prices — B’s trade-print proxy, not A’s quote test.** Quotes five seconds after signals do not exist here **(a)**. Use next-minute trade prints, with **6¢ round-trip before 09:45 and 3¢ afterward** as assumptions, not measured spreads **(b)**; add a doubled-cost stress and call the result a proxy, not proof of executable fills.

6. **Split — A for one frozen 2022–2025 run, but neither reviewer supplies a valid option reserve.** B’s split roughly halves an already small sample and cannot erase earlier feature selection on 2024–2025; if any P&L-driven tuning were intended, B’s chronological split would instead be mandatory. **(a,c)**

### 7. What both missed or left unresolved

- **There is no adequately powered, untouched option test in the held data.** 2021 has no option bars, and there are no 2026 bars **(a)**. The held late-2025 reserve, 20 November–31 December, has about **28 sessions**; at 150–400 setups per 970 sessions, expect only **4–12 setups**, not A’s 50–100 **(c)**.
- **Closed 2021 also affects features.** Early-2022 trailing 250-session percentiles or 200-day averages cannot silently use 2021. Seed them from 2018–2020 and update causally with opened data, or mark the warm-up missing. **(a,b)**
- **Print availability can select the sample.** Skipping strike/minute combinations without trades may disproportionately remove ITM, open, or fast-moving setups **(c)**. Report every setup’s SPY-R result, print coverage, and included-versus-skipped results; never silently drop an open trade lacking an exit print.
- **Several proposed items are not runnable.** A’s replay is excluded by the owner, so this tests codified rules, not his eye; B’s short verticals violate buy-only, and his 2026 vault is absent **(a)**. Their Tue/Thu expiry dates also conflict: do not hard-code either date or substitute 1DTE; skip sessions without an eligible observed 0DTE contract and disclose that proxy.

### 8. Regimes with only 150–400 setups

Use **decision-time labels only**: price versus a 200-session average and 20-day realised-volatility terciles, calculated solely from permitted past bars; VIX and term structure are unavailable **(a,b)**. Report counts, means and uncertainty for trend, volatility, and calls/puts separately. Matching placebos by day, time and side already controls much of the regime mix.

Do **not** require a pass in every regime or train regime-specific rules. Two trend groups × three volatility groups give six cells averaging only **25–67 trades**; adding calls/puts gives 12 cells averaging **12–33**, before year splits, with some cells much smaller or empty **(c)**. Keep the primary result unweighted; one declared sensitivity may weight the four calendar years **25% each**. No inverse-cell weighting or post-hoc selection of the “good” side or regime.

## Final 12-step plan

All numerical choices below are frozen **(b)** design conventions.

1. **Lock scope and dates.** Long 0DTE SPY calls/puts only, one contract, at most two entries daily; no 1DTE switch, short spreads or replay. Use 2018–2020 for design and 2022–19 November 2025 for the single scored run; keep 2021 closed.
2. **Freeze the owner’s written rules.** Use his local IBKR entry-time, side, strike, hold and re-entry metadata only to resolve ambiguities, not to select rules by profitability.
3. **Implement exact signals.** Use 1-minute bars for 09:31–09:40 and 5-minute bars for 09:40–14:30; bar \(t-1\) supplies the touch/wick and bar \(t\) the momentum close. Readings 3 and 4 remain mandatory, with only information available at the decision.
4. **Run shrunken S4.** On 2018–2020 trigger events only, scored in SPY R, choose confluence \(k=1,2,3\) among readings 1, 2 and 5 using one prewritten selection and tie rule.
5. **Freeze the traded plan.** Primary: nearest-strike ATM, wick stop, 1.5R target, one specified re-entry and 20-minute time stop. Declare only two one-factor sensitivities: ATM/60 minutes and 1% ITM/20 minutes.
6. **Freeze fill accounting.** Use the next minute’s option-bar open after each SPY signal or exit; assume stop-first when stop and target are ambiguous within one SPY minute. Charge 6¢/3¢ round-trip, report doubled costs, count unfilled entries, and carry missing exits forward rather than deleting trades.
7. **Run the count-only dry run.** Tabulate setups and print coverage by year, module, side and regime. If the projected total is below 150, use the single prewritten fallback \(k=1\); otherwise change nothing. If still below 150, label the test underpowered.
8. **Rehearse and state power.** Spoil future prices, shuffle days, plant a known edge, and test timestamps, expiries, stop/target ordering and missing prints. Estimate day-clustered variability from controls/placebo rather than assuming A’s 15% SD.
9. **Build all controls.** Use 1,000 matched placebo draws borrowing each setup’s stop distance; add trigger-only, predeclared fake levels, plan-versus-fixed-60-minute hold, and owner-record coverage on all entries—winners and losers—against the time-matched chance rate.
10. **Run everything once.** Produce the primary result first; the two instrument/exit sensitivities, cost stresses and subgroups are diagnostics, not alternatives from which to select a winner. If the primary fails, stop rather than pivoting on the same data.
11. **Apply the pass rule.** Require ≥150 trades, mean ≥+3% after assumed costs, five-session-block 5% lower bound >0, above the 95th percentile of placebo means, above fake levels, and positive in at least 3/4 years. Also report one-contract dollars, calls/puts and the broad regime summaries.
12. **Judge honestly.** A pass is still a **design pass**. If warranted, open 2021 once for a frozen SPY-R check only, and treat late-2025’s few option setups as descriptive. The held data cannot validate executable option performance; that requires a prospective timestamped one-contract log with actual quotes and fills before deploying the $5,000.