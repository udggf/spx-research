# PREREG: stake by the size of each trade's edge (8 Dec 2026, ~12:20 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** "Go all approved just continue".

## Known before the test
- 574 live-rule trades at the published fee: flat +91.6, Sharpe 13.7, worst day -12.9, drop 17.7, weeks [25.1, 48.2, 18.2].
- Seen already (edge-floor look, fee 0.07): trades with edge >= 0.05 earned +21.5% a trade (163), 0.04 - 0.05 about +4%, 0.03 - 0.04 about +13%
  (from +13.3% on all and +12.9% at >= 0.04). So W2's buckets are informed by that look; W1 and W3 use the edge as a number, not buckets.
- Edge = the larger of the clearing models' (side chance - ask - 0.07 ask (1 - ask)), as the live rule.

## Rules (stakes rescaled to an average of 1)
- W1: stake proportional to the edge, kept between 0.5 and 2 times the average edge.
- W2: stake 0.5 if edge < 0.04, 1.0 if 0.04 - 0.05, 1.5 if >= 0.05.
- W3: stake proportional to edge / (chance x (1 - chance)) (the mean-variance weight), kept 0.5 - 2 times its average.

## Reading and bar
- Total at equal average stake, Sharpe, worst day, drop, weeks. WORTH THE FORWARD READ only if: Sharpe at least 1.0 above flat's; total at least 90%
  of flat's; better than flat in two of three weeks. Best by Sharpe goes to the 14 Dec forward read; nothing in the pilot changes without the owner.

## Expected, written first
- The models are over-confident at the top (5-minute check showed it; 15-minute calibration not re-read here), so edge is a noisy guide.
  Chance one qualifies ~25%.
