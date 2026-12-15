# 15-minute exit diagnostic, 15 December 2026 Brisbane

Retrospective hypothesis, already familiar with several results. No live changes or forward judge.
Use only already studied W15 dip-rule filled simulations (imp7_pmd6_rule, imp7oos_zen_rule,
imp7oos_dec11_rule). For separate attribution use settled live newrule and w15 through
the 12:45 Brisbane start on Dec 15 and underlying Binance seconds only. No 12-18 December
15m books, prospective entrants, TWAP-Rev samples or shadow outcomes. No refitting.

At 420 and 540 seconds from window open, include only existing positions (entry signal or
live send plus two seconds at latest). Ahead = side-adjusted log Binance midpoint lead
against prior minute mean log midpoint. Use bars strictly before checkpoint minus 2 seconds.
Classify leads, losses of lead and recoveries with ledger or simulator settlement. For context
count strong leads >=10 bp, and post-entry 7-to-9 fade (positive at 7, smaller at 9).
Mirror the m5_eth_points interaction on Down. At each check use partial aligned 5m bar and
20 completed bars, signed 5m and 15m rises with outer 20% Bollinger, resistance and slowing
or wick or light volume, or failed break alone. No substitute when data missing.

Primary sell at 9 only if leading at 7, lead shrank by 9 and the interaction fired at 7 or
9. Comparisons sell at 7 on leading interaction, at 9 on leading interaction, any fade,
still positive fade, lead lost by 9, unconditional 7 or 9. Use one exit per rule per trade.
Separate positive and negative sale P&L at decision. Report hold outcomes, foregone winners,
conditional gain versus hold, totals, dates and BTC+ETH separately. Charge recorded entry
costs, sell rate .05 BTC / .01 others times b(1-b). At a valid two-sided bid submit at
displayed bid minus 1c, mark at observed bid after 1 second only when still marketable,
otherwise hold. Stress 2 seconds and 1c worse within limit. Also check +250ms where granular.
As-of quotes max 5s old (PMData compact states have no underlying update age).
No bid-size proof in compact feeds so report per share as indicative, never dollar savings.
Require at least 50 marked primary exits, improvement across >=2/3 sources, pooled positive
under stress and a positive 95% lower day-resampled bound to justify a fresh shadow test.
Otherwise retain hold as benchmark. Published historical diagnostics cannot authorize live exits.
