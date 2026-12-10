# Card v3 (simple: seven steady votes, weight 1 each) and two forward paper readings from the stored rows (written 8 Dec 2026, 15:06 AEST, before v3 is computed and before any forward session)

Owner, 8 Dec 2026: "Interesting so maybe we need to scale down the score for some"; "Go all approved jeep working under imrpovement after failure analysis until i am abcj".
A NEW candidate beside the frozen card. Nothing frozen is edited; Model V1 is not changed. FITTED: the votes below were chosen after seeing today's diagnosis
(`cdx_result_v1.json`), so every past number for v3 is description and will look better than it is. Only forward trades judge it.

## The rule by which votes were kept (applied to the diagnosis, not hand-picked)

A vote side is kept if, in busy hours, the next hour went its way in ALL FOUR periods (2017-18, 2019-20, 2022-23, 2024-25). Each kept side gets weight 1.
- **Up votes kept (4):** G2 contraction-day breakout; F4 short stretch, daily far side; N1 NEW0 1-hour turns high; F3 solid candle through mid.
- **Down votes kept (3):** N2 RSI 1-hour turns low; N3 bigger chart turns stretched low; N4 daily Bollinger turns low.
- **Dropped:** F1 hourly candle turn (both sides; its down side flipped after 2020), G3 heavy-volume candle (both sides), the down sides of G2, F3, F4.

## v3 signals, busy hours only (SPY's filed cut), five slots

- **v3 BUY:** at least one kept up vote and no kept down vote. Bought at the close of t+1, sold at t+61.
- **v3 SELL:** N2 down and no kept up vote (the form the put test described as +9.0% on 212 puts, seen after its run). Sold at t+1, bought back at t+61.

## Past description (one run, `c3_train2_v1.py`, shares after 9c, four periods; no verdict)

v3 BUY beside the frozen-form 1-point buy (points fitted without the tested period): trades, mean, up-hour %, score, by period; hours v3 adds and hours it drops, each
with their result; the same for v3 SELL beside "N2 down" alone.

## Forward paper readings (shares, from the stored rows of the frozen recorders; no new recorder, no cost)

Read by `fwd_reads_look_train2_v1.py` from `hc_fwd/hc_decisions.csv` (every vote of every decision row) and `hb_fwd/hb_decisions.csv` (the busy flag), counted from the
New York session of 8 Dec 2026. Figures are printed only for a reading that has reached its count:
- **R1, RSI-down sell** (busy hour, N2 down; the rule of `PREREG_2026-12-08_busy-hour-rsi-down-puts_v1.md`): first look at 15 trades, verdict at 45.
- **R2, v3 BUY** and **R3, v3 SELL**: first look at 15 trades each, verdict at 45.
- Verdict bar for each: HOLDS if the after-cost mean is above zero and the day-unit score is 1.5 or more; otherwise FAILS. One verdict each, on the first 45 trades.
Forward put quotes are not bought: the owner's US$10 covers calls on part 4 and DIA hours only.

## Past description (8 Dec 2026, 15:07 AEST, one run, `c3_result_v1.json`). FITTED: votes chosen on these years. Shares after 9c; periods 2017-18 / 2019-20 / 2022-23 / 2024-25.

- **v3 BUY:** 268 trades (34 a year, 20 days a year), +76.1c, 65% up-hours, score 4.03; periods +32 / +122 / +66 / +66c; every slot and every year positive.
  Frozen-form 1-point buy beside it: 380 trades, +58.2c, score 3.40.
  v3 keeps 241 of those (+73.9c) and **drops 139 (+31.1c, score 0.95; almost all in 2017-20)**; it adds 27 (+95.8c, thin).
  So v3 is the 1-point buy without its weaker third, not a different signal. Two or more up votes at once: 9 trades in eight years, no use as a bar.
- **v3 SELL:** 398 trades (51 a year, 24 days a year), +64.7c, 58% down-hours, score 3.63; periods +34 / +98 / +45 / +63c; **2023 -21c (42)**, 2017 -215c (3).
  N2 down alone (R1): 441, +60.6c. The 43 hours where an up vote also showed: +21.9c, mixed by period.
  Any kept down vote with no up vote: 710 trades (91 a year), +47.0c, all four periods positive (+44 / +64 / +42 / +33c): wider and weaker than N2 alone.
- Buy and sell fall on different days: 158 buy days, 191 sell days, 1 day with both. Together about 44 trade days a year.

The forward look script (`fwd_reads_look_train2_v1.py`) is in place; no forward rows exist yet. Nothing here changes Model V1 or any frozen file.

## Addition 1 (written 15:07 AEST, before its run): v3 BUY on the calls already priced. Description, FITTED, no verdict.

The 1-point busy-hour buys were priced as calls this morning (SPY 2017-23, `hbq_trades_v1.csv`) and this afternoon (SPX 2024-25, `hbs_trades_v1.csv`). Split those same
priced calls into "also a v3 BUY" and "dropped by v3" (`c3c_train2_v1.py`, no new pricing): mean, winners, score, by period. The 27 hours v3 adds are not priced.
This says whether dropping the weaker third helps the option result as it helped the shares; it cannot be a test, since v3 was built on these hours.

**Addition 1, result (15:08 AEST, `c3c_result_v1.json`; description, fitted).** The 244 priced 1-point calls: +3.92% a trade (57% winners, score 1.65).
- Also a v3 BUY: 169 calls, +4.61%, 57% winners, score 1.62; periods -0.9% (22) / +12.2% (32) / +0.9% (72) / +8.0% (43).
- Dropped by v3: 75 calls, +2.35%, score 0.53; 2017-18 +13.6% (26), 2019-20 -8.3% (45).
- So as CALLS v3 is only a little better than the plain 1-point buy (+4.6% against +3.9%) and no steadier: it is negative on 2017-18 where the dropped hours were good.
  The share result improved more (+76c against +58c) than the option result. SPY rose in 64% of the hours in both groups; the difference is noise at this size.
- Reading: on the buy side the simpler card is cleaner but not a better option trade. The buy side stays a lean of about +4% a call whichever card is used.
  The new thing today is the sell side (RSI vote down), not a better buy.

**Addition 2 (15:18 AEST, before the first forward session; 0 forward trades exist).** From the review checks (`PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md`): on seen data the RSI-down put paid in sell-off stretches and about broke even elsewhere.
- Readings R1 (RSI-down sell) and R3 (v3 SELL) are also read split in two: prior session's VIX close above 20, and 20 or below (CBOE's published daily close, looked up at the first look; known before the trading day, so no hindsight).
- Expectation written first: the above-20 half carries the result; the 20-or-below half is near zero after cost on shares. If the split shows the opposite at the verdict count, the sell-off explanation is wrong and is withdrawn.
- No new verdict is attached to the halves; they are description beside R1 / R3. First look and verdict counts are unchanged (15 / 45 on the whole reading).

**Addition 3 (15:23 AEST, before the first forward session; 0 forward trades exist).** From `PREREG_2026-12-08_rsi-down-put-held-to-close_v1.md` (seen data: holding the put to the close helped only with the prior-day VIX above 20).
- Reading R1c, shares, description beside R1: the first RSI-down busy signal of each day, sold at the close of t+1, bought back (i) at t+61 and (ii) at the 15:55 close, less 9c; each split by prior-day VIX above 20 / 20 or below.
- Hypothesis written first: above 20, (ii) beats (i) and both are positive; at 20 or below, both are near zero and (ii) is no better than (i). If the forward halves show no such difference at 45 signals, the sell-off explanation is withdrawn.
- No verdict of its own and no change to R1 / R3 counts. The look script gets this reading in a new file before the first look; no forward figure is read before the written counts.

**Look script for additions 2 and 3 (15:25 AEST, 0 forward rows stored):** `fwd_reads_look2_train2_v1.py` (new file; the first look script is unchanged). Prior-day VIX from `a17_fwd/VIX_History_fwd.csv` (the nightly CBOE file), 15:55 close from the stored Yahoo minute bars, early-close days left out of R1c. Self-test on made-up rows: PASS. It writes nothing and shows no figure before a reading has 15 trades.
