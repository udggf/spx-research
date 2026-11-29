"""The emergency flatten (SPEC §9, §10): cancel every open order on the account, then close everything held in the
underlying leg by leg (`core/flatten.py`), short legs first, at fresh marketable prices each wave, until the broker
holds nothing. Used by the watchdog when the engine goes quiet, and by the runner when it restarts mid-session.
It never opens anything: every order it sends reduces a position the broker reports.
"""
from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from decimal import Decimal

from adapters.broker import Orders
from core import eventlog, flatten


class Emergency:
    def __init__(self, broker: Orders, conn: sqlite3.Connection, day: date, env: str, symbol: str, tick: Decimal,
                 requote_seconds: int, who: str):
        self.broker = broker
        self.conn = conn
        self.day = day
        self.env = env
        self.symbol = symbol
        self.tick = tick
        self.requote = timedelta(seconds=requote_seconds)
        self.who = who  # "watchdog" or "engine": the prefix of its orders and events
        self.started: datetime | None = None
        self.waves = 0
        self._wave: list[str] = []
        self._wave_at: datetime | None = None
        self._settling = flatten.Settling(symbol, self.requote)
        self._waiting_logged: str | None = None

    def held(self) -> list:
        return [p for p in self.broker.positions() if p.symbol == self.symbol and p.quantity]

    def step(self, now: datetime) -> bool:
        """One step; True once the broker holds nothing in the underlying."""
        if self.started is None:
            self.started = now
            self.broker.cancel_all()
            self._event(now, f"{self.who}_flatten", "cancelled every open order; closing what is held, leg by leg")
            return False
        states = {s.ref: s for s in self.broker.states()}
        working = [ref for ref in self._wave if ref not in states or not states[ref].done]
        if working:
            if now - self._wave_at >= self.requote:
                for ref in working:
                    self.broker.cancel(ref)
                self._wave_at = now
            return False
        positions = self.broker.positions()
        if not self._settling.ready(now, self.broker.open_orders(), positions, states):
            if self._settling.waited != self._waiting_logged:
                self._waiting_logged = self._settling.waited
                self._event(now, f"{self.who}_flatten", f"waiting before the next wave: {self._settling.waited}")
            return False
        held = [p for p in positions if p.symbol == self.symbol and p.quantity]
        if not held:
            self._event(now, f"{self.who}_flatten", "the broker holds nothing in the underlying")
            return True
        quotes = self.broker.quotes([p.con_id for p in held])
        self.waves += 1
        wave = flatten.next_wave(held, self.symbol, quotes, self.tick, f"{self.day:%Y%m%d}-{self.env}-{self.who}"
                                                                     f"{self.waves}")
        for t in wave.tickets:
            self.broker.place([t])
            eventlog.append(self.conn, eventlog.OrderRecord(
                session_date=self.day, env=self.env, at=now, gate_decision_id=None, role="flatten",
                broker_order_id=t.ref, parent_broker_order_id=None,
                legs=[{"con_id": leg.con_id, "side": leg.side} for leg in t.legs], action=t.action,
                quantity=t.quantity, order_type=t.order_type, limit_price=t.limit_price, aux_price=None, shadow=False,
            ))
        self._wave, self._wave_at = [t.ref for t in wave.tickets], now
        self._settling.sent(positions, wave.tickets)
        sent = ", ".join(f"{t.action} {t.quantity} {t.legs[0].con_id} at {t.limit_price}" for t in wave.tickets)
        self._event(now, f"{self.who}_flatten", f"wave {self.waves}: {sent or 'nothing priceable'}"
                                                + "".join(f"; {why}" for why in wave.unpriced))
        return False

    def _event(self, at: datetime, kind: str, detail: str) -> None:
        eventlog.append(self.conn, eventlog.Event(self.day, self.env, at, kind, detail))
