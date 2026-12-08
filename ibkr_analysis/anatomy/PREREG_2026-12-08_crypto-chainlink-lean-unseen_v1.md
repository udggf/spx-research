# PREREG: the Chainlink lean on trades it has not been seen on (1 - 4 Dec), and a stake rule (8 Dec 2026, ~14:30 AEST, Claude) - written before any 1 - 4 Dec Chainlink price is joined

**Owner, 8 Dec:** "Ok live chainlink"; "Dont we have one" - yes: the AG-1 PolyBolt recorder on train2 has written Chainlink seconds since
1 Dec 12:05 UTC (`~/ctouch/ag1_forward/raw/ticks/`), with its own read-only credentials.

## Known before the test (16 - 30 Nov, `PREREG_2026-12-08_crypto-loss-id-chainlink-gap_v1.md`)
- Signed, demeaned Chainlink - Binance gap at the decision: against us > 2 bp: 39 trades, won 51%, +1.6%; within 2 bp: 168, 65%, +27.0%; our way
  > 2 bp: 41, 73%, +40.7%. AUC 0.561. This rule is shaped by that look, so it is judged only on trades not in that look.

## Data
- The live-rule trades of 1 Dec 12:05 UTC - 4 Dec (end of the backtest set), at the published fee; Chainlink `px` at 5 s before the open from the
  AG-1 ticks; gap as before (demeaned by the coin's previous-24-hour median at decision times, at least 40 of them; signed by side).
- Then the new-rule forward rows (7 Dec on) at the 14 Dec read, same rule, same bar.

## Rule (fixed now)
- S: stake 1.5 when Chainlink leans our way by more than 2 bp, 0.5 when it leans against us by more than 2 bp, else 1; rescaled to an average of 1.

## Reading and bar
- The three groups (against / within / our way): trades, won, mean a trade. HOLDS on this slice only if: our-way mean > against mean, AND S's total at
  equal average stake > flat's. With about 100 trades this is indicative; the 14 Dec forward read (with the same rule) is the judge, and nothing
  changes in the pilot without the owner and a live Chainlink feed on the VPS.

## Expected, written first
- If the lean is real it shows in order again; chance it HOLDS here ~50%.
