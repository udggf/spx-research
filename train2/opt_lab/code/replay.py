"""Replay a recorded night through the same decision loop, gate and simulated fills (SPEC §11, KICKOFF M8).

    python replay.py --env preview --day 2026-11-02 --rule-only     # the rule baseline decides: free
    python replay.py --env preview --day 2026-11-02                 # re-uses the agent answers a shadow night logged
    python replay.py --env preview --day 2026-11-02 --fresh-agent   # asks the model again: costs money

The night's quotes are read from the event log (`--log`, default the config's) and fed in the order they arrived,
with a manual clock ticking every second, to the decision loop that runs live. Fills are simulated at the far side
of the recorded quote (`core/book.py`). Everything the replay decides goes to its own log (`--out`, default
`replay/<day>-<mode>-<time>.db`, never the night's own log), and the night's report is printed.

The agent's answers are not repeatable, so by default a replay re-uses the answers the night's log holds: it
decides at the live night's own decision times (on the first whole second at or after each), uses each answer only
for the decision it was asked for (never one asked for later), and acts on it after the latency it had live, so it
never knows sooner than the live night did. `--fresh-agent` is a new run of the model on old data (the research
bench's job), logged in full so it can itself be replayed; its answers arrive instantly, as there is no live
latency to re-use.

A night recorded on delayed data (about 15 minutes behind the market) is replayed with its quotes treated as
real-time so the agent and the gate can run at all; the replay log and the report say so on their first line.
Delayed nights test the plumbing and give rough research; they are never evidence for promotion.

`--shift-delayed` moves delayed quotes back by the delay measured from the night's own exchange trade times
(`core/delay.py`), or `--delay-seconds` by a figure you give, so a delayed night's schedule (entry times, exits, event
windows, the flatten) meets the prices it was meant for; the live quotes and the log stay as they are.

`--spot-from-options` works out SPY's price from the real-time option quotes (`core/parity.py`), for a night when
SPY's quotes came late while the options came real-time (30 October); the report says so on its first line.

A night live would not have armed (its session times against that day's hours, an early close included; the event
calendar as it is now not covering it; the gateway restart inside the session) is replayed as live would have run it:
no session, with the reasons in the log, so neither a replay nor the bench scores trades live could not have made.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

from adapters.replay import DATA_TYPES, ReplayError, batches, first_arrival, load_night
from core import band, capital, config, delay, eventlog, events, gate, history, report
from core.book import SimBook
from core.clock import ET, ManualClock
from core.decision import agent, profile
from core.decision.agent import Backend
from core.decision import rule as rules
from core.engine import DecisionLoop, Night
from core.market import Market
from core.market_hours import MarketHours, Xnys
from core.parity import ParitySpot
from core.preopen import last_trade_time, night_refusals
from core.session import PreOpenChecks, Session

ROOT = Path(__file__).resolve().parent
PROFILE = ROOT / "agent" / "profile.yaml"
RULE = ROOT / "agent" / "rule.yaml"
MATCH_SECONDS = 2.0  # how far after a logged decision the replay's may fall and still re-use its answer
REAL_TIME = 1


def replay(
    cfg: config.Config,
    config_sha256: str,
    day: date,
    source: sqlite3.Connection,
    out: sqlite3.Connection,
    hours: MarketHours,
    bar_seconds: int,
    bars_lookback: int,
    prompt: str = "",
    backend: Backend | None = None,
    agent_profile: profile.Profile | None = None,
    mode: str = "rule only",
    source_name: str = "",
    the_rule: rules.Rule | None = None,
    spot_from_options: bool = False,
    delayed_shift: timedelta | None = None,
    bench_structures: tuple[str, ...] = (),
    menu: rules.Menu | None = None,
) -> DecisionLoop:
    """Run one recorded night; returns the finished loop. Records go to `out`, under the config's environment.
    `spot_from_options`: SPY's price is worked out from the real-time option quotes (core/parity.py) and the recorded
    SPY quotes are not used, for a night whose SPY quotes came late while its options came real-time.
    `delayed_shift`: delayed quotes are moved back by this much, to the moment their prices were true (bridge 3,
    core/delay.py), so the night's schedule meets the prices it was meant for.
    `bench_structures`: bench-only credit structures a bench candidate turned on (core/gate.py); the night is
    labelled, and every result from them says it is bench only.
    `menu`: the rule menu, for an agent whose profile says `decides: menu`; such a night decides on its interval, so
    the setups see every bar, and each logged answer is matched to the offer it answered."""
    env, symbol = cfg.mode, cfg.underlyings[0]
    the_rule = the_rule or rules.StandAside()
    recorded = load_night(source, day, symbol)
    market_hours = hours.hours(day)
    if market_hours is None:
        raise ReplayError(f"{day} is not a trading session")
    market = Market(recorded.underlying_con_id, recorded.contracts, bar_seconds)
    by_strike: dict[float, list[int]] = {}
    for c in recorded.contracts:
        by_strike.setdefault(c.strike, []).append(c.con_id)
    tracker = band.Tracker(by_strike, cfg.data.strike_band_half_width, cfg.data.recentre_move,
                           cfg.data.max_market_data_lines)
    last_trade = last_trade_time(recorded.contracts)
    try:  # the calendar as it is now, judged for that night as arming would judge it
        calendar = events.load(events.resolve(cfg.events.calendar, ROOT))
        tonight = calendar.on(day)
        event_problems = events.problems(calendar, cfg.events.rules, day)
        event_note = (f"; market events {', '.join(e.type for e in tonight) or 'none'} (calendar complete through "
                      f"{calendar.complete_through})")
    except config.ConfigError as exc:
        tonight, event_note, event_problems = (), f"; no event calendar ({exc})", [f"no event calendar: {exc}"]
    refusals = night_refusals(cfg, day, market_hours, event_problems)  # live would not arm: no session (R21)
    first = recorded.first if delayed_shift is None else first_arrival(source, day, delayed_shift)
    clock = ManualClock(first)
    stamp = agent.Stamp(out, day, env, shadow=True)
    the_agent = None
    if backend is not None:
        the_agent = agent.Agent(backend, agent_profile, cfg.agent.deadline_seconds,
                                cfg.agent.max_spend_per_night_usd, stamp, clock)
    logged = isinstance(backend, agent.ReplayBackend)  # decide when live did; each answer after its live latency
    on_menu = agent_profile is not None and agent_profile.decides == "menu"
    loop = DecisionLoop(
        cfg=cfg, night=Night(env, day, symbol, config_sha256, last_trade or market_hours.close, tonight), conn=out,
        market=market, book=SimBook(), session=Session(cfg.session, day),
        rule=agent.RuleDecider(the_rule, stamp, clock, symbol), agent=the_agent, prompt=prompt,
        bars_lookback=bars_lookback, config_sha256=lambda: config_sha256,
        schedule=backend.decision_times if logged and not on_menu else None,
        worker=agent.ClockExecutor(clock, lambda: backend.last_latency) if logged else None,
        bench_structures=bench_structures, menu=menu,
    )
    carried = history.warm(source, day, symbol, hours, bar_seconds, the_rule, menu)  # earlier sessions, never later
    if carried:
        loop._event(first, "history", carried)
    types = ", ".join(f"{DATA_TYPES.get(t, t)} {n:,}" for t, n in sorted(recorded.data_types.items()))
    delayed = recorded.delayed
    note = ("DELAYED NIGHT: quotes about 15 minutes behind the market, treated as real-time for this replay;"
            " not evidence for promotion. " if delayed else "")
    parity = ParitySpot(recorded.contracts, cfg.gate.max_quote_age_seconds) if spot_from_options else None
    if parity is not None:
        note += ("SPY'S PRICE DERIVED from the real-time option quotes (put-call parity at the strike nearest the"
                 " money); the recorded SPY quotes are not used. ")
    if bench_structures:
        note += (f"SELLS {', '.join(s.upper() for s in bench_structures)}: {gate.BENCH_LABEL.upper()}; priced at the"
                 " far side in the simulated book. ")
    if delayed_shift is not None:
        note += (f"DELAYED QUOTES SHIFTED back {delay.label(delayed_shift)} to the moment their prices were true;"
                 " live quotes unchanged. ")
    loop._event(first, "replay",
                f"{note}Replay of {source_name or 'a recorded night'}: {recorded.quote_rows:,} quotes"
                f" {recorded.first:%H:%M:%S}–{recorded.last:%H:%M:%S} ET ({types}); decisions by {mode};"
                f" fills simulated at the far side; answers arrive "
                f"{'after their logged latency' if logged else 'instantly'}{event_note}")
    if refusals:
        loop._event(first, "refused", "live would not arm this night: " + "; ".join(refusals))
    g = cfg.gate  # the night's limits: from the starting fund here, from the running balance on the bench
    loop._event(first, "limits", f"max loss per trade {g.max_loss_per_trade:.2f} USD, daily loss stop "
                                 f"{g.daily_loss_stop:.2f} USD")
    loop.start(first, PreOpenChecks(
        armed=not refusals, config_unchanged=True, account_matches_mode=True, data_real_time=True,
        expiry_loaded=last_trade is not None and market.min_tick is not None, flat=True,
        events_known=not event_problems, release_matches=True,
        fund_left=g.max_loss_per_trade > 0 and g.daily_loss_stop > 0,
    ))
    tick = first.replace(microsecond=0) + timedelta(seconds=1)
    unplaced: list = []  # (time, quote, why) of underlying quotes the band could not be placed around
    for at, quotes in batches(source, day, delayed_shift):
        if at > market_hours.close:  # a live night ends at the close (run.py); quotes after it are not the night's
            break
        while tick < at:  # quotes stamped exactly on a second are seen by that second's tick (rule 4: at or before)
            clock.set(max(tick, clock.now()))
            loop.tick(clock.now())
            tick += timedelta(seconds=1)
        clock.set(max(at, clock.now()))
        if parity is not None:  # causal: from the option quotes that have arrived by now (rule 4)
            options = [q for q in quotes if q.con_id != recorded.underlying_con_id]
            parity.update(options, at)
            derived = parity.quote(recorded.underlying_con_id, at) if options else None
            quotes = options + ([derived] if derived is not None else [])
        if delayed:
            quotes = [q if q.data_type == REAL_TIME else replace(q, data_type=REAL_TIME) for q in quotes]
        spot = [q for q in quotes if q.con_id == recorded.underlying_con_id]
        if spot:
            centre = band.mid(spot[-1].bid, spot[-1].ask)
            if centre is not None:
                try:
                    tracker.update(centre, loop.in_use())
                except band.BandError as exc:  # a quote no strike is near (a stub quote outside the session):
                    unplaced.append((at, spot[-1], exc))  # the band stays where it was, and the night says so
                else:
                    market.streamed = tracker.streamed
        loop.on_quotes(quotes, clock.now())
    while tick <= market_hours.close:
        clock.set(max(tick, clock.now()))
        loop.tick(clock.now())
        tick += timedelta(seconds=1)
    if unplaced:
        at, q, why = unplaced[0]
        inside = sum(1 for t, _, _ in unplaced if market_hours.open <= t <= market_hours.close)
        loop._event(clock.now(), "band", f"{len(unplaced)} {symbol} quotes had no strikes near them ({inside} during the "
                                         f"session); the band stayed where it was. First: {q.bid}/{q.ask} at "
                                         f"{at:%H:%M:%S} ET: {why}")
    loop.finish(max(market_hours.close, clock.now()))
    return loop


def measured_delay(source: sqlite3.Connection, day: date) -> timedelta:
    """The night's delay from its exchange trade times (core/delay.py), or a clear refusal."""
    start = datetime.combine(day, datetime.min.time(), tzinfo=ET)
    late = delay.measure(eventlog.delayed_trade_times(source, start, start + timedelta(days=1)))
    if late is None:
        raise ReplayError(f"cannot measure {day}'s delay: too few delayed quotes carry an exchange trade time (nights"
                          " recorded before 30 October's update have none); give --delay-seconds, for example the"
                          " night study's measured lag")
    return late


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Replay a recorded night through the decision loop.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--day", required=True, type=date.fromisoformat, help="the night's ET date, YYYY-MM-DD")
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--log", type=Path, help="the recorded event log (default: the config's)")
    parser.add_argument("--out", type=Path, help="the replay's own log (default: replay/<day>-<mode>-<time>.db)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--rule-only", action="store_true", help="the rule baseline decides")
    group.add_argument("--fresh-agent", action="store_true", help="ask the model again (costs money unless it is the "
                                                                    "free model on this computer)")
    parser.add_argument("--spot-from-options", action="store_true",
                        help="work out SPY's price from the real-time option quotes (put-call parity) instead of the "
                             "recorded SPY quotes: for a night when SPY came delayed and the options real-time")
    late = parser.add_mutually_exclusive_group()
    late.add_argument("--shift-delayed", action="store_true",
                      help="move delayed quotes back by the delay measured from the night's exchange trade times, "
                           "to the moment their prices were true")
    late.add_argument("--delay-seconds", type=float,
                      help="move delayed quotes back by this many seconds (e.g. the night study's measured lag)")
    parser.add_argument("--profile", type=Path, default=PROFILE,
                        help="the agent profile (default: agent/profile.yaml; e.g. agent/profile.local.yaml)")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    try:
        loaded = config.load(config_path, args.env)
        cfg = capital.night_config(loaded.config, loaded.config.gate.trading_capital_usd)  # the fund at its start
        log_path = args.log or cfg.eventlog
        if not Path(log_path).exists():
            raise ReplayError(f"no event log at {log_path}")
        source = eventlog.open_log(log_path)
        backend = agent_profile = None
        prompt = ""
        if args.rule_only:
            mode = "rule only"
            settings = profile.load_bundle(args.profile)
            bar_seconds, lookback = settings.bar_seconds, settings.bars_lookback
        elif args.fresh_agent:
            mode = "fresh agent"
            agent_profile = profile.load(args.profile, ROOT)
            backend = agent.backend_for(agent_profile)
            bar_seconds, lookback, prompt = agent_profile.bar_seconds, agent_profile.bars_lookback, \
                agent_profile.prompt
        else:
            mode = "logged agent answers"
            backend = agent.ReplayBackend(source, args.day, args.env, MATCH_SECONDS)
            if not backend.answers:
                raise ReplayError(f"the log holds no agent answers for {args.day}; use --rule-only or --fresh-agent")
            settings = profile.load_bundle(args.profile)
            bar_seconds, lookback = settings.bar_seconds, settings.bars_lookback
            agent_profile = profile.Profile("replay", backend.model, "", backend.prompt_version, 1, "omit",
                                            bar_seconds, lookback, profile.Prices(*([Decimal(0)] * 4)),
                                            decides=backend.decides)
        stamp = datetime.now(ET).strftime("%Y%m%dT%H%M%S")
        out_path = args.out or ROOT / "replay" / f"{args.day}-{mode.replace(' ', '-')}-{stamp}.db"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out = eventlog.open_log(out_path)
        shift = None
        if args.delay_seconds is not None:
            if not args.delay_seconds > 0:
                raise ReplayError("--delay-seconds must be above 0")
            shift = timedelta(seconds=args.delay_seconds)
        elif args.shift_delayed:
            shift = measured_delay(source, args.day)
        the_menu = rules.load_menu(RULE) if agent_profile is not None and agent_profile.decides == "menu" else None
        replay(cfg, loaded.sha256, args.day, source, out, Xnys(), bar_seconds, lookback, prompt, backend,
               agent_profile, mode, str(log_path), rules.load(RULE), args.spot_from_options, shift, menu=the_menu)
    except (config.ConfigError, ReplayError, band.BandError, agent.BackendError) as exc:
        print(f"REPLAY STOPPED: {exc}", file=sys.stderr)
        return 1
    print(report.night(out, args.day, args.env))
    print(f"\nReplay log: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
