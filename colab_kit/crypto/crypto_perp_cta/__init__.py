"""Standalone 3-Pillar Crypto Perpetual Futures CTA paper-trading engine."""
from .config import CTAConfig
from .signals import compute_latest_targets

__all__ = ["CTAConfig", "compute_latest_targets"]
