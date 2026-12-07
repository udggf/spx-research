# PREREG: card v2 = the frozen card plus three small votes, forward paper record beside v1 (written 8 Dec 2026 ~09:54 AEST, before any forward session is stored)

Owner, 8 Dec 2026: asked whether to take the leaned or closest ones; my answer (take the three that kept their direction in every period,
as small votes in a side card, judged forward only) got "Sure", then "Ok". The frozen card, its recorder and the busy-hour recorder are
not changed.

## The three votes (each worth 1 point; the card's strongest vote is 3.3)
- UP, "gap up holds" (owner's read R20, coded in `cv2_train2_v1.py`): the day opened at least 0.5% above the prior close AND price at the
  decision minute is at or above the open. Past: +39.4c / +6.1c on screening years, +14.5c on 2017-18 (under the bar each time).
- DOWN, "long upper tail" (R2b): the day's range so far is at least 0.3% of price, price is within 0.3 of the range from the open, and the
  upper tail (day high minus the higher of open and price) is at least half the range. Past: +14.7c / +46.5c, +20.3c on 2017-18.
- UP, "5-minute dip in a rising hour" (`tt2_train2_v1.py`): 5-minute trend down and 1-hour trend up (price against the 20-bar average
  and that average against 3 bars earlier). Past: +18.4c / +14.5c on screening years; 2017-18 not read.
- net2 = the frozen card's net + 1 (gap up holds) + 1 (dip in a rising hour) - 1 (long upper tail).

## Rule recorded
Busy-hour buy on net2: buy when net2 >= 2 in a busy hour (frozen cutoffs), close t+1 to close t+61, 9c cost; shares only. Beside:
net2 >= 1; the middle slots 11:35-13:35 only; and the rows where v2 and v1 differ (trades v2 adds, trades v2 removes).

## Standing and verdict
- Said now: the three votes were picked after seeing them and the weight of 1 is my choice. No past figure for card v2 is evidence; the
  parity run prints only how many busy 2-point buys v2 adds or removes on the screening years, labelled fitted.
- First look at 15 v2 trades. Verdict at 45: v2 KEPT if its day-unit score after cost is at least 1.5 AND the trades it adds make more
  after cost than zero; otherwise the three votes are dropped and v1 stands alone.
- Coding check before the first session: `cv3_parity_train2_v1.py` must reproduce the tested states exactly (R20, R2b from `cv2`, the dip
  from `tt2`) on both screening periods, from one shared function that the recorder also uses.

## Set up (8 Dec 2026 ~09:56 AEST; no forward session stored yet)
- Coding check `cv3_parity_train2_v1.py`: PARITY true. The shared function reproduces the tested states on every row of both screening
  periods (2,495 and 2,480 rows; 0 differences for the gap, the tail and the dip).
- FITTED, not evidence: on the screening years card v2 has 75 / 103 busy 2-point buys against v1's 55 / 80; it adds 20 / 24 (mean +117.7c /
  +48.9c before cost) and removes 0 / 1.
- Recorder `hv2_fwd_record_train2_v1.py`, frozen in `hv2_frozen_v1.json`; one file, one atomic write a run; its nightly summary holds
  counts only, and figures are read with mode `look`, which refuses before 15 v2 trades (audit finding 5). Cron on train2
  `55 22,23 * * 1-5`, after the busy-hour record. Files `hv2_fwd/`.
- Not yet proven end to end: the store step runs for the first time on the New York session of 8 Dec 2026 (the reads were smoke-tested on
  the live bars: 438 rows, counts only). I check the first stored session by hand. The recorder has had no independent read.
