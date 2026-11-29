"""Conditional entries (owner, 2026-10-29; `docs/ARCHITECTURE.md` §4): the agent's entry waits for the underlying
to trade through its trigger, then code fires it at once, and the gate checks the live quotes at that instant.

One pending entry at a time. A new entry replaces it; `stand_aside`, an unusable answer, the trigger's own time,
the no-new-entries time and any halt cancel it; `hold` keeps it. The trigger reads the underlying's bid-ask
midpoint, the price the agent sees.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from core.clock import at_et
from core.decision.contract import TradeDecision

WAIT, FIRE, EXPIRED = "wait", "fire", "expired"


@dataclass(frozen=True)
class Pending:
    decision: TradeDecision  # an enter decision with a trigger
    agent_call_id: int | None
    set_at: datetime
    source: str  # agent or rule


def status(p: Pending, price: Decimal | None, now: datetime) -> str:
    trigger = p.decision.enter.trigger
    if now >= at_et(now.date(), trigger.until):
        return EXPIRED
    if price is None:
        return WAIT
    if (trigger.when == "above" and price >= trigger.price) or (trigger.when == "below" and price <= trigger.price):
        return FIRE
    return WAIT
