from datetime import datetime, timedelta

import pytest

import paper_check
from adapters.broker import Batch, OptionContract, Quote
from adapters.fakebroker import FakeBroker
from conftest import values
from core.clock import ET, ManualClock

SPY = 756733


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


def contracts():
    return [OptionContract(s * 10 + (1 if r == "C" else 2), "SPY", "20261102", float(s), r, "SPY", "100",
                           "16:00:00", "US/Eastern", 0.01) for s in range(583, 590) for r in ("C", "P")]


class Feed:
    """SPY at 585.12; the 586/587 call spread quoted 0.30/0.33 far, until `drop_at`, when the 586 call falls."""

    def __init__(self, clock, kind="paper", drop_at=None):
        self.clock, self.kind, self.drop_at = clock, kind, drop_at
        self.subscribed = set()

    def connect(self):
        pass

    def account_kind(self):
        return self.kind

    def underlying(self, symbol):
        return SPY

    def options_expiring(self, symbol, expiry):
        return contracts()

    def subscribe(self, con_id):
        self.subscribed.add(con_id)

    def unsubscribe(self, con_id):
        self.subscribed.discard(con_id)

    def wait(self, seconds):
        self.clock.advance(timedelta(seconds=seconds))
        dropped = self.drop_at is not None and self.clock.now() >= self.drop_at
        books = {5861: (0.20, 0.22) if dropped else (0.41, 0.43), 5871: (0.11, 0.12)}
        qs = [Quote(SPY, None, 585.11, 585.13, 1, 1, None, None, 1)]
        qs += [Quote(c, None, b, a, 1, 1, None, None, 1) for c, (b, a) in books.items() if c in self.subscribed]
        return Batch(qs, [])

    def close(self):
        pass


@pytest.fixture
def setup(tmp_path, write_config):
    path = write_config(values(tmp_path))
    clock = ManualClock(et(10, 0))
    return path, clock


def run(setup, feed=None, contracts=2, stop_test=False, env="preview", prepare=None):
    path, clock = setup
    feed = feed or Feed(clock)
    holder = {}

    def orders_for(cfg, market):
        holder["broker"] = FakeBroker(market, clock=clock)
        if prepare:
            prepare(holder["broker"])
        return holder["broker"]

    lines = []
    results = paper_check.run(env, path, clock, lambda cfg: feed, orders_for, contracts, 3, stop_test, lines.append)
    return {r.name.split(".")[0]: r for r in results}, holder["broker"], lines


def test_every_check_passes_against_a_broker_that_behaves(setup):
    path, clock = setup
    results, broker, lines = run(setup, feed=Feed(clock, drop_at=et(10, 5)), stop_test=True)
    assert {k: r.verdict for k, r in results.items()} == {k: "PASS" for k in "123456"}
    assert results["3"].detail.startswith("close-out Filled at 10:03:")
    assert results["5"].detail.startswith("2 → 1:")
    assert lines[-1] == "account flat after the check" and broker.holdings.get(5861, 0) == 0
    a = [t for t in broker.placed[0]]
    assert [t.order_type for t in a] == ["LMT", "LMT", "STP", "LMT"] and a[0].quantity == 2  # the engine's bracket


def test_a_refused_combo_stop_fails_check_one(setup):
    def prepare(broker):
        broker.reject.add("check20261102100000-a-s")  # the check's tag is the time it starts
    results, broker, lines = run(setup, prepare=prepare)
    assert results["1"].verdict == "FAIL" and results["1"].detail == "stop Inactive"
    assert lines[-1] == "account flat after the check"


def test_a_market_that_runs_away_is_inconclusive_not_failed(setup):
    path, clock = setup
    def prepare(broker):
        broker.combos_fill = False  # nobody sells the spread at the limit
    results, _, _ = run(setup, contracts=1, prepare=prepare)
    assert [results[k].verdict for k in "12345"] == ["PASS", "INCONCLUSIVE", "INCONCLUSIVE", "INCONCLUSIVE",
                                                     "INCONCLUSIVE"]
    assert "the market moved away" in results["2"].detail and "needs --contracts 2" in results["5"].detail


@pytest.mark.parametrize("kind, held, env, why", [
    ("live", False, "preview", "paper account"),
    ("paper", True, "preview", "no SPY position and no open order"),
    ("paper", False, "prod", r"preview \(paper\) config only"),
])
def test_it_refuses_anything_but_a_clean_paper_account(setup, kind, held, env, why):
    path, clock = setup

    def prepare(broker):
        broker.kind = kind
        if held:
            broker.holdings = {5861: 1}
    with pytest.raises(paper_check.Refused, match=why):
        run(setup, feed=Feed(clock, kind=kind), env=env, prepare=prepare)
