"""Bench-only premium selling (docs/decisions/DECISION_2026-10-31_bench-premium-selling.md): credit spreads and iron
condors, priced at the far side in the simulated book, turned on only by a bench candidate, never sent."""
from datetime import time
from decimal import Decimal as D

import pytest

from core import config, gate, sizing
from core.decision import rule as rules
from core.gate import ExitPlan, Leg
from core.orders import Refused
from test_engine import Harness, et, start

CONDOR = (Leg("P", D(582), "buy"), Leg("P", D(583), "sell"), Leg("C", D(588), "sell"), Leg("C", D(589), "buy"))
WINGS = {(582, "P"): (0.05, 0.06), (583, "P"): (0.15, 0.16), (588, "C"): (0.14, 0.15), (589, "C"): (0.04, 0.05)}
SETTINGS = rules.PremiumSettings(entry_at=time(9, 42), structure="iron_condor", short_distance=D(2), wing_width=D(1),
                                 min_credit=D("0.10"), stop_multiple=D(2), target_fraction=D("0.5"),
                                 time_exit=time(15, 0))


def selling(tmp_path, write_config, **kw):
    h = Harness(tmp_path, write_config, rule_only=True, rule=rules.PremiumSelling(SETTINGS), **kw)
    start(h)
    h.quotes(585.12, WINGS)
    for minute in (42, 43):
        h.at(et(9, minute))
    return h


def test_a_candidate_sells_an_iron_condor_at_the_far_side_and_takes_its_target(tmp_path, write_config):
    h = selling(tmp_path, write_config, bench_structures=("iron_condor",))
    filled = h.events("entry_filled")
    # 0.15 + 0.14 bid on the sold legs, less 0.06 + 0.05 asked for the bought ones
    assert filled == ["p1: 1 × iron_condor buy 582P/sell 583P/sell 588C/buy 589C at 0.18 credit (simulated) (bench "
                      "only: not a structure the bot may trade)"]
    # buying it back now costs 0.05 + 0.05 asked less 0.01 + 0.01 bid = 0.08, under the 0.09 target
    h.quotes(585.12, {(582, "P"): (0.01, 0.02), (583, "P"): (0.04, 0.05), (588, "C"): (0.04, 0.05),
                      (589, "C"): (0.01, 0.02)})
    h.at(et(9, 44))
    assert h.trades() == [("p1", "rule", 1, 1, "0.18", "0.09", "target 0.09", "9.00")]  # (0.18 − 0.09) × 100
    assert "bench only" in h.events("closed")[0]


def test_its_stop_is_the_cost_to_buy_it_back_and_a_gap_fills_worse(tmp_path, write_config):
    h = selling(tmp_path, write_config, bench_structures=("iron_condor",))
    assert h.events("entry_filled")
    h.quotes(583.0, {(582, "P"): (0.10, 0.11), (583, "P"): (0.40, 0.41)})  # 0.41 + 0.15 − 0.10 − 0.04 = 0.42
    h.at(et(9, 44))
    assert h.trades() == [("p1", "rule", 1, 1, "0.18", "0.42", "stop 0.36", "-24.00")]


def test_without_the_candidates_key_the_gate_refuses_it(tmp_path, write_config):
    h = selling(tmp_path, write_config)
    assert not h.events("entry_filled")
    assert "allowed_structure: 'iron_condor' is bench only" in h.events("entry_rejected")[0]


def test_the_order_manager_can_never_carry_one(tmp_path, write_config):
    with pytest.raises(ValueError, match="only on the simulated book"):
        Harness(tmp_path, write_config, broker=True, bench_structures=("iron_condor",))
    with pytest.raises(ValueError, match="not bench-only structures"):
        Harness(tmp_path, write_config, bench_structures=("call_debit_spread",))
    h = Harness(tmp_path, write_config, broker=True)
    intent = gate.EntryIntent("SPY", "iron_condor", CONDOR, D("0.18"), D("0.18"), 1, 100,
                              ExitPlan(D("0.36"), D("0.09"), time(15, 0)), True)
    approved = gate.Decision(True, False, ())
    with pytest.raises(Refused, match="bench only"):
        h.book.enter(intent, "neutral", et(10, 0), h.market, "rule", None, None, approved)


def test_worst_case_size_and_the_far_side_credit():
    assert gate.worst_case_loss(D("0.18"), 100, 1, "iron_condor", CONDOR) == D("82.00")  # the 1-wide wing less 0.18
    assert gate.risk_per_share("call_debit_spread", (), D("0.40")) == D("0.40")
    assert sizing.quantity(D("123.45"), gate.risk_per_share("iron_condor", CONDOR, D("0.18")), 100) == 1
    assert sizing.quantity(D("45.50"), gate.risk_per_share("iron_condor", CONDOR, D("0.30")), 100) == 0  # 70 > 45.50


@pytest.mark.parametrize(("legs", "credit", "problem"), [
    (CONDOR, D("0.18"), ""),
    ((Leg("P", D(583), "buy"), Leg("P", D(582), "sell"), *CONDOR[2:]), D("0.18"), "sells the higher strike"),
    ((*CONDOR[:2], Leg("C", D(589), "sell"), Leg("C", D(588), "buy")), D("0.18"), "sells the lower strike"),
    ((Leg("P", D(586), "buy"), Leg("P", D(589), "sell"), Leg("C", D(588), "sell"), Leg("C", D(589), "buy")),
     D("0.18"), "sold put must be below"),
    (CONDOR, D("1.00"), "not less than the widest wing"),
    (CONDOR, D(0), "not a credit"),
])
def test_a_credit_structures_shape(legs, credit, problem):
    found = gate._credit_shape("iron_condor", legs, credit)
    assert (found == "") if not problem else (problem in found), found


def test_a_credit_position_keeps_its_first_plan():
    held = gate.OpenPosition("iron_condor", CONDOR, D("0.18"), 1, 100, ExitPlan(D("0.36"), D("0.09"), time(15, 0)))
    decision = gate.evaluate_adjustment(held, ExitPlan(D("0.30"), D("0.09"), time(15, 0)), None, None)
    assert not decision.approved and "keeps its first exit plan" in decision.failures[0].reason


def test_the_rule_stands_aside_on_a_thin_credit_and_tries_once():
    rule = rules.PremiumSelling(SETTINGS)
    snapshot = {"now": "2026-11-02T09:42:00-05:00", "positions": [], "underlying": {"mid": 585.12},
                "options": [{"right": r, "strike": k, "bid": b / 10, "ask": a / 10}
                            for (k, r), (b, a) in WINGS.items()]}
    answer = rule.decide(snapshot, "SPY")
    assert answer["action"] == "stand_aside" and "minimum is 0.10" in answer["rationale"]
    assert rule.decide(snapshot, "SPY")["rationale"] == "One attempt a night, already made."


def test_only_a_bench_candidate_may_name_the_rule(tmp_path):
    release = tmp_path / "rule.yaml"
    release.write_text("name: premium_selling\n")
    with pytest.raises(config.ConfigError, match="bench only; only a bench candidate"):
        rules.load(release)
    blank = {"name": "premium_selling", "premium_selling": {"entry_at": None}}
    with pytest.raises(config.ConfigError, match="premium_selling.structure: missing"):
        rules.from_data(blank, "candidate")
    assert rules.load(rules.Path(__file__).resolve().parent.parent / "agent" / "rule.yaml").name == "stand_aside"


def test_a_shadow_or_trading_loop_has_no_bench_structures(tmp_path, write_config):
    """run.py and shadow.py never pass bench_structures: a structure sold for a credit is refused there."""
    h = Harness(tmp_path, write_config)
    assert h.loop.bench_structures == () and h.loop._state(et(10, 0)).bench_structures == ()
    assert h.loop._state(et(10, 0)).simulated is True  # shadow is simulated, and still refuses: not turned on
