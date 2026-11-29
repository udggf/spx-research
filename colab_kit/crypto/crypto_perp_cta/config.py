"""Configuration for the 3-Pillar Crypto Perpetual Futures CTA engine."""
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class CTAConfig:
    symbols: Tuple[str, ...] = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
    interval: str = "4h"
    warmup_bars: int = 480  # 80 days of 4H bars (covers 360-bar z-score & 180-bar Donchian)

    # Pillar A: Donchian Channel Position (3d, 7d, 14d, 30d on 4H bars)
    donchian_windows: Tuple[int, ...] = (18, 42, 84, 180)
    donchian_smooth: int = 6

    # Pillar B: Volatility-Normalized EWMAC (1d/4d, 2d/8d, 4d/16d, 8d/32d)
    ewmac_pairs: Tuple[Tuple[int, int], ...] = ((6, 24), (12, 48), (24, 96), (48, 192))

    # Pillar D: ATR Keltner Breakout (4d, 12d, 28d)
    atr_spans: Tuple[int, ...] = (24, 72, 168)
    atr_window: int = 84

    # Risk & Vol-Targeting
    rv_window: int = 84            # 14d lagged realized 4H vol per coin
    port_rv_window: int = 120      # 20d lagged portfolio realized vol governor
    min_ann_vol: float = 0.15      # Vol floor so leverage never spikes in dead markets
    target_vol: float = 0.25       # Annualized target portfolio volatility (0.25 or 0.35)
    diversification_div: float = 2.2
    gov_min: float = 0.40
    gov_max: float = 1.50
    max_coin_leverage: float = 1.50

    # Execution & Paper-Trading Costs
    deadband: float = 0.10         # Rebalance coin only if |target_w - current_w| >= 0.10
    fee_bps: float = 8.0           # Conservative taker fee (one-way) in bps
    min_order_usd: float = 10.0    # Exchange minimum notional per order
    initial_equity_usd: float = 2000.0
    state_dir: str = "state"
