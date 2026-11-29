"""The decision contract (SPEC §6): the one JSON object the agent, or the rule baseline, answers with each interval.

`parse` turns an answer into a `TradeDecision` or raises `Malformed` listing every problem. It checks shape and
types only; whether the decision makes sense against the market and the book is `validate.py`'s job, and whether
it fits the owner's limits is the gate's. Only the block matching `action` may be filled. A quantity field is never
an error here: it is recorded, every key of the answer is kept in `keys`, and the gate rejects the entry
(`no_agent_quantity`), as SPEC §6 requires.

Conditional entries (owner, 2026-10-29): an `enter` block may carry a `trigger`, "enter if SPY trades above X
before HH:MM"; code then watches every quote and fires the entry the moment X trades (`core/pending.py`).

Plans (owner, 2 November 2026: the plan-ahead design): the `plan` action carries up to two such waiting entries, one
that fires above a level and one that fires below a lower one; when one fires, code cancels the other first. An
answer written before plans existed has no `plan` key; it reads as null.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import time
from decimal import Decimal
from typing import Any

from core.gate import ALL_SHAPES, SHAPES, ExitPlan, Leg

ACTIONS = ("enter", "exit", "adjust_exit", "hold", "stand_aside", "plan")
BLOCKS = ("enter", "exit", "adjust_exit", "plan")
MAX_PLAN_ENTRIES = 2  # the plan-ahead design's ceiling; the owner's config may allow fewer (agent.max_waiting_entries)
DIRECTION_FOR = {"long_call": "long", "call_debit_spread": "long", "long_put": "short", "put_debit_spread": "short",
                 # bench only (core/gate.py): a rule on the bench may decide these; the agent's schema never offers them
                 "put_credit_spread": "long", "call_credit_spread": "short", "iron_condor": "neutral"}
EXIT_REASONS = ("invalidation", "thesis_done", "other")
TRIGGER_WHEN = ("above", "below")
VIEWS = ("agree", "disagree", "neutral")


class Malformed(ValueError):
    """The answer does not follow the contract. Each line of the message is one problem."""

    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class Trigger:
    when: str  # "above" or "below"
    price: Decimal  # the underlying's price, as its bid-ask midpoint
    until: time  # ET; the trigger lapses at this time


@dataclass(frozen=True)
class Enter:
    direction: str
    structure: str
    legs: tuple[Leg, ...]
    max_entry_price: Decimal  # per share
    exit_plan: ExitPlan
    trigger: Trigger | None
    size_view: Decimal | None = None  # the AI's share of code's allowed size, 0 to 1; it can only lower the size


@dataclass(frozen=True)
class Exit:
    position_id: str
    reason: str


@dataclass(frozen=True)
class AdjustExit:
    position_id: str
    exit_plan: ExitPlan


@dataclass(frozen=True)
class TradeDecision:
    action: str
    underlying: str
    enter: Enter | None
    exit: Exit | None
    adjust_exit: AdjustExit | None
    confidence: float
    drivers: tuple[tuple[str, str], ...]  # (name, view)
    rationale: str
    keys: frozenset[str]  # every key anywhere in the answer, for the gate's quantity check
    plan: tuple[Enter, ...] | None = None  # the `plan` action's waiting entries, each with a trigger


_PLAN = {
    "type": "object",
    "properties": {
        "stop_premium": {"type": "number", "description": "exit if the position's value falls to this, per share; "
                                                          "above 0 (a broker-held stop on every position)"},
        "target_premium": {"type": "number", "description": "exit if the position's value rises to this, per share"},
        "invalidation_price": {"anyOf": [{"type": "number"}, {"type": "null"}],
                               "description": "the underlying's price that ends the thesis, or null for none"},
        "time_exit": {"type": "string", "description": "24-hour ET, HH:MM"},
    },
    "required": ["stop_premium", "target_premium", "invalidation_price", "time_exit"],
    "additionalProperties": False,
}

# Sent to the model as its output format, so a capable model answers in exactly this shape. Number ranges and
# time formats are not expressible in the API's schema subset; `parse` and `validate.py` check them.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": list(ACTIONS)},
        "underlying": {"type": "string"},
        "enter": {"anyOf": [{"type": "null"}, _ENTER := {
            "type": "object",
            "properties": {
                "direction": {"type": "string", "enum": ["long", "short"]},
                "structure": {"type": "string", "enum": list(SHAPES)},
                "legs": {"type": "array", "items": {
                    "type": "object",
                    "properties": {
                        "right": {"type": "string", "enum": ["C", "P"]},
                        "strike": {"type": "number"},
                        "side": {"type": "string", "enum": ["buy", "sell"]},
                    },
                    "required": ["right", "strike", "side"],
                    "additionalProperties": False,
                }},
                "max_entry_price": {"type": "number", "description": "the most to pay, per share"},
                "size_view": {"anyOf": [{"type": "number"}, {"type": "null"}],
                              "description": "optional: the share of the allowed size to use, 0 to 1 (1 = all of "
                                             "it); code sizes the trade and rounds down, so this can only lower it; "
                                             "null for the full allowed size"},
                "exit_plan": _PLAN,
                "trigger": {"anyOf": [{"type": "null"}, {
                    "type": "object",
                    "properties": {
                        "when": {"type": "string", "enum": list(TRIGGER_WHEN)},
                        "price": {"type": "number", "description": "the underlying's price"},
                        "until": {"type": "string", "description": "24-hour ET, HH:MM"},
                    },
                    "required": ["when", "price", "until"],
                    "additionalProperties": False,
                }]},
            },
            "required": ["direction", "structure", "legs", "max_entry_price", "size_view", "exit_plan", "trigger"],
            "additionalProperties": False,
        }]},
        "exit": {"anyOf": [{"type": "null"}, {
            "type": "object",
            "properties": {
                "position_id": {"type": "string"},
                "reason": {"type": "string", "enum": list(EXIT_REASONS)},
            },
            "required": ["position_id", "reason"],
            "additionalProperties": False,
        }]},
        "adjust_exit": {"anyOf": [{"type": "null"}, {
            "type": "object",
            "properties": {"position_id": {"type": "string"}, "exit_plan": _PLAN},
            "required": ["position_id", "exit_plan"],
            "additionalProperties": False,
        }]},
        "plan": {"anyOf": [{"type": "null"}, {
            "type": "object",
            "properties": {"entries": {"type": "array", "items": _ENTER,
                                       "description": "one or two waiting entries, each with a trigger: at most one "
                                                      "above and one below a lower level; when one fires, the other "
                                                      "is cancelled"}},
            "required": ["entries"],
            "additionalProperties": False,
        }]},
        "confidence": {"type": "number", "description": "0 to 1"},
        "drivers": {"type": "array", "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "view": {"type": "string", "enum": list(VIEWS)}},
            "required": ["name", "view"],
            "additionalProperties": False,
        }},
        "rationale": {"type": "string", "description": "one or two sentences for the morning report"},
    },
    "required": ["action", "underlying", "enter", "exit", "adjust_exit", "plan", "confidence", "drivers", "rationale"],
    "additionalProperties": False,
}

_HH_MM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


class _Reader:
    """Collects every problem rather than stopping at the first."""

    def __init__(self) -> None:
        self.problems: list[str] = []

    def fail(self, where: str, what: str) -> None:
        self.problems.append(f"{where}: {what}")

    def mapping(self, value: Any, where: str) -> dict | None:
        if not isinstance(value, dict):
            self.fail(where, "must be an object")
            return None
        return value

    def choice(self, obj: dict, key: str, options: tuple[str, ...], where: str) -> str | None:
        value = obj.get(key)
        if not isinstance(value, str) or value not in options:
            self.fail(f"{where}{key}", f"must be one of: {', '.join(options)}")
            return None
        return value

    def text(self, obj: dict, key: str, where: str, empty_ok: bool = False) -> str | None:
        value = obj.get(key)
        if not isinstance(value, str) or (not empty_ok and not value.strip()):
            self.fail(f"{where}{key}", "must be text")
            return None
        return value

    def number(self, obj: dict, key: str, where: str, nullable: bool = False) -> Decimal | None:
        value = obj.get(key)
        if value is None and nullable and key in obj:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            self.fail(f"{where}{key}", "must be a number" + (" or null" if nullable else ""))
            return None
        return Decimal(str(value))  # the decimal as written, not the float's binary expansion

    def et_time(self, obj: dict, key: str, where: str) -> time | None:
        value = obj.get(key)
        match = _HH_MM.fullmatch(value) if isinstance(value, str) else None
        if not match:
            self.fail(f"{where}{key}", "must be a 24-hour ET time, HH:MM")
            return None
        return time(int(match[1]), int(match[2]))

    def plan(self, value: Any, where: str) -> ExitPlan | None:
        obj = self.mapping(value, where.rstrip("."))
        if obj is None:
            return None
        stop = self.number(obj, "stop_premium", where)
        target = self.number(obj, "target_premium", where)
        invalidation = self.number(obj, "invalidation_price", where, nullable=True)
        time_exit = self.et_time(obj, "time_exit", where)
        if None in (stop, target, time_exit):
            return None
        return ExitPlan(stop, target, time_exit, invalidation)


def keys_in(value: Any) -> frozenset[str]:
    """Every object key anywhere in a parsed JSON value."""
    found: set[str] = set()
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            found.update(str(k) for k in item)
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return frozenset(found)


def parse(answer: Any) -> TradeDecision:
    """An answer, already decoded from JSON, as a TradeDecision; raises Malformed with every problem found."""
    r = _Reader()
    obj = r.mapping(answer, "answer")
    if obj is None:
        raise Malformed(r.problems)
    action = r.choice(obj, "action", ACTIONS, "")
    underlying = r.text(obj, "underlying", "")
    for block in BLOCKS:
        if block != action and obj.get(block) is not None:
            r.fail(block, f"must be null when the action is {action!r}")

    enter = exit_ = adjust = plan_entries = None
    if action == "enter":
        enter = _enter(r, obj.get("enter"))
    elif action == "plan":
        plan_entries = _plan(r, obj.get("plan"))
    elif action == "exit":
        e = r.mapping(obj.get("exit"), "exit")
        if e is not None:
            position_id = r.text(e, "position_id", "exit.")
            reason = r.choice(e, "reason", EXIT_REASONS, "exit.")
            if position_id is not None and reason is not None:
                exit_ = Exit(position_id, reason)
    elif action == "adjust_exit":
        a = r.mapping(obj.get("adjust_exit"), "adjust_exit")
        if a is not None:
            position_id = r.text(a, "position_id", "adjust_exit.")
            plan = r.plan(a.get("exit_plan"), "adjust_exit.exit_plan.")
            if position_id is not None and plan is not None:
                adjust = AdjustExit(position_id, plan)

    confidence = r.number(obj, "confidence", "")
    if confidence is not None and not 0 <= confidence <= 1:
        r.fail("confidence", "must be from 0 to 1")
    drivers: list[tuple[str, str]] = []
    raw_drivers = obj.get("drivers", [])
    if not isinstance(raw_drivers, list):
        r.fail("drivers", "must be a list")
    else:
        for n, item in enumerate(raw_drivers):
            d = r.mapping(item, f"drivers[{n}]")
            if d is not None:
                name = r.text(d, "name", f"drivers[{n}].")
                view = r.choice(d, "view", VIEWS, f"drivers[{n}].")
                if name is not None and view is not None:
                    drivers.append((name, view))
    rationale = r.text(obj, "rationale", "", empty_ok=True)

    if r.problems:
        raise Malformed(r.problems)
    return TradeDecision(action, underlying, enter, exit_, adjust, float(confidence), tuple(drivers), rationale,
                         keys_in(obj), plan_entries)


def _plan(r: _Reader, value: Any) -> tuple[Enter, ...] | None:
    obj = r.mapping(value, "plan")
    if obj is None:
        return None
    raw = obj.get("entries")
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_PLAN_ENTRIES:
        r.fail("plan.entries", f"must be a list of 1 to {MAX_PLAN_ENTRIES} waiting entries")
        return None
    entries = [_enter(r, item, f"plan.entries[{n}]") for n, item in enumerate(raw)]
    if any(e is None for e in entries):
        return None
    for n, e in enumerate(entries):
        if e.trigger is None:
            r.fail(f"plan.entries[{n}].trigger", "a plan's entry waits for its trigger: it must not be null")
    whens = [e.trigger.when for e in entries if e.trigger is not None]
    if len(whens) == 2:
        if sorted(whens) != ["above", "below"]:
            r.fail("plan.entries", "two waiting entries must be one above a level and one below a lower one")
        else:
            above = next(e for e in entries if e.trigger.when == "above").trigger.price
            below = next(e for e in entries if e.trigger.when == "below").trigger.price
            if not below < above:
                r.fail("plan.entries", f"the below level {below} must be under the above level {above}")
    return tuple(entries)


def _enter(r: _Reader, value: Any, where: str = "enter") -> Enter | None:
    obj = r.mapping(value, where)
    if obj is None:
        return None
    direction = r.choice(obj, "direction", ("long", "short", "neutral"), f"{where}.")
    structure = r.choice(obj, "structure", tuple(ALL_SHAPES), f"{where}.")  # the gate refuses the bench-only ones live
    legs: list[Leg] = []
    raw_legs = obj.get("legs")
    if not isinstance(raw_legs, list) or not raw_legs:
        r.fail(f"{where}.legs", "must be a non-empty list")
    else:
        for n, item in enumerate(raw_legs):
            at = f"{where}.legs[{n}]."
            leg = r.mapping(item, at.rstrip("."))
            if leg is None:
                continue
            right = r.choice(leg, "right", ("C", "P"), at)
            strike = r.number(leg, "strike", at)
            side = r.choice(leg, "side", ("buy", "sell"), at)
            if None not in (right, strike, side):
                legs.append(Leg(right, strike, side))
    price = r.number(obj, "max_entry_price", f"{where}.")
    plan = r.plan(obj.get("exit_plan"), f"{where}.exit_plan.")
    trigger = None
    if obj.get("trigger") is not None:
        t = r.mapping(obj["trigger"], f"{where}.trigger")
        if t is not None:
            when = r.choice(t, "when", TRIGGER_WHEN, f"{where}.trigger.")
            level = r.number(t, "price", f"{where}.trigger.")
            until = r.et_time(t, "until", f"{where}.trigger.")
            if None not in (when, level, until):
                trigger = Trigger(when, level, until)
    view = None
    if obj.get("size_view") is not None:
        view = r.number(obj, "size_view", f"{where}.")
        if view is not None and not 0 <= view <= 1:
            r.fail(f"{where}.size_view", "must be from 0 to 1 (a share of the allowed size), or null")
            view = None
    if None in (direction, structure, price, plan) or len(legs) != len(raw_legs or []):
        return None
    return Enter(direction, structure, tuple(legs), price, plan, trigger, view)


def plan_dict(plan: ExitPlan) -> dict:
    return {
        "stop_premium": str(plan.stop_premium),
        "target_premium": str(plan.target_premium),
        "invalidation_price": None if plan.invalidation_price is None else str(plan.invalidation_price),
        "time_exit": f"{plan.time_exit:%H:%M}",
    }


def enter_dict(e: Enter) -> dict:
    return {
        "direction": e.direction, "structure": e.structure,
        "legs": [{"right": leg.right, "strike": str(leg.strike), "side": leg.side} for leg in e.legs],
        "max_entry_price": str(e.max_entry_price), "size_view": None if e.size_view is None else str(e.size_view),
        "exit_plan": plan_dict(e.exit_plan),
        "trigger": None if e.trigger is None else {
            "when": e.trigger.when, "price": str(e.trigger.price), "until": f"{e.trigger.until:%H:%M}"},
    }


def to_dict(d: TradeDecision) -> dict:
    """The decision as plain JSON for the event log; numbers as exact decimal strings."""
    out: dict[str, Any] = {"action": d.action, "underlying": d.underlying, "enter": None, "exit": None,
                           "adjust_exit": None, "plan": None, "confidence": d.confidence,
                           "drivers": [{"name": n, "view": v} for n, v in d.drivers], "rationale": d.rationale}
    if d.enter is not None:
        out["enter"] = enter_dict(d.enter)
    if d.plan is not None:
        out["plan"] = {"entries": [enter_dict(e) for e in d.plan]}
    if d.exit is not None:
        out["exit"] = {"position_id": d.exit.position_id, "reason": d.exit.reason}
    if d.adjust_exit is not None:
        out["adjust_exit"] = {"position_id": d.adjust_exit.position_id,
                              "exit_plan": plan_dict(d.adjust_exit.exit_plan)}
    return out
