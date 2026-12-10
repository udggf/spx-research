# PREREG 6 Dec 2026: fade the CPI / jobs-report morning move when dealers are long gamma and VIX > 18 (research signal 2, simplified to data held)

Source: Gemini research pasted by the owner (signal 2: fade scheduled-macro overreactions in positive dealer-gamma regimes with VIX > 18; cited to Xiao et al. 2020,
Adams et al. 2026, Brogaard, Han & Won 2026). Overnight grant. Written before any number. Mirror of the release-day FOLLOW test (`PREREG_2026-12-06_release-day-
follow-option_v1.md`, -3.9% a trade), on the same quotes and code (`rdf_train2_v1.one`, reviewed).

## Rule
- Release day X (CPI or NFP, 08:30). Move = SPX level at 09:36 (parity, options expiring X) against the 15:59 level the session before. FADE: if the move is down,
  buy the same-day ATM call; if up, buy the put; at the 09:37-09:39 ask; sell at the 10:06 bid (primary; the research's 30-60 minute hold), 10:36 information.
- PRIMARY group: down moves only (buying the dip), with SqueezeMetrics GEX of the previous session > 0 (dealers long gamma) and VIX previous close > 18.
  Information: all fades; down-move fades without filters; up-move fades.
- Simplifications against the research, stated: no "first 1-minute bar closing above its midpoint" trigger, no 2.5-sigma size threshold (the move is pre-market,
  already in the 09:36 level), taker prices (ask in, bid out), $2.60 a contract. Data: SPXW quotes May 2022 - 19 Nov 2025; GEX `~/mm/in/squeezemetrics_dix_gex.csv`.

## Reading (fixed now)
- PASS: primary mean > 0, without the best 3 > 0, at least 10 trades; a pass is frozen as written and recorded forward. Expected 10-20 primary trades: low power.
- Expected, written first: down-move fades in long-gamma regimes slightly positive at 10:06; the all-fades line near the follow test's mirror. PASS about one in five.

## Amendment 1 (review, before any number)
- GEX and VIX coverage of every previous session is asserted (a missing value would silently drop a row from the primary group). By-year counts exclude missing
  exits. Two extra information lines (down moves with GEX > 0 only; with VIX > 18 only). Planned possibility: fewer than 10 primary trades = FAIL by the rule (low power).

## RESULT (6 Dec 2026, after Amendment 1; `rfg_result_v1.json` on train2): FAIL
- 80 releases (2 half days out), GEX / VIX complete. PRIMARY (down move, GEX > 0, VIX > 18): 15 trades, -9.6% a trade at 10:06 (33% winners, without the best 3 -26%);
  10:36 -2.3%. All fades +0.4% (80); down-move fades -0.8% (33); up-move fades +1.2% (47); GEX > 0 alone -4.3% (26); VIX > 18 alone -2.7% (22).
- Reading: fading the release-day move is as flat as following it was negative: the morning option after a scheduled release has no edge either way at taker
  prices; the gamma / VIX filter does not help. Closed.
