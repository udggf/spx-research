# PLAN 2026-11-29: Playback Desk - timing labels for the copy bot (owner: 40 a day for 10 days)

Filed 2026-11-29 ~17:45 AEST, before any playback answer exists.
- Why: every copy bot so far fails on WHEN (wait vs enter now) and on fast exits; his real trades make their money in the first 1-5 min and
  on holds < 15 min. A snapshot desk cannot record "wait 3 candles, enter on the solid one, out in 4 min". Playback can.
- Page: https://claude.ai/artifact/7r5uQ9VS3kqBznHp1a2Ts1 (built by `pages/make_playback.py`; data `../paper_bots/playback_data_v1.py` ->
  `playback_src/`; key `../paper_bots/playback_key_LOCAL_ONLY.json`).
  - 400 fresh days (2023-04 .. 2026-10), none used by any desk or round and none of his real trading days.
  - Each chart starts at a random 10:00-14:30 and plays 1m candles to the close.
  - He presses Buy (call) / Sell (put) at the minute he would enter, and Exit; "no trade" is a valid answer.
  - Saved per chart: every trade's entry / exit minute, side, price and optional reason; minutes watched; play / pause log; timeframes; note.
  - Nothing after the current minute is ever drawn.
- How the labels will be used (fixed now):
  1. Timing labels:
     - "enter" = his entry minutes;
     - "watched, did not enter" = every other minute he played while flat;
     - "exit" = his exit minutes;
     - "stay in" = the minutes he held.
  2. After ~200 charts (day 5), a timing + exit bot is trained on charts 1-150 and scored on 151-200. After 400, it is retrained on 1-300
     and scored on 301-400, the last days he answers. Both are pre-registered before training.
     - Entry: PR-AUC of the entry minute vs his watched flat minutes, against the chance level.
     - Exit: hit rate of his exit within +-2 min.
     - Money: the bot's own trades on the held-out charts vs random timing.
  3. His own playback trades are scored too (SPY move, real SPX options where quotes exist), so we learn whether the playback edge matches
     his real-trade edge (fast trades).
- Caveat: playback is still not live trading (no money at stake, chosen speed). The log keeps pauses and speed so this can be checked.

## Amendment 2026-11-29 ~18:05 AEST (owner, before any playback answer: his exits are where he loses)
- The bot copies his ENTRIES only. Exits are never learned from his clicks: on his real trades, quick trades (< 15 min) made money and longer
  holds lost it (figures stay local).
- The bot exits by a fixed, disciplined rule, chosen and tested before training: out within 5-15 min or at the first reversal sign.
- Exit on the page is optional. A new Buy / Sell while in a trade closes the open one ("new entry"). His exits are recorded only to compare
  them with the bot's.

## Exclusion (2026-11-29 ~21:25 AEST)
Chart 9 (p008) is left out of training and scoring (owner: "ok leave 9"). A page republish at 10:21:38 UTC reloaded his open page mid-chart; his trade was lost and the chart saved empty (watched 0). Fix: the page now keeps a per-chart draft in browser storage and resumes after a reload (built and tested locally; published only when the owner says he is between charts).

## Amendment: real stop and practice trades (2026-11-29 ~21:40 AEST, before any training)
Owner: in playback he keeps trading to the close but would not have to. Page change: "Finish this chart" = the minute he would really stop for the day; a trade can be tagged "Practice only" (key P). Training rule, fixed now: practice entries are not used as "enter" labels (and are not "wait" labels either); minutes after Finish are not watched, so they are not "wait" labels. Charts saved before the tag existed (charts 1-8) count every entry as real.
Owner follow-up (~21:45 AEST): trading on to the close is fine ("you never know as a trader when an opportunity comes"). Every entry counts as real unless tagged Practice; Finish is not read as a stop-for-the-day signal.

## Amendment: play order and the "you + market bot" test (2026-11-30 ~00:10 AEST, owner "Sure", before any result)
- Play order: the 83 unplayed charts dated on/after 13 Oct 2025 (the v3 encoder's cutoff) move to the front, shuffled (seed 20261129); the
  rest keep their order. Backup of the old order: `pages/playback_moments_order_v1_backup.json`. Published only when the owner says he is between charts.
- Early usefulness check at 50 played charts (cheap, one look): do his playback entries beat random entry minutes on the same charts
  (fixed exit E2_15, SPY move, day-block shift null)? If not (p > 0.2), playback is not capturing his real-trade edge and we stop and rethink
  before he plays more.
- Four-arm test on post-cutoff charts only, once ~90 are played, run only if the frozen v3 candidate passes its own one-shot test
  (`BRIEF_2026-11-29_to-antigravity_v3-audit_v1.md`): A = his entries, fixed exit; B = his entries where v3 agrees on side; C = where it
  disagrees; D = v3 alone at random minutes on the same charts. Pass: B > A, B > C, B > D, B mean > 0 with day-clustered t >= 2.
  Practice entries and chart 9 excluded as above.

## Exclusion (2026-11-30, owner: "take out trade 48 i gambled", with a screenshot)
Chart 118 (p117), 48th chart done: the call entered 11:57 and held to the close (-0.88% SPY) is left out of every label and score (owner: a gamble).
Its other three trades stay. About 0.6 points of that loss came from the final closing-auction print: 733.41 to 728.99 on 7.3M shares, with after-hours trading back at 731. The print is real, not a data error.
Update (owner, same day: "delete it completely i just gambled clicking hourly"): the WHOLE of chart 118 (p117) is excluded, all four trades,
marked `excluded` like the page's Discard button. The record is kept rather than hard-deleted: a deleted chart would be served to him again,
and he has already seen how that day ended.
Exclusion (owner, 30 Nov 2026, screenshot "take out this"): chart p397 (record row 48: 11 trades, 8 calls and 3 puts, -0.303% SPY), whole chart, marked `excluded`.
Exclusion (owner, 30 Nov 2026 ~21:45 AEST: "take out chart 297 no trade tonight i cant"): chart 297 (p296, 3 trades: two losing calls, then a put held to the close) is excluded as a whole. He is done for tonight.

## Owner rule to track (30 Nov 2026, owner "sounds good see what it does")
After 2 failed calls in a day, a 3rd call is allowed at half normal size at most. If that also fails, no more calls that day.
On his real fills, the 3rd call after 2 failed calls lost $2,992 over 28 trades; capped at half size, $258.
Track on Playback: how often a 3rd+ call comes after 2 failed calls, and those calls' SPY move (Playback has no size, so only the move and the count).

## Early check result (30 Nov 2026 ~22:30 AEST, claude_playback_early_check_v1.py): STOP AND RETHINK
- **Data:** 48 usable charts, 117 entries (88 calls). Excluded: discarded/excluded charts, excluded trades, same-minute taps, charts under 15 min.
- **Pre-registered test (fixed exit E2_15):** entries +0.0125%, against a shifted-timing null of +0.0086% (sd 0.0101); one-sided p = 0.34.
  - That is above the 0.2 bar, so playback is not (yet) showing his real-trade timing edge.
- **Extra check, not pre-registered:** his entries with his own hold lengths +0.048%, against +0.034% with timing shifted; p = 0.13.
- **3rd call after 2 failed calls:** 2 times so far.
