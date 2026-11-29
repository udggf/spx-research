from datetime import timedelta
"""The model asked on a worker thread (live nights): quotes, exits and conditional entries keep running meanwhile."""
import threading

from test_engine import HOLD, Harness, enter, et, start


def blocking(answer):
    """A scripted answer that waits until the test releases it, as a slow model would."""
    gate = threading.Event()

    def reply(user):
        gate.wait(timeout=10)
        return answer
    return gate, reply


def settle(h):
    h.loop._in_flight.future.result(timeout=10)


def test_a_conditional_entry_fires_while_the_next_answer_is_still_coming(tmp_path, write_config):
    trigger = {"when": "above", "price": 585.5, "until": "11:00"}
    release, slow = blocking(HOLD)
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger, max_entry_price=0.40), slow],
                asynchronous=True)
    start(h)  # 09:41: the first question goes out
    settle(h)
    h.at(et(9, 41, 1))  # its answer: the conditional entry is set
    assert h.loop.pending is not None
    h.at(et(9, 41, 38))  # the second question goes out and the model takes its time
    assert h.loop._in_flight is not None
    h.clock.set(et(9, 41, 40))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # the trigger trades: the entry goes out
    h.clock.set(et(9, 41, 40) + timedelta(milliseconds=500))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # its legs' next quote fills it
    assert h.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.38 (simulated)"]
    release.set()
    settle(h)
    h.at(et(9, 41, 41))
    assert h.loop._in_flight is None
    statuses = [r[0] for r in h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent'")]
    assert statuses == ["ok", "ok"]


def test_an_invalidation_exit_does_not_wait_for_the_model(tmp_path, write_config):
    release, slow = blocking(HOLD)
    h = Harness(tmp_path, write_config, answers=[enter(), slow], asynchronous=True)
    start(h)
    settle(h)
    h.at(et(9, 41, 1))
    h.at(et(9, 41, 2))  # the legs' next quote fills the entry
    assert h.book.positions
    h.at(et(9, 41, 38))  # a slow question in flight
    h.clock.set(et(9, 41, 39))
    h.quotes(583.5, {(585, "C"): (0.30, 0.31), (586, "C"): (0.08, 0.09)})
    assert h.trades()[0][6] == "invalidation: underlying 583.50 through 583.5"
    release.set()


def test_an_interval_is_skipped_while_an_answer_is_outstanding(tmp_path, write_config):
    release, slow = blocking(HOLD)
    h = Harness(tmp_path, write_config, answers=[slow, HOLD], asynchronous=True)
    start(h)
    h.at(et(9, 41, 37))
    assert h.events("no_decision") == ["the previous answer has not arrived; this interval is skipped"]
    release.set()
    settle(h)
    h.at(et(9, 41, 38))
    assert h.loop._in_flight is None


def test_an_answer_that_arrives_after_a_halt_is_logged_but_not_acted_on(tmp_path, write_config):
    release, slow = blocking(enter())
    h = Harness(tmp_path, write_config, answers=[slow], asynchronous=True)
    start(h)
    h.sha = "b" * 64
    h.at(et(9, 41, 5))  # the config changed: halt while the answer is outstanding
    release.set()
    settle(h)
    h.at(et(9, 41, 6))
    assert not h.book.positions and h.events("halt") == ["the config changed since arming"]
    assert h.events("entry_not_taken") == []  # not even considered: the night was over when it arrived
    assert h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent'").fetchone() == ("ok",)


def test_finish_waits_for_the_call_and_logs_it(tmp_path, write_config):
    release, slow = blocking(HOLD)
    h = Harness(tmp_path, write_config, answers=[slow], asynchronous=True)
    start(h)
    release.set()
    h.loop.finish(et(10, 0))
    assert h.conn.execute("SELECT COUNT(*) FROM agent_calls WHERE source = 'agent'").fetchone() == (1,)
    assert h.loop.session.state.value == "off"


def test_the_capped_agent_is_not_sent_to_the_worker(tmp_path, write_config):
    from core.decision import agent
    costly = agent.Reply(HOLD, input_tokens=3_000_000)
    h = Harness(tmp_path, write_config, answers=[costly], asynchronous=True)
    start(h)
    settle(h)
    h.at(et(9, 41, 1))
    h.at(et(9, 41, 38))  # $3 spent against a 2.71 cap: capped at once, no thread
    assert h.loop._in_flight is None and h.events("spend_cap")
    last = h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent' ORDER BY id DESC LIMIT 1").fetchone()
    assert last == ("capped",)


def test_the_failure_that_switches_the_agent_off_cancels_its_conditional_entry(tmp_path, write_config):
    """Review R14: live (asynchronous), the failing answer never reached the code that cancels a pending entry, so
    it could fire later with the agent switched off."""
    from core.engine import Mode
    trigger = {"when": "above", "price": 585.5, "until": "11:00"}
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger, max_entry_price=0.40), "not json"],
                cfg_changes={"agent": {"max_consecutive_failures": 1, "on_repeated_failure": "stand_aside"}},
                asynchronous=True)
    start(h)
    settle(h)
    h.at(et(9, 41, 1))
    assert h.loop.pending is not None
    h.at(et(9, 41, 37))  # the second answer is not JSON: one failure, and the owner's choice is stand_aside
    settle(h)
    h.at(et(9, 41, 38))
    assert h.loop.mode is Mode.STAND_ASIDE and h.loop.pending is None
    h.clock.set(et(9, 45))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # the old trigger price is reached
    assert h.events("entry_filled") == []
