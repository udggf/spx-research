"""Size and price an entry (SPEC §6: code sizes every trade; the agent never does).

Quantity is the most whole contracts whose worst case, the whole debit, fits the owner's max loss per trade. The
limit is the cheapest of the far side (the price that fills now), the mid plus the owner's allowance, and the
agent's ceiling, rounded down to the contract's tick so it never exceeds any of them.

A bench-only credit structure turns this round (core/gate.py): its worst case is the widest wing less the credit,
and its limit is the largest of the far-side credit, the mid credit less the allowance and the decision's floor,
rounded up to the tick so it is never below any of them.
"""
from __future__ import annotations

from decimal import ROUND_DOWN, ROUND_FLOOR, ROUND_UP, Decimal
from typing import Iterable

from core.gate import Leg
from core.market import Market


def quantity(max_loss: Decimal, price: Decimal, multiplier: int) -> int:
    """Whole contracts whose debit (or, for a credit structure, `gate.risk_per_share`) fits max_loss; 0 when not
    even one does."""
    if not price > 0 or not multiplier >= 1:
        return 0
    return int((max_loss / (price * multiplier)).to_integral_value(rounding=ROUND_FLOOR))


def round_down(price: Decimal, tick: Decimal) -> Decimal:
    return ((price / tick).to_integral_value(rounding=ROUND_DOWN) * tick).quantize(tick)


def round_up(price: Decimal, tick: Decimal) -> Decimal:
    return ((price / tick).to_integral_value(rounding=ROUND_UP) * tick).quantize(tick)


def entry_limit(legs: Iterable[Leg], market: Market, max_entry_price: Decimal,
                max_entry_above_mid: Decimal, credit: bool = False,
                walk_fraction: Decimal | None = None) -> tuple[Decimal | None, str]:
    """(limit, "") or (None, why there is no price). With `credit`, the limit is the least credit accepted, and
    `max_entry_price` is the decision's floor. With `walk_fraction` (the price walk, a debit only), the limit is that
    share of the way from the mid to the far side instead of the mid plus the allowance."""
    legs = tuple(legs)
    if market.min_tick is None or not market.min_tick > 0:
        return None, "today's options have no single minimum tick"
    far, mid = market.cost_to_open(legs), market.mid_value(legs)
    if far is None or mid is None:
        return None, "a leg has no usable quote"
    if credit:
        limit = round_up(max(-far, -mid - max_entry_above_mid, max_entry_price), market.min_tick)
        if not limit > 0:
            return None, f"the limit {limit} is not a credit"
        return limit, ""
    step = mid + max_entry_above_mid if walk_fraction is None else mid + walk_fraction * (far - mid)
    limit = round_down(min(far, step, max_entry_price), market.min_tick)
    if not limit > 0:
        return None, f"the limit {limit} is not a debit"
    return limit, ""
