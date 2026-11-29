"""Getting the engine's connection back before the open (review R23), for run.py and shadow.py alike.

Before the session leaves pre-open nothing has been sent, so a dropped connection can be connected again and the
night's setup run from the start; after that, each runner keeps its own rules (a paper night flattens and halts).
"""
from __future__ import annotations

import math
import sqlite3
from datetime import date, datetime, timedelta
from typing import Callable

from adapters.broker import BrokerDisconnected, MarketData
from core import eventlog
from core.clock import Clock
from core.session import State

RECONNECT_SECONDS = 30  # the pace of connection attempts, not a trading limit


def before_the_open(loop, conn: sqlite3.Connection, day: date, env: str) -> bool:
    """Nothing can have been sent yet: the session has not left pre-open and no watchdog has tripped."""
    return (loop is None or loop.session.state is State.PRE_OPEN) and not eventlog.watchdog_halts(conn, day, env)


def wait_alive(conn: sqlite3.Connection, day: date, env: str, clock: Clock, sleep: Callable[[float], None],
               seconds: float, every: float) -> None:
    """Wait, heartbeating as "reconnecting", so the watchdog knows the engine is alive: before the open nothing is
    held, and a watchdog trip would end the night that a reconnect can still start."""
    for _ in range(max(1, math.ceil(seconds / every))):
        eventlog.append(conn, eventlog.Heartbeat(day, env, clock.now(), "reconnecting"))
        sleep(min(every, seconds))


def connect_until(source: MarketData, conn: sqlite3.Connection, day: date, env: str, clock: Clock,
                  entry_start: datetime, sleep: Callable[[float], None], every: float) -> bool:
    """Connect, retrying a gateway that is not up yet (login, 2FA, its daily restart) until the entry start; False
    if it never came. Once the engine has heartbeated tonight it heartbeats while it waits (wait_alive)."""
    while True:
        try:
            source.connect()
            return True
        except BrokerDisconnected as exc:
            eventlog.append(conn, eventlog.Event(day, env, clock.now(), "connection", f"cannot connect: {exc}"))
            if clock.now() + timedelta(seconds=RECONNECT_SECONDS) >= entry_start:
                return False
            if eventlog.latest_heartbeat(conn, day, env) is not None:
                wait_alive(conn, day, env, clock, sleep, RECONNECT_SECONDS, every)
            else:
                sleep(RECONNECT_SECONDS)


def can_start_again(loop, conn: sqlite3.Connection, day: date, env: str, clock: Clock, entry_start: datetime,
                    exc: Exception) -> bool:
    """After a lost connection: True, and logged, when the night's setup can run again before the entry start."""
    if not before_the_open(loop, conn, day, env) or clock.now() + timedelta(seconds=RECONNECT_SECONDS) >= entry_start:
        return False
    eventlog.append(conn, eventlog.Event(day, env, clock.now(), "connection",
                                         f"lost before the open ({exc}): connecting again from the start; nothing was"
                                         " sent"))
    return True
