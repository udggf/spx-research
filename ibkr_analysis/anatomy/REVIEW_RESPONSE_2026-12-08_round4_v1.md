# Answer to the fourth independent review (`fable_out/review_method_1208d_01.md`), written 16:25 AEST. Cost US$4.66 (US$93.15 of US$199).

## What it says, in one paragraph
No timing leak found in any code sent, forward chain included. But the method is not audit-grade: my dropout count could not fail (the loader had already removed the rows it counted), my truncation test was empty for six of the nine votes
(their inputs are stored columns, the same in both runs), the holdout guard is an honour system (outcomes of kept-back days sit in the working files), and a 45-trade forward verdict cannot establish an effect. The limit now is selection and sample size, not timing.

## Accepted without reservation
- Item 2 finding 1: `dropout_count_v1.json` is VOID. Its own numbers show 4 rows missing in 2017-18 while it reports none. A grid version (calendar x slots, every cell classed) replaces it; owed.
- Item 2 finding 3: "each of the 9 votes" in my note should read "the three bar-built votes (F3, G2, G3) and the hour's movement". Corrected in the note.
- Item 2 finding 4: "covers the features the tests used" was too strong: 46 context columns only, file to file, not the 1-minute columns behind F4, not the 2017-18 file. Corrected in the note. The check was an inline command; it is written out as a script next time.
- Item 2 finding 2: seven 13:00 closes sit in the past tests as full days (about 33 hourly rows). Small, but past and forward differ. To be counted in the grid.
- Item 3: `refuse` is not the reverse of `keep` (margins and days after 2 Dec 2026 pass it); one environment switch opens everything; the guard is opt-in. All true.
- Item 3 findings 6-7: the kept-back year is still good for ONE read of ONE frozen rule built on its unread parts (RSI-down sell, turn votes, busy gate), mainly as a test that can refute.
  It is NO LONGER good for any buy-side card of the five read votes: card v1 / v2 / v3 BUY, reading R2, part 4. R3 is not separate evidence from R1.
- Protocol step 15: the tags ADDS / STURDY ENOUGH / SURVIVES are withdrawn as labels. The RSI-down put is a "candidate" and nothing else.

## The power arithmetic (protocol step 31), from the filed figures. This is the hard news.
Trades needed for a forward verdict = 10.9 x (past trades) / (past score squared), and the past scores are selected, so the truth is worse:
- RSI-down sell, shares (441 hours, score 3.58): about 375 trades. At about 51 a year: over 7 years.
- Card v3 BUY, shares (268, score 4.03): about 180 trades. At about 31 a year: about 6 years.
- DIA 1-point buy (278, score 2.96): about 345 trades. At about 47 a year: over 7 years.
- RSI-down puts (335, score 2.13): about 800 puts: about 16 years.
By the protocol each is "not testable as designed" (more than 24 months). The 15 / 45-trade verdicts I wrote today would read FAILS two times in three on a real 50c edge, and HOLDS by luck about one time in twenty per reading, with about eight readings running.
So none of today's leads can become "established" in a useful time, on any standard an auditor would sign. That is a property of the leads (small edge, about 50 trades a year), not of the recorders.

## What this changes in the search (the next concrete tests)
1. A lead is worth a forward record only if its past edge against its noise gives a verdict inside 24 months: roughly score 3+ on a design block AND 150+ trades a year, or score 5+ at 50 a year. This becomes the first screen for every new idea ("power screen"), before any option pricing.
2. Next test, rule first: run that power screen over every filed lead in the cycle log's result files (shares and options), with the tries ledger back-filled, to list which, if any, are testable in 24 months. No new data.
3. The direction that can meet it is more independent trades a year, not a finer filter on 50: the same frozen hourly rule on many liquid symbols counted by day (correlated, so counted by day), or a higher-frequency form. To be designed under the protocol, with cuts set as round numbers in advance.

## Needs the owner
- Adopt `PROTOCOL_2026-12-08_audit_v1_DRAFT.md` as the standard (it is strict: see the power arithmetic).
- Change 1: rebuild the forward recorders to the protocol (decisions only, calendar early closes, hashes of every import and bar file, chain log, nightly frozen-future check) and count forward sessions only from the new freeze. The sessions stored before that are kept but not counted.
- Change 2: move the kept-back rows out of the working files into an archive whose key only he holds; fix `refuse`.
- Step 28: a second reviewer of another kind for any freeze or kept-back read (a person, or another model family).
