# Extract: Toby Crabel, Day Trading with Short Term Price Patterns and Opening Range Breakout (owner's PDF, scanned; Downloads)
Extracted 26 Nov 2026 by a reader agent from page images (printed page numbers). Rules in our own words.

## Caveats for every number
- S&P futures 1982-88 (day session ~09:30-16:15). "Points" in the book = 0.01 index points: 0.80 / 1.60 = 0.80 / 1.60 index points
  (~0.3% / ~0.6% of price then). $ = per contract at $500 a point.
- Book tests: stop entry at open +- X, exit at the same day's close, no stops / costs, both sides counted. **Buy or sell for each row was
  chosen after the fact (in-sample direction)**: an honest test fixes the direction in advance. 1987 crash inside the sample.
- No day-of-week study in the book.

## Setups and the book's S&P numbers (claims, 1982-88)
| ID | Setup (pages) | Rule | Book's S&P result |
|---|---|---|---|
| CR-A1 | ORB with stretch (1-2, 6) | stretch = 10-day mean of min(H-O, O-L); buy stop O + stretch, sell stop O - stretch; first fill is the trade, other side its stop; best fills in the first 10 min; break-even stop within 1 h; exit at close (hold 2-3 days only with a large profit) | none for stretch version |
| CR-A2 | ORB preference (1-2) | only the bias-side stop (trend / gap direction / after upthrust-spring) | none |
| CR-A3 | Early entry Type 1 / 2 (9-14) | first 5-min bar range above its 10-day norm, open at one end and close at the other, second bar same thrust (Type 2: largest first-5-min range in 20 days); failure = a counter 5-min bar wider than bar 1 | claims only (~10% of days clean) |
| CR-A4 | Open outside yesterday's range, back inside by 2 ticks (9) | enter back-inside direction, exit at close | 67% close beyond the re-entry (market not stated) |
| CR-A5 | Move off the open tables (15-20, 116) | first touch of open +- X; % closing beyond the open: 0.80 -> 76 / 73; 1.60 -> 88 / 84; 3.00 -> 93 / 91 | after +-2.00, 90% / 88% closed beyond the open -> enter on a pullback toward the open in the move's direction, exit close |
| CR-A6 | Volume-spike counter-move (16-19) | counter-move bar with volume above the highest of the prior 7-10 bars, held 10-15 min -> enter with the initial move | none |
| CR-B1 | 5-day open-to-close patterns (51-52, 68) | signs of closes d-4..d-1 + today's open vs close; trade open -> close | best: ----- buy 70% (10 tr), -+--+ sell 70% (44), ++++- buy 66% (53) |
| CR-B3 | Close-to-open patterns (55-57) | signs of last 4 closes -> next open direction | ---- -> up 72%, -+-- -> up 66%, ++++ -> down 64% (counts not given) |
| CR-B4 | Range expansion (67, 69, 72) | after an up RE / RE4 day with a higher open, sell open -> close (59% / 61%); RE days mark ends more than continuations | |
| CR-B5/B6 | 2- and 3-day pattern + ORB +-0.80 (97-102) | e.g. +-+ then buy at open + 0.80: 62% (121) | |
| CR-C1 | Contraction / expansion + ORB (105-161) | day after NR4 / NR7 / ID / ID-NR4 / doji / 2-bar NR / 3-bar NR: follow the break; after WS4 / WS7: fade | open +1.60 buy: control 58%, NR4 62, NR7 67, ID/NR4 66, doji+NR4 65, 2-bar NR 75 (28 tr), 3-bar NR 74 (38); open -1.60 sell: control 49, NR4 61, doji+NR4 67, 3-bar NR 67; WS4 / WS7 below control (all markets: contractions beat control in 30 of 32 tests) |
| CR-C2 | NR7 counter-move entry (161) | enter on a 1/3 retracement after the first move off the open | "improved dramatically", no numbers |
| CR-C3 | Doji (abs(O-C) <= 0.50) + yesterday's range < 2.00 (131-135) | open -1.60 sell 67% (57), -1.00 sell 64% (100), +1.00 buy 63% (88) | |
| CR-C4 | Inside-day patterns (115-122) | P1: ID, then buy a higher open / sell a lower open, exit close: 68%; P2: ID close-up + higher open (or mirror): 74% (44 tr); P3/P4 tiny samples | control: fading the opening direction wins 56% |
| CR-C5/C6 | 2-bar / 3-bar NR (smallest 2- or 3-day range in 20 days) with 1-, 2-, 5-day exits (163-186) | ORB +1.60: same day 75% / 74%, 1 day 61% / 66%, 5 days 61% / 55% | hold only if in profit at the first close |
| CR-D1 | Gaps + ORB (243-248) | bigger S&P gaps continue; ORB against a big gap only in the first 5-7 min and must profit within 30 min | gap up >= 0.60: buy +1.60 67% (103) |
| CR-D2 | Yesterday's open / close thirds (235, 238) | O1/C1 (opened and closed in the bottom third) -> buy open +0.80: 74% (31) | |
| CR-D3 | Upthrust / spring (261-267) | upthrust: trade above a pivot top, close below the 2 prior closes, below the pivot, below its open and mid-range, range > prior; sell at close, exit 3 days | S&P: SELLING upthrusts lost; BUYING them won 73% (bull market) |
| CR-D4 | Bear hook / bull hook (271-279) | bear hook: open below prior low, close above prior close, narrower range -> downside ORB | tiny samples (5-20 trades) |
| CR-E1 | Daily bias framework (191-220) | 5 of 6 pattern tests agree + Gann 1-day swing trend -> buy open / buy a break / sell a rally / sell open | S&P tables not given |
Untested glossary patterns: gap reversal, 4DCR, 3DCR, 3DHR, springboard, terminal upthrust / shakeout.

## For our SPY test
Convert 0.80 / 1.60 to ~0.3% / ~0.6% or to a fraction of the stretch; fix direction in advance (the stable message: after contraction follow
the breakout, after expansion fade); our earlier Layer 4 Crabel tests (ORB, NR, upthrust / spring) used parts of this and failed; the full
book adds the stretch, early entry, move-off-open, doji, multi-day NR exits and the gap rules.
