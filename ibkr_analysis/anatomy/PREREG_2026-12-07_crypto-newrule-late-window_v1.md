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
