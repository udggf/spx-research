# Review: busy-hour RSI-down puts (Item 1) and forward option-book wrapper (Item 2)

I read the code and JSON in the bundle and ran nothing. Figures marked "≈" are my arithmetic from `rdp_result_v1.json`.

## ITEM 1: findings

**1. Blocker (label): the PASS is the SPX leg, mostly 2025.**
- The SPY leg (2017–23, 246 puts) has a mean of +3.42% and a day-unit score of ≈1.1. That is a weak LEAN on its own.
- 2022 and 2025 together make ≈85% of the summed P&L; 2025 alone makes 52%. The 14:35 slot makes 64%.
- Two regime cells (below 200-day with VIX > 20, and 2024–25 with VIX > 20) make ≈89%.
- Dropping the single +340% trade puts the pooled score at ≈1.9, under the bar.

**2. Blocker (wording): the bar was not a blind test.**
- The share move on these hours was already seen in all four periods before the bar was written (-29/-108/-44/-81c). An in-the-money put on hours known to fall will be positive in most periods, so "four periods positive" was largely known. 2017–18 was not kept back.
- 204 of the 246 SPY puts were already priced this morning by the same function. The 42 new SPY puts averaged ≈ -9.9% ((131×5.41 − 89×12.65)/42).
- The line "never priced +5.4% (131)" is therefore 89 SPX puts at +12.65% hiding a losing new SPY group.
- The only fresh option evidence is the 89 SPX puts, from years used to choose the vote and the gate.

**3. Should fix: exit quotes are not validity-checked.**
- In `hbp.day` and `sfo.one`, the entry goes through `valid()` but the exit takes the first row's bid as is. A crossed or stale bid is accepted, which can only flatter (a missing bid becomes 0, which is harsh).
- SPX is the only leg where a falling hour pays more (+53.6%) than a rising hour costs (-39.8%); the SPY legs are symmetric or worse. Check SPX exits first.

**4. Should fix: the two instruments are not the same trade.**
- SPY K+2 is ≈0.43% in the money at 470 and ≈0.74% at 270; SPX is 0.5%.
- The "0.996" equivalence is for calls and is not in the bundle.
- Both quote sets exist for May 2022–Dec 2023, and puts were never compared there.

**5. Should fix: quote-day coverage.**
- Coverage is probably the expiry calendar (Mon/Wed/Fri then), not outcome-picked. Confirming that needs the `opra_0dte` file list by weekday, how the files were chosen, `S5.SPAN`, `S5.HALF` and the run log.
- It still matters in 2017–18. All 58 hours fell 29c, the 38 priced hours fell ≈67c, so the 20 unpriced hours rose ≈42c. This assumes the -29c is a raw mean on the same definition.
- The +2.25% therefore sits on the favourable two-thirds. "2017–18" is really 2018 (one trade in 2017).

**6. Note: look-ahead, what checks out.**
- `rv60` uses closes up to t only.
- `newvotes` is causal. The vote stays on for the whole low run after an intraday turn, so it means "is low", not "just turned".
- The strike is chosen at stamp t, entry is t+1..t+3, exit is t+61..t+64, and the share move runs t+1 to t+61.
- The N2 cut is the 2022–25 lower tercile applied back to 2017–20. That is a small leak.

**7. Note: look-ahead, what cannot be determined from the bundle.**
- Whether `X[:,12]` (1-hour RSI) at row t uses only bars up to t. I need the feature builder behind `G["rows_of"]` in `sft_train2_v1`.
- Bar labelling per source, especially the early period (`sfz_train2_v1`, `hen_train2_v1.bars_of`).
- Whether a quote stamp is the interval end or start.
- Which years `hbz_cuts_v1.json` was computed on.
- `C.COMM` (`sfc_train2_v1`).

**8. Note: statistics.**
- The PASS/LEAN logic matches the text, the merge is 1:1, and there are no missing exits.
- The number of distinct days is not in the JSON.
- A score of 2.13 is about p = 0.02 one-sided, before counting today's other runs.
- The edge is all hit rate (59% down hours, symmetric payoff). There is no baseline for how often any busy hour falls.

**9. Note: process.**
- The result file is written last, so a crashed run leaves no trace. The prereg is stamped 15:03 and the result 15:04. I need a commit hash or file times to confirm the order.
- The 200-day average and VIX inputs include 2021 rows (description only). `HO.keep(...) | True` in `hbr` is a no-op.

## ITEM 1: wording and honest label (e)

- "The RSI vote carries it by itself" is too strong. "Alone" only excludes two other votes, and the split was seen after the run.
- "One bad year in seven" should say that two years carry it.
- "Puts never priced before +5.4%" should be split by instrument.
- "Only 2017–18 is kept back" is not true once its share result was read.
- Honest label: **seen-data candidate. PASS by the letter of a bar that was easy to meet. SPY leg alone a weak LEAN. No held-out evidence.**

## ITEM 1: three checks before trusting it (f)

1. **Does the vote add anything over the regime?** Take all busy hours on the same days and slots, with and without the vote. Compare the share move and the put return by period and by trend × VIX cell, with a day-clustered difference.
2. **Fragility.** Recompute the score leaving out each day in turn, leaving out April 2025, and leaving out 2025. Also compute it SPY-only and on return per underlying notional, with a day-block bootstrap. Report the number of days.
3. **Pricing audit.**
   - Reprice with exits passed through `valid()` and sold at min(bid, ask), and with entry at t+2 only.
   - Price the May 2022–Dec 2023 signals on both SPY and SPX puts and compare trade by trade.
   - For each trade, compare the bar close at t and t+1 with the parity level at stamps t and t+1, to prove the alignment per source.

## ITEM 1: verdict

The code does what the prereg says and I found no pricing bug that by itself creates the result. The PASS is mechanically correct. But the evidence is much thinner than "335 puts, four periods positive" suggests. The direction was known beforehand, most SPY puts were already priced, the new SPY puts lost, and the pass depends on 2025 SPX puts whose exits are unchecked. Treat it as a candidate for a forward paper record on the fixed rule and nothing more. The owner's message is a general go-ahead and does not approve put-quote spend; the prereg already says so.

## ITEM 2: findings

**1. Blocker (before the first look): `look()` does not match the prereg.**
- The code calls SPY 1 point "part 4", with a look at 15 and a verdict at 45, and gives SPY 2 points a verdict too.
- The prereg says part 4 is SPY 2 points, and SPY 1 point is description at 30 with no verdict.
- The "addendum of 8 Dec 2026" the code cites is not in the bundle. The run summary still counts part 4 as `spy2`.
- Fix the text or the code before any trade is priced.

**2. Should fix: the cap reading.** The ask was US$0.10 and the reply was "10 dollar". A US$1.00 cap is ten times the ask. Set it to 0.10, which covers years at this rate, or get a clear line from the owner.

**3. Should fix: figures can leak.**
- `M.main` writes the summary with figures first, and the wrapper strips them after. A crash in between leaves them on disk. Wrap `M.save` instead.
- The per-trade CSV is in clear text, so the blinding is by convention only.

**4. Should fix: flags are frozen at first listing.** An hour first seen in one record keeps a 0 for the other record forever, which puts it in the wrong group. Refresh the flags every run and freeze only `entry`.

**5. Should fix: `look()` details.**
- It ignores missing exits; use the harsher of ITM and ITM_at0, as in the reviewed runs.
- Duplicate (d, t) rows in a source file would be double-counted in the look, though not priced twice.
- The "first 15" can change if an earlier trade is priced late.

**6. Note: spend and ledger.**
- The wrapper cannot spend above US$1.00. `Budget.can` reads the patched constants and every path goes through `fwd=OB`.
- The other ledger is not touched.
- The only way round is deleting `spend.json` and re-running `init` while no option rows exist.

**7. Note: pricing and dropped hours.**
- The SPY price only centres the strike window (-8/+6 strikes), so a one-minute label error cannot misprice.
- I need the writer of `a17_fwd/yahoo_SPY_1m.parquet` to confirm what `m` means, and the `hb_fwd` and `dia_fwd` recorders to confirm what `t` means.
- An hour with no SPY bar is never listed and is only logged. Count these in the summary.
- An hour is not priced twice. It can be paid for twice only after a crash between the exit request and the CSV write.
- `hours()` was not exercised by `check`. Run a dry pass on a synthetic row.

## ITEM 2: verdict

The spend path is safe and separate, and the pricing is the reviewed code. The wrapper is not ready for a look. Its groups and verdicts contradict the written plan, the flags can go stale, and the figures sit briefly in the summary file. Fix findings 1, 3 and 4 while no forward trade exists, and settle the cap at US$0.10 unless the owner confirms ten dollars.