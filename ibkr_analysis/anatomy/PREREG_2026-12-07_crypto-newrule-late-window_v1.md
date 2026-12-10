# PREREG: other options under the new rule, 1 - the averaged ending (7 Dec 2026, ~13:50 AEST, Claude) - written before the prints are scored

**Owner, 7 Dec:** "Trading on realistic edge is what i need not fake ones. If headstart is deteriorating we have to explore other options under new rule."

## The idea
The new rule settles on the AVERAGE price over the last 60 s, not the last price. From t0+840 the result is being locked in second by second: with 30 s
left, half of the ending average is already known, so the leading side is safer than it was under the old rule. If sellers still price the last minute
the old way, the leading side is too cheap there. This is the mirror of the head start, at the other end of the window.

## Step 1 (this file): no model, real trades, actual settlements
- Data: every public print of the BTC / ETH 15-minute markets, new-rule windows 4 Dec 16:45 UTC - 6 Dec 23:45 UTC (`prints_dev_dec4_6_v1.json`, 442 windows)
  and, as the comparison, old-rule windows 16 Nov - 4 Dec (`prints_oldrule_nov16_dec4_v1.json`, 3,572 windows). Development period; nothing forward is read.
- Each taker BUY print at second s of the window, price p: return per $1 = (that token won) / (p + 0.07 p (1 - p)) - 1. A BUY print is a real
  purchase at the ask of that moment (for that size), not a stand-in built from a different time.
- Cells: time [600, 780), [780, 840), [840, 870), [870, 885), [885, 897) x price [0.50, 0.70), [0.70, 0.85), [0.85, 0.95), [0.95, 0.99).
  Per cell: prints, dollars, windows, dollar-weighted return, and the mean of per-window returns with its t (windows are the unit; prints inside one
  window are not independent).
- Reading: a cell is INTERESTING if new-rule windows give a per-window mean >= +2% with t >= 2 on >= 60 windows AND the old-rule cell is clearly lower.
  Anything interesting gets step 2 (a locked-in chance from the 1-second prices, compared with those prints) and then a forward dry run - never a pilot
  straight from this.
- Known limits: 2.3 days of new-rule windows; a print shows someone bought, not how much more was on offer; the fee formula is assumed.

## Expected, written first
- Old rule: favourites late roughly fair after the fee (about 0, maybe slightly negative).
- New rule: [840, 897) favourites at 0.70 - 0.95 slightly positive (+1 to +3%), not significant on 2.3 days. Chance of an INTERESTING cell about 25%.

## Other options, named so they are on the record (not run here)
2. The same real-ask rule on SOL and XRP 15-minute markets (the old pilot recorded their books; thinner markets may be priced worse).
3. Resting bids before the open instead of taking the ask (no spread paid): entry C of the forward-entries prereg.
4. A mid-window model (chance at t0+5 / t0+10 min against the real ask then).

## RESULT of step 1 (7 Dec 2026, ~13:45 AEST): INTERESTING - under the new rule, last-minute buyers of the leading side won far more often than they paid for
Script `crypto_newrule_latewindow_v1.py`. New rule: 442 windows (4 Dec 16:45 - 6 Dec 23:45 UTC), 37,640 late BUY prints, $1.05M. Old rule: 3,572 windows.
- Seconds 840 - 870 (the first half of the averaged ending), dollar-weighted:
  price 0.85 - 0.95: NEW won 99.7% at 0.909 -> +9.1% per $1 (68 windows, per-window mean +7.0%, t 4.1). OLD won 90.9% at 0.908 -> -0.5% (781 windows).
  price 0.95 - 0.99: NEW won 100% at 0.970 -> +2.9% (81 windows, t 28). OLD 97.2% at 0.971 -> -0.2%.
  price 0.70 - 0.85: NEW won 86.3% at 0.781 -> +8.9% (45 windows, per-window +15.4%, t 3.5). OLD 77.8% at 0.783 -> -2.1%.
- Seconds 870 - 885: NEW 0.85 - 0.95 won 100% (19 windows, +9.0%); 0.95 - 0.99 100% (25 windows, +2.9%). OLD 88.2% (-3.7%) and 94.0% (-3.5%).
- Seconds 780 - 840 (before the averaging starts): NEW 0.85 - 0.95 won 97.3% at 0.902 (+7.3% dollar-weighted; per-window +2.3%, t 1.0). OLD 87.9% (-3.8%).
- Every half day from 4 Dec pm to 6 Dec pm positive (seconds 840 - 897, price 0.70 - 0.95: +1.7%, +10.2%, +12.5%, +13.0%, +5.4%); BTC +9.8%, ETH +10.0%.
- Losses: favourite prints at >= 0.70 lost in 8 windows, all at prices 0.70 - 0.92 and nearly all in seconds 840 - 860; none after second 874.
- Dollars bought per window in these cells: median about $80 - $400. Underdog buyers (0.03 - 0.30) in the last minute: NEW won 10.1% at 0.121,
  OLD won 19.5% at 0.128 - the other face of the same thing.
- Against what was written first (+1 to +3%, not significant, 25% chance of an interesting cell): much stronger. The market is still pricing the last
  minute as if the last price decided it.
- What this is NOT yet: (1) 2.3 days only, and the market learned to price the head start within weeks; (2) a print is someone else's purchase - how much
  was on offer at that price for one more buyer is not known; (3) no check yet against the second-by-second prices; (4) the fee formula is assumed;
  (5) rare full losses: at 0.91 one loss costs ten wins (1 losing window in 68 puts the upper end of the loss rate near 7%, break-even is 8.5%).
- Next, in order: step 2 - the locked-in chance from 1-second prices against these prints (its own section below, written before it is run);
  step 3 - `ct-newrule-late` records both books at 780 - 890 s of every window from 7 Dec 03:45 UTC (records only); the forward rule on those
  real asks is preregistered once step 2 has fixed the chance formula. No pilot straight from this.

## Step 2 (7 Dec 2026, ~13:50 AEST, written before it is run): the locked-in chance from 1-second prices, against the same prints
- Chance, known one second before the purchase (1 s Binance mids up to the bar that opened 2 s before the print's second s):
  S = mean mid over [t0-60, t0). Before second 840: lead = last mid - S. From 840: k seconds of the ending average are known with mean A, r = 60 - k
  remain; lead = (k A + r last mid) / 60 - S. Remaining noise: per-second variance v from the last 300 s of 1 s changes; variance of what is still open
  = v * (seconds to 840 + 20.5) before 840, and v * r (r + 1)(2 r + 1) / 21600 from 840. z = lead / sd, signed for the token bought.
- z is turned into a chance by counting, not by a bell curve: all BTC / ETH windows 1 Jan 2025 - 4 Dec 2026 16:30 UTC (before the first print scored),
  seconds 780, 810, 840, 850, 860, 870, 880, 890, outcome rebuilt by the new rule; 60 equal-count z bins -> share won, made monotone. One map for all
  seconds (shown by second as a check).
- Scored on the new-rule prints of step 1 (actual settlements): BUY prints at 0.50 - 0.99 in seconds [780, 897) where chance >= price + fee + margin,
  margins 0.02 / 0.03 / 0.05; split 780 - 840 and 840 - 897. Per-window mean and t, dollar-weighted return, dollars. Also the prints the rule rejects,
  and chance against actual win share in five chance bands (is the chance honest on real markets).
- CONFIRMED if, in seconds 840 - 897 at margin 0.03: >= 60 windows, per-window mean >= +3% with t >= 2, and the chance bands are within 3 points of the
  actual win share. Then the forward rule on `ct-newrule-late` books is: buy the leading side at the recorded ask when chance >= ask + fee + 0.03.
- Expected, written first: confirmed for 840 - 897 (about +5 to +8% a trade on the accepted prints); before 840 weaker (+1 to +3%).

## RESULT of step 2 (7 Dec 2026, ~13:52 AEST): NOT CONFIRMED - step 1 was mostly a lucky 2.3 days, not a mispriced last minute
Scripts `crypto_newrule_lock_v1.py`, `crypto_newrule_lock_check_v1.py`, `crypto_newrule_lock_check2_v1.py` (the two checks were added after seeing the
first output, to explain it; they read no forward window).
- The chance map is honest on two years: 1,079,344 window-seconds (Jan 2025 - 4 Dec 2026); mean chance against actual by second within 0.6 point
  (840 s: 0.962 / 0.961; 870 s: 0.987 / 0.988). Stable by quarter (chance 0.85 - 0.97 at 840 - 870 s: 92.2% - 94.1% every quarter) and on weekends.
- By the rule written first (seconds 840 - 897, chance >= price + fee + 0.03): 361 prints, 30 windows, per-window mean -3.4% (t -0.3). Needed >= 60
  windows, >= +3%, t >= 2: NOT CONFIRMED. Before 840: +4.0% (t 0.55). Expected ("confirmed, +5 to +8%") was wrong.
- Why step 1 looked so good: buyers paid MORE than the two-year chance, not less (840 - 897 s, the rejected prints: price 0.904 against chance 0.844)
  and still won 94.4%. On all 442 new-rule windows, with no buyer selection, leaders in the chance band 0.8 - 0.9 held 94.5% and 0.9 - 0.97 held 97.3%:
  in those 2.3 days leaders simply held more often than usual. That is ordinary: in two years, 26% of 2.3-day stretches have EVERY such BTC window
  won at second 850 (median stretch 93.8%).
- The long-run picture for the price cell that looked best: states with chance 0.85 - 0.97 at 840 - 870 s win 93.1% over two years (42,545 rows), and
  buyers in those states paid about 0.95 on 4 - 6 Dec. Paying 0.95 + fee for 93% loses about 2 - 3% a trade unless the market knows more than this
  chance. So on the evidence the last minute is priced about right or a little dear, and step 1's +9% is not an edge to trade.
- Kept: `ct-newrule-late` goes on recording real asks at 780 - 890 s (records only). One read once it has 7 days (on or after 14 Dec 11:00 AEST):
  recorded ask against the two-year chance and against actual settlements, every window, no buyer selection. Rule for that read, written now:
  an edge is claimed only if windows with chance >= ask + fee + 0.03 number >= 100 and return >= +3% a trade with t >= 2. Expected: no edge.
- Next option to test (named in the list above, number 2): the real-ask rule on SOL and XRP 15-minute markets from the old pilot's recorded books -
  an independent sample for the one result that survived review today.
