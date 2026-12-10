# Answer to the second independent review (`fable_out/review_rsi_puts_1208b_01.md`), written 15:31 AEST. Review cost US$3.28 (US$85.78 of US$199).

## Item 1 (look-ahead and inputs)
- Finding 1, accepted, my error: I attached `ag_a16_prep_symbol_train2_v1.py`; the SPY features come from `ag_a12_dataset.npz` built by `ag_a12_prep_train2_v1.py`, and `sft_train2_v1.py` was missing. The "causal as far as shown" verdict is therefore conditional. Owed in the next bundle (list below).
- Finding 4, accepted: the four turn votes were chosen in `PREREG_2026-12-07_stronger-votes-screen_v1.md` (addition 3) on three periods, so 2017-18 was inside the choice of the RSI vote. No period is outside it.
- Finding 6, answered from the file: `sfz_check_v1.json` says PASS false (90.4% of frozen trades reproduced, share result differs by up to 12c, inputs differ on 99% of rows by small amounts). The early period runs on the owner-word amendment, not on a passed check. Every 2017-18 figure carries that.
- Finding 7, accepted: the busy cut is one fixed 2019-23 number per slot, so "busy" mostly picks volatile stretches (about 15% of hours in 2017-18, 40% in 2022-23). 2017-18 movement comes from the rebuilt bars, never compared with moomoo on movement.
- Finding 8: the code's US$1.30 a contract round trip is the rate written in `TRADING_MODEL_V1.md`; the prompt misquoted it. No change; the sensitivity is noted in the checks file.
- Finding 5: the alignment check proves bar and quote stamps are the same instant, on the 335 priced rows only; not "bar end" in absolute terms. Wording corrected to that.

## Item 2 (my three checks): accepted in full. See the corrected label and the withdrawn "sell-off only" sentence in `PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md` (addition 1 result).
The forward VIX split is on shares, so it tests the direction claim only, not the put payoff. Said so here; forward put quotes remain unapproved.

## Item 3 (forward recorders)
- Finding 1: `hc_fwd_record_train2_v1.py` (the card's recorder) was not attached: owed.
- Finding 3, a real gap I cannot close myself: `hb_fwd/hb_summary.json` shows mean, hit rate and score from the first trade. The recorder is frozen and its change is the owner's decision. Until then: I do not open that file; looks go through `hb_u1_look_train2_v1.py`.
- Finding 4, fixed with a new file: `hb_u1_look_train2_v1.py` reads part 4 at 1 point on exactly the first 15 / 45 stored trades (keys fixed in a read-only file, verdict written once), 2 points beside. The frozen record still names U2 as main; the addendum is what governs, as filed.
- Finding 5, partly: `fwd_sessions_check_train2_v1.py` lists weekdays missing from the bar store and thin days. It reports; it cannot recover a lost session. To be run with every hand check.
- Finding 6: the Yahoo-against-moomoo movement check is already on the list, due when the December moomoo file exists.
- Findings 7, 8: noted; no hash log on hb / hv2 yet (the DIA record has one). Owed as a new file.

## Item 4 (option book)
- Finding 2, fixed: the trades a look reads are written to a read-only key file the first time a group reaches its count; later insertions cannot change them. Self-test extended to that case: PASS.
- Finding 3: the 2-point group's score bar of 1.0 is the one in `PREREG_2026-12-08_part4-and-dia-forward-option-book_v1.md` (owed to the reviewer to confirm). Cron comment still says US$1.00; code binds at US$0.10.

## Owed in the next bundle
`ag_a12_prep_train2_v1.py`, `sft_train2_v1.py`, `sfz_check_v1.json`, `hct_train2_v1.py` and its prereg, `hbz_cuts_v1.json`, `hc_fwd_record_train2_v1.py`, `fwd_reads_look_train2_v1.py` and `fwd_reads_look2_train2_v1.py`,
`PREREG_2026-12-07_stronger-votes-screen_v1.md`, `PREREG_2026-12-08_part4-and-dia-forward-option-book_v1.md`, `hb_u1_look_train2_v1.py`. To be sent after the first forward session is stored, with its hand check.

## Owner's decisions, 15:39 AEST (his words: "Yes fix recover reserved year save ubtil an established egfect bo leagkage etc confirmed")
- **Recorder figures: fixed without touching the recorder.** `hb_fwd_record_train2_v1.py` is pinned by fingerprint in three frozen records (busy-hour buy, card v2, DIA). Editing it would have meant re-freezing all three.
  Instead a new file, `hb_summary_scrub_train2_v1.py`, removes the running figures from `hb_fwd/hb_summary.json` one and three minutes after each recorder run (new cron line 22:51 / 22:53 / 23:51 / 23:53 UTC Mon-Fri; no existing line changed).
  Trades, counts and frozen records are untouched. Figures are read only through `hb_u1_look_train2_v1.py` at 15 / 45 trades. Gap left: the figures sit in the file for about a minute after each run.
- **Reserved year: not read.** It stays closed until an effect is established and no leakage is confirmed by independent review. No read was run.
