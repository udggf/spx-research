# RESULT 2026-12-12 (~05:35 UTC) - why the losing live w15 trades were entered (owner): model vs market at the decision and after, per trade

Source: the bot's own logs (decisions + per-second rows), official margins from Gamma. Program `crypto_w15/w15_why_entered_v1.py`. Read-only.
At entry, losers and winners look the same: an ask dip and the model 3.3-5.8c above ask + fee (losers +3.4 to +5.5c; winners +3.3 to +5.8c).
5 of the 6 losses were still AHEAD with 5 minutes left (model 0.70-0.87, market 0.64-0.83 at s 600) and turned in the last 5 minutes by 0.9-8.0 bp:
XRP 12:45 (0.79/0.72 at s600), ETH 13:15 (0.76/0.67), XRP 13:15 (0.87/0.83), BTC 13:15 (0.70/0.64), BTC 14:15 (0.74/0.65). ETH 13:45 was wrong throughout (model 0.59 -> 0.18).
Expected losses from the s600 model chances over the 14 filled trades: ~3.4; observed 6 (~1.9 sd before correlation; 3 of the 6 are one window, 13:15, same direction).
Reading: not an entry-rule or data fault; today's last five minutes reversed well-ahead positions about twice as often as priced, partly one correlated move.
Next testable question (not yet run): do sides priced 0.65-0.85 at s 600 win less than their price on the recordings (12 Dec tonight + 11 Dec)?
