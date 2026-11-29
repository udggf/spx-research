"""The watchdog (SPEC §3, §10, KICKOFF M7): a separate process, with its own client ID, that flattens when the
engine cannot.

    python watchdog.py --env preview

It starts with the engine and watches until the close. It trips, once, when:

- the engine's heartbeat (written every `watchdog.heartbeat_seconds`) is older than `watchdog.stale_seconds` while
  the night is unfinished: the engine has crashed, hung or lost its connection; or
- the broker still holds anything in the underlying `watchdog.stale_seconds` after the flatten time, and the engine
  is not flattening it: its heartbeat is stale, or it has declared the night over.

One flattener at a time: while the engine is alive and flattening, the flatten is its own, and the watchdog waits
(two flatteners, each blind to the other's orders, overshoot into naked short options). The night counts as over
only when the engine wrote a final state of report, off or no session; a crash that writes its final state in the
middle of a flatten leaves the watchdog watching.

Tripping writes a `watchdog_halt` event (from then on the engine, alive or restarted, sends nothing more), cancels
every open order on the account, and closes what is held leg by leg, short legs first, at marketable prices
(`core/emergency.py`). It never re-arms. It acts only once it knows tonight's minimum tick, from the contracts the engine recorded; without
that it logs that it cannot price and cancels nothing, so the broker-held stops, targets and close-outs stay in
place.

Exit 0 when the close comes or the night is flat after a trip; exit 1 on a bad config.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import time as systime
from datetime import date, datetime, timedelta
from pathlib import Path

from adapters.broker import BrokerDisconnected, Orders
from adapters.ibkr import IbkrOrders
from core import config, eventlog
from core.clock import BRISBANE, Clock, SystemClock, at_et
from core.emergency import Emergency
from core.market_hours import MarketHours, Xnys

ROOT = Path(__file__).resolve().parent
POLL_SECONDS = 1.0
RECONNECT_SECONDS = 30
DONE = ("report", "off", "no_session")  # the engine's states once a night is over


def recorded_tick(conn: sqlite3.Connection, symbol: str, day: date):
    from decimal import Decimal
    ticks = {c.min_tick for c in eventlog.contracts_expiring(conn, symbol, day.strftime("%Y%m%d"))}
    return Decimal(repr(ticks.pop())) if len(ticks) == 1 and None not in ticks else None


class Watchdog:
    def __init__(self, cfg: config.Config, broker: Orders, conn: sqlite3.Connection, clock: Clock, day: date):
        self.cfg = cfg
        self.broker = broker
        self.conn = conn
        self.clock = clock
        self.day = day
        self.symbol = cfg.underlyings[0]
        self.stale = timedelta(seconds=cfg.watchdog.stale_seconds)
        self.flatten_at = at_et(day, cfg.session.flatten)
        self.tripped: str | None = None
        self.emergency: Emergency | None = None
        self.flat = False
        self._unpriced_logged = False

    def finished(self) -> bool:
        """The engine ended the night cleanly: a final state of report, off or no session."""
        return any(kind == "final_state" and detail.split(";")[0].strip() in DONE
                   for _, kind, detail in eventlog.events_for(self.conn, self.day, self.cfg.mode))

    def step(self) -> None:
        now = self.clock.now()
        if self.tripped is None:
            reason = self._reason(now)
            if reason is None:
                return
            self.tripped = reason
            self._event(now, "watchdog_halt", reason)
        if self.flat:
            return
        if self.emergency is None:
            tick = recorded_tick(self.conn, self.symbol, self.day)
            if tick is None:
                if not self._unpriced_logged:
                    self._unpriced_logged = True
                    self._event(now, "watchdog", "no minimum tick recorded for today's options: cannot price a close,"
                                                 " so nothing is cancelled; the broker-held exits stay in place")
                return
            self.emergency = Emergency(self.broker, self.conn, self.day, self.cfg.mode, self.symbol, tick,
                                       self.cfg.orders.requote_seconds, "watchdog")
        self.flat = self.emergency.step(now)

    def _reason(self, now: datetime) -> str | None:
        beat = eventlog.latest_heartbeat(self.conn, self.day, self.cfg.mode)
        stale = beat is None or now - beat[0] > self.stale
        if beat is not None and stale and beat[1] not in DONE and not self.finished():
            return f"no engine heartbeat for {(now - beat[0]).total_seconds():.0f} s (last state {beat[1]})"
        engine_flattening = not stale and beat[1] not in DONE
        if now > self.flatten_at + self.stale and not engine_flattening:
            held = [p for p in self.broker.positions() if p.symbol == self.symbol and p.quantity]
            if held:
                return (f"{len(held)} positions in {self.symbol} still held {self.cfg.watchdog.stale_seconds} s after"
                        f" the flatten time")
        return None

    def _event(self, at: datetime, kind: str, detail: str) -> None:
        eventlog.append(self.conn, eventlog.Event(self.day, self.cfg.mode, at, kind, detail))


def run(env: str, config_path: Path, clock: Clock, hours: MarketHours, broker: Orders,
        sleep=systime.sleep) -> str:
    """Watch until the close (or until flat after a trip). A lost connection is retried until the close."""
    cfg = config.load(config_path, env).config
    day = clock.now().date()
    market = hours.hours(day)
    if market is None:
        return f"{day}: not a trading session; nothing to watch"
    conn = eventlog.open_log(cfg.eventlog)
    dog = Watchdog(cfg, broker, conn, clock, day)
    connected = False
    try:
        while clock.now() < market.close and not dog.flat:
            try:
                if not connected:
                    broker.connect()
                    kind = broker.account_kind()
                    if kind != config.ACCOUNT_FOR[env]:
                        raise config.ConfigError(f"the watchdog reached a {kind} account; it must be "
                                                 f"{config.ACCOUNT_FOR[env]}")
                    connected = True
                broker.wait(POLL_SECONDS)
                dog.step()
            except BrokerDisconnected as exc:
                connected = False
                eventlog.append(conn, eventlog.Event(day, env, clock.now(), "watchdog", f"connection lost: {exc}"))
                sleep(RECONNECT_SECONDS)
    finally:
        broker.close()
        conn.close()
    if dog.tripped:
        return f"{day}: the watchdog tripped ({dog.tripped}); flat: {dog.flat}"
    return f"{day}: the watchdog never needed to act"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Watch the engine; cancel, flatten and halt if it goes quiet.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    clock = SystemClock()
    try:
        cfg = config.load(config_path, args.env).config
        broker = IbkrOrders(cfg.gateway, cfg.underlyings[0], client_id=cfg.gateway.watchdog_client_id)
        result = run(args.env, config_path, clock, Xnys(), broker)
    except config.ConfigError as exc:
        print(f"WATCHDOG STOPPED ({args.env}): {exc}", file=sys.stderr)
        return 1
    now = clock.now()
    print(f"{result} (at {now:%H:%M} ET / {now.astimezone(BRISBANE):%H:%M} Brisbane)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
