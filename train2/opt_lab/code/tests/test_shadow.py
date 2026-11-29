import json
from datetime import date, datetime, timedelta

import pytest
import yaml

import shadow
from adapters.broker import Batch, BrokerDisconnected, OptionContract, Quote
from arm import arm
from conftest import values
from core import config, eventlog
from core.clock import ET, ManualClock
from core.decision import agent
from core.market_hours import Hours
from core.release import Release
from test_decision import ENTER

DAY = date(2026, 11, 2)
SPY = 756733


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


class Hours10:
    def hours(self, day):
        return Hours(et(9, 30), et(10, 5))


def contracts():
    return [OptionContract(s * 10 + (1 if r == "C" else 2), "SPY", "20261102", float(s), r, "SPY", "100",
                           "16:00:00", "US/Eastern", 0.01) for s in range(580, 591) for r in ("C", "P")]


BOOK = {5851: (0.41, 0.43), 5861: (0.11, 0.12), 5852: (0.40, 0.42), 5842: (0.12, 0.13)}


class FakeSource:
    """Read-only market data: every wait brings a fresh SPY quote and the option book, one second later."""

    def __init__(self, clock, kind="paper", positions=(), orders=(), fail_at=None):
        self.clock, self.kind, self._positions, self._orders, self.fail_at = clock, kind, positions, orders, fail_at
        self.subscribed = set()
        self.closed = False

    def connect(self):
        pass

    def account_kind(self):
        return self.kind

    def underlying(self, symbol):
        return SPY

    def options_expiring(self, symbol, expiry):
        return contracts()

    def positions(self):
        return list(self._positions)

    def open_orders(self):
        return list(self._orders)

    def subscribe(self, con_id):
        self.subscribed.add(con_id)

    def unsubscribe(self, con_id):
        self.subscribed.discard(con_id)

    def wait(self, seconds):
        self.clock.advance(timedelta(seconds=seconds))
        if self.fail_at is not None and self.clock.now() >= self.fail_at:
            raise BrokerDisconnected("IB Gateway connection lost")
        quotes = [Quote(SPY, None, 585.11, 585.13, 100, 100, 585.12, 1, 1)]
        quotes += [Quote(c, None, b, a, 10, 10, None, None, 1) for c, (b, a) in BOOK.items() if c in self.subscribed]
        return Batch(quotes, [])

    def close(self):
        self.closed = True


@pytest.fixture
def night(tmp_path, write_config):
    data = values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:47", flatten="09:50")
    path = write_config(data)
    prof = {"provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v1.md",
            "max_tokens": 1000, "effort": "low", "bar_seconds": 60, "bars_lookback": 20,
            "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(yaml.safe_dump(prof))
    clock = ManualClock(et(9, 0))
    return path, profile_path, clock


CODE = Release("v-test", "c" * 40)  # the release the test nights are armed with, and run on


def armed(path, clock):
    arm("preview", path, clock, Hours10(), lambda: CODE)


def run(night, source=None, backend=None):
    path, profile_path, clock = night
    source = source or FakeSource(clock)
    return shadow.run("preview", path, clock, Hours10(), lambda cfg: source, backend, CODE, profile_path), source


def events(path, kind=None):
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    return [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if kind is None or k == kind], conn


def test_a_rule_only_shadow_night(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    result, source = run(night)
    assert result.startswith("2026-11-02: shadow night done, off, 0 simulated trades")
    states, conn = events(path, "state")
    assert states[0] == "pre_open → trading: entry start" and states[-1] == "report → off: report written"
    assert conn.execute("SELECT DISTINCT source, shadow FROM agent_calls").fetchall() == [("rule", 1)]
    assert conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0] > 1000  # recorded as well
    assert source.closed and not source.subscribed


def test_the_agent_decides_and_the_simulator_fills(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    obj = json.loads(json.dumps(ENTER))
    obj["enter"]["exit_plan"]["time_exit"] = "09:48"
    hold = json.dumps({**ENTER, "action": "hold", "enter": None})
    backend = agent.ScriptedBackend([json.dumps(obj)] + [hold] * 50, clock)
    result, _ = run(night, backend=lambda prof: backend)
    assert ", 1 simulated trades" in result
    kinds, conn = events(path)
    trade = conn.execute("SELECT source, simulated, entry_price, exit_price, exit_reason FROM trades").fetchone()
    assert trade == ("agent", 1, "0.32", "0.29", "time exit 09:48")
    system, _ = backend.requests[0]
    assert system[0].startswith("You make the trading decisions")  # the committed prompt
    assert conn.execute("SELECT COUNT(*) FROM agent_calls WHERE source = 'rule_shadow' AND shadow = 1").fetchone()[0] \
        == conn.execute("SELECT COUNT(*) FROM agent_calls WHERE source = 'agent'").fetchone()[0]


def test_without_arming_there_is_no_session_but_quotes_are_recorded(night):
    path, _, clock = night
    clock.set(et(9, 35))
    run(night)
    states, conn = events(path, "state")
    assert states[0].startswith("pre_open → no_session: tonight's session is not armed")
    assert conn.execute("SELECT COUNT(*) FROM agent_calls").fetchone() == (0,)
    assert conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0] > 1000


def test_a_live_account_or_open_positions_mean_no_session(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    run(night, source=FakeSource(clock, kind="live"))
    states, _ = events(path, "state")
    assert "the gateway's account does not match the config's mode" in states[0]


def test_a_lost_connection_halts_the_shadow_session(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    with pytest.raises(BrokerDisconnected):
        run(night, source=FakeSource(clock, fail_at=et(9, 43)))
    halts, _ = events(path, "halt")
    assert halts == ["broker connection lost: IB Gateway connection lost"]
    finals, _ = events(path, "final_state")
    assert finals[0].startswith("off; halted: broker connection lost")


def test_the_committed_profile_has_the_owners_bars_and_still_needs_a_model(night):
    path, _, clock = night
    from core.decision import profile
    settings = profile.load_bundle(shadow.PROFILE)  # rule-only nights can run (owner, 31 October)
    assert (settings.bar_seconds, settings.bars_lookback) == (60, 30)
    with pytest.raises(config.ConfigError, match="model: missing"):
        shadow.run("preview", path, clock, Hours10(), lambda cfg: FakeSource(clock), lambda p: None, CODE,
                   shadow.PROFILE)


class LateGateway(FakeSource):
    """IB Gateway is not up yet when the shadow night starts (login, 2FA), then drops once before the open."""

    def __init__(self, clock, up_at, drop_at):
        super().__init__(clock)
        self.up_at, self.drop_at, self.dropped, self.connects = up_at, drop_at, False, 0

    def connect(self):
        if self.clock.now() < self.up_at:
            raise BrokerDisconnected("cannot reach IB Gateway")
        self.connects += 1

    def wait(self, seconds):
        batch = super().wait(seconds)
        if not self.dropped and self.clock.now() >= self.drop_at:
            self.dropped = True
            raise BrokerDisconnected("IB Gateway connection lost")
        return batch


def test_a_shadow_night_waits_for_the_gateway_and_survives_a_drop_before_the_open(night):
    # Review R23: shadow.py connected once; a gateway not up yet, or a drop before the open, lost the shadow night
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    source = LateGateway(clock, up_at=et(9, 36), drop_at=et(9, 38))
    hold = json.dumps({**ENTER, "action": "hold", "enter": None})
    summary = shadow.run("preview", path, clock, Hours10(), lambda cfg: source,
                         lambda prof: agent.ScriptedBackend([hold] * 100, clock), CODE, profile_path,
                         sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    events = [(k, d) for _, k, d in eventlog.events_for(conn, DAY, "preview")]
    connection = [d for k, d in events if k == "connection"]
    assert connection[0] == "cannot connect: cannot reach IB Gateway" and source.connects == 2
    assert connection[-1].startswith("lost before the open (IB Gateway connection lost)")
    assert ("state", "pre_open → trading: entry start") in events and "shadow night done" in summary


def test_a_run_started_after_the_entry_start_says_so(night):
    # it reported only "not real-time": the true reason was that no quote had arrived before the entry start
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 45))
    run(night)
    late, _ = events(path, "late_start")
    assert late == ["started at 09:45 ET, after the 09:41 entry start, before any SPY quote arrived: the market-data "
                    "check fails for that, not for the data type"]


def test_a_shadow_night_counts_its_own_simulated_trades_toward_the_fund(night):
    from test_capital import trade
    from test_run import owners_fund
    path, _, clock = night
    owners_fund(path, trading_capital_usd=80, max_loss_per_trade_fraction=0.5)
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    trade(conn, date(2026, 10, 30), "-20", simulated=True)  # a shadow night's loss counts on a shadow night
    trade(conn, date(2026, 10, 30), "-50", simulated=False)  # a trading night's does not
    armed(path, clock)
    clock.set(et(9, 35))
    run(night)
    limits, _ = events(path, "limits")
    assert limits == ["the bot's fund 59.16 USD (start 80 from 2026-01-02, 1 closed trades -20 USD, commissions "
                      "0.84); tonight: max loss per trade 29.58 USD, daily loss stop 44.37 USD"]
