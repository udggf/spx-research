import json
from datetime import date, datetime, timedelta

import yaml

import run
from adapters.broker import Position
from adapters.fakebroker import FakeBroker
from core import config, eventlog
from core.decision import agent
from test_capital import trade
from test_decision import ENTER
from test_shadow import CODE, FakeSource, Hours10, armed, et, night  # noqa: F401 (night is a fixture)

DAY = date(2026, 11, 2)
HOLD = json.dumps({**ENTER, "action": "hold", "enter": None})


def entry():
    obj = json.loads(json.dumps(ENTER))
    obj["enter"]["exit_plan"]["time_exit"] = "09:48"
    return json.dumps(obj)


def trading_night(night, source=None, answers=None, prepare=None):
    path, profile_path, clock = night
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        if prepare:
            prepare(holder["broker"])
        return holder["broker"]

    backend = None if answers is None else (lambda prof: agent.ScriptedBackend(list(answers), clock))
    text = run.run("preview", path, clock, Hours10(), lambda cfg: source or FakeSource(clock), orders_for, backend,
                   CODE, profile_path, sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    return text, holder.get("broker"), conn


def kinds(conn, kind):
    return [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if k == kind]


def test_a_paper_night_places_a_bracket_and_ends_flat(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    text, broker, conn = trading_night(night, answers=[entry()] + [HOLD] * 50)
    assert kinds(conn, "entry_sent")[0].startswith("20261102-preview-e1: 3 × call_debit_spread")
    trade = conn.execute("SELECT simulated, entry_price, exit_price, exit_reason FROM trades").fetchone()
    assert trade == (0, "0.32", "0.29", "time exit 09:48")  # filled by the broker, not simulated
    assert broker.holdings == {5851: 0, 5861: 0}
    assert "verify_zero → report: zero option and share positions confirmed" in kinds(conn, "state")
    assert text.startswith("Night 2026-11-02 ET") and "final state: off; clean; 1 trades" in text
    assert conn.execute("SELECT COUNT(*) FROM heartbeats").fetchone()[0] > 100
    roles = [r[0] for r in conn.execute("SELECT role FROM orders ORDER BY id")]
    assert roles[:4] == ["entry", "target", "stop", "closeout"]


def test_without_arming_nothing_is_sent(night):
    path, _, clock = night
    clock.set(et(9, 35))
    text, broker, conn = trading_night(night, answers=[entry()] + [HOLD] * 50)
    assert broker.placed == [] and "tonight's session is not armed" in kinds(conn, "state")[0]


def test_a_restart_mid_session_flattens_and_halts(night):
    path, _, clock = night
    armed(path, clock)
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    eventlog.append(conn, eventlog.Event(DAY, "preview", et(9, 41), "state", "pre_open → trading: entry start"))
    clock.set(et(9, 43))
    held = [Position(5851, "SPY", "OPT", "C", 585.0, "20261102", 3.0, 32.0),
            Position(5861, "SPY", "OPT", "C", 586.0, "20261102", -3.0, 11.0)]

    def prepare(broker):
        broker.holdings = {5851: 3, 5861: -3}

    text, broker, conn = trading_night(night, source=FakeSource(clock, positions=held), answers=[HOLD] * 50,
                                       prepare=prepare)
    assert kinds(conn, "halt") == ["restarted mid-session with positions or orders at the broker: flattening"]
    assert broker.holdings == {5851: 0, 5861: 0}
    waves = kinds(conn, "engine_flatten")
    assert waves[0].startswith("cancelled every open order") and waves[-1] == "the broker holds nothing in the underlying"


def test_a_lost_connection_halts_then_flattens_on_reconnect(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    source = FakeSource(clock, fail_at=et(9, 43))
    text, broker, conn = trading_night(night, source=source, answers=[entry()] + [HOLD] * 50)
    assert kinds(conn, "halt")[0] == "broker connection lost: IB Gateway connection lost"
    assert broker.holdings == {5851: 0, 5861: 0}
    assert "the broker holds nothing in the underlying" in kinds(conn, "engine_flatten")


HELD = [Position(5851, "SPY", "OPT", "C", 585.0, "20261102", 3.0, 32.0),
        Position(5861, "SPY", "OPT", "C", 586.0, "20261102", -3.0, 11.0)]


def restarted_on(night, data_kind, order_kind):
    """A Preview engine restarted mid-session, its gateway now reaching an account of `data_kind` / `order_kind`
    (as when its port points at the live gateway), where a spread is held."""
    path, profile_path, clock = night
    armed(path, clock)
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    eventlog.append(conn, eventlog.Event(DAY, "preview", et(9, 41), "state", "pre_open → trading: entry start"))
    clock.set(et(9, 43))
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, kind=order_kind, clock=clock)
        holder["broker"].holdings = {5851: 3, 5861: -3}
        return holder["broker"]

    run.run("preview", path, clock, Hours10(), lambda cfg: FakeSource(clock, kind=data_kind, positions=HELD),
            orders_for, lambda prof: agent.ScriptedBackend([HOLD] * 50, clock), CODE, profile_path,
            sleep=lambda s: clock.advance(timedelta(seconds=s)))
    return holder.get("broker"), conn


def test_a_restart_on_the_wrong_account_cancels_and_sends_nothing(night):
    broker, conn = restarted_on(night, "live", "live")
    assert broker is None  # the market-data connection was refused first: the order connection was never opened
    assert kinds(conn, "no_session") == ["rule 9: the preview engine's market-data connection reached a live "
                                         "account; it must be paper. Nothing was cancelled or sent."]
    assert kinds(conn, "halt") == [] and kinds(conn, "engine_flatten") == []


def test_an_order_connection_on_the_wrong_account_sends_nothing(night):
    broker, conn = restarted_on(night, "paper", "live")
    assert broker.global_cancels == 0 and broker.placed == [] and broker.holdings == {5851: 3, 5861: -3}
    assert kinds(conn, "no_session")[0].startswith("rule 9: the preview engine's order connection reached a live")


def test_a_reconnect_that_lands_on_the_wrong_account_does_not_flatten(night):
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        return holder["broker"]

    def sleep(seconds):  # while the engine waits to reconnect, the gateway is pointed at the live account
        holder["broker"].kind = "live"
        clock.advance(timedelta(seconds=seconds))

    run.run("preview", path, clock, Hours10(), lambda cfg: FakeSource(clock, fail_at=et(9, 43)), orders_for,
            lambda prof: agent.ScriptedBackend([entry()] + [HOLD] * 50, clock), CODE, profile_path, sleep=sleep)
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    broker = holder["broker"]
    assert broker.global_cancels == 0 and broker.holdings == {5851: 3, 5861: -3}  # left to IBKR's exits
    assert kinds(conn, "engine_flatten") == ["not flattening: rule 9: the preview engine's order connection "
                                             "reached a live account; it must be paper. Nothing was cancelled or sent."]


def test_a_gateway_that_never_comes_back_still_ends_with_a_report(night):
    """Both connections go through one gateway; it drops at 09:43 and stays down."""
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    holder = {}

    class Dropping(FakeSource):
        def wait(self, seconds):
            batch = super().wait(seconds)
            if self.clock.now() >= et(9, 43):
                holder["broker"].lost = True
                raise run.BrokerDisconnected("IB Gateway connection lost")
            return batch

        def connect(self):
            if self.clock.now() >= et(9, 43):
                raise run.BrokerDisconnected("cannot reach IB Gateway")
            super().connect()

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        return holder["broker"]

    text = run.run("preview", path, clock, Hours10(), lambda cfg: Dropping(clock), orders_for,
                   lambda prof: agent.ScriptedBackend([entry()] + [HOLD] * 50, clock), CODE, profile_path,
                   sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    assert text.startswith("Night 2026-11-02 ET")
    assert kinds(conn, "halt")[0] == "broker connection lost: IB Gateway connection lost"
    assert any(d.startswith("could not finish the night with the broker") for d in kinds(conn, "disconnect"))
    assert kinds(conn, "final_state") == []  # never declared over while the broker may hold something


def test_held_legs_stay_streamed_when_spy_moves_the_band(night):
    """Review R6: SPY jumps six dollars with a 585/586 call spread held; its legs must keep streaming."""
    from adapters.broker import Batch, Quote
    from test_shadow import BOOK, SPY
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))

    class Moving(FakeSource):
        def wait(self, seconds):
            self.clock.advance(timedelta(seconds=seconds))
            spot = 591.12 if self.clock.now() >= et(9, 43) else 585.12
            quotes = [Quote(SPY, None, spot - 0.01, spot + 0.01, 100, 100, spot, 1, 1)]
            quotes += [Quote(c, None, b, a, 10, 10, None, None, 1) for c, (b, a) in BOOK.items()
                       if c in self.subscribed]
            return Batch(quotes, [])

    source = Moving(clock)
    seen = []
    original = run.Recorder._place_band

    def watch(self, spot):
        original(self, spot)
        if self.keep():
            seen.append(self.keep() <= self.streamed)

    run.Recorder._place_band = watch
    try:
        text, broker, conn = trading_night(night, source=source, answers=[entry()] + [HOLD] * 50)
    finally:
        run.Recorder._place_band = original
    bands = [d for _, k, d in eventlog.recorder_events(conn) if k == "band"]
    assert any("options in use kept outside the band" in d for d in bands)
    assert seen and all(seen)


def test_a_config_edited_and_re_armed_after_the_start_means_no_session(night):
    """Review R9: run.py loaded config A; the owner then edited it to B and re-armed B. The engine would trade A,
    which was armed no longer: the arming is compared with the config loaded, not with the file read again."""
    import yaml
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))

    class Rearm(FakeSource):
        def connect(self):
            data = yaml.safe_load(path.read_text())
            data["gate"]["max_loss_per_trade"] = 40.0
            path.write_text(yaml.safe_dump(data, sort_keys=False))
            armed(path, clock)
            super().connect()

    text, broker, conn = trading_night(night, source=Rearm(clock), answers=[entry()] + [HOLD] * 50)
    assert broker.placed == [] and kinds(conn, "entry_sent") == []
    assert "the config changed since arming" in kinds(conn, "state")[0]


def test_a_checkout_that_is_not_the_armed_release_means_no_session(night):
    path, profile_path, clock = night
    armed(path, clock)  # armed on CODE
    clock.set(et(9, 35))
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        return holder["broker"]

    run.run("preview", path, clock, Hours10(), lambda cfg: FakeSource(clock), orders_for,
            lambda prof: agent.ScriptedBackend([entry()] + [HOLD] * 50, clock),
            run.release.Release("v-test", "d" * 40), profile_path, sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    assert holder["broker"].placed == []
    assert "the code running is not the release that was armed" in kinds(conn, "state")[0]


class DropsOnceAt(FakeSource):
    """The gateway drops once at `at` (a quick IB Gateway restart, a Wi-Fi blip) and is back for the next connect."""

    def __init__(self, clock, at):
        super().__init__(clock)
        self.at, self.dropped, self.connects = at, False, 0

    def connect(self):
        self.connects += 1

    def wait(self, seconds):
        batch = super().wait(seconds)
        if not self.dropped and self.clock.now() >= self.at:
            self.dropped = True
            raise run.BrokerDisconnected("IB Gateway connection lost")
        return batch


def test_a_drop_before_the_open_reconnects_and_the_night_still_trades(night):
    # Review R23: a disconnect before the open halted the night (or escaped with no report), losing it
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    source = DropsOnceAt(clock, et(9, 38))
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        return holder["broker"]

    text = run.run("preview", path, clock, Hours10(), lambda cfg: source, orders_for,
                   lambda prof: agent.ScriptedBackend([entry()] + [HOLD] * 50, clock), CODE, profile_path,
                   sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    assert source.connects == 2
    assert kinds(conn, "connection") == ["lost before the open (IB Gateway connection lost): connecting again from"
                                         " the start; nothing was sent"]
    assert kinds(conn, "halt") == [] and "pre_open → trading: entry start" in kinds(conn, "state")
    assert holder["broker"].placed  # the night traded
    beats = conn.execute("SELECT at, state FROM heartbeats WHERE session_date = ? ORDER BY id",
                         (DAY.isoformat(),)).fetchall()
    times = [datetime.fromisoformat(at) for at, _ in beats]
    assert "reconnecting" in {state for _, state in beats}
    cfg = config.load(path, "preview").config
    assert max(b - a for a, b in zip(times, times[1:])).total_seconds() < cfg.watchdog.stale_seconds  # no trip
    assert "final state: off; clean" in text


def test_a_drop_too_close_to_the_open_still_ends_the_night_safely(night):
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    source = DropsOnceAt(clock, et(9, 40, 45))  # 30 s of reconnect wait would pass the 09:41 entry start
    run.run("preview", path, clock, Hours10(), lambda cfg: source, lambda cfg, market: FakeBroker(market, clock=clock),
            lambda prof: agent.ScriptedBackend([HOLD] * 50, clock), CODE, profile_path,
            sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    assert kinds(conn, "connection") == [] and kinds(conn, "halt") == ["broker connection lost: IB Gateway connection"
                                                                       " lost"]


def owners_fund(path, **gate):
    data = yaml.safe_load(path.read_text())
    data["gate"].update(gate)
    path.write_text(yaml.safe_dump(data, sort_keys=False))


def test_the_bots_fund_sizes_the_night(night):
    path, _, clock = night
    owners_fund(path, trading_capital_usd=80, max_loss_per_trade_fraction=0.5)  # 40 USD: one spread at 0.32
    armed(path, clock)
    clock.set(et(9, 35))
    text, broker, conn = trading_night(night, answers=[entry()] + [HOLD] * 50)
    assert kinds(conn, "limits") == ["the bot's fund 80 USD (start 80 from 2026-01-02, 0 closed trades +0 USD, "
                                     "commissions 0); tonight: max loss per trade 40.00 USD, daily loss stop "
                                     "60.00 USD"]
    assert kinds(conn, "entry_sent")[0].startswith("20261102-preview-e1: 1 × call_debit_spread")  # not 3


def test_a_used_up_fund_means_no_session(night):
    path, _, clock = night
    owners_fund(path, trading_capital_usd=80)
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    trade(conn, date(2026, 10, 30), "-80", simulated=False)  # an earlier night lost the whole fund
    armed(path, clock)
    clock.set(et(9, 35))
    text, broker, conn = trading_night(night, answers=[entry()] + [HOLD] * 50)
    assert broker.placed == []
    assert kinds(conn, "state")[0] == ("pre_open → no_session: the bot's fund is below your floor or used up (start it again with a new "
                                       "amount and date)")
    assert kinds(conn, "limits")[0].endswith("; the fund is used up, so no session")
