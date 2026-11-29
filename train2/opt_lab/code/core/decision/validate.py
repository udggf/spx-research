"""Handling the answer (SPEC §6): is it usable, and if not, what happens instead.

An answer that is not JSON, breaks the contract, or contradicts itself or the market (strikes that don't form the
structure, a stop above the entry, an invalidation on the winning side, a trigger already through) is not used:
the night carries on as `stand_aside` when flat and `hold` when positions are open, which keeps every open
position's exit plan, and the reason is logged. Whether a usable decision fits the owner's limits is the gate's
call, not this module's.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, time
from decimal import Decimal

from core.clock import at_et
from core.decision import contract, menu
from core.gate import ALL_SHAPES, QUANTITY_FIELDS, ExitPlan, _credit_shape, _width, is_credit

OK, MALFORMED, INCONSISTENT = "ok", "malformed", "inconsistent"


@dataclass(frozen=True)
class Context:
    """What an answer is checked against, as of the moment it is used."""
    now: datetime  # ET
    underlying: str
    price: Decimal | None  # the underlying's bid-ask midpoint; None if there is no usable quote
    position_ids: frozenset[str]
    no_new_entries: time
    flatten: time
    max_waiting: int = 1  # agent.max_waiting_entries: how many waiting entries a plan may leave
    offered: tuple | None = None  # the rule menu's offers (core/decision/menu.py) when the agent picks from it


@dataclass(frozen=True)
class Checked:
    status: str  # ok, malformed or inconsistent
    decision: contract.TradeDecision | None  # None when malformed
    problems: tuple[str, ...]
    violations: tuple[str, ...]  # size fields the agent must never send (SPEC §6)

    @property
    def usable(self) -> bool:
        return self.status == OK


def fallback_action(position_ids: frozenset[str]) -> str:
    """What an unusable answer turns into: no entry, and open positions keep their plan."""
    return "hold" if position_ids else "stand_aside"


def check(text: str, ctx: Context) -> Checked:
    """Never raises: an answer that cannot be read or judged, however it fails (a 400-digit number, nesting deeper
    than Python allows, a value no check expected), is malformed, logged and not used (rule 3; review R15)."""
    try:
        answer = json.loads(text)
    except (ValueError, TypeError, RecursionError) as exc:  # JSONDecodeError, and too many digits, are ValueErrors
        return Checked(MALFORMED, None, (f"not JSON: {_short(exc)}",), ())
    violations: tuple[str, ...] = ()
    try:
        violations = tuple(sorted(QUANTITY_FIELDS & {k.lower() for k in contract.keys_in(answer)}))
        violations = tuple(f"size field {name!r} ignored; code sizes every trade" for name in violations)
        if ctx.offered is not None:  # the rule menu: a pick becomes the setup's own trade, worked out by code
            answer = menu.resolve(answer, ctx.offered, ctx.underlying)
        decision = contract.parse(answer)
        problems = consistency(decision, ctx)
    except contract.Malformed as exc:
        return Checked(MALFORMED, None, tuple(exc.problems), violations)
    except Exception as exc:  # anything else in a model's answer that our checks cannot judge: fail closed
        return Checked(MALFORMED, None, (f"cannot be judged: {_short(exc)}",), violations)
    return Checked(INCONSISTENT if problems else OK, decision, tuple(problems), violations)


def _short(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:200]


def consistency(d: contract.TradeDecision, ctx: Context) -> list[str]:
    problems: list[str] = []
    if d.underlying != ctx.underlying:
        problems.append(f"underlying {d.underlying!r} is not tonight's {ctx.underlying!r}")
    if d.enter is not None:
        problems += _enter(d.enter, ctx)
    if d.plan is not None:
        if len(d.plan) > ctx.max_waiting:
            problems.append(f"plan: {len(d.plan)} waiting entries; your config allows {ctx.max_waiting}"
                            " (agent.max_waiting_entries)")
        for n, e in enumerate(d.plan, 1):
            problems += [p.replace("enter:", f"plan entry {n}:", 1) for p in _enter(e, ctx)]
    if d.exit is not None and d.exit.position_id not in ctx.position_ids:
        problems.append(f"exit: no open position {d.exit.position_id!r}")
    if d.adjust_exit is not None:
        if d.adjust_exit.position_id not in ctx.position_ids:
            problems.append(f"adjust_exit: no open position {d.adjust_exit.position_id!r}")
        plan = d.adjust_exit.exit_plan
        if not 0 <= plan.stop_premium < plan.target_premium:
            problems.append("adjust_exit: the stop must be at least 0 and below the target")
        problems += _time_exit(plan, ctx, "adjust_exit")
    return problems


def _enter(e: contract.Enter, ctx: Context) -> list[str]:
    problems: list[str] = []
    if contract.DIRECTION_FOR[e.structure] != e.direction:
        problems.append(f"enter: a {e.structure} is not a {e.direction} trade")
    if sorted((leg.right, leg.side) for leg in e.legs) != sorted(ALL_SHAPES[e.structure]):
        problems.append(f"enter: the legs do not form a {e.structure}")
        return problems  # the checks below assume the shape
    if len({leg.key for leg in e.legs}) != len(e.legs):
        problems.append("enter: two legs are the same contract")
    if is_credit(e.structure):
        return problems + _credit(e, ctx)
    width = None
    if len(e.legs) == 2:
        buy = next(leg for leg in e.legs if leg.side == "buy")
        sell = next(leg for leg in e.legs if leg.side == "sell")
        width = abs(buy.strike - sell.strike)
        if e.structure == "call_debit_spread" and not buy.strike < sell.strike:
            problems.append("enter: a call debit spread buys the lower strike")
        if e.structure == "put_debit_spread" and not buy.strike > sell.strike:
            problems.append("enter: a put debit spread buys the higher strike")
    if not e.max_entry_price > 0:
        problems.append("enter: the entry price must be above 0")
    if width is not None and not e.max_entry_price < width:
        problems.append(f"enter: the entry price must be below the spread's width {width}")
    plan = e.exit_plan
    if not 0 <= plan.stop_premium < e.max_entry_price:
        problems.append("enter: the stop must be at least 0 and below the entry price")
    if not plan.target_premium > e.max_entry_price:
        problems.append("enter: the target must be above the entry price")
    if width is not None and plan.target_premium > width:
        problems.append(f"enter: the target is above the spread's width {width}")
    problems += _time_exit(plan, ctx, "enter")

    if ctx.price is None:
        problems.append("enter: there is no current underlying price to check the plan against")
        return problems
    reference = ctx.price
    if e.trigger is not None:
        t = e.trigger
        if t.when == "above" and not t.price > ctx.price:
            problems.append(f"enter: trigger above {t.price} is not above the current price {ctx.price}")
        if t.when == "below" and not t.price < ctx.price:
            problems.append(f"enter: trigger below {t.price} is not below the current price {ctx.price}")
        if not at_et(ctx.now.date(), t.until) > ctx.now:
            problems.append("enter: the trigger's time has already passed")
        if t.until > ctx.no_new_entries:
            problems.append("enter: the trigger runs past the no-new-entries time")
        if plan.time_exit <= t.until:
            problems.append("enter: the time exit is not after the trigger's time")
        reference = t.price
    level = plan.invalidation_price
    if level is not None:
        if e.direction == "long" and not level < reference:
            problems.append(f"enter: a long trade's invalidation {level} must be below {reference}")
        if e.direction == "short" and not level > reference:
            problems.append(f"enter: a short trade's invalidation {level} must be above {reference}")
    return problems


def _credit(e: contract.Enter, ctx: Context) -> list[str]:
    """A bench-only credit structure: `max_entry_price` is the least credit accepted; the stop and target are costs
    to buy it back, the target below the credit and the stop above it, not above the widest wing."""
    problems = []
    shape = _credit_shape(e.structure, e.legs, e.max_entry_price)
    if shape:
        problems.append(f"enter: {shape}")
    plan, width = e.exit_plan, _width(e.legs)
    if not 0 <= plan.target_premium < e.max_entry_price:
        problems.append("enter: a credit's target must be at least 0 and below the credit")
    if width is not None and not e.max_entry_price < plan.stop_premium <= width:
        problems.append(f"enter: a credit's stop must be above the credit and not above the widest wing {width}")
    if e.trigger is not None:
        problems.append("enter: a bench-only structure takes no trigger")
    if plan.invalidation_price is not None and e.direction == "neutral":
        problems.append("enter: an iron condor has no single invalidation price")
    return problems + _time_exit(plan, ctx, "enter")


def _time_exit(plan: ExitPlan, ctx: Context, where: str) -> list[str]:
    problems = []
    if not at_et(ctx.now.date(), plan.time_exit) > ctx.now:
        problems.append(f"{where}: the time exit has already passed")
    if plan.time_exit > ctx.flatten:
        problems.append(f"{where}: the time exit is after the flatten time")
    return problems
