"""Black-Scholes for SPY's same-day options (owner, 3 November 2026: "a factor comparison on if greeks are included,
IV ... can this be computed"): a price from a volatility, the implied volatility from a price, and the Greeks.

Same-day options live for hours, so the interest rate and SPY's dividend are left out: over a few hours they move a
price by less than a cent. Time is calendar time to the session's close, the usual convention for an annualized
implied volatility. European formulas: SPY's options are American, which for calls without a dividend in the window,
and for the hours a same-day put lives, makes no practical difference. Pure; floats.
"""
from __future__ import annotations

import math

SECONDS_PER_YEAR = 365.25 * 24 * 3600


def _cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def years_to(seconds: float) -> float:
    return max(seconds, 0.0) / SECONDS_PER_YEAR


def price(right: str, spot: float, strike: float, years: float, vol: float) -> float:
    """The option's value per share."""
    if years <= 0 or vol <= 0:
        return max(0.0, spot - strike) if right == "C" else max(0.0, strike - spot)
    sd = vol * math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * sd * sd) / sd
    call = spot * _cdf(d1) - strike * _cdf(d1 - sd)
    return call if right == "C" else call - spot + strike  # put-call parity without interest


def implied_vol(right: str, spot: float, strike: float, years: float, premium: float) -> float | None:
    """The volatility that prices the option at `premium`; None when no volatility can (at or below its intrinsic
    value, above its bound, or no time left)."""
    intrinsic = max(0.0, spot - strike) if right == "C" else max(0.0, strike - spot)
    bound = spot if right == "C" else strike
    if years <= 0 or not intrinsic < premium < bound:
        return None
    low, high = 1e-4, 10.0
    if price(right, spot, strike, years, high) < premium:
        return None
    for _ in range(100):  # bisection: slow but sure, and the price rises with the volatility
        mid = (low + high) / 2
        if price(right, spot, strike, years, mid) < premium:
            low = mid
        else:
            high = mid
        if high - low < 1e-7:
            break
    return (low + high) / 2


def greeks(right: str, spot: float, strike: float, years: float, vol: float) -> dict[str, float]:
    """delta (per 1 USD of SPY), gamma (delta's change per 1 USD), theta (USD a minute, time passing), vega (USD per
    one point of volatility, 0.01)."""
    if years <= 0 or vol <= 0:
        itm = (spot > strike) if right == "C" else (spot < strike)
        return {"delta": (1.0 if itm else 0.0) * (1 if right == "C" else -1), "gamma": 0.0, "theta": 0.0, "vega": 0.0}
    sd = vol * math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * sd * sd) / sd
    delta = _cdf(d1) if right == "C" else _cdf(d1) - 1.0
    gamma = _pdf(d1) / (spot * sd)
    theta_year = -spot * _pdf(d1) * vol / (2.0 * math.sqrt(years))
    return {"delta": delta, "gamma": gamma, "theta": theta_year / (365.25 * 24 * 60),
            "vega": spot * _pdf(d1) * math.sqrt(years) / 100.0}
