"""The price walk (owner, 3 November 2026): each try's limit a share of the way from the mid to the far side,
re-priced every requote_seconds, every step re-checked by the gate, sized so the last step still fits."""
import copy
import json
from decimal import Decimal as D

import pytest

from conftest import values
from core import config
from test_decision import ENTER
from test_engine import Harness, et, start, subdir

WALK = {"orders": {"walk_fractions": [0.25, 0.5, 0.75, 1]}}


def answer():
    obj = copy.deepcopy(ENTER)
    obj["enter"]["max_entry_price"] = 0.40
    return json.dumps(obj)


def test_the_walk_reads_and_is_checked(tmp_path, write_config):
    data = values(tmp_path)
    assert config.load(write_config(data), "preview").config.orders.walk_fractions is None  # left out: as before
    data["orders"]["walk_fractions"] = [0.25, 0.5, 0.75, 1]
    orders = config.load(write_config(data), "preview").config.orders
    assert orders.walk_fractions == (D("0.25"), D("0.5"), D("0.75"), D("1")) and orders.tries() == 3
    for bad, problem in (([0.5, 0.25], "must rise"), ([0.5, 1.5], "up to 1"), ([], "a list of 1 to 10")):
        data["orders"]["walk_fractions"] = bad
        with pytest.raises(config.ConfigError, match=problem):
            config.load(write_config(data), "preview")


def test_the_bench_walks_up_to_the_ask_and_fills(tmp_path, write_config):
    # spread 585C/586C: far side 0.43 - 0.11 = 0.32, mid 0.42 - 0.115 = 0.305
    h = Harness(tmp_path, write_config, answers=[answer()], cfg_changes=WALK)
    start(h)
    assert h.book.working and h.events("entry_filled") == []  # 0.30 is below the far side: waits, not missed
    for second in (8, 15, 22):  # every 6 s (requote_seconds): 0.31, 0.31, then 0.32 = the ask
        h.at(et(9, 41, second))
    h.at(et(9, 41, 29))
    filled = h.events("entry_filled")
    assert len(filled) == 1 and filled[0].endswith("at 0.32 (simulated)")
    assert filled[0].startswith("p1: 3 ×")  # sized at 0.32, the walk's top: 3 × 32 fits the 123.45 max loss


def test_without_the_walk_a_price_below_the_ask_is_missed(tmp_path, write_config):
    # a 0.005 allowance: mid 0.305 + 0.005 = 0.31, below the 0.32 ask; one price only, as before the walk
    h = Harness(tmp_path, write_config, answers=[answer()], cfg_changes={"gate": {"max_entry_above_mid": 0.005}})
    start(h)
    h.at(et(9, 41, 8))
    assert h.events("entry_filled") == [] and not h.book.working


def test_the_walk_lets_the_same_tight_allowance_fill(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[answer()],
                cfg_changes={"gate": {"max_entry_above_mid": 0.005}, **WALK})
    start(h)
    for second in (8, 15, 22, 29):
        h.at(et(9, 41, second))
    assert h.events("entry_filled")[0].endswith("at 0.32 (simulated)")  # the walk, not the allowance, sets the steps


def test_a_step_the_gate_refuses_ends_the_walk(tmp_path, write_config):
    # the agent's own ceiling of 0.31 stops the walk below the ask: missed after the last step
    obj = copy.deepcopy(ENTER)
    obj["enter"]["max_entry_price"] = 0.31
    h = Harness(tmp_path, write_config, answers=[json.dumps(obj)], cfg_changes=WALK)
    start(h)
    for second in (8, 15, 22, 29, 36):
        h.at(et(9, 41, second))
    assert h.events("entry_filled") == [] and not h.book.working and not h.book.positions


def test_live_the_order_manager_walks_the_same_steps(tmp_path, write_config):
    """With IBKR (the fake broker): the resting order is re-priced 0.30 → 0.31 → 0.32, and fills at the ask."""
    h = Harness(tmp_path, write_config, answers=[answer()] + ['{"action": "hold"}'] * 0,
                cfg_changes={"gate": {"max_entry_above_mid": 0.005},
                             "orders": {"requote_seconds": 6, "max_requotes": 9,
                                        "walk_fractions": [0.25, 0.5, 0.75, 1]}},
                broker=True)
    start(h)
    assert list(h.book.working) and not h.book.positions  # 0.30 rests below the 0.32 ask
    for second in range(2, 40):
        h.at(et(9, 41, second))
    limits = [t.limit_price for t in h.broker.modified]
    assert limits and limits[-1] == D("0.32") and limits == sorted(limits)  # rising, ending at the ask
    assert len(h.book.positions) == 1
