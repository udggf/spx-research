"""Reconcile (SPEC §9, rule 5): the broker is the source of truth. What it holds is compared with what tonight's
book says should be held; any difference, and any share position at all, is a problem, and the caller flattens and
halts. Pure: the caller fetches both sides.
"""
from __future__ import annotations

from typing import Iterable, Mapping

from adapters.broker import OpenOrder, Position


def problems(expected: Mapping[int, int], positions: Iterable[Position], symbol: str,
             open_orders: Iterable[OpenOrder] = (), expected_orders: int | None = None) -> list[str]:
    """Every difference between the broker and the book, in words; empty when they agree.

    `expected` maps an option's contract ID to the contracts the book holds (negative when sold). With
    `expected_orders`, the count of open orders on the account must match too (None: not checked).
    """
    out: list[str] = []
    held: dict[int, int] = {}
    for p in positions:
        if p.symbol != symbol or not p.quantity:
            continue
        if p.sec_type == "STK":
            out.append(f"{p.quantity:g} shares of {symbol} are held")
        elif p.sec_type == "OPT":
            held[p.con_id] = held.get(p.con_id, 0) + int(p.quantity)
        else:
            out.append(f"an unexpected {p.sec_type} position in {symbol} (contract {p.con_id})")
    for con_id in sorted(set(expected) | set(held)):
        want, have = expected.get(con_id, 0), held.get(con_id, 0)
        if want != have:
            out.append(f"contract {con_id}: the broker holds {have}, the book expects {want}")
    if expected_orders is not None:
        count = len(list(open_orders))
        if count != expected_orders:
            out.append(f"{count} open orders at the broker, the book expects {expected_orders}")
    return out
