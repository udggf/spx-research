"""The rule menu (owner, 3 November 2026: docs/decisions/DECISION_2026-11-03_rule-menu.md): code works out the setups,
the AI only picks one or stands aside.

Each setup on the menu is one of the fixed rules in `core/decision/rule.py`, with the owner's numbers from
`agent/rule.yaml`. Every decision interval, code runs every setup on the same snapshot the AI would read; a setup
whose condition is met tonight is **offered**, with the whole trade code worked out for it (direction, structure,
strikes, most to pay, stop, target, invalidation, time exit). The AI is asked only when something is offered, and may
answer only:

- `{"action": "pick", "pick": {"setup": "<id>", "size_view": <0 to 1 or null>}, ...}`: take that setup's trade
  exactly as code worked it out; or
- `{"action": "stand_aside", "pick": null, ...}`: take none of them.

It cannot change a strike, a price or an exit, and any other key is refused. A pick becomes an ordinary `enter` in
the decision contract (`resolve`), and from there everything is as before: the sense checks, code's size (the size
view can only lower it), all 22 gate checks, the bracket at the broker. Each setup gets one offer a night, as each
rule gets one attempt: a setup the AI passes on is not offered again.

Pure: no I/O, no clock. The offers are the engine's; this module only reads an answer against them.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any

from core.decision import contract

ACTIONS = ("pick", "stand_aside")
TOP_KEYS = frozenset({"action", "pick", "confidence", "drivers", "rationale"})
PICK_KEYS = frozenset({"setup", "size_view"})


@dataclass(frozen=True)
class Offer:
    """A setup whose condition is met now, with the trade code worked out for it (the decision contract's `enter`)."""
    setup: str  # the setup's id on the menu (its rule's name)
    enter: dict  # direction, structure, legs, max_entry_price, exit_plan, trigger (always null: it is for now)
    why: str  # the rule's own reason, in words


@dataclass(frozen=True)
class Note:
    """Where a setup stands this interval, offered or not, for the AI's view and the night's log."""
    setup: str
    offered: bool
    why: str


# Sent to the model as its output format when its profile says `decides: menu`. Ranges are checked by `resolve`.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": list(ACTIONS)},
        "pick": {
            "anyOf": [
                {"type": "object",
                 "properties": {
                     "setup": {"type": "string", "description": "the id of one setup in the snapshot's `setups` that"
                                                                " is offered now"},
                     "size_view": {"anyOf": [{"type": "number"}, {"type": "null"}],
                                   "description": "the share of code's size to use, 0 to 1, or null for all of it; it "
                                                  "can only lower the size"},
                 },
                 "required": ["setup", "size_view"],
                 "additionalProperties": False},
                {"type": "null"},
            ],
        },
        "confidence": {"type": "number", "description": "0 to 1"},
        "drivers": {"type": "array", "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "view": {"type": "string", "enum": list(contract.VIEWS)}},
            "required": ["name", "view"], "additionalProperties": False}},
        "rationale": {"type": "string"},
    },
    "required": ["action", "pick", "confidence", "drivers", "rationale"],
    "additionalProperties": False,
}


def view(notes: list[Note], offers: list[Offer]) -> list[dict]:
    """The snapshot's `setups`: every setup on the menu, with the whole trade for those offered now."""
    trades = {o.setup: o.enter for o in offers}
    return [{"id": n.setup, "offered": n.offered, "why": n.why, "trade": trades.get(n.setup)} for n in notes]


def resolve(answer: Any, offered: tuple[Offer, ...], underlying: str) -> dict:
    """A menu answer as an answer in the decision contract (an `enter` with the picked setup's trade, or
    `stand_aside`); raises contract.Malformed with every problem found. Strict: an unknown key anywhere, a setup not
    offered now, or a size view outside 0 to 1 is refused, never repaired."""
    problems: list[str] = []
    if not isinstance(answer, dict):
        raise contract.Malformed(["answer: must be a JSON object"])
    for key in sorted(set(answer) - TOP_KEYS, key=str):
        problems.append(f"{key}: not part of a menu answer (pick a setup or stand aside; code works out the trade)")
    action = answer.get("action")
    if action not in ACTIONS:
        problems.append(f"action: must be one of {', '.join(ACTIONS)} (the menu: pick a setup or stand aside)")
    pick = answer.get("pick")
    enter = None
    if action == "stand_aside" and pick is not None:
        problems.append("pick: must be null when the action is 'stand_aside'")
    if action == "pick":
        if not isinstance(pick, dict):
            problems.append("pick: must be an object with setup and size_view")
        else:
            for key in sorted(set(pick) - PICK_KEYS, key=str):
                problems.append(f"pick.{key}: unknown key (code works out the trade; the AI only picks)")
            by_id = {o.setup: o for o in offered}
            setup = pick.get("setup")
            if not isinstance(setup, str) or setup not in by_id:
                ready = ", ".join(by_id) or "none"
                problems.append(f"pick.setup: {setup!r} is not offered now (offered: {ready})")
            view_ = pick.get("size_view")
            if view_ is not None and (isinstance(view_, bool) or not isinstance(view_, (int, float))
                                      or not 0 <= view_ <= 1):
                problems.append("pick.size_view: must be a number from 0 to 1, or null")
            if not problems:
                enter = copy.deepcopy(by_id[setup].enter)
                enter["size_view"] = view_
    if problems:
        raise contract.Malformed(problems)
    return {
        "action": "enter" if action == "pick" else "stand_aside",
        "underlying": underlying,
        "enter": enter,
        "exit": None,
        "adjust_exit": None,
        "plan": None,
        "confidence": answer.get("confidence"),
        "drivers": answer.get("drivers", []),
        "rationale": answer.get("rationale"),
    }
