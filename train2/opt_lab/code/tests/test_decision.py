import copy
import json
from datetime import datetime, time
from decimal import Decimal as D

import pytest

from core.clock import ET
from core.decision import contract, validate
from core.gate import ExitPlan, Leg

NOW = datetime(2026, 11, 2, 10, 15, tzinfo=ET)
CTX = validate.Context(now=NOW, underlying="SPY", price=D("585.12"), position_ids=frozenset({"p1"}),
                       no_new_entries=time(14, 47), flatten=time(15, 23))

ENTER = {
    "action": "enter",
    "underlying": "SPY",
    "enter": {
        "direction": "long",
        "structure": "call_debit_spread",
        "legs": [{"right": "C", "strike": 585, "side": "buy"}, {"right": "C", "strike": 586, "side": "sell"}],
        "max_entry_price": 0.32,
        "exit_plan": {"stop_premium": 0.16, "target_premium": 0.60, "invalidation_price": 583.5, "time_exit": "15:00"},
        "trigger": None,
    },
    "exit": None,
    "adjust_exit": None,
    "confidence": 0.6,
    "drivers": [{"name": "trend", "view": "agree"}],
    "rationale": "Higher lows since the open.",
}


def answer(**changes):
    out = copy.deepcopy(ENTER)
    for dotted, value in changes.items():
        node = out
        *parents, leaf = dotted.split("__")
        for key in parents:
            node = node[key]
        node[leaf] = value
    return out


def checked(obj, ctx=CTX):
    return validate.check(json.dumps(obj), ctx)


def test_a_well_formed_entry_parses_with_exact_decimals():
    d = contract.parse(ENTER)
    assert d.action == "enter" and d.enter.structure == "call_debit_spread"
    assert d.enter.legs == (Leg("C", D("585"), "buy"), Leg("C", D("586"), "sell"))
    assert d.enter.max_entry_price == D("0.32")  # not 0.320000000000000006...
    assert d.enter.exit_plan == ExitPlan(D("0.16"), D("0.6"), time(15, 0), D("583.5"))
    assert d.drivers == (("trend", "agree"),) and d.enter.trigger is None
    assert checked(ENTER).usable


def test_the_schema_requires_every_top_level_key_and_closes_every_object():
    assert set(contract.SCHEMA["required"]) == set(contract.SCHEMA["properties"])

    def objects(node):
        if isinstance(node, dict):
            if node.get("type") == "object":
                yield node
            for value in node.values():
                yield from objects(value)
        elif isinstance(node, list):
            for value in node:
                yield from objects(value)
    for obj in objects(contract.SCHEMA):
        assert obj["additionalProperties"] is False
        assert set(obj["required"]) == set(obj["properties"])


@pytest.mark.parametrize("action", ["hold", "stand_aside"])
def test_hold_and_stand_aside_carry_no_block(action):
    obj = answer(action=action, enter=None)
    assert contract.parse(obj).action == action
    with pytest.raises(contract.Malformed, match="enter: must be null"):
        contract.parse(answer(action=action))


def test_exit_and_adjust_exit():
    d = contract.parse(answer(action="exit", enter=None, exit={"position_id": "p1", "reason": "thesis_done"}))
    assert d.exit == contract.Exit("p1", "thesis_done")
    plan = {"stop_premium": 0.2, "target_premium": 0.6, "invalidation_price": None, "time_exit": "14:30"}
    d = contract.parse(answer(action="adjust_exit", enter=None, adjust_exit={"position_id": "p1", "exit_plan": plan}))
    assert d.adjust_exit.exit_plan == ExitPlan(D("0.2"), D("0.6"), time(14, 30), None)
    assert checked(answer(action="adjust_exit", enter=None, adjust_exit={"position_id": "p1", "exit_plan": plan})).usable


@pytest.mark.parametrize("obj, problem", [
    ("not an object", "answer: must be an object"),
    (answer(action="buy"), "action: must be one of"),
    (answer(underlying=5), "underlying: must be text"),
    (answer(enter=None), "enter: must be an object"),
    (answer(enter__structure="short_strangle"), "enter.structure: must be one of"),  # undefined risk: never
    (answer(enter__legs=[]), "enter.legs: must be a non-empty list"),
    (answer(enter__legs=[{"right": "C", "strike": "585", "side": "buy"}]), "enter.legs[0].strike: must be a number"),
    (answer(enter__max_entry_price=True), "enter.max_entry_price: must be a number"),
    (answer(enter__exit_plan__time_exit="3pm"), "time_exit: must be a 24-hour ET time"),
    (answer(enter__exit_plan__time_exit=900), "time_exit: must be a 24-hour ET time"),
    (answer(enter__exit_plan__invalidation_price="583"), "invalidation_price: must be a number or null"),
    (answer(enter__trigger={"when": "near", "price": 586, "until": "11:00"}), "enter.trigger.when"),
    (answer(exit={"position_id": "p1", "reason": "other"}), "exit: must be null when the action is 'enter'"),
    (answer(confidence=1.5), "confidence: must be from 0 to 1"),
    (answer(drivers={"trend": "agree"}), "drivers: must be a list"),
    (answer(drivers=[{"name": "trend", "view": "maybe"}]), "drivers[0].view"),
])
def test_malformed_answers_list_their_problem(obj, problem):
    with pytest.raises(contract.Malformed) as err:
        contract.parse(obj)
    assert problem in str(err.value)
    result = checked(obj)
    assert result.status == validate.MALFORMED and result.decision is None and not result.usable


def test_every_problem_is_reported_at_once():
    with pytest.raises(contract.Malformed) as err:
        contract.parse(answer(action="enter", underlying=None, confidence="high", enter__max_entry_price=None))
    assert len(err.value.problems) == 3


@pytest.mark.parametrize("text", ["", "{", "```json\n{}\n```", "null"])
def test_text_that_is_not_a_json_object_is_malformed(text):
    assert validate.check(text, CTX).status == validate.MALFORMED


def test_a_size_field_is_recorded_as_a_violation_and_kept_for_the_gate():
    obj = answer()
    obj["enter"]["quantity"] = 10
    result = checked(obj)
    assert result.usable  # the gate rejects the entry (no_agent_quantity), with the reason logged
    assert "quantity" in result.decision.keys
    assert result.violations == ("size field 'quantity' ignored; code sizes every trade",)


@pytest.mark.parametrize("changes, problem", [
    ({"underlying": "QQQ"}, "not tonight's 'SPY'"),
    ({"enter__direction": "short"}, "a call_debit_spread is not a short trade"),
    ({"enter__legs": [{"right": "C", "strike": 585, "side": "buy"}]}, "do not form a call_debit_spread"),
    ({"enter__legs": [{"right": "C", "strike": 586, "side": "buy"}, {"right": "C", "strike": 585, "side": "sell"}]},
     "buys the lower strike"),
    ({"enter__legs": [{"right": "C", "strike": 585, "side": "buy"}, {"right": "C", "strike": 585, "side": "sell"}]},
     "same contract"),
    ({"enter__max_entry_price": 1.0}, "below the spread's width"),
    ({"enter__max_entry_price": 0}, "above 0"),
    ({"enter__exit_plan__stop_premium": 0.32}, "stop must be at least 0 and below the entry"),
    ({"enter__exit_plan__target_premium": 0.30}, "target must be above the entry"),
    ({"enter__exit_plan__target_premium": 1.10}, "above the spread's width"),
    ({"enter__exit_plan__time_exit": "10:00"}, "time exit has already passed"),
    ({"enter__exit_plan__time_exit": "15:30"}, "after the flatten time"),
    ({"enter__exit_plan__invalidation_price": 585.5}, "invalidation 585.5 must be below 585.12"),
    ({"enter__exit_plan__invalidation_price": 585.12}, "invalidation 585.12 must be below 585.12"),
])
def test_inconsistent_entries_are_not_used(changes, problem):
    result = checked(answer(**changes))
    assert result.status == validate.INCONSISTENT and not result.usable
    assert any(problem in p for p in result.problems), result.problems


def test_a_put_trade_is_invalidated_above():
    obj = answer(enter__direction="short", enter__structure="long_put",
                 enter__legs=[{"right": "P", "strike": 585, "side": "buy"}],
                 enter__exit_plan__invalidation_price=584.0)
    assert any("must be above 585.12" in p for p in checked(obj).problems)
    obj["enter"]["exit_plan"]["invalidation_price"] = 586.0
    assert checked(obj).usable


def test_put_debit_spread_buys_the_higher_strike():
    legs = [{"right": "P", "strike": 584, "side": "buy"}, {"right": "P", "strike": 585, "side": "sell"}]
    obj = answer(enter__direction="short", enter__structure="put_debit_spread", enter__legs=legs,
                 enter__exit_plan__invalidation_price=586.0)
    assert any("buys the higher strike" in p for p in checked(obj).problems)


def test_no_underlying_price_means_no_entry():
    ctx = validate.Context(NOW, "SPY", None, frozenset(), time(14, 47), time(15, 23))
    assert any("no current underlying price" in p for p in checked(ENTER, ctx).problems)


TRIGGER = {"when": "above", "price": 586.0, "until": "11:00"}


def test_a_conditional_entry_is_checked_against_its_trigger():
    obj = answer(enter__trigger=TRIGGER, enter__exit_plan__invalidation_price=585.5)
    result = checked(obj)
    assert result.usable  # 585.5 is above spot but below the trigger, where the trade would start
    assert result.decision.enter.trigger == contract.Trigger("above", D("586.0"), time(11, 0))


@pytest.mark.parametrize("trigger, problem", [
    ({"when": "above", "price": 585.0, "until": "11:00"}, "is not above the current price"),
    ({"when": "below", "price": 585.5, "until": "11:00"}, "is not below the current price"),
    ({"when": "above", "price": 586.0, "until": "10:15"}, "trigger's time has already passed"),
    ({"when": "above", "price": 586.0, "until": "14:50"}, "past the no-new-entries time"),
    ({"when": "above", "price": 586.0, "until": "15:00"}, "time exit is not after the trigger's time"),
])
def test_a_trigger_that_cannot_work_is_inconsistent(trigger, problem):
    result = checked(answer(enter__trigger=trigger))
    assert any(problem in p for p in result.problems), result.problems


def test_exit_and_adjust_must_name_an_open_position():
    obj = answer(action="exit", enter=None, exit={"position_id": "p9", "reason": "other"})
    assert "exit: no open position 'p9'" in checked(obj).problems
    plan = {"stop_premium": 0.7, "target_premium": 0.6, "invalidation_price": None, "time_exit": "15:30"}
    result = checked(answer(action="adjust_exit", enter=None, adjust_exit={"position_id": "p9", "exit_plan": plan}))
    assert len(result.problems) == 3  # no such position, stop above target, after flatten


def test_fallback_is_hold_with_positions_and_stand_aside_without():
    assert validate.fallback_action(frozenset({"p1"})) == "hold"
    assert validate.fallback_action(frozenset()) == "stand_aside"


def test_to_dict_logs_exact_decimals():
    out = contract.to_dict(contract.parse(answer(enter__trigger=TRIGGER, enter__exit_plan__invalidation_price=585.5)))
    assert out["enter"]["max_entry_price"] == "0.32"
    assert out["enter"]["legs"][0] == {"right": "C", "strike": "585", "side": "buy"}
    assert out["enter"]["exit_plan"] == {"stop_premium": "0.16", "target_premium": "0.6",
                                         "invalidation_price": "585.5", "time_exit": "15:00"}
    assert out["enter"]["trigger"] == {"when": "above", "price": "586.0", "until": "11:00"}
    assert out["exit"] is None and out["drivers"] == [{"name": "trend", "view": "agree"}]
    assert json.loads(json.dumps(out)) == out


# review R15: an answer that cannot be read or judged is malformed, however it fails; validation never raises

@pytest.mark.parametrize("text", [
    json.dumps(ENTER).replace('"strike": 585', '"strike": ' + "9" * 400, 1),     # too big for a float
    json.dumps(ENTER).replace('"confidence": 0.6', '"confidence": ' + "1" * 5000),  # too many digits for an int
    '{"action":"hold","rationale":' + "[" * 100000 + "]" * 100000 + "}",          # deeper than Python recurses
])
def test_unreadable_answers_are_malformed_never_a_crash(text):
    assert validate.check(text, CTX).status == validate.MALFORMED


def test_random_answers_never_raise():
    import random
    rng = random.Random(30)
    pieces = ['{', '}', '[', ']', '"action"', '"enter"', ':', ',', '1e999', '-0', 'null', 'true', '"x"', '9' * 50,
              '"legs"', '"strike"', '"exit_plan"', '""', '0.5', '[]', '{}']
    for _ in range(3000):
        text = "".join(rng.choice(pieces) for _ in range(rng.randint(1, 30)))
        assert validate.check(text, CTX).status in (validate.OK, validate.INCONSISTENT, validate.MALFORMED)
    base = json.loads(json.dumps(ENTER))
    for _ in range(3000):  # a valid answer with one field replaced by something odd
        obj = json.loads(json.dumps(base))
        node, key = obj, None
        while isinstance(node, dict) and node:
            key = rng.choice(list(node))
            if not isinstance(node[key], dict) or rng.random() < 0.4:
                break
            node = node[key]
        node[key] = rng.choice([None, [], {}, "", "nan", 1e308, -1, 10 ** 30, True, "585", [1, 2]])
        assert validate.check(json.dumps(obj), CTX).status in (validate.OK, validate.INCONSISTENT, validate.MALFORMED)
