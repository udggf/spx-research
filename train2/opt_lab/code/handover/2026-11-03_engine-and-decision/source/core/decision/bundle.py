"""The agent's input bundle (SPEC §6), in two parts so the provider can cache the first:

- the static part, fixed for the night: the prompt and tonight's box (the owner's limits, the allowed structures,
  the session times), sent as system text;
- the snapshot, new each interval: time, session, SPY, complete bars, the streamed options, open positions and
  any pending conditional entry, sent as compact JSON with sorted keys.

Bump BUNDLE_VERSION whenever what the agent sees changes; it is logged with every call and pinned by the release.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Iterable, Sequence

from core.book import BookPosition
from core.config import Config
from core.decision.contract import plan_dict, to_dict
from core.events import MarketEvent
from core.exits import minutes_until
from core.market import Market, two_sided
from core.pending import Pending

BUNDLE_VERSION = "2"  # 2: tonight's market events in the box
MENU_BUNDLE_VERSION = "2-menu"  # the same, plus the rule menu's setups (core/decision/menu.py)


def _json(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"cannot put {type(value).__name__} in the bundle")


def box(cfg: Config, underlying: str, multiplier: int, last_trade_time: datetime,
        events: Iterable[MarketEvent] = ()) -> str:
    g, s = cfg.gate, cfg.session
    tonight = []
    for e in events:
        rule = cfg.events.rules.get(e.type)
        effect = "no rule" if rule is None else {
            "window": f"no new entries {rule.before_minutes} min before to {rule.after_minutes} min after",
            "all_day": "no new entries all day", "flag_only": "nothing blocked"}[rule.mode]
        tonight.append({"type": e.type, "time_et": f"{e.at:%H:%M}" if e.at else None, "note": e.note,
                        "effect": effect})
    data = {
        "underlying": underlying,
        "contract_multiplier": multiplier,
        "allowed_structures": list(g.allowed_structures),
        "max_loss_per_trade_usd": g.max_loss_per_trade,
        "daily_loss_stop_usd": g.daily_loss_stop,
        "max_open_positions": g.max_open_positions,
        "max_trades_per_session": g.max_trades_per_session,
        "max_entry_above_mid": g.max_entry_above_mid,
        "max_quote_spread": g.max_quote_spread,
        "times_et": {
            "entry_start": f"{s.entry_start:%H:%M}",
            "no_new_entries": f"{s.no_new_entries:%H:%M}",
            "flatten": f"{s.flatten:%H:%M}",
            "options_last_trade": f"{last_trade_time:%H:%M}",
        },
        "market_events_tonight": tonight,
    }
    return "## Tonight's box (fixed for the session)\n\n" + json.dumps(data, indent=1, sort_keys=True, default=_json)


@dataclass(frozen=True)
class SessionView:
    state: str
    entries_used: int
    realised_pnl: Decimal
    open_pnl: Decimal


def _age(now: datetime, then: datetime) -> float:
    return round((now - then).total_seconds(), 1)


def snapshot(now: datetime, cfg: Config, market: Market, bars_lookback: int, positions: Iterable[BookPosition],
             waiting: "Pending | Sequence[Pending] | None", session: SessionView) -> dict:
    entries = [] if waiting is None else [waiting] if isinstance(waiting, Pending) else list(waiting)
    u = market.underlying()
    underlying = None
    if u is not None:
        underlying = {"bid": u.bid, "ask": u.ask, "mid": market.underlying_mid(), "age_seconds": _age(now, u.received_at)}
    bars = [[f"{b.start:%H:%M:%S}", b.open, b.high, b.low, b.close, b.quotes]
            for b in market.completed[-bars_lookback:]]
    options = []
    for con_id in sorted(market.streamed, key=lambda c: (market.key_of[c][1], market.key_of[c][0])):
        right, strike = market.key_of[con_id]
        q = market.latest.get(con_id)
        row: dict[str, Any] = {"right": right, "strike": strike, "bid": None, "ask": None, "mid": None,
                               "spread": None, "age_seconds": None}
        if q is not None:
            row.update(bid=q.bid, ask=q.ask, age_seconds=_age(now, q.received_at))
            if two_sided(q):
                row.update(mid=(q.bid + q.ask) / 2, spread=q.ask - q.bid)
        options.append(row)
    held = []
    for p in positions:
        at_mid, at_far = market.mid_value(p.legs), market.value_to_close(p.legs)
        held.append({
            "position_id": p.id,
            "structure": p.structure,
            "legs": [{"right": leg.right, "strike": leg.strike, "side": leg.side} for leg in p.legs],
            "entry_price": p.entry_price,
            "quantity": p.quantity,
            "value_mid": at_mid,
            "value_far": at_far,
            "pnl_usd": None if at_far is None else p.pnl_at(at_far),
            "minutes_held": round((now - p.opened_at).total_seconds() / 60, 1),
            "exit_plan": plan_dict(p.exit_plan),
        })
    return {
        "now": now.isoformat(timespec="seconds"),
        "session": {
            "state": session.state,
            "entries_used": session.entries_used,
            "realised_pnl_usd": session.realised_pnl,
            "open_pnl_usd": session.open_pnl,
            "minutes_to_no_new_entries": round(minutes_until(now, cfg.session.no_new_entries), 1),
            "minutes_to_flatten": round(minutes_until(now, cfg.session.flatten), 1),
        },
        "underlying": underlying,
        "bars": bars,
        "options": options,
        "positions": held,
        "pending_entry": None if not entries else to_dict(entries[0].decision)["enter"],
        "waiting_entries": [to_dict(w.decision)["enter"] for w in entries],  # a plan may leave two
    }


def render(snap: dict) -> str:
    return json.dumps(snap, sort_keys=True, separators=(",", ":"), default=_json)
