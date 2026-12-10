# Carbon, round 2 (owner paste, 7 Dec 2026): condensed, with the record check

Prompt: round 2 (results of the first seven ideas, costs, do-not-propose list, no description of Trading Model V1) plus the add-on asking for at most 2
intraday ideas on 5-minute or 10-minute bars. Carbon was NOT told about Model V1, so its headline is written without it.

## Carbon's headline (its words, condensed)
- "No persistent, standalone directional edge exists" for a long-only buyer of 0DTE / 1DTE SPY or SPX options at retail cost at 20+ trades a year. Ways out it
  names: selling premium, or futures / shares. Both are outside the owner's rules (no option selling, options only, no margin).
- Status here: an opinion, not a result. Our record holds one family that has paid at real quotes on seen years (weak closes bought and held overnight: Model V1,
  forward records running). The search continues; nothing in this file closes it.

## Idea 1: S&P 500 additions / deletions, forced closing flow in the other 499 stocks
- Rule: the day before a change takes effect, if the float value added minus removed is over +$30B buy a next-day SPY put at 15:45 (funds sell the rest to pay
  for the addition); under -$30B buy a call. Out at 15:59. Claimed 5-6 a year, +6 to +14 bp after a 60% haircut.
- Record check: NOT on file. New mechanism.
- Claim status: evidence marked "measured" by Carbon is ASSERTED for this claim. Beneish & Whaley 1996 and Chen, Noronha & Singal 2004 measure the added /
  deleted stock itself; Greenwood 2005 is the Nikkei 225 reweighting; Chinco & Fos 2021 is about rebalancing cascades, not a 15-35 bp move in the last 15 minutes
  (from memory, not re-read). Details wrong: quarterly changes take effect after the close of the third Friday, not "the Friday before the third Friday".
  Frequency is not counted: a gap over $30B needs an added company of about $45B+, which is mostly a 2023-2025 event.
- Scale check: $30B is about 0.06% of the index's float; with about a quarter held passively the forced selling of the rest is about $7-8B at the close.
- Status: TESTED 7 Dec on shares: NOT FOUND (`PREREG_2026-12-07_carbon-r2-index-change-flow_v1.md`): 13 checkable dates of +$30B in 9 years; SPY rose 9.6 bp into the close instead of falling (t -1.4); the days around look the same.

## Idea 2: one-day drop of more than $40B in the Fed's overnight reverse repo balance (13:15 ET) -> same-day put, 13:20 to 15:50
- Record check: NOT on file.
- Claim status: asserted (Carbon says so). Two problems before any test: (1) the balance has been near zero since late 2025, so the trigger cannot fire going
  forward (Carbon says this itself): a pass would have no forward life; (2) the large one-day drops sit on the first day after a month or quarter end (the
  window-dressing unwind), which is a calendar effect, and calendar effects are on the closed list.
- Status: PARKED, not run (no forward use).

## Intraday idea (5-minute bars): HYG shock against SPY in the fastest tenth of markets
- Rule: 10:05-14:45; SPY's 30-minute range in the top tenth of its last 60 sessions for that time of day; HYG moves 0.20% or more in one 5-minute bar while SPY's
  bar is flat or the other way; trade SPY in HYG's direction from the next bar for 30 or 60 minutes. Claimed 20-25 a year, 53.5-55% right, +18 to +25 cents.
- Record check: nearest is cycle 21 (1 Dec): HYG's last 30 minutes at every 5-minute mark, six periods, three holds: nothing on 2019-23 or 2024-26. A speed gate on
  a failed intraday signal is on the do-not-propose list. This differs as a rare-event version (one large HYG bar against SPY), so it is a close variant, not a repeat.
- Claim status: asserted. The frequency is not counted ("4-sigma bars at a 5% rate" does not add up). Carbon's own expected gain is +8 to +13 cents after cost,
  about +2% of premium a trade: even as hoped it adds about +5% a year at 10% size, far from the goal.
- Status: TESTED 7 Dec on shares: NOT FOUND (`PREREG_2026-12-07_carbon-r2-hyg-shock_v1.md`): 15 trades in 5.45 years (2.8 a year), -154 cents, 47% right; SPY had already moved before the HYG bar.

## Carbon's closing advice
- "If this fails, stop looking for a 5m / 10m long-option rule; trade micro futures." Not taken as a verdict: futures are outside the owner's rules, and the
  owner's standing instruction is that a failed line gets a new 0DTE / 1DTE angle.
