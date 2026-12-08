# Stress checks on the big-tech put lead: can it fail? (written 8 Dec 2026, 20:36 AEST, before any run)

Owner, 8 Dec 2026 evening: "Keep trying so its unconfirmed". Yes: the lead (RSI-down put with big tech lagging, +8.5% on 154) is unconfirmed and no older minute bars exist to confirm it on
(stock and QQQ files start Nov 2018). What can be done tonight is to try to break it on the data in hand. Each check below can fail. Seen data, the filed 335 puts (`bho_trades_v1.csv`), no new pricing.

## Checks (`bts_train2_v1.py`, one run)
1. **Chance.** Gap G = mean put return with small below zero minus mean with small zero or above, puts from 2019 on. 10,000 shuffles of small among the puts within each period. p = share of shuffles with a gap at least G.
   Then adjusted for tonight's search: seven candidates and two sides were looked at, so the bar is p at or under 0.05 / 14 = 0.0036 for "beyond the search", p at or under 0.05 for "beyond one look".
2. **Dose.** The puts cut in three by big7 itself (the raw number, thirds of these puts): most lagging / middle / most leading. Passes if the return falls in that order.
3. **One stock.** big7 recomputed seven times with one stock left out (same cuts). Passes if the lagging-minus-rest gap stays above zero all seven times and never under half of G.
4. **Fed days.** The gap without Fed-decision days (`official_calendar_2016_2025.json`). Passes if above zero and at least half of G.
5. **Cut.** The gap with the lagging cut moved to half and to double its filed size. Passes if both are above zero.
6. **Years.** Gap by calendar year 2019-2025 (a year counts with 8 or more puts on each side). Passes if positive in all counted years but at most one.

## Reading, written first
SURVIVES THE STRESS = checks 2-6 all pass and check 1 p at or under 0.05. BEYOND THE SEARCH only if p is at or under 0.0036 as well.
Any failed check is named and the lead's wording is lowered to match. Whatever happens the forward reading R5 stays as built (it is frozen); this run changes no rule.

## RESULT (8 Dec 2026, 20:37 AEST, one run, `bts_result_v1.json`): FAILED four of six. The put lead is withdrawn as a lead; it is what chance gives.

297 puts from 2019 with stock bars; 154 with big tech lagging at +8.54%, the other 143 at +3.96%; gap 4.58 points.
1. **Chance: FAIL.** A random split of the same puts gives a gap this large 24% of the time (p = 0.24). Not beyond one look, let alone the search.
2. **Dose: FAIL.** By big tech's raw lead in thirds: most lagging +5.3%, middle +8.9%, most leading +4.8%. No order.
3. **One stock: FAIL.** The gap stays positive with any one stock left out (+1.9 to +5.7) but drops under half without Microsoft or Apple.
4. **Fed days: pass.** Without the 6 Fed-day puts the gap is +7.5.
5. **Cut: pass.** Half and double the cut: +4.3 and +4.6.
6. **Years: FAIL.** The gap is positive in 2 of 6 years: 2023 (+21.4) and 2025 (+16.8). Negative in 2019, 2020, 2022 and 2024 (-16.0).
- Mechanism of the mistake: the three-period table looked steady because each period pools two years and one strong year carried each pair. Put returns are wide (a single put can be +70%),
  so 150 against 150 puts differ by 4-5 points from noise alone.
- Consequences: "LEAD" in `PREREG_2026-12-08_big-tech-vote-on-priced-options_v1.md` is lowered to NOT SUPPORTED. Forward reading R5 stays as built and frozen (it costs nothing and cannot mislead:
  it shows no figure before 15 trades), with the expectation now written as "no difference between R5 and R5b".
- Still standing from pool 8, untested by these checks: the SHARE-side sort of card v3's signals (+139c against +22c on buys). Next run puts it through the same checks.
