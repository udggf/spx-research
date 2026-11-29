"""Unit tests for the 3-Pillar Crypto Perp CTA engine."""
import tempfile
import numpy as np
import pandas as pd

from crypto_perp_cta.config import CTAConfig
from crypto_perp_cta.signals import compute_latest_targets
from crypto_perp_cta.paper_engine import PaperPortfolio


def _make_synthetic_bars(n: int = 450, drift: float = 0.001, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ts = np.arange(1700000000, 1700000000 + n * 14400, 14400)
    rets = drift + rng.normal(0.0, 0.015, size=n)
    close = 100.0 * np.exp(np.cumsum(rets))
    open_ = np.concatenate([[100.0], close[:-1]])
    high = np.maximum(open_, close) * (1.0 + rng.uniform(0.0, 0.005, size=n))
    low = np.minimum(open_, close) * (1.0 - rng.uniform(0.0, 0.005, size=n))
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close}, index=ts)


def test_signals_bounds_and_direction():
    cfg = CTAConfig()
    bars = {
        "BTCUSDT": _make_synthetic_bars(drift=+0.002, seed=1),
        "ETHUSDT": _make_synthetic_bars(drift=+0.002, seed=2),
        "SOLUSDT": _make_synthetic_bars(drift=-0.002, seed=3),
        "XRPUSDT": _make_synthetic_bars(drift=-0.002, seed=4),
    }
    ts, targets = compute_latest_targets(bars, cfg)
    assert ts == int(bars["BTCUSDT"].index[-1])
    assert targets["BTCUSDT"]["combined_signal"] > 0.2
    assert targets["SOLUSDT"]["combined_signal"] < -0.2
    for sym, t in targets.items():
        assert -1.0 <= t["combined_signal"] <= 1.0
        assert -cfg.max_coin_leverage <= t["target_weight"] <= cfg.max_coin_leverage
        assert np.isfinite(t["target_weight"])


def test_paper_engine_deadband_and_accounting():
    cfg = CTAConfig(initial_equity_usd=2000.0, deadband=0.10, fee_bps=8.0)
    with tempfile.TemporaryDirectory() as tmp:
        port = PaperPortfolio(cfg, tmp)
        targets = {
            "BTCUSDT": {"close": 50000.0, "combined_signal": 0.8, "target_weight": 0.25},
            "ETHUSDT": {"close": 3000.0, "combined_signal": 0.0, "target_weight": 0.05},  # < deadband!
            "SOLUSDT": {"close": 100.0, "combined_signal": -0.8, "target_weight": -0.20},
            "XRPUSDT": {"close": 1.0, "combined_signal": 0.0, "target_weight": 0.0},
        }
        res1 = port.step(1700000000, targets, {s: 0.0001 for s in cfg.symbols}, source="test")
        assert not res1["skipped"]
        # BTC (+0.25) and SOL (-0.20) cross 0.10 deadband; ETH (+0.05) stays 0
        syms_traded = {o["symbol"] for o in res1["orders"]}
        assert syms_traded == {"BTCUSDT", "SOLUSDT"}
        assert port.state["equity_usd"] < 2000.0  # fees deducted

        # Duplicate bar must be skipped
        res_dup = port.step(1700000000, targets, {s: 0.0001 for s in cfg.symbols}, source="test")
        assert res_dup["skipped"]

        # Next bar: BTC rises +10%, SOL falls -10% -> both positions profit!
        targets2 = {
            "BTCUSDT": {"close": 55000.0, "combined_signal": 0.8, "target_weight": 0.25},
            "ETHUSDT": {"close": 3000.0, "combined_signal": 0.0, "target_weight": 0.05},
            "SOLUSDT": {"close": 90.0, "combined_signal": -0.8, "target_weight": -0.20},
            "XRPUSDT": {"close": 1.0, "combined_signal": 0.0, "target_weight": 0.0},
        }
        res2 = port.step(1700014400, targets2, {s: 0.0001 for s in cfg.symbols}, source="test")
        assert res2["mtm_pnl_usd"] > 80.0
        assert port.state["equity_usd"] > 2080.0
