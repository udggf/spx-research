"""Shadow mode (KICKOFF M5): a live night where the agent decides and nothing can be sent.

    python shadow.py --env preview              # the agent decides (agent/profile.yaml filled, ANTHROPIC_API_KEY set)
    python shadow.py --env preview --rule-only  # the rule baseline decides: no model, no API cost

The IBKR connection is read-only, as for the recorder, so no order can reach the broker. Every interval the agent
(or the rule) decides; the gate checks each entry against the owner's limits; a simulator fills it at the far side
of the live quote and plays the stop, target, invalidation and time exits (`core/book.py`). Every decision, gate
check, simulated fill and closed trade goes to the event log, as on a trading night, and the rule baseline's
decision is logged beside the agent's every interval.

It needs tonight's arming (`arm.py`) and the full config, and runs the same pre-open checks as a trading night: a
failed check means no session (quotes are still recorded). It records quotes exactly as `record.py` does, so a
shadow night is also a recorded night for replay; run one or the other, not both. Start it before the entry start.
If the connection drops, the shadow session halts and the night carries on as a plain recording.

Exit 0: the night ran (or there was no session); exit 1: a bad config or profile, with the reason.
"""
from __future__ import annotations

import argparse
import sys
import time as systime
from datetime import datetime
from pathlib import Path
from typing import Callable

import record
from adapters.broker import BrokerDisconnected, MarketData
from adapters.ibkr import IbkrMarketData
from core import capital, config, eventlog, events, history, release
from core.book import SimBook
from core.clock import BRISBANE, Clock, SystemClock, at_et
from core.decision import agent, profile
from core.decision.agent import Backend
from core.decision import rule as rules
from core.engine import DecisionLoop, Night
from core.keepawake import keep_awake
from core.market import Market
from core.market_hours import MarketHours, Xnys
from core.preopen import pre_open_checks
from core.reconnect import RECONNECT_SECONDS, can_start_again, connect_until, wait_alive
from core.recorder import Recorder, RecorderError
from core.session import Session

ROOT = Path(__file__).resolve().parent
PROFILE = ROOT / "agent" / "profile.yaml"
RULE = ROOT / "agent" / "rule.yaml"


def run(
    env: str,
    config_path: Path,
    clock: Clock,
    hours: MarketHours,
    source_for: Callable[[config.Config], MarketData],
    backend_for: Callable[[profile.Profile], Backend] | None,
    code: release.Release | str,
    profile_path: Path = PROFILE,
    rule_path: Path = RULE,
    sleep: Callable[[float], None] = systime.sleep,
) -> str:
    """One shadow night; returns a one-line summary. `backend_for` None means rule-only."""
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
        return f"{day}: not a trading session (XNYS); no shadow session"
    if clock.now() >= market_hours.close:
        return f"{day}: after the {market_hours.close:%H:%M} ET close; no shadow session"

    conn = eventlog.open_log(cfg.eventlog)
    fund = capital.fund(conn, env, day, cfg.gate, simulated=True)  # the bot's own money, not the account's
    cfg = capital.night_config(cfg, fund.balance)  # tonight's max loss per trade and daily loss stop
    entry_start = at_et(day, cfg.session.entry_start)
    while True:  # the night's setup again, from the connect, when the connection drops before the open (R23)
        source = source_for(cfg)
        if not connect_until(source, conn, day, env, clock, entry_start, sleep, cfg.watchdog.heartbeat_seconds):
            conn.close()
            raise BrokerDisconnected("IB Gateway could not be reached before the entry start")
        loop: DecisionLoop | None = None
        recorder: Recorder | None = None
        again = False
        try:
            kind = source.account_kind()
            eventlog.append_recorder_event(conn, clock.now(), "started",
                                           f"{env}, {symbol}, shadow ({'agent' if prof else 'rule only'}), code "
                                           f"{release.label(code)}, config sha256 {loaded.sha256}")
            holder: dict = {}

            def on_batch(quotes, received_at):
                market = holder.get("market")
                if market is None:
                    return
                market.streamed = recorder.streamed
                if "loop" in holder:
                    holder["loop"].on_quotes(quotes, received_at)
                else:
                    market.update(quotes, received_at)  # before the loop exists: keep the latest quotes and bars

            recorder = Recorder(source, conn, clock, symbol, cfg.data, day, on_batch=on_batch)
            recorder.setup()
            market = Market(recorder.underlying_con_id, recorder.contracts, bar_seconds)
            holder["market"] = market
            while market.underlying() is None and clock.now() < entry_start:
                recorder.step()

            armings = eventlog.armings(conn, day, env)
            tonight, event_problems, event_note = _events(cfg, day)
            u = market.underlying()
            checks, last_trade = pre_open_checks(
                env, armings, loaded.sha256, kind, u.data_type if u else None, recorder.contracts,
                source.positions(), source.open_orders(), event_problems, code,
                capital.usable(loaded.config.gate, fund.balance),
            )
            night = Night(env, day, symbol, armings[-1].config_sha256 if checks.armed else None,
                          last_trade or market_hours.close, tonight)
            stamp = agent.Stamp(conn, day, env, shadow=True)
            the_agent = None
            if prof is not None:
                the_agent = agent.Agent(backend, prof, cfg.agent.deadline_seconds,
                                        cfg.agent.max_spend_per_night_usd, stamp, clock,
                                        spent=agent.spent_tonight(conn, day, env))
            loop = DecisionLoop(
                cfg=cfg, night=night, conn=conn, market=market, book=SimBook(), session=Session(cfg.session, day),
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
            loop.start(clock.now(), checks)
            while clock.now() < market_hours.close:
                recorder.step()
                loop.tick(clock.now())
        except BrokerDisconnected as exc:
            again = can_start_again(loop, conn, day, env, clock, entry_start, exc)  # nothing decided yet (R23)
            if not again:
                if loop is not None:
                    loop._halt(clock.now(), f"broker connection lost: {exc}")
                raise
        except Exception as exc:
            eventlog.append_recorder_event(conn, clock.now(), "failed", f"{type(exc).__name__}: {exc}")
            raise
        finally:
            if loop is not None and not again:
                loop.finish(clock.now())
            if recorder is not None:
                try:
                    recorder.stop()
                except Exception as exc:  # the connection may already be gone
                    eventlog.append_recorder_event(conn, clock.now(), "stop_failed", f"{type(exc).__name__}: {exc}")
            source.close()
            if not again:
                conn.close()
        if again:
            wait_alive(conn, day, env, clock, sleep, RECONNECT_SECONDS, cfg.watchdog.heartbeat_seconds)
            continue
        trades = len(loop.book.closed)
        return (f"{day}: shadow night done, {loop.session.state.value}, {trades} simulated trades, realised "
                f"{loop.book.realised_pnl} USD; recorded {recorder.rows} quote rows")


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
    parser = argparse.ArgumentParser(description="Run tonight in shadow: decisions logged, nothing sent.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--rule-only", action="store_true", help="the rule baseline decides; no model is called")
    parser.add_argument("--profile", type=Path, default=PROFILE,
                        help="the agent profile (default: the release's agent/profile.yaml; for testing, e.g. "
                             "agent/profile.local.yaml for the Qwen on this computer)")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    clock = SystemClock()

    def source_for(cfg):
        return IbkrMarketData(cfg.gateway, cfg.gateway.engine_client_id,
                              config.DATA_TYPE_CODES[cfg.data.market_data_type])

    backend_for = None if args.rule_only else agent.backend_for
    try:
        with keep_awake():
            try:
                result = run(args.env, config_path, clock, Xnys(), source_for, backend_for,
                             release.running(ROOT), args.profile)
            except BrokerDisconnected as exc:
                print(f"SHADOW ({args.env}): {exc}; the shadow session halted, recording the rest of the night",
                      file=sys.stderr)
                result = record.run_until_close(args.env, config_path, clock, Xnys(), source_for,
                                                release.describe(ROOT), systime.sleep)
    except (config.ConfigError, RecorderError, agent.BackendError) as exc:
        print(f"SHADOW STOPPED ({args.env}): {exc}", file=sys.stderr)
        return 1
    now: datetime = clock.now()
    print(f"{result} (at {now:%H:%M} ET / {now.astimezone(BRISBANE):%H:%M} Brisbane)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
