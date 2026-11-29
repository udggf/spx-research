import copy
from datetime import datetime, time
from decimal import Decimal as D

import pytest

from adapters.broker import OptionContract, Quote
from core import exits, pending, sizing
from core.clock import ET
from core.decision import contract
from core.gate import ExitPlan, Leg
from core.market import Market
from test_decision import ENTER

NOW = datetime(2026, 11, 2, 10, 15, tzinfo=ET)


@pytest.mark.parametrize("max_loss, price, multiplier, expected", [
    (D("123.45"), D("0.32"), 100, 3),     # 3 × 32 = 96; 4 × 32 = 128 would exceed
    (D("128"), D("0.32"), 100, 4),        # exactly on the limit fits
    (D("31.99"), D("0.32"), 100, 0),      # not even one
    (D("123.45"), D("0"), 100, 0),
    (D("123.45"), D("0.32"), 0, 0),
])
def test_quantity_fits_the_whole_debit_inside_the_max_loss(max_loss, price, multiplier, expected):
    n = sizing.quantity(max_loss, price, multiplier)
    assert n == expected
    assert n * price * multiplier <= max_loss


def market(tick=0.01):
    cs = [OptionContract(c, "SPY", "20261102", s, "C", "SPY", "100", "20261102:1615", "US/Eastern", tick)
          for c, s in ((1, 585.0), (2, 586.0))]
    m = Market(9, cs, 60)
    m.streamed = frozenset({1, 2})
    m.update([Quote(1, None, 0.41, 0.45, 1, 1, None, None, 1), Quote(2, None, 0.10, 0.12, 1, 1, None, None, 1)], NOW)
    return m


SPREAD = (Leg("C", D("585"), "buy"), Leg("C", D("586"), "sell"))


@pytest.mark.parametrize("ceiling, above_mid, expected", [
    (D("0.50"), D("0.10"), D("0.35")),   # far side 0.45 − 0.10 is cheapest
    (D("0.50"), D("0.01"), D("0.33")),   # mid 0.32 + 0.01
    (D("0.305"), D("0.10"), D("0.30")),  # the agent's ceiling, rounded down to the tick
])
def test_entry_limit_is_the_cheapest_of_far_mid_and_ceiling(ceiling, above_mid, expected):
    assert sizing.entry_limit(SPREAD, market(), ceiling, above_mid) == (expected, "")


def test_no_limit_without_a_tick_or_a_quote():
    assert sizing.entry_limit(SPREAD, market(tick=None), D("0.5"), D("0.1"))[0] is None
    legs = (Leg("C", D("587"), "buy"),)
    assert sizing.entry_limit(legs, market(), D("0.5"), D("0.1")) == (None, "a leg has no usable quote")
    assert sizing.entry_limit(SPREAD, market(), D("0.004"), D("0.1"))[0] is None  # rounds to 0


PLAN = ExitPlan(D("0.16"), D("0.60"), time(15, 0), D("583.50"))


@pytest.mark.parametrize("direction, price, fires", [
    ("long", D("583.50"), True), ("long", D("583.51"), False),
    ("short", D("583.50"), True), ("short", D("583.49"), False),
])
def test_invalidation_fires_when_the_underlying_trades_through(direction, price, fires):
    due = exits.due([exits.Watched("p1", direction, PLAN)], price, NOW)
    assert bool(due) is fires
    if fires:
        assert due[0][1].startswith("invalidation")


def test_time_exit_fires_at_its_time_even_without_a_price():
    later = datetime(2026, 11, 2, 15, 0, tzinfo=ET)
    assert exits.due([exits.Watched("p1", "long", PLAN)], None, later) == [("p1", "time exit 15:00")]
    no_level = ExitPlan(D("0.16"), D("0.60"), time(15, 0), None)
    assert exits.due([exits.Watched("p1", "long", no_level)], D("1"), NOW) == []
    assert exits.minutes_until(NOW, time(10, 45)) == 30


def decision_with(trigger):
    obj = copy.deepcopy(ENTER)
    obj["enter"]["trigger"] = trigger
    return contract.parse(obj)


@pytest.mark.parametrize("when, price, expected", [
    ("above", D("585.99"), pending.WAIT), ("above", D("586.00"), pending.FIRE),
    ("below", D("584.01"), pending.WAIT), ("below", D("584.00"), pending.FIRE),
])
def test_a_trigger_fires_when_its_level_trades(when, price, expected):
    level = 586.0 if when == "above" else 584.0
    p = pending.Pending(decision_with({"when": when, "price": level, "until": "11:00"}), 1, NOW, "agent")
    assert pending.status(p, price, NOW) == expected


def test_a_trigger_lapses_at_its_time_and_waits_without_a_price():
    p = pending.Pending(decision_with({"when": "above", "price": 586.0, "until": "11:00"}), 1, NOW, "agent")
    assert pending.status(p, None, NOW) == pending.WAIT
    assert pending.status(p, D("590"), datetime(2026, 11, 2, 11, 0, tzinfo=ET)) == pending.EXPIRED
