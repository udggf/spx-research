"""Exits the engine fires without asking the agent again (SPEC §6): the underlying through a position's
invalidation price, or its time exit reached. The stop and target are broker-held (the bracket), not watched here.
The invalidation is read on the underlying's bid-ask midpoint, the same price the agent sees.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time
from decimal import Decimal
from typing import Iterable

from core.clock import at_et
from core.gate import ExitPlan


@dataclass(frozen=True)
class Watched:
    position_id: str
    direction: str  # "long" profits as the underlying rises, "short" as it falls
    exit_plan: ExitPlan


def due(positions: Iterable[Watched], price: Decimal | None, now: datetime) -> list[tuple[str, str]]:
    """(position_id, reason) for every position whose exit has come. With no price, only time exits fire."""
    out = []
    for p in positions:
        plan = p.exit_plan
        if now >= at_et(now.date(), plan.time_exit):
            out.append((p.position_id, f"time exit {plan.time_exit:%H:%M}"))
            continue
        if through_invalidation(p.direction, plan, price):
            out.append((p.position_id, f"invalidation: underlying {price} through {plan.invalidation_price}"))
    return out


def through_invalidation(direction: str, plan: ExitPlan, price: Decimal | None) -> bool:
    """The underlying is at or past the plan's invalidation: a held position closes; a pending entry is dropped."""
    level = plan.invalidation_price
    if level is None or price is None:
        return False
    return (direction == "long" and price <= level) or (direction == "short" and price >= level)


def minutes_until(now: datetime, when: time) -> float:
    return (at_et(now.date(), when) - now).total_seconds() / 60
