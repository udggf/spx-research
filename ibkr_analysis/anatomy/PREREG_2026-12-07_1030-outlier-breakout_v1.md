# PREREG 7 Dec 2026: the playbook's Setup 3, "10:30 long-only outlier trend breakout" (SPY, and SPX same-day call information)

Source: `research/OWNER_UPLOAD_2026-12-07_SPY_Directionality_ML_Meta-Labeling_Playbook.md` Part 2 Setup 3 (claims 45-52% winners, payoff about 2x). Overnight grant
("everything go if not tested"). Written before any number.

## Rule (as written; VIX = previous close, stated)
- At 10:30 (the 10:30 bar close): anchor = max(09:31 open, previous close); signal when price >= anchor x (1 + VIX / 3000), price > previous day's high (regular
  session), price > session VWAP (09:30-10:30).
- Entry: the 10:31 close. Stop: exit at the first minute close below max(anchor, session VWAP to that minute); otherwise exit at the 15:58 close. Long only.
- Data: SPY 4 Jan 2016 - 19 Nov 2025 (`hss_train2_v1.load_min` + volume from `css_train2_v1.load_min_v`). Options (information): SPXW same-day call, strike nearest the
  10:30 parity level, 10:31-10:33 ask, sold at the bid of the first row at or after the SPY exit minute (within 3 minutes); 2 May 2022 - 19 Nov 2025.
## Reading (fixed now)
- PASS (freeze): SPY mean >= +10 bp, t >= 2, positive in >= 60% of years with >= 5 trades; AND the option form mean > 0 and without the best 3 > 0.
- Expected, written first: SPY a few bp positive (v2-like continuation); the same-day option negative. PASS about one in six.

## Amendment 1 (reviewer, before any number)
- Option exit: first quote row after the entry minute and at or after the SPY exit minute (within 3 minutes) with a finite bid > 0; a trade with no such row is
  dropped in the PASS form and reported separately with the bid as 0.
- Days with no SPY volume before 10:31 are skipped and counted (no VWAP). Trades a year = trades / (eligible sessions / 252).
- Side check: SPY exit at the bar after the stop (one-minute latency). Option trade count shown beside the SPY trades from 2 May 2022.
- The "09:31 open" is the open of the first 1-minute bar (the 09:30 opening print).

## RESULT (7 Dec 2026, after Amendment 1; `obr_result_v1.json`): FAIL
- SPY 2016 - Nov 2025: 25 signals only (2.9 a year on 2,187 eligible sessions; the 1 + VIX/3000 band above the higher of open / previous close, plus above
  yesterday's high and VWAP at 10:30, is rare). +6.4 bp a trade (t 0.88), 44% winners, median -11.8, without the best 3 -1.4; 56% stopped out. One-minute exit
  latency: +6.2. Years mixed (positive 2016, 2018, 2022, 2023; negative 2017, 2019, 2020, 2024, 2025).
- SPX same-day call 10:31 -> stop / 15:58 (14 trades 2022-25, no missing exits): +12.1% mean on two big days, median -32.7%, without the best 3 -29.0%.
- The playbook's 45-52% winners at about 2x payoff are not seen on SPY: 44% winners, payoff too small to cover anything. Closed.
