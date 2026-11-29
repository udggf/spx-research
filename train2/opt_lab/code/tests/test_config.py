from datetime import time
from decimal import Decimal
from pathlib import Path

import pytest
import yaml

from conftest import values
from core import config

ROOT = Path(__file__).resolve().parent.parent


def _without(data: dict, dotted: str) -> dict:
    *parents, leaf = dotted.split(".")
    node = data
    for key in parents:
        node = node[key]
    del node[leaf]
    return data


def _with(data: dict, dotted: str, value) -> dict:
    *parents, leaf = dotted.split(".")
    node = data
    for key in parents:
        node = node[key]
    node[leaf] = value
    return data


def test_valid_config_loads_with_types(write_config):
    loaded = config.load(write_config(), "preview")
    c = loaded.config
    assert c.mode == "preview"
    assert c.underlyings == ("SPY",)
    assert c.session.entry_start == time(9, 41)
    assert c.gate.max_loss_per_trade == Decimal("123.45")  # exact decimal, not a binary float
    assert c.gate.max_entry_above_mid == Decimal("0.03")
    assert c.gate.allowed_structures == ("call_debit_spread", "put_debit_spread")


@pytest.mark.parametrize("key", config.required_keys())
def test_every_missing_key_is_an_error(write_config, tmp_path, key):
    path = write_config(_without(values(tmp_path), key))
    with pytest.raises(config.ConfigError, match=rf"{key}: missing"):
        config.load(path, "preview")


@pytest.mark.parametrize("key", config.required_keys())
def test_every_null_key_is_an_error(write_config, tmp_path, key):
    path = write_config(_with(values(tmp_path), key, None))
    with pytest.raises(config.ConfigError, match=rf"{key}: missing"):
        config.load(path, "preview")


def test_all_problems_are_reported_at_once(write_config, tmp_path):
    data = _with(_with(values(tmp_path), "gate.max_open_positions", None), "session.flatten", None)
    with pytest.raises(config.ConfigError) as err:
        config.load(write_config(data), "preview")
    assert "gate.max_open_positions: missing" in str(err.value)
    assert "session.flatten: missing" in str(err.value)


def test_unknown_key_is_an_error(write_config, tmp_path):
    path = write_config(_with(values(tmp_path), "gate.max_loss_per_trad", 1))
    with pytest.raises(config.ConfigError, match=r"gate.max_loss_per_trad: unknown key"):
        config.load(path, "preview")


def test_duplicate_key_is_an_error(write_config, tmp_path):
    text = yaml.safe_dump(values(tmp_path), sort_keys=False)
    text = text.replace("  max_open_positions: 3\n", "  max_open_positions: 3\n  max_open_positions: 4\n")
    with pytest.raises(config.ConfigError, match="appears twice"):
        config.load(write_config(text=text), "preview")


def test_unquoted_time_is_an_error(write_config, tmp_path):
    text = yaml.safe_dump(values(tmp_path), sort_keys=False).replace("flatten: '15:23'", "flatten: 15:23")
    assert "flatten: 15:23" in text
    with pytest.raises(config.ConfigError, match=r"session.flatten: must be a quoted"):
        config.load(write_config(text=text), "preview")


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [
        ("mode", "live", "must be one of"),
        ("underlyings", ["SPX"], "unsupported"),
        ("underlyings", [], "non-empty list"),
        ("underlyings", ["SPY", "SPY"], "twice"),
        ("eventlog", "relative/eventlog.db", "absolute"),
        ("gateway.port", 0, "1–65535"),
        ("gateway.port", "4002", "whole number"),
        ("gateway.engine_client_id", -1, "at least 0"),
        ("session.entry_start", "9:41", "HH:MM"),
        ("session.entry_start", "24:00", "HH:MM"),
        ("session.flatten_margin_minutes", 0, "at least 1"),
        ("gate.max_loss_per_trade", 0, "above zero"),
        ("gate.max_loss_per_trade", -5, "above zero"),
        ("gate.max_loss_per_trade", True, "number"),
        ("gate.max_loss_per_trade", ".inf", "number"),
        ("gate.daily_loss_stop", float("nan"), "finite"),
        ("gate.max_open_positions", 0, "at least 1"),
        ("gate.max_open_positions", 2.5, "whole number"),
        ("gate.max_trades_per_session", True, "whole number"),
        ("gate.allowed_structures", ["short_put"], "unsupported"),
        ("gate.allowed_structures", [], "non-empty list"),
        ("gate.max_entry_above_mid", -0.01, "not be negative"),
        ("gate.max_quote_spread", 0, "above zero"),
        ("gate.max_quote_age_seconds", 0, "at least 1"),
        ("data.market_data_type", "realtime", "must be one of"),
        ("data.strike_band_half_width", 0, "above zero"),
        ("data.recentre_move", -1, "above zero"),
        ("data.max_market_data_lines", 2, "at least 3"),
    ],
)
def test_invalid_values_are_errors(write_config, tmp_path, key, value, message):
    path = write_config(_with(values(tmp_path), key, value))
    with pytest.raises(config.ConfigError, match=rf"{key}: .*{message}"):
        config.load(path, "preview")


def test_zero_entry_allowance_is_allowed(write_config, tmp_path):
    loaded = config.load(write_config(_with(values(tmp_path), "gate.max_entry_above_mid", 0)), "preview")
    assert loaded.config.gate.max_entry_above_mid == 0


@pytest.mark.parametrize(
    ("entry_start", "no_new_entries", "flatten"),
    [("14:47", "09:41", "15:23"), ("09:41", "15:23", "14:47"), ("09:41", "09:41", "15:23")],
)
def test_session_times_must_run_in_order(write_config, tmp_path, entry_start, no_new_entries, flatten):
    data = values(tmp_path)
    data["session"].update(entry_start=entry_start, no_new_entries=no_new_entries, flatten=flatten)
    with pytest.raises(config.ConfigError, match="entry_start < no_new_entries < flatten"):
        config.load(write_config(data), "preview")


@pytest.mark.parametrize("key, value", [("gateway.watchdog_client_id", 7), ("gateway.order_client_id", 7),
                                        ("gateway.order_client_id", 8)])
def test_client_ids_must_differ(write_config, tmp_path, key, value):
    path = write_config(_with(values(tmp_path), key, value))
    with pytest.raises(config.ConfigError, match="different client IDs"):
        config.load(path, "preview")


def test_mode_must_match_the_environment(write_config):
    with pytest.raises(config.ConfigError, match="this is the 'prod' config"):
        config.load(write_config(), "prod")


def test_unknown_environment_is_an_error(write_config):
    with pytest.raises(config.ConfigError, match="unknown environment"):
        config.load(write_config(), "staging")


@pytest.mark.parametrize("text", ["", "- a list\n", "gate: [unclosed\n"])
def test_unusable_files_are_errors(write_config, text):
    with pytest.raises(config.ConfigError):
        config.load(write_config(text=text), "preview")


def test_missing_file_is_an_error(tmp_path):
    with pytest.raises(config.ConfigError, match="cannot read"):
        config.load(tmp_path / "absent.yaml", "preview")


def test_hash_is_of_the_exact_bytes(write_config):
    path = write_config()
    loaded = config.load(path, "preview")
    assert loaded.sha256 == config.file_sha256(path)
    path.write_text(path.read_text() + "# a comment is a change too\n")
    assert config.file_sha256(path) != loaded.sha256


def test_dataclasses_match_the_schema():
    sections = {"gateway": config.Gateway, "session": config.Session, "gate": config.Gate, "data": config.Data,
                "agent": config.Agent, "orders": config.Orders, "watchdog": config.Watchdog,
                "events": config.Events}
    expected = [f.name for f in config.Config.__dataclass_fields__.values() if f.name not in sections]
    expected += [f"{name}.{f}" for name, cls in sections.items() for f in cls.__dataclass_fields__
                 if (name, f) != ("agent", "events")]
    expected += [f"agent.events.{f}" for f in config.AskEvents.__dataclass_fields__]
    assert sorted(expected) == sorted(config.keys())


@pytest.mark.parametrize("env", config.MODES)
def test_examples_hold_every_key_and_no_numbers(env):
    path = ROOT / "config" / f"{env}.example.yaml"
    data = yaml.safe_load(path.read_text())

    def leaves(node, prefix=""):
        for key, value in node.items():
            if isinstance(value, dict):
                yield from leaves(value, f"{prefix}{key}.")
            else:
                yield prefix + key, value

    found = dict(leaves(data))
    assert sorted(found) == sorted(config.required_keys())  # the optional plan-ahead keys are shown as comments
    filled = {key: value for key, value in found.items() if value is not None}
    # everything else is the owner's to write; the calendar's place is a fact of the repository, not a choice
    assert filled == {"mode": env, "underlyings": ["SPY"], "events.calendar": "data/events.yaml"}


@pytest.mark.parametrize("env", config.MODES)
def test_examples_do_not_load(env):
    with pytest.raises(config.ConfigError, match="missing"):
        config.load(ROOT / "config" / f"{env}.example.yaml", env)


def test_recentre_move_must_fit_inside_the_band(write_config, tmp_path):
    data = values(tmp_path)
    data["data"].update(strike_band_half_width=4.5, recentre_move=4.75)
    with pytest.raises(config.ConfigError, match="recentre_move must not exceed"):
        config.load(write_config(data), "preview")


def test_recording_needs_only_its_own_keys(write_config, tmp_path):
    data = values(tmp_path)
    data["session"] = None
    data["gate"] = {key: None for key in data["gate"]}
    data["agent"] = None
    loaded = config.load_for_recording(write_config(data), "preview")
    assert loaded.config.data.max_market_data_lines == 41
    with pytest.raises(config.ConfigError, match="gate.max_loss_per_trade: missing"):
        config.load(write_config(data), "preview")  # arming still needs everything


def test_a_recording_config_from_before_m6_still_records(write_config, tmp_path):
    data = values(tmp_path)
    del data["gateway"]["order_client_id"]
    assert config.load_for_recording(write_config(data), "preview").config.gateway.order_client_id is None
    with pytest.raises(config.ConfigError, match="gateway.order_client_id: missing"):
        config.load(write_config(data), "preview")  # arming needs it


@pytest.mark.parametrize("key", [k for k in config.keys() if k.split(".")[0] in config.RECORDING_KEYS
                                 and k not in config.RECORDING_OPTIONAL])
def test_recording_still_requires_its_keys(write_config, tmp_path, key):
    with pytest.raises(config.ConfigError, match=rf"{key}: missing"):
        config.load_for_recording(write_config(_with(values(tmp_path), key, None)), "preview")


def test_recording_still_refuses_unknown_keys(write_config, tmp_path):
    data = values(tmp_path)
    data["sesion"] = {}
    with pytest.raises(config.ConfigError, match="sesion: unknown key"):
        config.load_for_recording(write_config(data), "preview")


@pytest.mark.parametrize("env", config.MODES)
def test_recording_example_lists_what_is_missing(env):
    with pytest.raises(config.ConfigError) as err:
        config.load_for_recording(ROOT / "config" / f"{env}.example.yaml", env)
    assert "data.strike_band_half_width: missing" in str(err.value)
    assert "gate." not in str(err.value) and "session." not in str(err.value) and "agent." not in str(err.value)


def test_halt_age_is_not_below_stand_aside_age(write_config, tmp_path):
    data = values(tmp_path)
    data["gate"].update(max_quote_age_seconds=30, halt_quote_age_seconds=20)
    with pytest.raises(config.ConfigError, match="halt_quote_age_seconds must not be below"):
        config.load(write_config(data), "preview")


def test_agent_deadline_fits_inside_the_interval(write_config, tmp_path):
    data = values(tmp_path)
    data["agent"].update(decision_interval_seconds=30, deadline_seconds=31)
    with pytest.raises(config.ConfigError, match="deadline_seconds must not exceed"):
        config.load(write_config(data), "preview")


def test_agent_failure_handling_is_one_of_the_choices(write_config, tmp_path):
    data = values(tmp_path)
    data["agent"]["on_repeated_failure"] = "retry"
    with pytest.raises(config.ConfigError, match="on_repeated_failure: must be one of: rule, stand_aside, halt"):
        config.load(write_config(data), "preview")
    loaded = config.load(write_config(values(tmp_path)), "preview")
    assert loaded.config.agent.max_spend_per_night_usd == Decimal("2.71")


def test_the_watchdog_waits_longer_than_one_heartbeat(write_config, tmp_path):
    data = values(tmp_path)
    data["watchdog"].update(heartbeat_seconds=5, stale_seconds=5)
    with pytest.raises(config.ConfigError, match="stale_seconds must be longer than heartbeat_seconds"):
        config.load(write_config(data), "preview")


@pytest.mark.parametrize("rules, problem", [
    ({"cpi": {"mode": "window", "before_minutes": 5}}, "a window needs before_minutes and after_minutes"),
    ({"cpi": {"mode": "window", "before_minutes": -1, "after_minutes": 5}}, "whole numbers of 0 or more"),
    ({"cpi": {"mode": "all_day", "before_minutes": 5}}, "all_day takes no minutes"),
    ({"cpi": {"mode": "pause"}}, "needs mode window, all_day, flag_only"),
    ({}, "must map each event type to its rule"),
])
def test_event_rules_are_checked(write_config, tmp_path, rules, problem):
    data = values(tmp_path)
    data["events"]["rules"] = rules
    with pytest.raises(config.ConfigError, match=problem):
        config.load(write_config(data), "preview")


def test_event_rules_load(write_config, tmp_path):
    rules = config.load(write_config(values(tmp_path)), "preview").config.events.rules
    assert rules["cpi"] == config.EventRule("window", 7, 23) and rules["fomc"] == config.EventRule("all_day", None, None)



def test_overrides_are_validated_and_leave_the_file_alone(write_config, tmp_path):
    path = write_config()
    before = path.read_bytes()
    cfg = config.load_overridden(path, "preview", {"gate.max_loss_per_trade": 250, "agent.decision_interval_seconds": 60})
    assert cfg.gate.max_loss_per_trade == Decimal("250") and cfg.agent.decision_interval_seconds == 60
    assert path.read_bytes() == before
    with pytest.raises(config.ConfigError, match="override gate.max_los: not a config key"):
        config.load_overridden(path, "preview", {"gate.max_los": 1})
    with pytest.raises(config.ConfigError, match="max_loss_per_trade: must be above zero"):
        config.load_overridden(path, "preview", {"gate.max_loss_per_trade": 0})
