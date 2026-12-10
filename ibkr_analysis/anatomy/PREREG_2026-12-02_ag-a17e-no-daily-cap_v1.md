# PREREG A17e: the four forward books without the two-trades-a-day cap (owner's rule)

**Status:** plan, written and committed before the first counted session opens. Claude, A-line, 2 Dec 2026, about 18:00 AEST.
**Owner (2 Dec 2026, about 17:55 AEST):** "I don't think it's wise to stop it from doing it if it wants to or it believes in it because that pretty much caps the upside ... I still don't want to cap it ... the number of days where I have done one trade and closed it is like maybe two percent of my total career trading days."

## 1. What changes
- Every A-line model since A11 has traded under a rule Antigravity wrote: **one position at a time, at most 2 trades a day**, and 10 minutes between an exit and the next entry. The A16 results, and the four forward books started today, all carry that cap.
- **From the first counted day, each book is also recorded with no daily cap.** Same model, same scores, same threshold, same entries and exits; the only difference is that the third and later qualifying signals of a day are taken instead of ignored.
- **The uncapped ledger is the one the owner's rule is read on.** The capped ledger keeps running unchanged beside it, because it is the form that was scored in A16 and frozen, and it shows what the cap would have cost or saved.
- Kept, and said plainly so the owner can remove them too: **one position at a time** (a second signal while a trade is open is not taken) and the **10-minute gap** after an exit. Both also limit the number of trades.

## 2. What is not known
- **The uncapped rule has never been scored on any year.** Under the freeze it will not be. So nothing is known about whether the extra trades help; this is forward only.
- More trades pay more cost. If a book has no edge, the uncapped version loses more; if it has one, it earns more. The owner has chosen that trade-off.
- One description is allowed and is run before the first counted day, with no outcome read: from the stored A16 predictions, **how often the cap was binding** (how many qualifying signals it blocked a day, and on what share of days). It says how different the two ledgers are likely to be, not which is better.

## 3. How it is recorded
- Script `ag_a17e_forward_score_nocap_train2_v1.py`, run by the same daily script after the capped scorers. It recomputes each book's scores with the same functions and writes its own ledgers `a17_fwd/a17nc_<book>_forward_*` (append-only, mismatch log). **The capped scorers and their ledgers are not edited.**
- Check built into the script: with the cap set back to 2 it must reproduce the capped scorer's trades exactly; otherwise it stops.
- Counted from 2 Dec 2026 for every book (each book's models were saved and hashed before the 2 Dec open; this plan and script are committed before it).

## 4. How it is read
- The pass and fail rules are unchanged (A17 section 8; A17d section 5: arm T t of 2.0, books S / TS / TQ t of 2.5; comparison with the benchmark after cost), now applied to the **uncapped** ledger of each book.
- Each read shows, per book: uncapped, capped, and the paired day-by-day difference between them net of 9 cents a trade (what the extra trades added or lost).
- Capped and uncapped are the same model and mostly the same trades, so they are one book read two ways, not two chances.

## 5. Amendment before the first counted session (2 Dec 2026, about 18:40 AEST): a third reading, without the 10-minute gap
- Claude asked the owner whether to remove the 10-minute gap after an exit as well. His reply began "Yes please" and went on to another request, so it is not certain the "yes" was for the gap.
- So that either answer is honoured from the first counted day, each book also gets a ledger **with no daily cap and no gap** (`a17_fwd/a17ncg_<book>_forward_*`): a new entry is allowed at the first decision at or after the exit. One position at a time is still kept.
- **Which one is judged, fixed now so it cannot be picked after results:** the judged ledger is "no cap, gap kept" (section 1) **unless the owner confirms before 09:30 New York on 2 Dec (00:30 AEST, 3 Dec) that the gap goes too**; then it is "no cap, no gap". The other is shown beside it as information. His confirmation, or its absence, is logged with the time.

## 6. The owner's confirmation, before the first counted session: NO GAP
- At 19:01 AEST on 2 Dec 2026 (09:01 UTC), asked in the 0DTE session "10 minute gap versus no 10 minute gap", the owner answered "No gaap" (no gap). Logged by that session in `CYCLE_LOG_0dte_v1.md` ("Owner confirmation (19:01 AEST ...)", git `e9ad494`) and passed to this one.
- This is the confirmation section 5 asked for, given five and a half hours before the session opens. **The judged ledger of each book is `a17_fwd/a17ncg_<book>_forward_*`: no daily cap, no 10-minute gap after an exit, one position at a time.** The "no cap, gap kept" and the capped ledgers are shown beside it as information.
- It supersedes the reading Claude logged of his "I agree" in this session (that entry gave the time as about 19:10 AEST; by the clock it was before 19:01, so his "no gap" is the later and the explicit statement).
