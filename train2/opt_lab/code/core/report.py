"""The night's report (SPEC §12), from the event log alone: every item listed on its own line, then the totals.

Used after a replay (M8) and for the morning report (M9). Nothing is averaged. Times are ET with Brisbane beside
the header. P&L is per closed trade before commissions; simulated trades are already priced at the far side of the
recorded quote, as `docs/PROMOTION.md` part C asks.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime
from decimal import Decimal

from core import eventlog
from core.clock import BRISBANE

QUIET = ("hold", "stand_aside")


def _t(iso: str | None) -> str:
    return datetime.fromisoformat(iso).strftime("%H:%M:%S") if iso else "--:--:--"


def _legs(legs: list[dict]) -> str:
    return "/".join(f"{leg['side']} {leg['strike']}{leg['right']}" for leg in legs)


def _decision_text(d: dict | None) -> str:
    if not d:
        return ""
    out = d["action"]
    if d.get("enter"):
        e = d["enter"]
        plan = e["exit_plan"]
        out += (f" {e['structure']} {_legs(e['legs'])} max {e['max_entry_price']}; stop {plan['stop_premium']},"
                f" target {plan['target_premium']}, invalidation {plan['invalidation_price']},"
                f" time exit {plan['time_exit']}")
        if e.get("trigger"):
            t = e["trigger"]
            out += f"; if {t['when']} {t['price']} before {t['until']}"
    if d.get("exit"):
        out += f" {d['exit']['position_id']} ({d['exit']['reason']})"
    if d.get("adjust_exit"):
        plan = d["adjust_exit"]["exit_plan"]
        out += (f" {d['adjust_exit']['position_id']}: stop {plan['stop_premium']}, target {plan['target_premium']},"
                f" invalidation {plan['invalidation_price']}, time exit {plan['time_exit']}")
    return out


def _ms(a: str, b: str) -> str:
    return f"{(datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds():.1f} s"


def _timing(conn: sqlite3.Connection, call_id: int | None, gate_id: int | None, day: date, env: str) -> str:
    """Decision → answer → gate → order sent → first fill, for a trade the broker filled (SPEC §6, §12)."""
    call = conn.execute("SELECT decided_at, answered_at FROM agent_calls WHERE id = ?", (call_id,)).fetchone() \
        if call_id else None
    gate = conn.execute("SELECT at FROM gate_decisions WHERE id = ?", (gate_id,)).fetchone() if gate_id else None
    sent = conn.execute("SELECT id, at FROM orders WHERE session_date = ? AND env = ? AND gate_decision_id = ? AND"
                        " role = 'entry'", (day.isoformat(), env, gate_id)).fetchone() if gate_id else None
    if not (call and gate and sent):
        return ""
    fill = conn.execute("SELECT at FROM order_events WHERE order_id = ? AND filled > 0 ORDER BY id LIMIT 1",
                        (sent[0],)).fetchone()
    parts = [f"decided {_t(call[0])}", f"answer +{_ms(call[0], call[1] or call[0])}",
             f"gate +{_ms(call[0], gate[0])}", f"sent +{_ms(call[0], sent[1])}"]
    if fill:
        parts.append(f"filled +{_ms(call[0], fill[0])}")
    return "; ".join(parts)


def profit_factor(wins: Decimal, losses: Decimal) -> str:
    if losses == 0:
        return "no losing trades" if wins > 0 else "no trades with a result"
    return f"{wins / losses:.2f}"


def night(conn: sqlite3.Connection, day: date, env: str) -> str:
    lines: list[str] = []
    events = eventlog.events_for(conn, day, env)
    first = datetime.fromisoformat(events[0][0]) if events else None
    when = f" (Brisbane {first.astimezone(BRISBANE):%a %d %b})" if first else ""
    lines.append(f"Night {day} ET{when}, {env}")
    row = eventlog.session_row(conn, day, env)
    if row:
        lines.append(f"  release {row[2]}, commit {row[3][:12]}, config sha256 {row[4][:12]}, armed {_t(row[5])}")

    lines.append("")
    lines.append("Events")
    for at, kind, detail in events:
        lines.append(f"  {_t(at)}  {kind:<15} {detail}")
    if not events:
        lines.append("  none")

    calls = conn.execute(
        "SELECT decided_at, requested_at, answered_at, source, shadow, model, prompt_version, status, decision,"
        " detail, cost_usd FROM agent_calls WHERE session_date = ? AND env = ? ORDER BY id",
        (day.isoformat(), env)).fetchall()
    primary = [c for c in calls if c[3] != "rule_shadow"]
    lines.append("")
    lines.append("Decisions")
    for decided, requested, answered, source, shadow, model, prompt, status, decision, detail, cost in primary:
        d = json.loads(decision) if decision else None
        took = ""
        if requested and answered:
            took = f" {(datetime.fromisoformat(answered) - datetime.fromisoformat(requested)).total_seconds():.1f}s"
        used = "" if status == "ok" else f" [{status.upper()}: not used]"
        lines.append(f"  {_t(decided)}  {source:<5}{took} {_decision_text(d)}{used}")
        if d and d.get("rationale"):
            lines.append(f"            confidence {d['confidence']}: {d['rationale']}")
        if detail:
            for item in detail.splitlines():
                lines.append(f"            ! {item}")
    if not primary:
        lines.append("  none")
    shadow_rule = [c for c in calls if c[3] == "rule_shadow"]
    if shadow_rule:
        lines.append("")
        lines.append("Rule baseline, in shadow (decided every interval, never traded)")
        acting = [c for c in shadow_rule if not c[8] or json.loads(c[8]).get("action") not in QUIET]
        for c in acting:
            lines.append(f"  {_t(c[0])}  {_decision_text(json.loads(c[8]) if c[8] else None)} [{c[7]}]")
        lines.append(f"  {len(shadow_rule) - len(acting)} of {len(shadow_rule)} decisions were hold or stand aside")

    gates = conn.execute(
        "SELECT at, kind, approved, halt, intent, checks FROM gate_decisions WHERE session_date = ? AND env = ?"
        " ORDER BY id", (day.isoformat(), env)).fetchall()
    lines.append("")
    lines.append("Gate decisions")
    for at, kind, approved, halt, intent, checks in gates:
        verdict = "approved" if approved else ("HALT" if halt else "rejected")
        i = json.loads(intent)
        what = (f"{i['structure']} {_legs(i['legs'])} × {i['quantity']} at {i['limit_price']}"
                if kind in ("entry", "requote") else f"{i['position_id']} new plan")
        lines.append(f"  {_t(at)}  {kind:<10} {verdict:<8} {what}")
        for c in json.loads(checks):
            if not c["passed"]:
                lines.append(f"            ✗ {c['name']}: {c['reason']}")
    if not gates:
        lines.append("  none")

    orders = conn.execute(
        "SELECT id, at, role, broker_order_id, action, quantity, order_type, limit_price, aux_price FROM orders"
        " WHERE session_date = ? AND env = ? ORDER BY id", (day.isoformat(), env)).fetchall()
    if orders:
        lines.append("")
        lines.append("Orders and fills")
        fills = conn.execute("SELECT order_ref, at, con_id, side, quantity, price, commission FROM fills"
                             " WHERE session_date = ? AND env = ? ORDER BY id", (day.isoformat(), env)).fetchall()
        for row_id, at, role, ref, action, qty, kind, limit, aux in orders:
            price = f"{kind} {limit}" if limit is not None else f"{kind} {aux}"
            lines.append(f"  {_t(at)}  {role:<9} {ref} {action} {qty} {price}")
            for e_at, status, filled, remaining, avg, detail in conn.execute(
                    "SELECT at, status, filled, remaining, avg_fill_price, detail FROM order_events WHERE order_id = ?"
                    " ORDER BY id", (row_id,)):
                lines.append(f"            {_t(e_at)} {status} {filled}/{remaining}"
                             + (f" avg {avg}" if avg else "") + (f" ({detail})" if detail else ""))
            for f_ref, f_at, con_id, side, f_qty, f_price, commission in fills:
                if f_ref == ref:
                    lines.append(f"            fill {_t(f_at)} {con_id} {side} {f_qty} at {f_price}, commission "
                                 f"{commission}")

    trades = conn.execute(
        "SELECT position_id, source, simulated, structure, legs, quantity, entry_price, exit_price, opened_at,"
        " closed_at, exit_reason, pnl_usd, agent_call_id, gate_decision_id FROM trades WHERE session_date = ? AND"
        " env = ? ORDER BY id", (day.isoformat(), env)).fetchall()
    lines.append("")
    lines.append("Trades")
    wins = losses = Decimal(0)
    for pid, source, simulated, structure, legs, qty, entry, exit_, opened, closed, reason, pnl, call_id, gate_id \
            in trades:
        pnl = Decimal(pnl)
        wins += max(pnl, Decimal(0))
        losses += max(-pnl, Decimal(0))
        held = (datetime.fromisoformat(closed) - datetime.fromisoformat(opened)).total_seconds() / 60
        sim = " (simulated)" if simulated else ""
        lines.append(f"  {pid} {source}: {qty} × {structure} {_legs(json.loads(legs))}, {_t(opened)} at {entry} →"
                     f" {_t(closed)} at {exit_}, held {held:.1f} min, {reason}: {pnl:+} USD{sim}")
        timing = _timing(conn, call_id, gate_id, day, env)
        if timing:
            lines.append(f"            {timing}")
    if not trades:
        lines.append("  none")

    lines.append("")
    lines.append("Totals")
    net = wins - losses
    lines.append(f"  closed trades {len(trades)}; net P&L {net:+} USD before commissions; gross wins {wins} USD,"
                 f" gross losses {losses} USD; profit factor {profit_factor(wins, losses)}")
    agent_calls = [c for c in calls if c[3] == "agent"]
    if agent_calls:
        by_status: dict[str, int] = {}
        for c in agent_calls:
            by_status[c[7]] = by_status.get(c[7], 0) + 1
        cost = sum((Decimal(c[10]) for c in agent_calls if c[10] is not None), Decimal(0))
        statuses = ", ".join(f"{k} {v}" for k, v in sorted(by_status.items()))
        lines.append(f"  agent calls {len(agent_calls)} ({statuses}); model {agent_calls[0][5]}, prompt"
                     f" {agent_calls[0][6]}; cost {cost:.4f} USD")
    finals = [d for _, k, d in events if k == "final_state"]
    lines.append(f"  final state: {finals[-1] if finals else 'not written (the night did not finish)'}")
    return "\n".join(lines)

