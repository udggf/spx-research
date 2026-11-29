# 3-Pillar Crypto Perpetual Futures CTA (Paper-Trading Engine)

Standalone, zero-API-key paper-trading engine for the backtest-verified **3-Pillar Crypto Perp CTA** (`BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `XRPUSDT`, 4-hour bars).

## Strategy Summary
- **Signal (`1/3` equal weight, zero fitted parameters):**
  1. **Donchian Channel Position** (`3d, 7d, 14d, 30d` high-low channels, 6-bar EMA smoothed)
  2. **Volatility-Normalized EWMAC** (`1d/4d, 2d/8d, 4d/16d, 8d/32d` crossovers)
  3. **ATR Keltner Breakout** (`(Close - EMA) / ATR14` across `4d, 12d, 28d`)
- **Risk Engine:** Equal-risk-parity per coin (14d realized vol) + lagged 20d portfolio volatility governor (`target_vol = 25%`, average gross leverage `~0.40x`) + `0.10` rebalance deadband.
- **Data Feed:** Key-free public REST (`Binance USDT-M Futures` primary, `Bybit v5 Linear` automatic fallback). Uses **closed 4H bars only** (zero lookahead).

## Quick Start

From the workspace root:

```powershell
# 1. Dry-run live market snapshot (no files written)
.\.venv\Scripts\python.exe -m crypto_perp_cta.run --dry-run

# 2. Run a single paper-trading cycle (updates crypto_perp_cta/state/)
.\.venv\Scripts\python.exe -m crypto_perp_cta.run --once --equity 2000 --target-vol 0.25

# 3. Check saved paper portfolio status
.\.venv\Scripts\python.exe -m crypto_perp_cta.run --status

# 4. Run continuously (wakes up 15s after every 4H UTC close)
.\.venv\Scripts\python.exe -m crypto_perp_cta.run --daemon --equity 2000 --target-vol 0.25
```

## Saved State & Logs (`crypto_perp_cta/state/`)
- `portfolio_state.json` — current positions, equity, peak equity, max drawdown, cumulative fees & funding.
- `trades.csv` — every deadband-crossing paper rebalance order.
- `equity_curve.csv` — 4-hourly mark-to-market equity, leverage, funding, and drawdown log.

## Running Unit Tests
```powershell
.\.venv\Scripts\python.exe -m pytest crypto_perp_cta/test_cta.py -v
```
