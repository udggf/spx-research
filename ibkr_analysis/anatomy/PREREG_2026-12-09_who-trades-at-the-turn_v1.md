# PREREG: who trades at the turn: put volume against call volume in the 15 minutes into a down-turn (v1)

Written 9 Dec 2026 ~14:00 AEST, before any volume is pulled or seen. Owner, 9 Dec: "Run it" (cost estimate), then "All approved keep
going" to the narrowed paid test quoted at about US$40 (hard cap US$40 in `wtp_train2_v1.py`) and the free forward recorder.
Follows `fat` and `xfa` (option quotes: SAME twice). One reading.

## Rows
The labelled down-turns and falling hours (`lbl_labels_v1.csv`, rule v2: kept = close t+60 below close t) on quote days of the svs5
spans (2017-18 expiry days, 2019-20, 10 Jan 2022 - 29 Dec 2023), as in `fat`. 2021 never loaded.

## The reading
From the paid 1-minute volume bars: same-day SPY calls and puts, whole-dollar strikes within 5 of the parity level at t, card minutes
t-15..t. PUTSHARE = put volume / (put + call volume); no reading if under 100 contracts in all (50 after amendment 1). Usual = median PUTSHARE of the 200 most
recent EARLIER rows (strictly earlier days, any kind). HEAVY = PUTSHARE above its usual (puts being traded more than usual into the turn).
Volume bars have no buyer / seller side (the schema with quotes starts 28 Mar 2023): heavy put volume can be buying or selling. Said now.

## Words (as `fat` / `xfa`)
Kept share (ends lower) for HEAVY vs NOT, day-clustered z. **PASS**: HEAVY ends lower 58%+ pooled, beats NOT by 5+ points in every span,
z >= 2.5. **LEAN**: +5 points pooled, z >= 1.5, ahead in 2 of 3 spans. **WORSE**: z <= -1.5 (heavy put trading = the fall gets bought).
**SAME** otherwise. Down-turns main; falling hours beside; C-type / R-type and years shown.

## Expectation, written first
SAME. Volume without a side is a weak reading of "who"; the quotes said nothing twice.

## What follows
PASS / LEAN: the reading on the put hours as a gate, rules first; the free forward recorder then confirms it on new days. WORSE: the reverse
as a lead, rules first. SAME: the free forward recorder (moomoo, buyer / seller side by trade price against the quote, live) is the last
input of this family; judged when it holds 200 turns.

## Files
`wtp_train2_v1.py` (pull), `wht_train2_v1.py` (the reading; one run; refuses if `wht_result_v1.json` exists; result read-only).

## Amendment 1 (9 Dec ~11:50 AEST, before any volume is pulled or seen): trimmed to fit the cap
The exact quote for all turns and falling hours at +/-5 strikes was US$96.73 (over the US$40 cap and over friend2's remaining credit;
nothing bought). Owner: "Do what you recommend": DOWN-TURNS ONLY (the falling hours are dropped from this test) and strikes within 3 of
the level (not 5); "no reading" below 50 contracts (not 100), since fewer strikes trade less. Everything else unchanged. Pull on the
friend2 key only, hard cap US$40.

## Amendment 2 (9 Dec ~12:10 AEST, before any volume): the trimmed quote (down-turns, +/-3) was US$42.54, over the cap; nothing bought. Strikes within 2 of the level (not 3); "no reading" below 30 contracts. Everything else unchanged.

## RESULT (9 Dec 2026 ~17:35 AEST, one run, `wht_result_v1.json`): SAME; heavy put trading leans "keeps falling" by 2.5 points, fading
Pull complete: 2,397 requests, 0 server-failed, US$34.63 on the friend2 key. All 2,397 windows had 30+ contracts; 2,195 down-turns read
(the first 200 have no earlier reference). Median put share 59.1%; heavy 50%.
- All: heavy put share ended the hour lower 49.0% (1,091, 578 days) vs 46.5% (1,104); gap +2.5 points, z 1.14. SAME.
- Spans: 2017-18 +7.7 (z 1.61; 458 turns), 2019-20 +2.6 (z 0.71), 2022-23 +0.4 (z 0.12). Years: 2018 +9.2, 2020 +4.4, others -1.9 to +1.3.
- Already falling before the turn (C-type) +4.8 (z 1.35); fresh turns (R-type) +1.2 (z 0.44).
**Mechanism.** The put share says puts were traded, not who started the trade: a heavy print is as likely a seller writing puts into the
drop as a buyer paying up for protection, and those mean opposite things. The small lean is in the years before same-day options were
busy (2018) and in falls already under way; by 2022-23, when 0DTE volume is mostly short-term traders on both sides, it is gone.
**Next.** Who started the trade: buyer-paid (at the ask) vs seller-hit (at the bid) put volume at the turn. Free going forward from
the moomoo recorder (buy/sell side on each trade, running from tonight); for history, Databento `tcbbo` (each trade with the quote
at that moment) exists from 28 Mar 2023, so Apr-Dec 2023 down-turns could be read once a free cost check and the owner's yes are in.
