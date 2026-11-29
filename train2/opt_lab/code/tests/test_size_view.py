"""The AI's size view (owner, 2 November 2026: "approved, round down"): a share of code's allowed size that can only
lower it, rounded down; at one contract, a view below 1 means no trade."""
import copy
import json

import pytest

from core.decision import contract
from test_decision import ENTER
from test_engine import Harness, et, start, subdir


def answer(view):
    obj = copy.deepcopy(ENTER)
    obj["enter"].update(size_view=view, max_entry_price=0.40)
    return json.dumps(obj)


def test_the_view_reads_and_must_be_a_share():
    assert contract.parse(json.loads(answer(0.5))).enter.size_view == contract.Decimal("0.5")
    assert contract.parse(copy.deepcopy(ENTER)).enter.size_view is None  # an older answer: no view
    with pytest.raises(contract.Malformed, match="enter.size_view: must be from 0 to 1"):
        contract.parse(json.loads(answer(1.5)))


def filled(h):
    return h.events("entry_filled")


def test_left_out_code_sizes_alone(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[answer(0.5)])
    start(h)
    h.at(et(9, 41, 1))
    assert filled(h) and filled(h)[0].startswith("p1: 3 ×") and h.events("size_view") == []


def test_the_view_lowers_the_size_rounded_down(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[answer(0.5)], cfg_changes={"agent": {"size_view": "use"}})
    start(h)
    h.at(et(9, 41, 1))
    assert h.events("size_view") == ["code allows 3, the AI's view 0.5: 1"]  # 1.5 rounded down
    assert filled(h)[0].startswith("p1: 1 ×")
    h2 = Harness(subdir(tmp_path, "b"), write_config, answers=[answer(1)], cfg_changes={"agent": {"size_view": "use"}})
    start(h2)
    h2.at(et(9, 41, 1))
    assert filled(h2)[0].startswith("p1: 3 ×")  # never above code's size


def test_less_than_one_contract_means_no_trade(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[answer(0.2)], cfg_changes={"agent": {"size_view": "use"}})
    start(h)
    h.at(et(9, 41, 1))
    assert h.events("entry_not_taken") == ["the AI's size view 0.2 of 3 contracts leaves less than one: no trade"]
    assert filled(h) == [] and not h.book.positions
