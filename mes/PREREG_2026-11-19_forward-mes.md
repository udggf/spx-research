# Pre-registration: MES NoiseArea forward PAPER record (19 Nov 2026, before any forward day is scored)

Owner, 19 Nov 2026: "Gi" (= go) to "set up the MES paper record". Paper only; no live orders, no broker.

**Rule, frozen.** Antigravity's `mes_research/noise_area_mes.py`, copied unchanged to `D:\0dte\mes\fwd\noise_area_mes.py`
and `train2:~/fwdmes/noise_area_mes.py`, sha256 `c78f046c460b6d879603817fc8932128101c0b4db9cb9da6e28b6e46b4acc007`.
Config 1 only: `StrategyConfig(max_trades_day=1, regime="vix14")` = long only; trade only if the previous trading day's
VIX close >= 14; noise band = anchor x (1 +/- mean over the previous 14 full days of |close(minute)/open(09:30) - 1|),
anchor high = max(today's 09:30 open, previous close); decisions at 10:00, 10:30 ... 15:30 on the completed previous
bar, entry at the next bar's open when the close is above the upper band; exit when a completed bar closes below the
session VWAP, at a 0.5% stop (checked on each bar's low), or at 15:55; at most one trade a day; days with fewer than
300 regular-hours bars are skipped. P&L for one MES ($5 a point): 0.25 point slippage each side + $1.24 fees
(`pnl_1t`); `pnl_2t` (0.5 point a side) beside. Backtest it came from (2016-2023, tuned there, NOT pre-registered):
427 trades, +$4,737, about +$11 a trade, t 2.98; placebo (buy 10:00 on every gated day) -$4,961.

**Data (free).** ES 1-minute bars from Yahoo's chart API for the two nearest quarterly contracts (`ESZ26.CME`,
`ESH27.CME`, ...), bar-start stamps; each day the contract with the larger previous-day regular-hours volume is
used, and the last ~24 days are re-read from that same contract so the previous close is the same contract's.
VIX: CBOE `VIX_History.csv` (the backtest's source). Bars with no price are dropped before the 300-bar check.
Known differences from the backtest: Yahoo bars, not the Hugging Face ES file (no overlapping period to compare);
missing minutes in a Yahoo day can make it a skipped "half day" (counted as a data gap, e.g. 5 Nov 2026 had 101 empty bars).

**Running.** `train2:~/fwdmes/fwdmes.py`, cron Mon-Fri, acts once per day between 16:30 and 17:30 ET, after the close:
it replays the day with the frozen causal code (each decision uses only completed bars, entries at the next bar's
open), which gives the same trades as running it live minute by minute on the same bars. Ledgers: `days.csv` (one row
per trading day: contract, VIX, gate, bars, trade or why not) and `trades.csv`; raw bars kept under `bars/`.

**Scored days.** Trading days from Friday 20 Nov 2026 on. The warm-up days before that (Yahoo history used to fill the
14-day band) are not scored and their trades are not reported.

**Judging, stated now.** Measure: net `pnl_1t` per trade. Frozen backtest rerun 19 Nov: 427 trades (53 a year),
mean +$11.09, SD $76.9, win 45%, exits VWAP 223 / 15:55 172 / stop 32; rescaled to ES 7,417 (returns x today's
price, same costs): mean +$26.3, SD $161 a trade. t 2 at the backtest's effect needs about 150 trades, about 2.8 years. So the checkpoints (28 Nov-5 Dec 2026, then quarterly) are health checks and
description only: data gaps, trade count vs the backtest's rate, win rate, mean gross bps, real Yahoo-bar behaviour.
No rule changes after seeing forward results; a changed rule starts a new record.

**Risk at one MES (stated against USD 2,000).** The 0.5% stop is about 37 ES points = about $185 at ES 7,400, plus
slippage; a gap through the stop inside a minute can cost more. The worst backtest trade was -$116 at 2016-23
prices (-$191 rescaled to today's). Paper only.

Not run: the Hugging Face ES file also covers 2024-01 .. 2025-11-03, unseen by the rule (Antigravity locked it). It
is about 95 trades, expected t about 1.4 at the backtest effect (below the 2.3 run bar), so it is not a pass/fail
test; opening it is the owner's decision.

## Status Update (2026-11-19 ~19:17 AEST, owner approved)
- Holdout `2024-01-01 .. 2025-11-03` run once under `PREREG_2026-11-19_holdout-mes.md`: `117` trades, `-0.6 bp` gross, `38.5%` win, net `-$4.82` / trade (`-$564` total, `t = -0.69`, `maxDD = $1,462`).
- Per owner decision ("Disable fwdmes cron on train2 and keep its files archived"), the `fwdmes` cron entry on `train2` was disabled on `2026-11-19` (`~19:17 AEST`); `~/fwdmes` scripts, bars, and ledgers remain archived intact.
