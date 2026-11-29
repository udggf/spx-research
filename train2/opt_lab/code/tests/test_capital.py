"""The bot's own fund and the night's limits drawn from it (core/capital.py)."""
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal as D

import pytest
import yaml

from conftest import values
from core import capital, config, eventlog
from core.clock import ET

DAY = date(2026, 11, 2)
LEGS = [{"right": "C", "strike": "585", "side": "buy"}, {"right": "C", "strike": "586", "side": "sell"}]


def cfg_with(tmp_path, write_config, **gate):
    data = values(tmp_path)
    data["gate"].update(gate)
    return config.load(write_config(data), "preview").config


def trade(conn, day, pnl, simulated, env="preview", quantity=1, legs=LEGS):
    eventlog.append(conn, eventlog.TradeRecord(
        session_date=day, env=env, position_id=f"{day}-{env}-{pnl}", source="agent", simulated=simulated,
        structure="call_debit_spread", legs=legs, quantity=quantity, multiplier=100, entry_price=D("0.40"),
        exit_price=D("0.20"), opened_at=datetime(day.year, day.month, day.day, 10, 0, tzinfo=ET),
        closed_at=datetime(day.year, day.month, day.day, 11, 0, tzinfo=ET), exit_reason="stop", pnl_usd=D(pnl),
        agent_call_id=None, gate_decision_id=None))


def fill(conn, day, quantity, commission, env="preview"):
    eventlog.append(conn, eventlog.Fill(
        session_date=day, env=env, at=datetime(day.year, day.month, day.day, 10, 0, tzinfo=ET),
        broker_exec_id=f"x{quantity}{commission}", broker_order_id="1", con_id=5851, side="BOT", quantity=quantity,
        price=D("0.40"), commission=None if commission is None else D(commission), order_ref=None))


@pytest.fixture
def cfg(tmp_path, write_config):
    return cfg_with(tmp_path, write_config, trading_capital_usd=65, trading_capital_since="2026-10-01",
                    max_loss_per_trade_fraction=0.7, max_loss_per_trade=50, daily_loss_stop_fraction=0.5,
                    daily_loss_stop=100)


@pytest.fixture
def gate(cfg):
    return cfg.gate


def test_a_new_fund_is_its_starting_amount(gate):
    f = capital.fund(None, "preview", DAY, gate, simulated=False)
    assert (f.balance, f.trades, f.commissions) == (D("65"), 0, 0)
    assert capital.limits(gate, f.balance) == (D("45.50"), D("32.50"))


def test_a_trading_night_counts_the_brokers_trades_and_commissions(tmp_path, cfg, gate):
    conn = eventlog.open_log(tmp_path / "log.db")
    trade(conn, date(2026, 10, 30), "-20", simulated=False)
    trade(conn, date(2026, 10, 29), "12.5", simulated=False)
    fill(conn, date(2026, 10, 30), 1, "1.30")
    fill(conn, date(2026, 10, 30), 1, None)  # IBKR never reported it: counted at the owner's rate
    trade(conn, date(2026, 10, 28), "-99", simulated=True)  # a shadow night's: not the broker's money
    trade(conn, date(2026, 10, 28), "-99", simulated=False, env="prod")  # the other environment's
    trade(conn, date(2026, 9, 30), "-99", simulated=False)  # before the fund started
    trade(conn, DAY, "-99", simulated=False)  # tonight's own: tonight's limits are fixed at the start
    fill(conn, DAY, 9, "9")
    f = capital.fund(conn, "preview", DAY, gate, simulated=False)
    assert (f.trades, f.pnl, f.commissions, f.estimated) == (2, D("-7.5"), D("1.51"), 1)
    assert f.balance == D("55.99")
    assert capital.limits(gate, f.balance) == (D("39.19"), D("27.99"))  # rounded down to the cent
    line = capital.describe(f, capital.night_config(cfg, f.balance).gate)
    assert line.startswith("the bot's fund 55.99 USD (start 65 from 2026-10-01, 2 closed trades -7.5 USD, "
                           "commissions 1.51 (1 at your rate: no broker figure))")
    assert line.endswith("tonight: max loss per trade 39.19 USD, daily loss stop 27.99 USD")


def test_a_shadow_night_counts_its_simulated_trades_at_the_owners_rate(tmp_path, gate):
    conn = eventlog.open_log(tmp_path / "log.db")
    trade(conn, date(2026, 10, 30), "-20", simulated=True, quantity=2)
    trade(conn, date(2026, 10, 30), "-99", simulated=False)
    f = capital.fund(conn, "preview", DAY, gate, simulated=True)
    # 2 legs × 2 contracts × bought and sold × 0.21
    assert (f.trades, f.pnl, f.commissions, f.balance) == (1, D("-20"), D("1.68"), D("43.32"))


def test_the_ceilings_cap_a_fund_that_has_grown(gate):
    assert capital.limits(gate, D("1000")) == (D("50"), D("100"))  # not 700 and 500


def test_a_used_up_fund_gives_no_limits_and_says_so(cfg, gate):
    for balance in (D("0"), D("-3"), D("0.01")):  # 0.7 and 0.5 of a cent round down to nothing
        assert not capital.usable(gate, balance)
    night = capital.night_config(cfg, D("-3")).gate
    assert (night.max_loss_per_trade, night.daily_loss_stop) == (0, 0)
    assert capital.describe(capital.fund(None, "preview", DAY, gate, False), night).endswith(
        "; the fund is used up, so no session")
    assert capital.usable(gate, D("0.02"))


def test_the_night_config_changes_only_the_two_limits(cfg):
    night = capital.night_config(cfg, D("40"))
    assert (night.gate.max_loss_per_trade, night.gate.daily_loss_stop) == (D("28.00"), D("20.00"))
    assert night.gate.max_loss_per_trade_fraction == D("0.7") and night.gate.trading_capital_usd == D("65")
    assert night.session == cfg.session and night.agent == cfg.agent
    assert (cfg.gate.max_loss_per_trade, cfg.gate.daily_loss_stop) == (D("50"), D("100"))  # the ceilings stay


def test_reading_the_fund_for_a_check_writes_nothing(tmp_path, gate):
    missing = tmp_path / "none.db"
    assert capital.fund_at(missing, "preview", DAY, gate, False).balance == D("65")
    assert not missing.exists()
    conn = eventlog.open_log(tmp_path / "log.db")
    trade(conn, date(2026, 10, 30), "-20", simulated=False)
    conn.close()
    assert capital.fund_at(tmp_path / "log.db", "preview", DAY, gate, False).balance == D("45")


@pytest.mark.parametrize(("key", "value", "problem"), [
    ("max_loss_per_trade_fraction", 0, "above 0, up to 1"),
    ("max_loss_per_trade_fraction", 1.5, "above 0, up to 1"),
    ("daily_loss_stop_fraction", True, "above 0, up to 1"),
    ("trading_capital_usd", 0, "above zero"),
    ("trading_capital_since", "2026-13-01", "must be a date"),
    ("trading_capital_since", "2 Nov", "must be a date"),
    ("trading_capital_since", None, "missing; there is no default"),
])
def test_the_fund_keys_are_checked(tmp_path, write_config, key, value, problem):
    data = values(tmp_path)
    data["gate"][key] = value
    with pytest.raises(config.ConfigError, match=problem):
        config.load(write_config(data), "preview")


def test_a_whole_share_and_an_unquoted_date_are_accepted(tmp_path, write_config):
    data = values(tmp_path)
    data["gate"]["daily_loss_stop_fraction"] = 1
    text = yaml.safe_dump(data, sort_keys=False).replace("'2026-01-02'", "2026-01-02")
    gate = config.load(write_config(text=text), "preview").config.gate
    assert gate.trading_capital_since == date(2026, 1, 2) and gate.daily_loss_stop_fraction == D("1")


def test_below_the_owners_floor_the_fund_is_used_up(tmp_path, write_config):
    """Owner, 31 October: stop and review after losing half (US$32.50 of US$65)."""
    gate = cfg_with(tmp_path, write_config, trading_capital_usd=65, max_loss_per_trade_fraction=0.7,
                    max_loss_per_trade=50, daily_loss_stop_fraction=0.5, daily_loss_stop=100,
                    trading_capital_floor_usd=32.5).gate
    assert capital.usable(gate, D("32.50")) and not capital.usable(gate, D("32.49"))
    f = capital.Fund(D("65"), gate.trading_capital_since, D("-40"), D("2.60"), 1, 0)
    night = capital.night_config(config.load(write_config(), "preview").config, f.balance).gate
    line = capital.describe(f, replace(night, trading_capital_floor_usd=D("32.5")))
    assert line.endswith("; the fund is below your floor of 32.5 USD, so no session")


@pytest.mark.parametrize(("floor", "problem"), [(65, "must be below trading_capital_usd"), (-1, "must not be negative")])
def test_the_floor_is_checked(tmp_path, write_config, floor, problem):
    data = values(tmp_path)
    data["gate"].update(trading_capital_usd=65, trading_capital_floor_usd=floor)
    with pytest.raises(config.ConfigError, match=problem):
        config.load(write_config(data), "preview")


def test_none_means_no_usd_cap_the_share_alone(tmp_path, write_config):
    """Owner, 2 November: max loss and daily loss as percentages only, 20% and 40% of the fund."""
    cfg = cfg_with(tmp_path, write_config, trading_capital_usd=500, max_loss_per_trade_fraction=0.2,
                   max_loss_per_trade="none", daily_loss_stop_fraction=0.4, daily_loss_stop="None")
    gate = cfg.gate
    assert (gate.max_loss_per_trade, gate.daily_loss_stop) == (None, None)
    assert capital.limits(gate, D("500")) == (D("100.00"), D("200.00"))
    assert capital.limits(gate, D("1234.56")) == (D("246.91"), D("493.82"))  # grows with the fund, rounded down
    night = capital.night_config(cfg, D("300")).gate
    assert (night.max_loss_per_trade, night.daily_loss_stop) == (D("60.00"), D("120.00"))  # numbers on every night
    assert capital.usable(gate, D("300"))


@pytest.mark.parametrize(("value", "problem"), [
    (None, "missing; there is no default"),  # blank is never "no cap": it must be written
    ("unlimited", "or none for no USD cap"),
    (0, "above zero, or none"),
])
def test_a_cap_is_a_number_or_the_word_none(tmp_path, write_config, value, problem):
    data = values(tmp_path)
    data["gate"]["max_loss_per_trade"] = value
    with pytest.raises(config.ConfigError, match=problem):
        config.load(write_config(data), "preview")
