# PREREG 6 Dec 2026: the owner's bigger-chart "no trade" checks on the full read's trades (screen, 2019-2020 only)

Written before any number below is computed. Source: the owner's reasons on Replay Fifteen cases r01-r05 and his stretch rule this morning
(`research/OWNER_READ_2026-12-05_trend-levels-candle-story_v2.md`, addenda of 6 Dec). His reasons were almost all about the 15m / hourly
context, which the coded read uses only as a trend label. This screen asks whether trades that pass his context checks move his way.

## Trades
Arm A of the full read (engine 059c7ca342e2c470, unchanged), c_A = 0.67, 2019-01-01 to 2020-12-31 only (1,200 trades, the set of
`PREREG_2026-12-06_band-profit-exit_v1.md`). 2021 and 2022-2025 are not read. Decision at the close of minute m (side +1 call, -1 put).

## The four checks (all from candles completed by the end of minute m; Bollinger 20, 2 on closes; bands may cross days, completed candles only)
- V1 band holds in trend (owner r04): veto a put when the 5m trend label is up (t5 = +1) and, within the last 3 one-minute bars, a bar's low
  reached the 1m lower band while that bar closed at or above it, and a later bar up to m closed at or above the 1m mid band. Mirror for a call
  (t5 = -1, upper band, close at or below the mid band).
- V2 unclear trend at a 15m extreme (owner r04): veto when the 15m trend label is 0 and the last completed 15m close is beyond 0.8 of the way
  to an outer 15m band (z15 = (close - mid) / (2 sd) with |z15| >= 0.8).
- V3 the 15m mid band (owner r01, r05): veto a call when the last completed 15m close is below the 15m mid band; veto a put when it is above.
- V4 stretch (owner, 6 Dec morning; as amendment 1 of the 1-second screen): veto when side x z >= 1 on any of 5m, 15m, 60m.
- KEPT = trades that no check vetoes.

## Outcomes
SPY move in the trade's direction from the entry open to the open 5 and 15 minutes later (fixed holds, bp), and the trade's own exit result.

## Reading (decided now)
- Primary: KEPT trades' 15-minute fixed move above 0 with a day-clustered 2.5% bound above 0, above 0 in 2019 and in 2020, and KEPT minus
  VETOED (per-day paired where both exist) above 0 with a bound above 0.
- Shown: each check alone (kept / vetoed, counts), 5-minute move, own-exit result, own exit with the band take-profit (XB), calls vs puts,
  the share of trades kept.
- Count first: fewer than 150 KEPT trades means the screen cannot see 2-3 bp; say so.
- A pass leads to a written plan for forward days; never to 2022-2025. A screen on years used to set the cut-off can reject, not confirm.
- Expected, written first: KEPT a little above VETOED (V3 does most of the work), KEPT near +0.5 bp, not significant; fail about 3 in 4.

## Amendment 1 (before the run; Qwen audit)
- Qwen's point 1 is not adopted: V4 uses the 1-minute close against each timeframe's band, which is the definition this prereg cites (amendment 1
  of the 1-second screen: "1m close ... minus that timeframe's Bollinger mid"); here the 1m close of the decision minute m. Kept as written.
- Qwen's point 2 adopted: the trade file is also checked to start on or after 2019-01-01.

## Result (6 Dec 2026 ~13:00 AEST; `fr_veto_v1.py`, `fr_out/veto_2019_2020.json`; Qwen FIX FIRST -> fixed / not adopted, Kimi RUN): FAIL
1,200 trades; 294 kept (24.5%), 906 vetoed by at least one check. Move in the trade's direction (bp; day-clustered 2.5% bound; 2019 / 2020):
- 15-minute fixed hold: ALL -1.66; KEPT -0.47 (-2.80; +0.40 / -1.44); VETOED -2.05. KEPT minus VETOED per day: +1.88 (bound -1.41, 163 days).
- 5-minute: KEPT +0.21 (-0.99). Own exit: KEPT -0.87. Own exit with the band take-profit: KEPT -0.38.
- Alone: V1 vetoed 0 trades (the full read's puts never came off a held lower band in a 5m uptrend under this definition); V2 120 (kept
  -1.67 / vetoed -1.65); V3 623 (kept -1.37 / vetoed -1.93); V4 369 (kept -1.72 / vetoed -1.54).
- Kept puts +0.36, kept calls -1.32 at 15 minutes.
Reading: the checks remove worse trades on average (kept beat vetoed by about 1.9 bp), but what is left still does not move the trade's way
and the difference is not shown. Fails every primary condition.
