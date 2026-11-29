from datetime import date, datetime
from decimal import Decimal as D

import report as report_cli
from core import config, eventlog, report, scorecard
from core.clock import ET
from test_run import HOLD, entry, kinds, trading_night
from test_shadow import armed, et, night  # noqa: F401 (night is a fixture)

DAY = date(2026, 11, 2)


def paper_night(night):
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    return trading_night(night, answers=[entry()] + [HOLD] * 50)


def test_the_morning_report_lists_orders_fills_and_timings(night):
    text, broker, conn = paper_night(night)
    assert "Orders and fills" in text
    assert "entry     20261102-preview-e1 BUY 3 LMT 0.32" in text
    assert "closeout  20261102-preview-e1-c SELL 3 LMT 0.01" in text
    assert "fill 09:41:01 5851 BOT 3 at 0.32, commission 1.95" in text
    # the model is asked on a worker thread; the engine acts on the answer at its next look, a second later
    assert "decided 09:41:00; answer +0.0 s; gate +1.0 s; sent +1.0 s; filled +1.0 s" in text


def test_the_scorecard_reprices_at_the_far_side_after_commissions(night):
    _, _, conn = paper_night(night)
    [t] = scorecard.priced_trades(conn, DAY, "preview", "SPY")
    assert (t.entry_far, t.exit_far, t.commissions) == (D("0.32"), D("0.29"), D("7.80"))
    assert t.pnl_far_net == D("-16.80")  # −9.00 on the quotes, less 4 executions × 1.95
    card = scorecard.scorecard(conn, "preview", "SPY")
    assert "2026-11-02  ended flat yes; stop and target held at IBKR yes; every entry gate-approved yes" in card
    assert "Preview sessions 1 (need 40); closed trades 1 (need 30)" in card
    assert "net -16.80 USD" in card and "6. net P&L -16.80 USD: not yet" in card
    assert "7. profit factor 0.00 (floor 1.3): not yet" in card
    assert "8. the rule baseline (stand_aside) never trades: 0 USD; the agent does not yet beat it" in card
    assert card.rstrip().endswith("Verdict: not yet")


def test_an_entry_with_no_closing_record_cannot_be_scored(tmp_path):
    conn = eventlog.open_log(tmp_path / "x.db")
    at = datetime(2026, 11, 2, 9, 41, tzinfo=ET)
    eventlog.append(conn, eventlog.Event(DAY, "preview", at, "state", "pre_open → trading: entry start"))
    gate_id = eventlog.append(conn, eventlog.GateDecisionRecord(DAY, "preview", at, None, "entry", {}, True, False,
                                                                []))
    row = eventlog.append(conn, eventlog.OrderRecord(DAY, "preview", at, gate_id, "entry", "r-e1", None, [], "BUY", 3,
                                                     "LMT", D("0.32"), None, False))
    eventlog.append(conn, eventlog.OrderEvent(row, at, "Filled", 3, 0, D("0.32"), ""))
    for role in ("target", "stop"):
        eventlog.append(conn, eventlog.OrderRecord(DAY, "preview", at, gate_id, role, f"r-e1-{role[0]}", "r-e1", [],
                                                   "SELL", 3, "LMT", D("0.6"), None, False))
    eventlog.append(conn, eventlog.Event(DAY, "preview", at, "state",
                                         "verify_zero → report: zero option and share positions confirmed"))
    check = scorecard.night_check(conn, DAY, "preview")
    assert check.ended_flat and check.brackets and check.approved  # everything else looks clean
    assert check.unclosed == ["r-e1"] and not check.clean
    assert "NO CLOSING RECORD for r-e1" in scorecard.scorecard(conn, "preview", "SPY")


def a_flat_session(conn, *between):
    at = datetime(2026, 11, 2, 9, 41, tzinfo=ET)
    eventlog.append(conn, eventlog.Event(DAY, "preview", at, "state", "pre_open → trading: entry start"))
    for kind, detail in between:
        eventlog.append(conn, eventlog.Event(DAY, "preview", at, kind, detail))
    eventlog.append(conn, eventlog.Event(DAY, "preview", at, "state",
                                         "verify_zero → report: zero option and share positions confirmed"))


def test_a_reconcile_mismatch_fails_the_night_on_a3(tmp_path):
    # Review R20: a night halted on a reconcile mismatch still counted as clean, so the verdict could pass without A3
    conn = eventlog.open_log(tmp_path / "x.db")
    a_flat_session(conn, ("halt", "reconcile: broker holds 3 of con_id 5851, the book 0"))
    check = scorecard.night_check(conn, DAY, "preview")
    assert check.ended_flat and check.brackets and check.approved and not check.unclosed  # the rest looks clean
    assert check.mismatches == ["reconcile: broker holds 3 of con_id 5851, the book 0"] and not check.clean
    card = scorecard.scorecard(conn, "preview", "SPY")
    assert "no reconcile mismatch NO" in card and "this night fails A3 until you explain it" in card


def test_a_baseline_that_never_ran_is_not_beaten(tmp_path):
    # Review R20: with no rule_shadow rows, C8 was judged against a stand_aside baseline that never ran
    conn = eventlog.open_log(tmp_path / "x.db")
    a_flat_session(conn)
    assert not scorecard.night_check(conn, DAY, "preview").baseline
    card = scorecard.scorecard(conn, "preview", "SPY")
    assert "8. the rule baseline did not run in shadow on 1 sessions (2026-11-02): not judged" in card
    assert "never trades: 0 USD" not in card
    empty = eventlog.open_log(tmp_path / "empty.db")
    assert "8. the rule baseline: no Preview sessions yet" in scorecard.scorecard(empty, "preview", "SPY")


def test_simulated_trades_are_listed_apart_and_not_counted(tmp_path, night):
    from test_replay import entry_at_0948, record_shadow_night
    loaded, conn = record_shadow_night(night, answers=[entry_at_0948()] + [HOLD] * 50)
    card = scorecard.scorecard(conn, "preview", "SPY")
    assert "closed trades 0 (need 30)" in card and "Simulated trades" in card
    assert "p1 agent 3 × call_debit_spread: entry 0.32, exit 0.29 (time exit 09:48)" in card


def test_the_cli_prints_the_latest_night_or_the_scorecard(night, capsys):
    path, _, _ = night
    paper_night(night)
    assert report_cli.main(["--env", "preview", "--config", str(path)]) == 0
    assert capsys.readouterr().out.startswith("Night 2026-11-02 ET")
    assert report_cli.main(["--env", "preview", "--config", str(path), "--scorecard"]) == 0
    assert capsys.readouterr().out.startswith("Promotion scorecard, preview")
    assert report_cli.main(["--env", "preview", "--config", str(path), "--scorecard", "--since", "2026-11-03"]) == 0
    assert "no Preview sessions yet" in capsys.readouterr().out
