import math
from pathlib import Path
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D

import pytest
import yaml

import bench as bench_cli
import record
from adapters.broker import Batch, OptionContract, Quote
from conftest import values
from core import bench, eventlog
from core.clock import ET, ManualClock
from core.market_hours import Hours
from core.release import Release

SPY = 756733
DAYS = [date(2026, 11, 2), date(2026, 11, 3), date(2026, 11, 4), date(2026, 11, 5)]
CODE = "c" * 40  # the code the test runs are made with (release.fingerprint)


class ShortHours:
    def hours(self, day):
        return Hours(datetime.combine(day, time(9, 30), tzinfo=ET), datetime.combine(day, time(9, 50), tzinfo=ET))


class RisingFeed:
    """SPY climbs a cent a second from 585.00 at the open; each option is priced off it (intrinsic value plus a time
    value that fades away from the money), two cents wide."""

    def __init__(self, clock, data_type=1):
        self.clock, self.data_type = clock, data_type
        self.subscribed = set()

    def connect(self):
        pass

    def account_kind(self):
        return "paper"

    def underlying(self, symbol):
        return SPY

    def options_expiring(self, symbol, expiry):
        base = (expiry.toordinal() % 1000) * 100_000  # every expiry has its own contract IDs, as at IBKR
        return [OptionContract(base + s * 10 + (1 if r == "C" else 2), "SPY", expiry.strftime("%Y%m%d"), float(s), r,
                               "SPY", "100", "16:00:00", "US/Eastern", 0.01) for s in range(580, 596) for r in "CP"]

    def subscribe(self, con_id):
        self.subscribed.add(con_id)

    def unsubscribe(self, con_id):
        self.subscribed.discard(con_id)

    def wait(self, seconds):
        self.clock.advance(timedelta(seconds=seconds))
        now = self.clock.now()
        spy = 585.0 + 0.01 * max(0, int((now - now.replace(hour=9, minute=30, second=0)).total_seconds()))
        quotes = [Quote(SPY, None, round(spy - 0.01, 2), round(spy + 0.01, 2), 1, 1, None, None, self.data_type)]
        for con_id in self.subscribed:
            if con_id == SPY:
                continue
            strike, right = (con_id % 100_000) // 10, "C" if con_id % 10 == 1 else "P"
            intrinsic = max(0.0, spy - strike if right == "C" else strike - spy)
            value = intrinsic + 0.6 * math.exp(-abs(spy - strike) / 1.5)  # time value, highest at the money
            bid = max(0.01, round(value - 0.01, 2))
            quotes.append(Quote(con_id, None, bid, round(bid + 0.02, 2), 1, 1, None, None, self.data_type))
        return Batch(quotes, [])

    def close(self):
        pass


def record_nights(tmp_path, write_config, days, delayed=()):
    data = values(tmp_path)
    data["data"].update(strike_band_half_width=4.5, recentre_move=1.25)
    data["session"].update(entry_start="09:31", no_new_entries="09:46", flatten="09:47", flatten_margin_minutes=2)
    data["gate"].update(max_quote_spread=0.05, max_entry_above_mid=0.05)
    path = write_config(data)
    for day in days:
        clock = ManualClock(datetime.combine(day, time(9, 29), tzinfo=ET))
        feed = RisingFeed(clock, data_type=3 if day in delayed else 1)
        record.run("preview", path, clock, ShortHours(), lambda cfg: feed, "v-test")
    return path, data


def spec_file(tmp_path, cfg_path, data, candidates, development=2, evaluation=1):
    spec = {
        "env": "preview", "config": str(cfg_path), "recorded_log": data["eventlog"],
        "ledger": str(tmp_path / "bench" / "ledger.db"), "starting_balance_usd": 2000,
        "commission_per_contract_usd": 0.65, "budget_usd": 0, "spot_from_options": False, "shift_delayed": False,
        "split": {"development_nights": development, "evaluation_nights": evaluation},
        "candidates": candidates,
    }
    path = tmp_path / "bench.yaml"
    path.write_text(yaml.safe_dump(spec))
    return path


FLAT = {"name": "flat", "rule": {"name": "stand_aside"}, "bar_seconds": 60, "bars_lookback": 20}
BREAKOUT = {"name": "breakout", "bar_seconds": 60, "bars_lookback": 20,
            "rule": {"name": "opening_range", "opening_range": {
                "range_start": "09:30", "range_end": "09:32", "structure": "debit_spread", "stop_fraction": 0.5,
                "target_multiple": 1.5, "time_exit": "09:45"}}}


def test_the_spec_needs_every_number(tmp_path):
    path = tmp_path / "bench.yaml"
    path.write_text(yaml.safe_dump({"env": "preview", "candidates": [FLAT]}))
    with pytest.raises(bench.BenchError) as err:
        bench.load_spec(path, tmp_path)
    for key in ("starting_balance_usd", "commission_per_contract_usd", "budget_usd", "split", "ledger",
                "spot_from_options", "shift_delayed"):
        assert f"{key}: missing" in str(err.value)


def test_a_candidate_is_checked_when_the_spec_loads(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, [])
    bad = {**BREAKOUT, "rule": {"name": "opening_range", "opening_range": {**BREAKOUT["rule"]["opening_range"],
                                                                           "stop_fraction": 2}}}
    with pytest.raises(bench.BenchError, match="above 0 and below 1"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [bad]), tmp_path)
    with pytest.raises(bench.BenchError, match="cannot both size it"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [{**FLAT, "risk_fraction": 0.05,
                                                               "overrides": {"gate.max_loss_per_trade": 100}}]),
                        tmp_path)
    with pytest.raises(bench.BenchError, match="the same name"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [FLAT, FLAT]), tmp_path)


def test_the_split_is_permanent_and_only_walks_forward(tmp_path):
    ledger = bench.Ledger(tmp_path / "l.db")
    now = datetime(2026, 11, 10, tzinfo=ET)
    split = ledger.assign(DAYS[:3], [DAYS[3]], 2, 1, now)
    assert split == {DAYS[0]: "development", DAYS[1]: "development", DAYS[2]: "evaluation", DAYS[3]: "development"}
    later = ledger.assign(DAYS[:3] + [date(2026, 11, 6)], [DAYS[3]], 3, 1, now)  # walk forward: the old sealed night
    assert later[DAYS[2]] == "development" and later[date(2026, 11, 6)] == "evaluation"  # develops, a new one seals
    with pytest.raises(bench.BenchError, match="can never be sealed"):
        ledger.assign(DAYS[:3] + [date(2026, 11, 6)], [DAYS[3]], 1, 3, now)
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        with ledger.conn:
            ledger.conn.execute("DELETE FROM assignments")


def test_development_runs_rank_candidates_by_the_account_they_leave(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT, BREAKOUT])
    code = bench_cli.main(["--spec", str(spec), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=ShortHours())
    out = capsys.readouterr().out
    assert code == 0, out
    assert "Research bench, development nights (tuned on these nights: not evidence)" in out
    assert "flat (spec" in out and "ending balance 2000.00 USD (+0.00%)" in out
    lines = [l for l in out.splitlines() if l.startswith("  2026-11-0")]
    assert len(lines) == 4  # two nights for each candidate, every night on its own line
    rank = out[out.index("By ending balance"):]
    assert rank.splitlines()[1].startswith("  1. breakout")  # SPY rose all night: the breakout made money
    # each night: the trades at the far side, less 0.65 per contract per leg per side, carried into the balance
    # (5 one-lot spreads: 2 legs opened and closed, 20 contracts, 13.00)
    assert ("2026-11-02  max loss/trade 123.45: 1 trades, P&L +52.50 at the far side, commissions 13.00, AI 0.0000:"
            " net +39.50 → balance 2039.50") in out
    assert "ending balance 2079.00 USD (+3.95%)" in out


def test_compounding_sizes_each_night_from_the_balance(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:2])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [{**BREAKOUT, "name": "compound",
                                                                  "risk_fraction": 0.05}]), tmp_path)
    source = eventlog.open_log(spec.recorded_log)
    import replay
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development"), (DAYS[1], "development")], source,
                       ShortHours(), None, replay.replay, [D(0)], CODE)
    first, second = result.nights
    assert first.max_loss_used == D("100.00")  # 5% of 2000
    assert second.max_loss_used == (first.balance_after * D("0.05")).quantize(D("0.01"), rounding="ROUND_DOWN")
    again = bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], source, ShortHours(), None,
                      replay.replay, [D(0)], CODE)
    assert again.nights[0] == first  # kept, not run again


def test_the_owners_shares_size_each_night_from_the_balance(tmp_path, write_config):
    """As a live night's limits come from the bot's fund (core/capital.py), a bench night's come from its balance."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:2])
    data["gate"].update(max_loss_per_trade_fraction=0.05, daily_loss_stop_fraction=0.1)
    write_config(data)
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    source = eventlog.open_log(spec.recorded_log)
    import replay
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development"), (DAYS[1], "development")], source,
                       ShortHours(), None, replay.replay, [D(0)], CODE)
    first, second = result.nights
    assert first.max_loss_used == D("100.00")  # 5% of 2000, under the 123.45 ceiling
    assert second.max_loss_used == (first.balance_after * D("0.05")).quantize(D("0.01"), rounding="ROUND_DOWN")
    kept = sorted((spec.runs / f"breakout-{spec.candidates[0].sha256[:12]}").glob(f"{DAYS[0]}-maxloss*.db"))
    out = eventlog.open_log(kept[0])
    assert [d for _, k, d in eventlog.events_for(out, DAYS[0], "preview") if k == "limits"] == [
        "max loss per trade 100.00 USD, daily loss stop 200.00 USD"]  # 10% of 2000, under the 456.78 ceiling


def test_an_evaluation_run_is_a_counted_trial_tied_to_a_release(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT])
    now = datetime(2026, 11, 10, tzinfo=ET)
    from core.release import ReleaseError

    def dirty():
        raise ReleaseError("the checkout has uncommitted changes")
    assert bench_cli.main(["--spec", str(spec), "--set", "evaluation"], now=now, hours=ShortHours(),
                          current_release=dirty) == 1
    assert "uncommitted changes" in capsys.readouterr().err
    tagged = lambda: Release("v-bench", "d" * 40)  # noqa: E731
    assert bench_cli.main(["--spec", str(spec), "--set", "evaluation"], now=now, hours=ShortHours(),
                          current_release=tagged) == 0
    out = capsys.readouterr().out
    assert "sealed: counted trials" in out and "so far, all candidates: 1" in out
    ledger = bench.Ledger(tmp_path / "bench" / "ledger.db")
    assert ledger.conn.execute("SELECT candidate, night_set, release FROM runs").fetchall() == [
        ("flat", "evaluation", "v-bench")]
    changed = spec_file(tmp_path, cfg_path, data, [{**FLAT, "bars_lookback": 30}])
    assert bench_cli.main(["--spec", str(changed), "--set", "development"], now=now, hours=ShortHours()) == 1
    assert "a changed candidate is a new candidate" in capsys.readouterr().err


def test_delayed_nights_only_ever_develop(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3], delayed=[DAYS[1]])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT], development=1, evaluation=1)
    assert bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET)) == 0
    out = capsys.readouterr().out
    assert "2026-11-03  development  (delayed data)" in out and "2026-11-04  evaluation" in out


def test_the_budget_stops_agent_candidates(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    agent_candidate = {"name": "model", "rule": {"name": "stand_aside"}, "agent": {
        "provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v1.md", "max_tokens": 100,
        "effort": "low", "bar_seconds": 60, "bars_lookback": 20,
        "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}}
    from pathlib import Path
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [agent_candidate]), Path(__file__).parent.parent)
    import replay
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], eventlog.open_log(spec.recorded_log),
                       ShortHours(), lambda prof: None, replay.replay, [D(0)], CODE)
    assert result.stopped == "2026-11-02: the bench budget 0 USD is spent" and result.nights == []


def test_a_provider_failure_stops_the_bench_and_keeps_no_night(tmp_path, write_config):
    """A refused call (a free tier's daily limit, an outage) is not the model's decision: the night is not kept and
    the bench stops, so a later run replays it instead of scoring it as no trade (owner's Gemini bench, 3 November)."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    agent_candidate = {"name": "model", "rule": {"name": "stand_aside"}, "agent": {
        "provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v1.md", "max_tokens": 100,
        "effort": "low", "bar_seconds": 60, "bars_lookback": 20,
        "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}}
    from pathlib import Path
    path = spec_file(tmp_path, cfg_path, data, [agent_candidate])
    raw = yaml.safe_load(path.read_text())
    raw["budget_usd"] = 1
    path.write_text(yaml.safe_dump(raw))
    spec = bench.load_spec(path, Path(__file__).parent.parent)
    from core.decision import agent as agent_module

    class Refusing:
        model = "claude-test"
        extra_system = ""

        def ask(self, *a):
            raise agent_module.BackendError('HTTP 429: {"error": "quota exceeded"}')
    import replay
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], eventlog.open_log(spec.recorded_log),
                       ShortHours(), lambda prof: Refusing(), replay.replay, [D(0)], CODE)
    assert result.nights == [] and result.stopped.startswith("2026-11-02: the AI provider failed")
    assert "HTTP 429" in result.stopped and "Run the bench again later" in result.stopped
    assert not any(spec.runs.rglob("*.db"))  # nothing kept, partial removed


def one_night(spec, c, code=CODE, night_set="development"):
    import replay
    return bench.run(spec, c, [(DAYS[0], night_set)], eventlog.open_log(spec.recorded_log), ShortHours(), None,
                     replay.replay, [D(0)], code).nights[0]


def test_a_kept_night_is_run_again_when_the_config_or_the_code_changes(tmp_path, write_config):
    # Review R19: a finished night was reused whatever had changed since, so a tightened config still scored the
    # trades it now forbids
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    first = one_night(spec, spec.candidates[0])
    assert first.trades == 1
    assert one_night(spec, spec.candidates[0]) == first  # nothing changed: kept
    data["gate"]["allowed_structures"] = ["long_put"]  # the owner forbids the call spread the breakout trades
    cfg_path.write_text(yaml.safe_dump(data, sort_keys=False))
    assert one_night(spec, spec.candidates[0]).trades == 0
    assert one_night(spec, spec.candidates[0], code="d" * 40).trades == 0  # other code: run again, and still none


def test_an_interrupted_night_is_never_kept_or_counted_twice(tmp_path, write_config, monkeypatch):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    from core.engine import DecisionLoop
    finish = DecisionLoop.finish

    def interrupted(self, now):
        raise KeyboardInterrupt("Ctrl-C near the end of the night")
    monkeypatch.setattr(DecisionLoop, "finish", interrupted)
    with pytest.raises(KeyboardInterrupt):
        one_night(spec, spec.candidates[0])
    monkeypatch.setattr(DecisionLoop, "finish", finish)
    again = one_night(spec, spec.candidates[0])
    assert again.trades == 1  # once, not the interrupted run's trade as well
    folder = next(spec.runs.iterdir())
    assert [p.name for p in folder.iterdir() if "partial" in p.name] == []


def test_overrides_may_tighten_the_owners_limits_never_loosen_them(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, [])
    loose = {**FLAT, "name": "loose", "overrides": {
        "gate.max_loss_per_trade": 50000, "gate.daily_loss_stop": 1000000, "gate.max_open_positions": 99,
        "gate.allowed_structures": ["long_call", "call_debit_spread"], "session.flatten": "15:50",
        "session.entry_start": "09:30", "events.rules": {"cpi": {"mode": "flag_only"}}}}
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [loose]), tmp_path)
    with pytest.raises(bench.BenchError) as err:
        bench.limits_kept(spec, spec.candidates[0])
    text = str(err.value)
    for key in ("gate.max_loss_per_trade", "gate.daily_loss_stop", "gate.max_open_positions",
                "gate.allowed_structures", "session.flatten", "session.entry_start"):
        assert f"{key}: " in text and "would loosen your" in text
    assert "events.rules: not a setting a candidate may change" in text
    with pytest.raises(bench.BenchError, match="would loosen"):
        one_night(spec, spec.candidates[0])  # refused before any night runs
    tight = {**FLAT, "name": "tight", "overrides": {
        "gate.max_loss_per_trade": 100, "gate.max_open_positions": 1, "gate.allowed_structures": ["call_debit_spread"],
        "session.no_new_entries": "09:45", "session.flatten": "09:46", "session.entry_start": "09:35",
        "session.flatten_margin_minutes": 3,
        "agent.decision_interval_seconds": 120}}
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [tight]), tmp_path)
    bench.limits_kept(spec, spec.candidates[0])  # tighter, and a tuning setting: allowed


def test_no_usd_cap_is_the_loosest_a_candidate_may_only_add_one(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, [])
    loose = {**FLAT, "name": "loose", "overrides": {"gate.max_loss_per_trade": "none"}}
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [loose]), tmp_path)
    with pytest.raises(bench.BenchError, match="gate.max_loss_per_trade: None would loosen"):
        bench.limits_kept(spec, spec.candidates[0])  # the owner's cap may not be taken away
    data["gate"]["max_loss_per_trade"] = "none"
    cfg_path = write_config(data)
    capped = {**FLAT, "name": "capped", "overrides": {"gate.max_loss_per_trade": 75}}
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [capped]), tmp_path)
    bench.limits_kept(spec, spec.candidates[0])  # adding a cap where the owner has none tightens: allowed


def test_the_cli_refuses_a_loosening_candidate_before_running_any(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    loose = {**FLAT, "name": "loose", "overrides": {"gate.max_trades_per_session": 99}}
    spec = spec_file(tmp_path, cfg_path, data, [FLAT, loose])
    assert bench_cli.main(["--spec", str(spec), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=ShortHours()) == 1
    assert "gate.max_trades_per_session: 99 would loosen your 5" in capsys.readouterr().err
    assert not (tmp_path / "bench" / "ledger-runs").exists()  # nothing ran, not even the first candidate


def test_a_night_live_would_not_arm_says_so_in_the_bench(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    Path(data["events"]["calendar"]).write_text("complete_through: null\nevents: []\n")  # as it shipped at first
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    n = one_night(spec, spec.candidates[0])
    assert n.trades == 0 and n.final_state.startswith("live would not arm this night: the event calendar")


def test_the_spec_says_where_spys_price_comes_from_and_a_change_runs_the_night_again(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    path = spec_file(tmp_path, cfg_path, data, [FLAT])
    text = path.read_text().replace("spot_from_options: false", "spot_from_options: maybe")
    path.write_text(text)
    with pytest.raises(bench.BenchError, match="spot_from_options: must be true or false"):
        bench.load_spec(path, tmp_path)
    seen = []

    def replay_night(*args, **kwargs):
        seen.append(kwargs["spot_from_options"])
        import replay
        return replay.replay(*args, **kwargs)
    for flag in (False, True, True):
        spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [FLAT]), tmp_path)
        spec = __import__("dataclasses").replace(spec, spot_from_options=flag)
        bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], eventlog.open_log(spec.recorded_log),
                  ShortHours(), None, replay_night, [D(0)], CODE)
    assert seen == [False, True]  # the third run reused the night kept for True


def test_shift_delayed_needs_a_measurable_delay_on_delayed_nights(tmp_path, write_config):
    import dataclasses
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:2], delayed=[DAYS[1]])  # no trade times recorded
    spec = dataclasses.replace(bench.load_spec(spec_file(tmp_path, cfg_path, data, [FLAT]), tmp_path),
                               shift_delayed=True)
    source = eventlog.open_log(spec.recorded_log)
    import replay
    real = bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], source, ShortHours(), None,
                     replay.replay, [D(0)], CODE)
    assert real.nights[0].final_state.startswith("off")  # a real-time night has nothing to shift
    with pytest.raises(bench.BenchError, match="shift_delayed is on, but this night's delay cannot be measured"):
        bench.run(spec, spec.candidates[0], [(DAYS[1], "development")], source, ShortHours(), None, replay.replay,
                  [D(0)], CODE)


SELLER = {"name": "condor", "bar_seconds": 60, "bars_lookback": 20, "bench_structures": ["iron_condor"],
          "rule": {"name": "premium_selling", "premium_selling": {
              "entry_at": "09:35", "structure": "iron_condor", "short_distance": 2, "wing_width": 1,
              "min_credit": 0.05, "stop_multiple": 2, "target_fraction": 0.5, "time_exit": "09:45"}}}


def test_a_selling_candidate_names_its_structures_and_only_a_rule_may_sell(tmp_path, write_config):
    cfg_path, data = record_nights(tmp_path, write_config, [])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [SELLER]), tmp_path)
    assert spec.candidates[0].bench_structures == ("iron_condor",)
    no_key = {k: v for k, v in SELLER.items() if k != "bench_structures"}
    with pytest.raises(bench.BenchError, match="sells: name its structures in bench_structures"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [no_key]), tmp_path)
    with pytest.raises(bench.BenchError, match="a list from call_credit_spread, put_credit_spread, iron_condor"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [{**SELLER, "bench_structures": ["short_strangle"]}]),
                        tmp_path)
    agent = {"name": "ai", "rule": {"name": "stand_aside"}, "bench_structures": ["iron_condor"],
             "agent": {"provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v1.md",
                       "max_tokens": 100, "effort": "low", "bar_seconds": 60, "bars_lookback": 20,
                       "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}}
    with pytest.raises(bench.BenchError, match="the agent never sells"):
        bench.load_spec(spec_file(tmp_path, cfg_path, data, [agent]), Path(__file__).resolve().parent.parent)


def test_a_selling_night_is_labelled_bench_only(tmp_path, write_config, capsys):
    import replay
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:1])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [SELLER]), tmp_path)
    source = eventlog.open_log(spec.recorded_log)
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development")], source, ShortHours(), None,
                       replay.replay, [D(0)], CODE)
    kept = next((spec.runs / f"condor-{spec.candidates[0].sha256[:12]}").glob(f"{DAYS[0]}-maxloss*.db"))
    out = eventlog.open_log(kept)
    note = [d for _, k, d in eventlog.events_for(out, DAYS[0], "preview") if k == "replay"][0]
    assert "SELLS IRON_CONDOR: BENCH ONLY: NOT A STRUCTURE THE BOT MAY TRADE" in note
    logged = eventlog.events_for(out, DAYS[0], "preview")
    # judged like any entry: on this test feed the condor's credit is thin, and the cost limit refuses it
    assert [d for _, k, d in logged if k in ("entry_filled", "closed")] == []
    assert "friction_within_limit" in [d for _, k, d in logged if k == "entry_rejected"][0]
    assert "sells iron_condor: bench only" in bench.report([result], "development", 0)


def test_a_run_says_each_night_as_it_goes_and_keeps_it_durably(tmp_path, write_config):
    """The owner's first run printed nothing for an hour and was stopped: now each night says itself."""
    import sqlite3
    import replay
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:2])
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    source = eventlog.open_log(spec.recorded_log)
    said: list[str] = []
    nights = [(DAYS[0], "development"), (DAYS[1], "development")]
    bench.run(spec, spec.candidates[0], nights, source, ShortHours(), None, replay.replay, [D(0)], CODE, say=said.append)
    assert said[0].startswith("breakout  2026-11-02  1/2  1 trades, net +39.50 -> 2039.50")
    bench.run(spec, spec.candidates[0], nights, source, ShortHours(), None, replay.replay, [D(0)], CODE, say=said.append)
    assert said[-1].endswith("(kept from an earlier run)")
    kept = next((spec.runs / f"breakout-{spec.candidates[0].sha256[:12]}").glob("*.db"))
    assert not Path(f"{kept}-wal").exists() or Path(f"{kept}-wal").stat().st_size == 0  # written out in full
    assert sqlite3.connect(kept).execute("PRAGMA integrity_check").fetchone() == ("ok",)


def test_a_strategy_stops_where_its_fund_falls_below_the_owners_floor(tmp_path, write_config):
    """A live night would not start below the floor, so the bench does not replay the nights after it."""
    import replay
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:2])
    data["gate"]["trading_capital_floor_usd"] = 2010  # the bench starts at 2000: already below it
    write_config(data)
    spec = bench.load_spec(spec_file(tmp_path, cfg_path, data, [BREAKOUT]), tmp_path)
    source = eventlog.open_log(spec.recorded_log)
    result = bench.run(spec, spec.candidates[0], [(DAYS[0], "development"), (DAYS[1], "development")], source,
                       ShortHours(), None, replay.replay, [D(0)], CODE)
    assert result.nights == [] and result.stopped == "2026-11-02: the balance 2000.00 is below your floor of 2010 USD: stopped here"
    assert "STOPPED: 2026-11-02: the balance 2000.00 is below your floor" in bench.report([result], "development", 0)


def test_the_report_adds_sharpe_sortino_payoff_and_a_breakdown(tmp_path, write_config, capsys):
    """Reviewer point 3 (owner, 31 October): beyond the balance, and by what kind of day it was."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [BREAKOUT], development=3, evaluation=0)
    assert bench_cli.main(["--spec", str(spec), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=ShortHours()) == 0
    out = capsys.readouterr().out
    assert "Sortino n/a (yearly scale, 252 trading days); average winning night +39.50, average losing night n/a," \
           " payoff n/a" in out  # three wins, no losing night: no downside to measure, no payoff ratio
    assert "by weekday: Mon 1 nights, 1 trades, net +39.50; Tue 1 nights" in out
    assert "by market events: none 3 nights, 3 trades, net +118.50" in out
    assert "by SPY's move that day: " in out and "(quiet: a range under" in out


def test_risk_stats_from_the_nights():
    r = bench.Result(None, D("100"))
    for day, net in ((DAYS[0], D("10")), (DAYS[1], D("-5")), (DAYS[2], D("5"))):
        balance = (r.nights[-1].balance_after if r.nights else D("100")) + net
        r.nights.append(bench.NightResult(day, "development", 1, net, D(0), D(0), D("50"), balance, "off"))
    s = bench.risk_stats(r)
    assert s["avg_win"] == D("7.5") and s["avg_loss"] == D("5") and s["payoff"] == D("1.5")
    assert s["sharpe"] > 0 and s["sortino"] > s["sharpe"]


def test_take_every_setup_on_a_one_setup_menu_trades_like_the_rule_alone(tmp_path, write_config, capsys):
    """The rule menu (DECISION_2026-11-03_rule-menu.md): with no AI, `name: menu` takes each setup when offered, so a
    menu of the breakout alone leaves the same account as the breakout."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    every = {"name": "take-every", "bar_seconds": 60, "bars_lookback": 20,
             "rule": {**BREAKOUT["rule"], "name": "menu", "menu": {"setups": ["opening_range"]}}}
    spec = spec_file(tmp_path, cfg_path, data, [BREAKOUT, every])
    code = bench_cli.main(["--spec", str(spec), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=ShortHours())
    out = capsys.readouterr().out
    assert code == 0, out
    assert out.count("ending balance 2079.00 USD (+3.95%)") == 2


def test_a_first_look_runs_only_the_latest_development_nights(tmp_path, write_config, capsys):
    """Owner, 3 November: a first screen on fewer nights; an evaluation trial still runs on every sealed night."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT])
    code = bench_cli.main(["--spec", str(spec), "--set", "development", "--last", "1"],
                          now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    out = capsys.readouterr().out
    assert code == 0, out
    assert "A first look: the latest 1 of 2 development nights (2026-11-03 to 2026-11-03)" in out
    assert len([l for l in out.splitlines() if l.startswith("  2026-11-0")]) == 1
    refused = bench_cli.main(["--spec", str(spec), "--set", "evaluation", "--last", "1"],
                             now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    assert refused == 1 and "--last is for development nights only" in capsys.readouterr().err



def test_the_report_shows_how_often_it_trades_and_compares_with_cash(tmp_path, write_config, capsys):
    """Owner, 3 November: a strategy that rarely trades leaves the fund idle; the bank pays interest, and running the
    bot costs money. With the owner's two optional numbers, every candidate is set against cash."""
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    path = spec_file(tmp_path, cfg_path, data, [FLAT, BREAKOUT])
    raw = yaml.safe_load(path.read_text())
    raw["cash_rate_per_year"] = 0.05
    raw["fixed_costs_usd_per_month"] = 10
    path.write_text(yaml.safe_dump(raw))
    code = bench_cli.main(["--spec", str(path), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=ShortHours())
    out = capsys.readouterr().out
    assert code == 0, out
    assert "how often: 0.0 trades a month (21 nights), a trade on 0% of nights, the longest stretch without a trade 2" \
           " nights" in out  # flat
    assert "how often: 21.0 trades a month (21 nights), a trade on 100% of nights" in out  # breakout, one a night
    # two nights, 2 calendar days: the bank at 5% a year; less 10 USD a month of fixed costs for those days
    assert "against cash over 2 calendar days: the bank at 5.00% a year would hold 2000.53 USD; this candidate " \
           "1999.34 USD after fixed costs of 10 USD a month: 1.19 USD worse than cash" in out  # flat: costs only
    assert "after fixed costs 2078.34, cash 2000.53" in out
    raw["cash_rate_per_year"] = 1.5
    path.write_text(yaml.safe_dump(raw))
    with pytest.raises(bench.BenchError, match="cash_rate_per_year: must be a share a year"):
        bench.load_spec(path, Path(__file__).parent.parent)
