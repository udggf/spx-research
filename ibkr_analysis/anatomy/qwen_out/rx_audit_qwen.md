## BLOCKING

**1. Loss cap is keyed to the *fair* entry price, but one exit time is used for both fills — L56 (`lp <= CAP * f_in`), L66–68.**
Plan: cap = 50% of *the entry price*, and entry price differs by assumption (pessimistic = bar high, fair = bar open). Example: high 1.00 / open 0.90 → threshold should be 0.50 under pessimistic, 0.45 under fair; a print of 0.47 fires the cap only in the fair leg, so `B_p` is computed with a cap that never triggered for the price actually paid. This directly moves the judged B−A difference.
Fix: run the exit loop twice (or carry two flags), `bm_p` using `CAP*p_in`, `bm_f` using `CAP*f_in`; price/report each separately (`b_reason` per fill).

**2. The look-ahead test is vacuous and is not the pre-registered test — L59–62.**
(i) It only spoils `o[j+1:], c[j+1:]` and then re-calls `sign_at(...jj<=j)`, which by construction reads only indices ≤ jj ≤ j — it can never fail, so 300/300 is guaranteed regardless of bugs elsewhere. (ii) It fires only on the bar where `bm` was just set (inside `if bm is None`), i.e. ~1 bar per trade, and only for trades that reach it; `la_cases` counts 4 nested `jj` values, so "300 cases" ≈ 75 exit bars, not 300 random decisions. (iii) It never tests the cap (`last_print`), the option fills, or the exit-selection loop. (iv) No `assert la_cases == 300`.
Fix: sample 300 random (trade, decision bar m ∈ [em+1, min(xm,955)]) pairs; spoil SPY `o,c` after j **and** `Z['bars'][:, m-570:] = nan`; recompute the *whole* decision (sign, cap, chosen exit minute) and require identical; assert count == 300.

**3. No upper date bound — L13–14.** Only `HO.keep` and `r["di"]>=20220101` are applied; the plan restricts to folds 1–4, 1 Jan 2022–31 Oct 2025. Any rows in `t_trades.parquet` dated Nov 2025 (or later, if `HO.keep` only excludes 2021 and >19 Nov) are silently priced and judged.
Fix: `T = T[(T.date_int>=20220101)&(T.date_int<=20251031)]` and record `date_min/date_max` in `res`.

**4. The `mv_c` agreement check is counted, never enforced — L41, L71.** Plan says the recomputed SPY move "must match" T's `mv_c`; the script prints `mv_bad` and writes the result anyway. A NaN close also just increments the counter (`abs(nan-…)<0.5` is False).
Fix: `assert mv_bad == 0` before writing `rx_result.json` (or refuse to emit `B_better`).

**5. B's fallback exit can be at/before entry or after the 15:55 deadline — L64 (`bm = min(em+1, 959)`).** If `em >= 955` the loop body never runs: `em=957 → bm=958` (past the plan's 15:55 latest); `em=959 → bm=959` (exit in the entry minute, zero hold); `em=960 → bm=959` (**exit before entry**, a price the trade could not have had). Same hazard for `cm = xm` at L65 if `xm <= em`.
Fix: `bm = min(max(em+1, LAST_M), LAST_M)` is contradictory — instead drop and count trades with `em >= LAST_M` (and `xm <= em`) from all legs alike.

**6. Cap uses a 15-minute-window mid, not "the last print" — L55 / `V.last_print(back=15)`, returns `(high+low)/2`.** Plan: "the option's last print before the decision", no window. Example: entry 1.00, last print 0.30 at mi−22, nothing since → `lp is None`, cap never fires and B rides to 15:55; also a bar with high 0.60 / low 0.40 gives 0.50 even if the last trade was 0.41.
Fix: `back=390` (or maintain a running last-print per contract) and use a stored trade price; if only OHLC exists, state the proxy in the prereg and use the same proxy on both sides.

## MINOR

- **L75 `boot_lb`:** `g.sum()` skips NaN but `g.size()` counts NaN rows → downward-biased mean if any leg is NaN (missing SPY bar / zero premium). Use `g.count()` or drop NaN pairs first; also guard `len(R)==0`.
- **L~86 year gate:** `if y in ...` silently drops absent years, so 3 positive out of only 3 present years passes the "3 of 2022–2025" rule. Require all four years present, else "not shown".
- **L59–62:** `la_cases < 300` is checked outside the inner loop → can end at 303; report/assert the exact count.
- **L32 `money`:** `fin == 0` → `inf`/`nan` poisons means and bootstrap. Drop and count zero-premium entries.
- **L44:** if `c[ej]` is NaN, `S` is NaN and `V.pick`'s `argmin(|K-NaN|)` returns an arbitrary contract. Guard `np.isfinite(S)` and count the drop.
- **L49/L66 `V.exit_`:** fills can land many minutes after the decision (scan to 390), and A and B can land on the *same* later print; `median_hold_*` uses decision minutes only. Record `xa[3]/xb[3]` reasons and the fill lag, report the `expiry_value` share.
- **L13:** no provenance check that `t_trades.parquet` is frozen arm T (row count / mean `mv_c` ≈ +12.78c). Add an assert or file hash to `res`.
- **L16:** `pivot_table` defaults to `mean`, silently averaging duplicate `(di,m)` rows; use `pivot` (raises on duplicates).
- **L28:** the ≥10-finite requirement is applied to the 20-bar body average too; the plan specifies it only for the middle line, so early-session breaks are skipped. Document or relax.
- **L~88 `B_better`:** requires ≥3 positive years under *both* fills; the plan states the year-sign condition once. Harmless but stricter — note it in the result file.