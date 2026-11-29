"""A trading night (KICKOFF M7): the agent decides, the gate checks, the order manager places the orders.

    python run.py --env preview               # Preview: the paper account
    python run.py --env preview --rule-only   # the rule baseline decides (plumbing tests; it never trades yet)

Prod (`--env prod`, the live account) runs only a release the owner promoted, started by the owner on the Prod
host; never from a Claude session (CLAUDE.md).

Two connections to IB Gateway: market data read-only (`gateway.engine_client_id`) and orders on their own client ID
(`gateway.order_client_id`); run `watchdog.py` beside it with the third. Before the session, SPEC §4's pre-open
checks: armed, config unchanged, both connections on the account the environment expects, real-time data, today's
expiry loaded, and nothing already held or working. Then the decision loop runs to the close: entries go out as
brackets with a close-out held at IBKR; at the flatten time everything is closed and the zero check (no option, no
share) is made with the broker. Quotes are recorded as by `record.py`. The night's report is printed at the end.

Restarted mid-session (tonight's session had started and the broker holds positions or orders): it does not resume.
It cancels every order, closes everything leg by leg and halts (SPEC §9: unexplained state → flatten and halt).
A lost connection halts the session; on reconnecting it does the same flatten. Until then the broker-held exits
and close-out protect the positions, and the watchdog acts if it can reach the gateway.

Exit 0: the night ran, or there was no session; exit 1: a bad config or profile.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import time as systime
from datetime import date
from pathlib import Path
from typing import Callable

from adapters.broker import BrokerDisconnected, MarketData, Orders
from adapters.ibkr import IbkrMarketData, IbkrOrders
from core import capital, config, eventlog, events, history, release, report
from core.clock import BRISBANE, Clock, SystemClock, at_et
from core.decision import agent, profile
from core.decision.agent import Backend
from core.decision import rule as rules
from core.emergency import Emergency
from core.engine import DecisionLoop, Night
from core.keepawake import keep_awake
from core.market import Market
from core.market_hours import MarketHours, Xnys
from core.orders import OrderManager
from core.preopen import pre_open_checks
from core.reconnect import RECONNECT_SECONDS, can_start_again, connect_until, wait_alive
from core.recorder import Recorder, RecorderError
from core.session import Session

ROOT = Path(__file__).resolve().parent
PROFILE = ROOT / "agent" / "profile.yaml"
RULE = ROOT / "agent" / "rule.yaml"


class WrongAccount(Exception):
    """A connection reached an account of another kind than the environment's (rule 9): nothing may be sent."""


def check_account(env: str, connection: str, kind: str) -> None:
    expected = config.ACCOUNT_FOR[env]
    if kind != expected:
        raise WrongAccount(f"rule 9: the {env} engine's {connection} connection reached a {kind} account; it must be "
                           f"{expected}. Nothing was cancelled or sent.")


def session_started(conn: sqlite3.Connection, day: date, env: str) -> bool:
    return any(kind == "state" and detail.startswith("pre_open → trading")
               for _, kind, detail in eventlog.events_for(conn, day, env))


def run(
    env: str,
    config_path: Path,
    clock: Clock,
    hours: MarketHours,
    source_for: Callable[[config.Config], MarketData],
    orders_for: Callable[[config.Config, Market], Orders],
    backend_for: Callable[[profile.Profile], Backend] | None,
    code: release.Release | str,
    profile_path: Path = PROFILE,
    sleep: Callable[[float], None] = systime.sleep,
    rule_path: Path = RULE,
) -> str:
    loaded = config.load(config_path, env)
    cfg = loaded.config
    the_rule = rules.load(rule_path)
    symbol = cfg.underlyings[0]
    if backend_for is not None:
        prof = profile.load(profile_path, ROOT)
        backend = backend_for(prof)  # a missing API key stops here, before anything connects
        bar_seconds, lookback, prompt = prof.bar_seconds, prof.bars_lookback, prof.prompt
    else:
        prof = None
        settings = profile.load_bundle(profile_path)
        bar_seconds, lookback, prompt = settings.bar_seconds, settings.bars_lookback, ""
    # the rule menu (owner, 3 November 2026), read before anything connects: a broken menu stops here
    the_menu = rules.load_menu(rule_path) if prof is not None and prof.decides == "menu" else None
    day = clock.now().date()
    market_hours = hours.hours(day)
    if market_hours is None:
        return f"{day}: not a trading session (XNYS); no session"
    if clock.now() >= market_hours.close:
        return f"{day}: after the {market_hours.close:%H:%M} ET close; no session"

    conn = eventlog.open_log(cfg.eventlog)
    fund = capital.fund(conn, env, day, cfg.gate, simulated=False)  # the bot's own money, not the account's
    cfg = capital.night_config(cfg, fund.balance)  # tonight's max loss per trade and daily loss stop
    entry_start = at_et(day, cfg.session.entry_start)
    while True:  # the night's setup again, from the connect, when the connection drops before the open (R23)
        source = source_for(cfg)
        if not connect_until(source, conn, day, env, clock, entry_start, sleep, cfg.watchdog.heartbeat_seconds):
            eventlog.append(conn, eventlog.Event(day, env, clock.now(), "no_session",
                                                 "IB Gateway could not be reached before the entry start"))
            text = report.night(conn, day, env)
            conn.close()
            return text
        broker: Orders | None = None
        loop: DecisionLoop | None = None
        recorder: Recorder | None = None
        lost: str | None = None
        again = False
        try:
            kind = source.account_kind()
            check_account(env, "market-data", kind)
            eventlog.append_recorder_event(conn, clock.now(), "started", f"{env}, {symbol}, trading night "
                                           f"({'agent' if prof else 'rule only'}), code {release.label(code)}, config sha256 "
                                           f"{loaded.sha256}")
            holder: dict = {}

            def on_batch(quotes, received_at):
                market = holder.get("market")
                if market is None:
                    return
                market.streamed = recorder.streamed
                if "loop" in holder:
                    holder["loop"].on_quotes(quotes, received_at)
                else:
                    market.update(quotes, received_at)

            recorder = Recorder(source, conn, clock, symbol, cfg.data, day, on_batch=on_batch)
            recorder.setup()
            market = Market(recorder.underlying_con_id, recorder.contracts, bar_seconds)
            holder["market"] = market
            broker = orders_for(cfg, market)
            broker.connect()
            order_kind = broker.account_kind()
            check_account(env, "order", order_kind)  # before anything below can cancel, flatten or send
            while market.underlying() is None and clock.now() < entry_start:
                recorder.step()

            armings = eventlog.armings(conn, day, env)
            tonight, event_problems, event_note = _events(cfg, day)
            u = market.underlying()
            positions, open_orders = source.positions(), source.open_orders()
            checks, last_trade = pre_open_checks(
                env, armings, loaded.sha256, kind if kind == order_kind else "mismatched",
                u.data_type if u else None, recorder.contracts, positions, open_orders, event_problems, code,
                capital.usable(loaded.config.gate, fund.balance),
            )
            restarted = not checks.flat and session_started(conn, day, env)
            night = Night(env, day, symbol, armings[-1].config_sha256 if checks.armed else None,
                          last_trade or market_hours.close, tonight)
            stamp = agent.Stamp(conn, day, env, shadow=False)
            the_agent = None
            if prof is not None:
                the_agent = agent.Agent(backend, prof, cfg.agent.deadline_seconds,
                                        cfg.agent.max_spend_per_night_usd, stamp, clock,
                                        spent=agent.spent_tonight(conn, day, env))
            book = OrderManager(broker, cfg, conn, day, env, symbol)
            loop = DecisionLoop(
                cfg=cfg, night=night, conn=conn, market=market, book=book, session=Session(cfg.session, day),
                rule=agent.RuleDecider(the_rule, stamp, clock, symbol), agent=the_agent, prompt=prompt,
                bars_lookback=lookback, config_sha256=lambda: config.file_sha256(config_path), asynchronous=True,
                menu=the_menu,
            )
            holder["loop"] = loop
            recorder.keep = loop.in_use  # held and working options stay streamed wherever the band moves
            recorder.on_notices = loop.on_notices  # IB Gateway losing IBKR stops new entries (R24)
            loop._event(clock.now(), "events", event_note)
            loop._event(clock.now(), "limits", capital.describe(fund, cfg.gate))
            carried = history.warm(conn, day, symbol, hours, bar_seconds, the_rule, the_menu)  # earlier sessions
            if carried:
                loop._event(clock.now(), "history", carried)
            if u is None and clock.now() >= entry_start:  # say why the data check fails (review, low)
                loop._event(clock.now(), "late_start", f"started at {clock.now():%H:%M} ET, after the "
                            f"{entry_start:%H:%M} entry start, before any {symbol} quote arrived: the "
                            "market-data check fails for that, not for the data type")
            if restarted:
                loop._halt(clock.now(), "restarted mid-session with positions or orders at the broker: flattening")
                _emergency(broker, conn, day, env, symbol, market, cfg, clock, recorder, market_hours.close, loop)
            else:
                loop.start(clock.now(), checks)
            while clock.now() < market_hours.close:
                recorder.step()
                loop.tick(clock.now())
        except WrongAccount as exc:
            eventlog.append(conn, eventlog.Event(day, env, clock.now(), "no_session", str(exc)))
        except BrokerDisconnected as exc:
            again = can_start_again(loop, conn, day, env, clock, entry_start, exc)  # nothing traded yet (R23)
            if not again:
                lost = str(exc)
            if lost is not None and loop is not None:
                try:
                    loop._halt(clock.now(), f"broker connection lost: {exc}")
                except BrokerDisconnected:
                    pass  # the halt is logged; its flatten waits for the reconnect below
        except Exception as exc:
            eventlog.append_recorder_event(conn, clock.now(), "failed", f"{type(exc).__name__}: {exc}")
            raise
        finally:
            if lost is not None and loop is not None and broker is not None:
                _reconnect_and_flatten(source, broker, conn, day, env, symbol, loop.market, cfg, clock,
                                       market_hours.close, sleep, loop)
            if loop is not None and not again:
                try:
                    loop.finish(clock.now())
                except BrokerDisconnected as exc:  # the gateway never came back: what IBKR holds stays with IBKR
                    eventlog.append(conn, eventlog.Event(
                        day, env, clock.now(), "disconnect",
                        f"could not finish the night with the broker ({exc}): its exits and close-out stay at IBKR, "
                        "and the watchdog keeps watching"))
            if recorder is not None:
                try:
                    recorder.stop()
                except Exception as exc:  # the connection may already be gone
                    eventlog.append_recorder_event(conn, clock.now(), "stop_failed", f"{type(exc).__name__}: {exc}")
            source.close()
            if broker is not None:
                try:
                    broker.close()
                except BrokerDisconnected:
                    pass
        if again:
            wait_alive(conn, day, env, clock, sleep, RECONNECT_SECONDS, cfg.watchdog.heartbeat_seconds)
            continue
        text = report.night(conn, day, env)
        conn.close()
        return text



def _emergency(broker, conn, day, env, symbol, market, cfg, clock, recorder, close, loop) -> None:
    """The restart flatten: heartbeats keep going (the engine is alive and flattening, so the watchdog waits), and
    if the watchdog has tripped it owns the flatten and the engine sends nothing."""
    tick = market.min_tick
    if tick is None:
        eventlog.append(conn, eventlog.Event(day, env, clock.now(), "engine_flatten",
                                             "no single minimum tick: cannot price a close; the broker-held exits"
                                             " stay in place"))
        return
    em = Emergency(broker, conn, day, env, symbol, tick, cfg.orders.requote_seconds, "engine")
    while clock.now() < close:
        loop._heartbeat(clock.now(), "flatten")  # not "no_session": the watchdog must act if this flatten dies
        if loop.watchdog_took_over(clock.now()) or em.step(clock.now()):
            return
        recorder.step()


def _reconnect_and_flatten(source, broker, conn, day, env, symbol, market, cfg, clock, close, sleep, loop) -> None:
    """Back from a lost connection: flatten as the restart does, unless the watchdog took over while it was gone."""
    while clock.now() < close:
        try:
            sleep(RECONNECT_SECONDS)
            source.connect()
            broker.connect()
            check_account(env, "market-data", source.account_kind())
            check_account(env, "order", broker.account_kind())
            tick = market.min_tick
            if tick is None:
                return
            em = Emergency(broker, conn, day, env, symbol, tick, cfg.orders.requote_seconds, "engine")
            while clock.now() < close:
                loop._heartbeat(clock.now(), "flatten")
                if loop.watchdog_took_over(clock.now()) or em.step(clock.now()):
                    return
                broker.wait(1.0)
            return
        except WrongAccount as exc:
            eventlog.append(conn, eventlog.Event(day, env, clock.now(), "engine_flatten", f"not flattening: {exc}"))
            return
        except BrokerDisconnected as exc:
            eventlog.append(conn, eventlog.Event(day, env, clock.now(), "disconnect", f"reconnect failed: {exc}"))


def _events(cfg: config.Config, day) -> tuple[tuple, list[str], str]:
    """Tonight's market events, what stops the session (fail closed), and a line for the log."""
    try:
        calendar = events.load(events.resolve(cfg.events.calendar, ROOT))
    except config.ConfigError as exc:
        return (), [str(exc)], f"event calendar unreadable: {exc}"
    tonight = calendar.on(day)
    problems = events.problems(calendar, cfg.events.rules, day)
    listed = "; ".join(f"{e.type} {e.at:%H:%M}" if e.at else f"{e.type} (no time)" for e in tonight) or "none"
    return tonight, problems, (f"tonight: {listed}; calendar complete through {calendar.complete_through},"
                               f" sha256 {calendar.sha256[:12]}" + "".join(f"; {p}" for p in problems))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run tonight's session: the agent decides, the gate checks, orders go "
                                                 "to IBKR.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--rule-only", action="store_true", help="the rule baseline decides; no model is called")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    clock = SystemClock()

    def source_for(cfg):
        return IbkrMarketData(cfg.gateway, cfg.gateway.engine_client_id,
                              config.DATA_TYPE_CODES[cfg.data.market_data_type])

    def orders_for(cfg, market):
        return IbkrOrders(cfg.gateway, cfg.underlyings[0])

    backend_for = None if args.rule_only else agent.backend_for
    try:
        with keep_awake():
            result = run(args.env, config_path, clock, Xnys(), source_for, orders_for, backend_for,
                         release.running(ROOT))
    except (config.ConfigError, RecorderError, agent.BackendError, BrokerDisconnected) as exc:
        print(f"ENGINE STOPPED ({args.env}): {exc}", file=sys.stderr)
        return 1
    now = clock.now()
    print(result)
    print(f"(at {now:%H:%M} ET / {now.astimezone(BRISBANE):%H:%M} Brisbane)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
