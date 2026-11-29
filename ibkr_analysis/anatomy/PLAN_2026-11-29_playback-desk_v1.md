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
