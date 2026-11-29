# 3-Pillar crypto perp CTA: forward paper on train2 (from 21 Nov 2026)

**Status:** running on paper since 21 Nov 2026 14:28 AEST (04:28 UTC). The owner chose train2. Set up by Antigravity
and checked by Claude on 21 Nov. Paper only: no keys, no orders, public Binance data (Bybit as a fallback).

## Where and how it runs
- Folder: `train2:~/crypto_perp_cta_live/` (package copy + `state/`). This is the only copy that trades on paper; the
  copies in `D:\0dte\colab_kit\crypto\crypto_perp_cta\` and the Antigravity worktree have empty `state/` and must not be
  started in daemon or `--once` mode.
- Schedule: crontab, `2 0,4,8,12,16,20 * * *` UTC = 10:02, 14:02, 18:02, 22:02, 02:02, 06:02 AEST, 2 minutes after each
  4-hour bar closes. Each run processes the newest closed bar once (an already-processed bar is skipped).
- Settings: 4 coins (BTC, ETH, SOL, XRP), $2,000 paper equity, 25% target vol, 8 bps fee a side (the backtest used 5 bps,
  so paper is the stricter of the two), 0.10 rebalance deadband.
- Log: `~/crypto_perp_cta_live/cta.log`. State: `state/portfolio_state.json`, `state/trades.csv`, `state/equity_curve.csv`.

## Checking it
```bash
ssh train2 'cd ~/crypto_perp_cta_live && /home/replay/venv/bin/python -m crypto_perp_cta.run --status --state-dir /home/replay/crypto_perp_cta_live/state'
ssh train2 'tail -30 ~/crypto_perp_cta_live/cta.log'
```

## Weekly parity check (added 21 Nov)
- Script: `train2:~/crypto_perp_cta_live/parity_check.py` (source `D:\0dte\colab_kit\crypto\tools\parity_check.py`),
  read-only on the trader's state. Cron `30 0 * * 1` UTC = **Monday 10:30 AEST**.
- Checks every processed bar: (1) no missing, duplicated or late bars; (2) a replay with the package's own code on
  re-fetched Binance bars reproduces the recorded orders, weights and equity; (3) the same targets on a 1,500-bar
  history, as the backtest sees them (measures the live 480-bar window); (4) the trader's funding charge against
  Binance's settled funding events.
- Verdict OK / WARN / FAIL. Reports: `parity/parity_report_<date>.txt`; one line a week in `parity/parity.log`.
- First run 21 Nov 15:30 AEST: OK (1 bar; replay identical; window effect 0.0004). A test on a doctored copy of the
  state gave FAIL, as it should.
- Read it with: `ssh train2 'tail -5 ~/crypto_perp_cta_live/parity/parity.log'`

## What forward paper can and can't show
- **It can show the engine works as the backtest assumes:** every bar processed, positions matching the backtest's
  weights on the same bars, real funding and fees in line with the backtest, no missed or doubled bars.
- **It can't prove the edge within weeks.** At a Sharpe of about 1, a year of results still has a wide range
  (roughly −1 to +3 Sharpe). Weeks of paper are a mechanics check; the money case rests on the 2021-26 backtest, with
  its caveats (settings chosen with those years in view, 4 survivor coins).
- First state at start: short BTC −0.15, ETH −0.11, SOL −0.10 (all three pillars bearish), XRP flat.

## Open owner decisions
- Any real money, leverage or vol target above 25%.
