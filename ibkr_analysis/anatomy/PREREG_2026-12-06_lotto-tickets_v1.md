# PREREG 6 Dec 2026: cheap same-day "lottery tickets" (1-5 cent SPY options), by day type, at conservative trade prices (written before any result is computed)

Owner, 6 Dec 2026: "if there is a chance something 10x in a day from 3c to 3 dollar just once a year i would take it". A ticket strategy wins only if the rare big
winners pay for every losing ticket, so it is judged by money per dollar of tickets, never by win rate. Not tested before (the cycle log has near-the-money only).

## Data
`~/mm/in/hf_spy_options_<year>.parquet` (SPY option 1-minute TRADE bars, all strikes, bars START-labelled: the bar starting at minute m covers m..m+1),
same-day expiry only; SPY 1-minute bars (moomoo, END-labelled); previous session's VIX close (`~/mm/oos/VIX_History_ext.csv`); FOMC decision days from the
official calendar (`ag_intraday/official_calendar_2016_2025.json`); SPY dip-buy v2.0 signal days (`~/dipq/plan.json`). Build 10 Jan 2022 - 29 Dec 2023;
check 2 Jan 2024 - 19 Nov 2025 (nothing after 19 Nov 2025 is read; no 2021).
## Ticket (fixed now)
At time T (10:00 or 13:00 New York), on every day with a same-day expiry, buy one call ticket and one put ticket:
- the out-of-the-money contract nearest the money whose last trade in the 10 minutes before T was 1-5 cents (call: strike above SPY's close at T; put: below);
- bought at the HIGH of its first trade bar starting at or after T (within 5 minutes; else no ticket): the worst price traded that minute;
- a sell order at m x the entry price, m = 10 or 20, filled at that price if any LATER bar's high reaches it; otherwise sold at the LOW of its last trade bar from
  15:50 to 15:59, or worth $0 if it does not trade then;
- commission $0.65 a contract at entry and $0.65 at a sale (none if it expires unsold). Dollars a contract = 100 x (sale - entry) - commissions.
## Day types (known before T)
ALL; FOMC (decision day); VIX25 (previous VIX close >= 25); GAP (|first-minute open / previous close - 1| >= 1%); DIPNEXT (the session after a SPY dip-buy v2.0
signal day). 20 cells = 2 times x 2 targets x 5 day types; each cell buys the call and the put ticket on its days.
## Measures
Per cell: days, tickets, target hits (and on how many days), total dollars, return per dollar of tickets = total dollars / total cost (premium + entry commission),
the share of day-resampled bootstraps (4,000) with a positive total, the best day's share of the total. Descriptive hit table on build: how often 1-5 cent tickets
reach 5x, 10x, 20x, 50x, 100x by T.
## Choice and read (fixed now)
- On BUILD, the cell with the highest return per dollar among cells with at least 15 days is chosen.
- PASS ("pays on unseen days"): on CHECK (read once) the chosen cell's return per dollar is above 0 with target hits on at least 2 different days.
  This cannot prove a lottery strategy in two years; it only says whether it paid on days it was not chosen on. The bootstrap share is reported beside it.
- FAIL otherwise. Expectation written now: low; far out-of-the-money options are usually overpriced, and the cheapest tickets lose most of their value to the
  minute's high and the commission (a $0.65 commission is 22% of a 3-cent ticket).
## Checks
Independent code review before the run; look-ahead test (strike choice and entry use bars ending by T or starting at or after T only).

## Amendment 1 (6 Dec 2026, owner: "we can predict volatility? why not use it then on those cheap lottery tickets"; before any run)
A sixth day type, FAST: today's realised movement (root of summed squared 1-minute log returns from the 09:31 close to T) at least 1.5 x its median at the same T
over the previous 20 sessions; known at T. 24 cells (2 times x 2 targets x 6 day types); the choice and pass rules are unchanged. Context written now: move size is
far more predictable than direction (our measures rank it at 0.62-0.72 against about 0.51), but option prices already include the expected move (cycle 4: straddles
bought on big forecasts lost more; CS1: the fastest tenth still lost -1.8%), so FAST pays only if cheap tails stay underpriced on fast days.

## Amendment 2 (6 Dec 2026, after the independent code review; before any result was read)
A first run of the unreviewed script was started and stopped after the review arrived; its output was deleted unread. Script now `lotto_train2_v2.py`. Changes:
1. 22 Aug 2025 (Jackson Hole speech, not a decision) removed from FOMC; the 2022-2025 decision days must number 32.
2. A target counts only when a later bar of the same session TRADES THROUGH it (high at least the target + 1 cent, in whole cents); a bare touch is reported beside
   it, not used. Every hit is listed (minute, high, close, volume, SPY then). Bars after the close never count.
3. Half days (7 in range) close at 13:00: the late sale is in the session's last 10 minutes; no 13:00 ticket on them; no post-close bars used for the gap.
4. The look-ahead test can fail now: on every ticket, prices of all bars from T on are randomised and fake strikes added at T; the strike pick must not change.
5. Prices are compared in whole cents (1-5 cents; the 10x / 20x levels). Reported also: the best day's share of the total and the total without the best day;
   picked strikes with no entry print, per cell.

## RESULT (6 Dec 2026, v2 after Amendment 2; train2 `lotto/lotto_result_v2.json`, every hit in `lotto/lotto_hits_v2.csv`): FAIL
- 3,547 tickets on 891 days; look-ahead test changed 0 of 3,550; 3 picked strikes with no entry print.
- Hit table, build (1-5 cent tickets bought at the minute's high): 10:00: >=2x 27%, >=5x 9.6%, >=10x 5.4%, >=20x 2.0%, >=50x 0.6%, >=100x 0%;
  13:00: 34% / 11.0% / 5.0% / 1.8% / 0.5% / 0.12%.
- Build, return per dollar of tickets: ALL days -52% to -58% (no bootstrap positive); GAP, VIX25, FAST, DIPNEXT -50% to -95%; best: FOMC 13:00 10x -3.9%
  (16 days, 3 hits on 2 days; without the best day -$103 on $172 of tickets).
- Chosen FOMC 13:00 10x. Check 2024 - 19 Nov 2025 (read once): -35.9% (15 days, 2 hits on 2 days; bootstrap positive 14%); 2024 +16.9%, 2025 -95.5%.
- Reading: cheap same-day tickets are priced at about twice their worth on average, wild days included; Fed-day afternoons are the least overpriced but not positive.
