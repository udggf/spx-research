# Part 5 CANDIDATE of Trading Model V1: the busy-hour RSI-down put (written 8 Dec 2026, 22:25 AEST, before any forward put exists)

Owner, 8 Dec 2026, asked which direction to pursue for a fifth part: **"Put side"**. This file fixes, before the first forward trade, the rule
and the conditions on which the put joins Model V1 as part 5. It is a candidate until then. `TRADING_MODEL_V1.md`, the four parts, their
recorders and their frozen files are not edited. Paper only; single puts; no order is ever placed.

## The rule (already fixed in the recorders; nothing new is fitted here)
- **When:** 10:35, 11:35, 12:35, 13:35 or 14:35 New York time, same five clock times as part 4.
- **Signal:** the hour is busy (part 4's frozen cut, `hb_fwd/hb_decisions.csv`) AND the hourly card's vote "RSI 1-hour turns low" is down
  (`hc_fwd/hc_decisions.csv`). The card's total plays no part. Half days after 13:00 are out.
- **Trade:** one SPY same-day put, 2 strikes in the money, bought at the first valid ask in the next 1-3 minutes, sold at the bid 60 minutes
  later, no stop, US$1.30 a contract both ways. 0DTE, about 50 trades a year on about 24 days.
- **Record:** `pb_fwd_options_train2_v1.py` (`PREREG_2026-12-08_rsi-down-forward-put-book_v1.md`), counting from the New York session of 8 Dec 2026.

## What it rests on (all seen data; the vote was chosen on these years)
- Shares, sold for the hour: 398 trades, +0.095% a trade after cost (+64.7c per US$680 share), chance p = 0.0001, 6 of 7 years positive.
- Real puts: 335 at about +6% a trade, 6 of 7 years; 2023 (a steady grind up) lost 7.3%.
- Closed around it, not to be re-proposed: adding the Bollinger vote (no gain), holding to the close, the big-tech confirmation (failed its
  stress checks), a pre-market version at 09:30 (wrong sign).

## Joining Model V1 (fixed now)
1. **First look at 15 priced forward puts:** information only. No change of any kind follows from it.
2. **Verdict at 45 priced forward puts** (about 11 months): the reading already filed in the put book.
   - HOLDS (mean return above zero AND day-unit score 1.0 or more, a missing exit counted at US$0): the put joins Model V1 as **part 5**, on
     paper, on the owner's word of 8 Dec 2026. The rule above is then frozen as it stands.
   - FAILS: it does not join. The failure is analysed by where it lost (year, slot, trend, with / without a card up vote) and the next
     down-side test is named in the same report.
3. **Before the verdict counts:** `pb_fwd_options_train2_v1.py` must have been read by someone other than its author, and the first stored
   forward put hand-checked against the quotes. Until then every figure from it is labelled "unreviewed".
4. **No peeking and no tuning:** figures stay out of logs and summaries until each count; the puts read at each count are fixed at that look;
   nothing in the rule (slots, strike, hold, the busy cut, the vote's cut) is changed before the verdict.

## What HOLDS at 45 does and does not mean
It means the forward record has not contradicted the past figure. It does not establish the edge: the reviews' power figure is about 800 puts.
Size and any money decision are separate and the owner's (Model V1, "Size and risk").

## Beside it (description, no verdict)
Hours with no card up vote at all (card v3 SELL), at 30 puts; the same hours in shares (`bt_fwd` readings); an hour where part 4 buys a call
and this rule buys a put is recorded in both books as it falls.
