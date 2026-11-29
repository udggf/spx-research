"""The promotion scorecard (`docs/PROMOTION.md`, KICKOFF M9), from the event log alone.

Every Preview trade is listed with its fills re-priced at the far side of the quote recorded at fill time (entries at
the asks of bought legs less the bids of sold ones, exits the other way round), after its commissions; then the
totals and each criterion. Nothing is averaged. A trade with no recorded quote at a fill time cannot be re-priced and
is shown as such, never priced by guess. Simulated trades (shadow nights, replays) are not Preview sessions and do
not count; they are listed apart.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from core import eventlog
from core.report import profit_factor

MIN_SESSIONS, MIN_TRADES, MIN_PROFIT_FACTOR = 40, 30, Decimal("1.3")  # docs/PROMOTION.md B and C, owner-confirmed


def _dec(value) -> Decimal | None:
    return None if value is None else Decimal(repr(float(value)))


def quote_at(conn: sqlite3.Connection, con_id: int, at: datetime) -> tuple[Decimal | None, Decimal | None] | None:
    """The contract's last recorded (bid, ask) at or before `at`, that same ET day."""
    start = eventlog.micros(at.replace(hour=0, minute=0, second=0, microsecond=0))
    row = conn.execute("SELECT bid, ask FROM quotes WHERE con_id = ? AND received_us <= ? AND received_us >= ?"
                       " ORDER BY received_us DESC, id DESC LIMIT 1", (con_id, eventlog.micros(at), start)).fetchone()
    return None if row is None else (_dec(row[0]), _dec(row[1]))


def leg_contracts(conn: sqlite3.Connection, day: date, symbol: str, legs: list[dict]) -> list[tuple[int, str]] | None:
    """(con_id, side) for each leg, from the contracts recorded that night; None if any is missing."""
    out = []
    for leg in legs:
        row = conn.execute("SELECT con_id FROM contracts WHERE symbol = ? AND expiry = ? AND option_right = ?"
                           " AND strike = ?", (symbol, day.strftime("%Y%m%d"), leg["right"],
                                               float(leg["strike"]))).fetchone()
        if row is None:
            return None
        out.append((row[0], leg["side"]))
    return out


def far(conn: sqlite3.Connection, legs: list[tuple[int, str]], at: datetime, opening: bool) -> Decimal | None:
    """Opening: the asks of bought legs less the bids of sold ones. Closing: the bids of bought legs (none counts
    as 0) less the asks of sold ones. Per share; None if a needed side was never recorded."""
    total = Decimal(0)
    for con_id, side in legs:
        q = quote_at(conn, con_id, at)
        if q is None:
            return None
        bid, ask = q
        bought = side == "buy"
        if opening:
            price = ask if bought else bid
        else:
            price = (bid or Decimal(0)) if bought else ask
        if price is None:
            return None
        total += price if bought else -price
    return total


@dataclass(frozen=True)
class PricedTrade:
    day: date
    position_id: str
    source: str
    simulated: bool
    structure: str
    legs: list
    quantity: int
    multiplier: int
    entry_fill: Decimal
    exit_fill: Decimal
    entry_far: Decimal | None
    exit_far: Decimal | None
    commissions: Decimal | None
    reason: str

    @property
    def pnl_far_net(self) -> Decimal | None:
        if self.entry_far is None or self.exit_far is None or self.commissions is None:
            return None
        return (self.exit_far - self.entry_far) * self.multiplier * self.quantity - self.commissions


def _commissions(conn: sqlite3.Connection, day: date, env: str, gate_id: int | None, legs: list[tuple[int, str]],
                 opened: str, closed: str) -> Decimal | None:
    """The trade's commissions: its bracket's fills, plus the leg-by-leg flatten fills of its contracts while it was
    open. None when a fill's commission was never reported."""
    key = (day.isoformat(), env)
    bracket = {r[0] for r in conn.execute("SELECT broker_order_id FROM orders WHERE session_date = ? AND env = ?"
                                          " AND gate_decision_id = ?", (*key, gate_id))}
    flatten = {r[0] for r in conn.execute("SELECT broker_order_id FROM orders WHERE session_date = ? AND env = ?"
                                          " AND gate_decision_id IS NULL", key)}
    con_ids = {c for c, _ in legs}
    total = Decimal(0)
    for ref, con_id, at, commission in conn.execute(
            "SELECT order_ref, con_id, at, commission FROM fills WHERE session_date = ? AND env = ?", key):
        if ref in bracket or (ref in flatten and con_id in con_ids and opened <= at <= closed):
            if commission is None:
                return None
            total += Decimal(commission)
    return total


def priced_trades(conn: sqlite3.Connection, day: date, env: str, symbol: str) -> list[PricedTrade]:
    out = []
    for (pid, source, simulated, structure, legs, qty, mult, entry, exit_, opened, closed, reason,
         gate_id) in conn.execute(
            "SELECT position_id, source, simulated, structure, legs, quantity, multiplier, entry_price, exit_price,"
            " opened_at, closed_at, exit_reason, gate_decision_id FROM trades WHERE session_date = ? AND env = ?"
            " ORDER BY id", (day.isoformat(), env)):
        legs = json.loads(legs)
        cons = leg_contracts(conn, day, symbol, legs)
        entry_far = exit_far = None
        commissions = None
        if cons is not None:
            entry_far = far(conn, cons, datetime.fromisoformat(opened), opening=True)
            exit_far = far(conn, cons, datetime.fromisoformat(closed), opening=False)
            commissions = None if simulated else _commissions(conn, day, env, gate_id, cons, opened, closed)
        out.append(PricedTrade(day, pid, source, bool(simulated), structure, legs, qty, mult, Decimal(entry),
                               Decimal(exit_), entry_far, exit_far, commissions, reason))
    return out


@dataclass(frozen=True)
class NightCheck:
    day: date
    release: str
    traded: bool  # the session reached trading
    ended_flat: bool
    brackets: bool  # every position had a broker-held stop and target
    approved: bool  # every entry order has an approved gate decision
    halts: list[str]
    unclosed: list[str]  # filled entries with no closing record (a restart or a lost connection): not scorable
    baseline: bool  # the rule baseline decided in shadow that night (C8 needs it on every session)

    @property
    def mismatches(self) -> list[str]:
        """The night's reconcile halts: the book and the broker disagreed at two heartbeats running (A3)."""
        return [h for h in self.halts if h.startswith("reconcile:")]

    @property
    def clean(self) -> bool:
        # A3 asks for no *unexplained* mismatch; only the owner can explain one, so the log alone never passes it
        return self.ended_flat and self.brackets and self.approved and not self.unclosed and not self.mismatches


def night_check(conn: sqlite3.Connection, day: date, env: str) -> NightCheck:
    events = eventlog.events_for(conn, day, env)
    states = [d for _, k, d in events if k == "state"]
    row = eventlog.session_row(conn, day, env)
    calls = conn.execute("SELECT model, prompt_version, bundle_version FROM agent_calls WHERE session_date = ? AND"
                         " env = ? AND source = 'agent' ORDER BY id LIMIT 1", (day.isoformat(), env)).fetchone()
    release = (row[2] if row else "unarmed") + (f" / {calls[0]} / prompt {calls[1]} / bundle {calls[2]}" if calls
                                                else " / no agent calls")
    entries = conn.execute("SELECT o.broker_order_id, o.gate_decision_id, g.approved FROM orders o LEFT JOIN"
                           " gate_decisions g ON g.id = o.gate_decision_id WHERE o.session_date = ? AND o.env = ?"
                           " AND o.role = 'entry'", (day.isoformat(), env)).fetchall()
    roles = {}
    for ref, role in conn.execute("SELECT parent_broker_order_id, role FROM orders WHERE session_date = ? AND env = ?"
                                  " AND parent_broker_order_id IS NOT NULL", (day.isoformat(), env)):
        roles.setdefault(ref, set()).add(role)
    filled = {r[0] for r in conn.execute(
        "SELECT o.broker_order_id FROM order_events e JOIN orders o ON o.id = e.order_id WHERE o.session_date = ?"
        " AND o.env = ? AND o.role = 'entry' AND e.filled > 0", (day.isoformat(), env))}
    closed_gates = {r[0] for r in conn.execute("SELECT gate_decision_id FROM trades WHERE session_date = ? AND"
                                               " env = ? AND simulated = 0", (day.isoformat(), env))}
    return NightCheck(
        day=day,
        release=release,
        traded=any(s.startswith("pre_open → trading") for s in states),
        ended_flat=any(s == "verify_zero → report: zero option and share positions confirmed" for s in states),
        brackets=all({"stop", "target"} <= roles.get(ref, set()) for ref, _, _ in entries if ref in filled),
        approved=all(approved == 1 for _, _, approved in entries),
        halts=[d for _, k, d in events if k == "halt"],
        unclosed=sorted(ref for ref, gate_id, _ in entries if ref in filled and gate_id not in closed_gates),
        baseline=conn.execute("SELECT 1 FROM agent_calls WHERE session_date = ? AND env = ? AND source ="
                              " 'rule_shadow' LIMIT 1", (day.isoformat(), env)).fetchone() is not None,
    )


def nights(conn: sqlite3.Connection, env: str, since: date | None) -> list[date]:
    days = sorted({date.fromisoformat(r[0]) for r in conn.execute(
        "SELECT DISTINCT session_date FROM events WHERE env = ?", (env,))})
    return [d for d in days if since is None or d >= since]


def scorecard(conn: sqlite3.Connection, env: str, symbol: str, since: date | None = None) -> str:
    lines = [f"Promotion scorecard, {env} (docs/PROMOTION.md)" + (f", nights from {since}" if since else "")]
    checks = [night_check(conn, d, env) for d in nights(conn, env, since)]
    sessions = [c for c in checks if c.traded]
    trades = [t for d in nights(conn, env, since) for t in priced_trades(conn, d, env, symbol)]
    real = [t for t in trades if not t.simulated]
    simulated = [t for t in trades if t.simulated]
    releases = sorted({c.release for c in sessions})

    lines += ["", "A. Runs clean, every session"]
    for c in sessions:
        marks = (f"ended flat {'yes' if c.ended_flat else 'NO'}; stop and target held at IBKR "
                 f"{'yes' if c.brackets else 'NO'}; every entry gate-approved {'yes' if c.approved else 'NO'}; "
                 f"no reconcile mismatch {'NO' if c.mismatches else 'yes'}")
        lines.append(f"  {c.day}  {marks}")
        lines.append(f"            release {c.release}")
        for h in c.halts:
            if h in c.mismatches:
                lines.append(f"            halt: {h} (A3: the book and IBKR disagreed; this night fails A3 until you "
                             "explain it, and a bug restarts the count)")
            else:
                lines.append(f"            halt: {h} (a limit doing its job, or a bug? a bug restarts the count)")
        for ref in c.unclosed:
            lines.append(f"            NO CLOSING RECORD for {ref} (restart or lost connection): not scorable")
    if not sessions:
        lines.append("  no Preview sessions yet")
    lines.append("  4. Fault drills: run `pytest tests/test_drills.py` on the release; the log cannot show it")
    if len(releases) > 1:
        lines.append(f"  NOTE: {len(releases)} releases in these nights; each release counts on its own")

    lines += ["", "B. Long enough",
              f"  Preview sessions {len(sessions)} (need {MIN_SESSIONS}); closed trades {len(real)} (need "
              f"{MIN_TRADES})"]

    lines += ["", "C. Priced at the far side of the recorded quote, after commissions"]
    wins = losses = Decimal(0)
    unpriced = 0
    for t in real:
        net = t.pnl_far_net
        far_text = (f"entry {t.entry_fill} (far {t.entry_far}), exit {t.exit_fill} (far {t.exit_far}), commissions "
                    f"{t.commissions}")
        if net is None:
            unpriced += 1
            lines.append(f"  {t.day} {t.position_id} {t.quantity} × {t.structure}: {far_text}: CANNOT RE-PRICE")
            continue
        wins += max(net, Decimal(0))
        losses += max(-net, Decimal(0))
        lines.append(f"  {t.day} {t.position_id} {t.quantity} × {t.structure}: {far_text}: net {net:+} USD")
    if not real:
        lines.append("  no Preview trades yet")
    net_total = wins - losses
    pf = profit_factor(wins, losses)
    lines.append(f"  6. net P&L {net_total:+} USD: {'pass' if net_total > 0 else 'not yet'}")
    pf_ok = losses > 0 and wins / losses >= MIN_PROFIT_FACTOR or (losses == 0 and wins > 0)
    lines.append(f"  7. profit factor {pf} (floor {MIN_PROFIT_FACTOR}): {'pass' if pf_ok else 'not yet'}")
    if unpriced:
        lines.append(f"  {unpriced} trades could not be re-priced (no recorded quote at a fill): they block the verdict")
    rules = {r[0] for d in {c.day for c in sessions} for r in conn.execute(
        "SELECT DISTINCT model FROM agent_calls WHERE session_date = ? AND env = ? AND source = 'rule_shadow'",
        (d.isoformat(), env))}
    missing = [c.day for c in sessions if not c.baseline]
    if not sessions:
        beat = False
        lines.append("  8. the rule baseline: no Preview sessions yet")
    elif missing:  # a baseline that never ran is not one the agent beat (review R20)
        beat = False
        lines.append(f"  8. the rule baseline did not run in shadow on {len(missing)} sessions "
                     f"({', '.join(map(str, missing[:5]))}{', …' if len(missing) > 5 else ''}): not judged")
    elif rules == {"rule:stand_aside"}:
        beat = net_total > 0
        lines.append(f"  8. the rule baseline (stand_aside) never trades: 0 USD; the agent {'beats' if beat else 'does'
                     ' not yet beat'} it")
    else:
        beat = False
        lines.append(f"  8. rule baseline {sorted(rules)}: replay these nights with --rule-only to price it")

    lines += ["", "D. When a strategy lab picked the candidate",
              "  Count only nights after the pick: pass --since with the first night after it (owner's input)."]
    if simulated:
        lines += ["", "Simulated trades (shadow nights and replays; not Preview sessions, not counted)"]
        for t in simulated:
            lines.append(f"  {t.day} {t.position_id} {t.source} {t.quantity} × {t.structure}: entry {t.entry_fill},"
                         f" exit {t.exit_fill} ({t.reason})")

    ready = (sessions and all(c.clean for c in sessions) and len(sessions) >= MIN_SESSIONS
             and len(real) >= MIN_TRADES and net_total > 0 and pf_ok and beat and not unpriced and len(releases) == 1)
    lines += ["", "Verdict: " + ("meets A1–A3, B and C on the log; confirm the fault drills (A4), then it is the"
                                  " owner's decision" if ready else "not yet")]
    return "\n".join(lines)
