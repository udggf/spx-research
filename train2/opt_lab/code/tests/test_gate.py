"""M2: every gate check has a pass test and a fail test; missing or bad input fails closed.

The test values (conftest.TEST_VALUES) exercise the code and are not suggestions for the owner's config.
"""
from dataclasses import replace
from datetime import datetime, time
from decimal import Decimal as D

import pytest

from core import config, gate
from core.clock import ET
from core.gate import EntryIntent, ExitPlan, Leg, LegQuote, OpenPosition, SessionState

BAND = frozenset((r, D(k)) for k in range(581, 590) for r in ("C", "P"))
CHAIN = frozenset((r, D(k)) for k in range(570, 601) for r in ("C", "P"))
NOW = datetime(2026, 11, 2, 10, 30, tzinfo=ET)
FRESH = datetime(2026, 11, 2, 10, 29, 58, tzinfo=ET)  # 2 s before NOW; the test limits are 9 s and 47 s
QUOTES = {
    ("C", D(585)): LegQuote(bid=D("0.60"), ask=D("0.62"), data_type=1, received_at=FRESH),
    ("C", D(586)): LegQuote(bid=D("0.28"), ask=D("0.30"), data_type=1, received_at=FRESH),
    ("P", D(585)): LegQuote(bid=D("0.55"), ask=D("0.57"), data_type=1, received_at=FRESH),
    ("P", D(584)): LegQuote(bid=D("0.25"), ask=D("0.27"), data_type=1, received_at=FRESH),
}
AGENT_KEYS = frozenset({"ts", "release", "action", "underlying", "enter", "direction", "structure", "legs",
                        "right", "strike", "side", "max_entry_price", "exit_plan", "stop_premium",
                        "target_premium", "invalidation_price", "time_exit", "confidence", "drivers", "rationale"})


@pytest.fixture
def cfg(write_config):
    return config.load(write_config(), "preview").config


def entry(**changes) -> EntryIntent:
    base = EntryIntent(
        underlying="SPY",
        structure="call_debit_spread",
        legs=(Leg("C", D(585), "buy"), Leg("C", D(586), "sell")),
        max_entry_price=D("0.34"),
        limit_price=D("0.33"),  # combo mid 0.32; the test allowance above mid is 0.03
        quantity=3,  # worst case 0.33 × 100 × 3 = 99, under the test max loss 123.45
        multiplier=100,
        exit_plan=ExitPlan(stop_premium=D("0.16"), target_premium=D("0.60"), time_exit=time(15, 0)),
        bracket_attached=True,
        agent_keys=AGENT_KEYS,
    )
    return replace(base, **changes)


def state(**changes) -> SessionState:
    base = SessionState(
        now=NOW,
        armed=True,
        armed_config_sha256="a" * 64,
        config_sha256="a" * 64,
        entries_today=1,
        open_positions=0,
        realised_pnl=D("-50"),
        open_pnl=D("0"),
        share_position=0,
        underlying_data_type=1,
        underlying_quote_at=FRESH,
        chain=CHAIN,
        streamed=BAND,
        quotes=QUOTES,
        last_trade_time=datetime(2026, 11, 2, 16, 0, tzinfo=ET),
    )
    return replace(base, **changes)


def quotes_with(key, **changes):
    q = dict(QUOTES)
    q[key] = replace(QUOTES[key], **changes)
    return q


# Pass tests: a valid entry passes every check, and the decision approves it.


@pytest.mark.parametrize(("name", "check"), gate.ENTRY_CHECKS, ids=[n for n, _ in gate.ENTRY_CHECKS])
def test_every_check_passes_a_valid_entry(cfg, name, check):
    result = check(entry(), state(), cfg)
    assert result == gate.Check(name, True)


def test_a_valid_entry_is_approved(cfg):
    decision = gate.evaluate(entry(), state(), cfg)
    assert decision.approved and not decision.halt
    assert [c.name for c in decision.checks] == [n for n, _ in gate.ENTRY_CHECKS]


def test_a_valid_put_spread_and_a_long_option_pass_the_shape_checks(cfg):
    put_spread = entry(structure="put_debit_spread", legs=(Leg("P", D(585), "buy"), Leg("P", D(584), "sell")),
                       limit_price=D("0.31"), max_entry_price=D("0.32"))
    assert gate.evaluate(put_spread, state(), cfg).approved
    long_call = entry(structure="long_call", legs=(Leg("C", D(585), "buy"),), limit_price=D("0.61"),
                      max_entry_price=D("0.62"), quantity=2,
                      exit_plan=ExitPlan(D("0.30"), D("1.20"), time(15, 0)))
    for name in ("defined_risk", "max_loss_per_trade", "entry_price_sane", "exit_plan_valid"):
        assert dict(gate.ENTRY_CHECKS)[name](long_call, state(), cfg).passed, name


# Fail tests: one per check, each failing that check alone.

FAILS = [
    ("armed", {}, {"armed": False}, "not armed", False),
    ("config_integrity", {}, {"config_sha256": "b" * 64}, "changed since arming", True),
    ("config_integrity", {}, {"armed_config_sha256": None}, "no config hash", True),
    ("underlying_allowed", {"underlying": "SPX"}, {}, "not in the allowed underlyings", False),
    ("allowed_structure", {"structure": "long_call", "legs": (Leg("C", D(585), "buy"),)}, {}, "not in the allowed menu", False),
    ("allowed_structure", {"structure": "iron_condor"}, {"simulated": True}, "bench only, and no bench candidate", False),
    # a structure sold for a credit, whenever the book can send orders, even if a candidate turned it on
    ("bench_only", {"structure": "iron_condor"}, {"bench_structures": ("iron_condor",)}, "bench only: not a structure",
     False),
    ("defined_risk", {"structure": "short_put"}, {}, "not a defined-risk structure", False),
    ("defined_risk", {"legs": (Leg("C", D(585), "sell"), Leg("C", D(586), "buy"))}, {}, "buys the lower strike", False),
    ("defined_risk", {"legs": (Leg("C", D(585), "buy"), Leg("P", D(586), "sell"))}, {}, "do not form", False),
    ("defined_risk", {"legs": (Leg("C", D(585), "buy"), Leg("C", D(585), "sell"))}, {}, "same contract", False),
    ("defined_risk", {"limit_price": D("1.00"), "max_entry_price": D("1.00")}, {}, "not less than the spread's width", False),
    ("defined_risk", {"limit_price": D("0")}, {}, "not a debit", False),
    ("max_loss_per_trade", {"quantity": 4}, {}, "exceeds the max loss", False),
    ("max_loss_per_trade", {"quantity": 0}, {}, "at least 1", False),
    ("max_open_positions", {}, {"open_positions": 3}, "the limit is 3", False),
    ("max_trades_per_session", {}, {"entries_today": 5}, "the limit is 5", False),
    ("daily_loss_stop", {}, {"realised_pnl": D("-456.78")}, "reached the daily loss stop", True),
    ("daily_loss_stop", {}, {"realised_pnl": D("-400"), "open_pnl": D("-56.78")}, "reached the daily loss stop", True),
    ("time_window", {}, {"now": datetime(2026, 11, 2, 9, 40, tzinfo=ET)}, "outside the entry window", False),
    ("time_window", {}, {"now": datetime(2026, 11, 2, 14, 47, tzinfo=ET)}, "outside the entry window", False),
    ("no_share_position", {}, {"share_position": 100}, "shares of the underlying are held", True),
    ("market_data_real_time", {}, {"underlying_data_type": 3}, "not real-time", True),
    ("market_data_real_time", {}, {"quotes": quotes_with(("C", D(586)), data_type=2)}, "not real-time", True),
    ("quotes_fresh", {}, {"underlying_quote_at": datetime(2026, 11, 2, 10, 29, 50, tzinfo=ET)}, "10 s old", False),
    ("quotes_fresh", {}, {"underlying_quote_at": datetime(2026, 11, 2, 10, 29, 0, tzinfo=ET)}, "60 s old", True),
    ("quotes_fresh", {}, {"quotes": quotes_with(("C", D(586)), received_at=datetime(2026, 11, 2, 10, 29, 40, tzinfo=ET))},
     "20 s old", False),
    ("strikes_valid", {"legs": (Leg("C", D(595), "buy"), Leg("C", D(596), "sell"))}, {}, "outside the streamed band", False),
    ("strikes_valid", {"legs": (Leg("C", D("585.5"), "buy"), Leg("C", D(586), "sell"))}, {}, "not in today's chain", False),
    ("entry_price_sane", {"limit_price": D("0.36"), "max_entry_price": D("0.40")}, {}, "above the mid", False),
    ("entry_price_sane", {"max_entry_price": D("0.32")}, {}, "above the agent's ceiling", False),
    ("entry_price_sane", {}, {"quotes": quotes_with(("C", D(585)), ask=D("0.70"))}, "wider than", False),
    ("entry_price_sane", {}, {"quotes": quotes_with(("C", D(585)), bid=D("0"))}, "no bid", False),
    ("entry_price_sane", {}, {"quotes": quotes_with(("C", D(585)), bid=D("0.63"))}, "crossed", False),
    ("entry_price_sane", {}, {"quotes": quotes_with(("C", D(585)), bid=None)}, "no complete quote", False),
    # the sold leg's mid lifted so the net mid is 0.02: 4 × 0.21 + 2 × (0.33 − 0.02) × 100 = 62.84 on 33.00 paid
    ("friction_within_limit", {}, {"quotes": quotes_with(("C", D(586)), bid=D("0.585"), ask=D("0.615"))},
     "of the $33.00 paid; the limit is 60%", False),
    ("friction_within_limit", {}, {"quotes": quotes_with(("C", D(586)), ask=None)}, "no complete quote", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("0.33"), D("0.60"), time(15, 0))}, {}, "below the entry", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("-0.01"), D("0.60"), time(15, 0))}, {}, "at least 0", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("0.16"), D("0.33"), time(15, 0))}, {}, "above the entry", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("0.16"), D("1.10"), time(15, 0))}, {}, "above the spread's width", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("0.16"), D("0.60"), time(15, 30))}, {}, "after the flatten time", False),
    ("exit_plan_valid", {"exit_plan": ExitPlan(D("0.16"), D("0.60"), time(10, 0))}, {}, "already passed", False),
    ("flat_before_bell", {}, {"last_trade_time": datetime(2026, 11, 2, 15, 30, tzinfo=ET)}, "options' last trade", False),
    ("no_agent_quantity", {"agent_keys": AGENT_KEYS | {"quantity"}}, {}, "size field: quantity", False),
    ("no_agent_quantity", {"agent_keys": AGENT_KEYS | {"Contracts"}}, {}, "size field: contracts", False),
    ("bracket_attached", {"bracket_attached": False}, {}, "no broker-held stop", False),
    ("event_window", {}, {"event_blocks": ("cpi at 08:30 ET: no new entries 08:23–08:53 ET",)}, "cpi at 08:30", False),
]


@pytest.mark.parametrize(("name", "intent_changes", "state_changes", "reason", "halts"), FAILS,
                         ids=[f"{f[0]}-{i}" for i, f in enumerate(FAILS)])
def test_each_check_fails_its_own_bad_input(cfg, name, intent_changes, state_changes, reason, halts):
    decision = gate.evaluate(entry(**intent_changes), state(**state_changes), cfg)
    failed = {c.name: c for c in decision.failures}
    assert name in failed, decision.failures
    assert reason in failed[name].reason
    assert failed[name].halts is halts
    assert not decision.approved
    assert decision.halt is any(c.halts for c in decision.failures)


def test_every_check_has_a_fail_test():
    assert {f[0] for f in FAILS} == {n for n, _ in gate.ENTRY_CHECKS}


# Limits come from the config: the same entry flips with the owner's numbers.


def test_limits_are_read_from_the_config(write_config, tmp_path):
    from conftest import values

    data = values(tmp_path)
    data["gate"]["max_loss_per_trade"] = 132
    roomier = config.load(write_config(data), "preview").config
    assert gate.evaluate(entry(quantity=4), state(), roomier).approved
    data["gate"]["max_quote_spread"] = 0.01
    tighter = config.load(write_config(data), "preview").config
    assert "entry_price_sane" in {c.name for c in gate.evaluate(entry(), state(), tighter).failures}


# Fail closed.


def test_every_failure_is_reported_not_only_the_first(cfg):
    decision = gate.evaluate(entry(bracket_attached=False, underlying="SPX"), state(armed=False), cfg)
    assert {c.name for c in decision.failures} == {"armed", "underlying_allowed", "bracket_attached"}


def test_mistyped_input_fails_closed(cfg):
    decision = gate.evaluate(entry(limit_price=0.33), state(), cfg)  # a float, not a Decimal
    assert not decision.approved
    assert any("could not be checked" in c.reason for c in decision.failures)


def test_missing_quote_fails_closed(cfg):
    quotes = {k: v for k, v in QUOTES.items() if k != ("C", D(586))}
    decision = gate.evaluate(entry(), state(quotes=quotes), cfg)
    assert not decision.approved
    assert {"market_data_real_time", "quotes_fresh", "entry_price_sane"} <= {c.name for c in decision.failures}


def test_a_check_that_raises_rejects_the_entry(cfg, monkeypatch):
    def broken(i, s, c):
        raise RuntimeError("boom")

    monkeypatch.setattr(gate, "ENTRY_CHECKS", gate.ENTRY_CHECKS + (("broken", broken),))
    decision = gate.evaluate(entry(), state(), cfg)
    assert not decision.approved
    assert decision.failures == (gate.Check("broken", False, "could not be checked: RuntimeError: boom"),)


def test_armed_must_be_true_not_merely_truthy(cfg):
    assert not gate.check_armed(entry(), state(armed="yes"), cfg).passed


def test_the_menu_matches_the_config_choices():
    assert set(gate.SHAPES) == set(config.STRUCTURES)


def test_worst_case_loss_is_the_whole_debit():
    assert gate.worst_case_loss(D("0.33"), 100, 3) == D("99.00")


# Adjusting an open position's exit plan.


def position(**changes) -> OpenPosition:
    base = OpenPosition(
        structure="call_debit_spread",
        legs=(Leg("C", D(585), "buy"), Leg("C", D(586), "sell")),
        entry_price=D("0.33"),
        quantity=3,
        multiplier=100,
        exit_plan=ExitPlan(D("0.16"), D("0.60"), time(15, 0)),
    )
    return replace(base, **changes)


@pytest.mark.parametrize(
    ("plan", "approved", "failing"),
    [
        (ExitPlan(D("0.25"), D("0.60"), time(15, 0)), True, None),        # stop tightened
        (ExitPlan(D("0.16"), D("0.60"), time(14, 0)), True, None),        # time exit earlier
        (ExitPlan(D("0.10"), D("0.60"), time(15, 0)), True, None),        # loosened: loss 69, within 123.45
        (ExitPlan(D("0"), D("0.60"), time(15, 0)), False, "stop"),        # no stop: rule 6 needs a broker stop
        (ExitPlan(D("-0.01"), D("0.60"), time(15, 0)), False, "stop"),
        (ExitPlan(D("0.16"), D("0.16"), time(15, 0)), False, "target"),
        (ExitPlan(D("0.16"), D("1.10"), time(15, 0)), False, "target"),
        (ExitPlan(D("0.16"), D("0.60"), time(15, 30)), False, "time_exit"),  # after flatten
        (ExitPlan(D("0.16"), D("0.60"), time(10, 0)), False, "time_exit"),   # already passed
        (ExitPlan(D("0.16"), D("0.60"), time(15, 20)), True, None),          # later, still before flatten
    ],
)
def test_adjustments(cfg, plan, approved, failing):
    decision = gate.evaluate_adjustment(position(), plan, state(), cfg)
    assert decision.approved is approved
    if failing:
        assert failing in {c.name for c in decision.failures}


def test_a_looser_stop_beyond_the_max_loss_is_refused(cfg):
    big = position(quantity=4, entry_price=D("0.30"))  # loss at a stop of 0.01 would be 116: within 123.45
    assert gate.evaluate_adjustment(big, ExitPlan(D("0.01"), D("0.60"), time(15, 0)), state(), cfg).approved
    bigger = position(quantity=5, entry_price=D("0.30"), exit_plan=ExitPlan(D("0.10"), D("0.60"), time(15, 0)))
    decision = gate.evaluate_adjustment(bigger, ExitPlan(D("0.05"), D("0.60"), time(15, 0)), state(), cfg)
    assert not decision.approved
    assert "above the max loss" in decision.failures[0].reason


def test_tightening_is_never_blocked_by_session_limits(cfg):
    # Daily loss stop hit, trade limit reached, config changed: tightening still goes through.
    s = state(realised_pnl=D("-999"), entries_today=99, config_sha256="b" * 64, armed=False)
    assert gate.evaluate_adjustment(position(), ExitPlan(D("0.25"), D("0.60"), time(14, 0)), s, cfg).approved

