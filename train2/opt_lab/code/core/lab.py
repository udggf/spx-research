"""The Strategy Lab's data and actions (`lab.py` serves them to the owner's browser on this computer only).

Everything here reads: the event logs and the bench's files are opened read-only, so the Lab can be open while the
recorder or the bench writes. The actions are a fixed list of the bot's checking, studying and testing commands,
run one at a time; none of them can send an order, and nothing typed in the page reaches a command except a date
or a folder name, each checked first.
"""
from __future__ import annotations

import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
import threading
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

from adapters.replay import ReplayError, load_night
from core import bench, capital, config, eventlog, preopen
from core.clock import BRISBANE, ET, at_et
from core.decision.bundle import MENU_BUNDLE_VERSION
from core.market_hours import Xnys

SYMBOL = "SPY"


@dataclass(frozen=True)
class Settings:
    root: Path
    env: str
    config_path: Path
    spec_path: Path


def settings(root: Path, env: str = "preview") -> Settings:
    return Settings(root, env, root / "config" / f"{env}.yaml", root / "config" / "bench.yaml")


def read_only(path: Path) -> sqlite3.Connection | None:
    """A connection that cannot write, or None when there is no such file yet."""
    path = Path(path)
    if not path.exists():
        return None
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, check_same_thread=False)


def _num(value) -> float | None:
    return None if value is None else float(value)


def _spec(s: Settings) -> tuple[bench.Spec | None, str]:
    try:
        return bench.load_spec(s.spec_path, s.root), ""
    except (bench.BenchError, config.ConfigError, OSError) as exc:
        return None, str(exc)


# --- Today ---

def today(s: Settings, now: datetime | None = None) -> dict:
    now = (now or datetime.now(ET)).astimezone(ET)
    out: dict = {"now_et": f"{now:%a %d %b %H:%M}", "now_brisbane": f"{now.astimezone(BRISBANE):%a %d %b %H:%M}",
                 "env": s.env}
    try:
        cfg = config.load(s.config_path, s.env).config
        out["config"] = "complete"
    except config.ConfigError as exc:
        cfg, out["config"] = None, str(exc)
    if cfg is not None:
        try:
            f = capital.fund_at(cfg.eventlog, s.env, now.date(), cfg.gate, simulated=False)
            night = capital.night_config(cfg, f.balance).gate
            out["fund"] = {"balance": _num(f.balance), "start": _num(f.start), "since": f.since.isoformat(),
                           "trades": f.trades, "pnl": _num(f.pnl), "commissions": _num(f.commissions),
                           "max_loss": _num(night.max_loss_per_trade), "daily_stop": _num(night.daily_loss_stop),
                           "floor": _num(cfg.gate.trading_capital_floor_usd),
                           "usable": capital.usable(cfg.gate, f.balance)}
        except sqlite3.Error as exc:
            out["fund_error"] = str(exc)
        out["last_night"], out["paper"] = _last_night(cfg.eventlog, s.env)
        out["session"] = _session(cfg, now)
    spec, problem = _spec(s)
    out["bench"] = _bench_state(spec) if spec else {"problem": problem}
    return out


def _session(cfg: config.Config, now: datetime) -> dict:
    """The next session (today's while it is open) for the page's time rail: the exchange's open and close, early
    closes included, the owner's own entry window and flatten time from the config, and `refused`: why the pre-open
    checks would refuse that day (the same check arm.py, replay and the bench use), for example a flatten time after
    an early close, when the bot sits the day out."""
    hours, day = Xnys(), now.date()
    try:
        for _ in range(10):
            h = hours.hours(day)
            if h is not None and now < h.close:
                break
            day += timedelta(days=1)
        else:
            return {"problem": "no session in the next ten days"}
    except ValueError as exc:  # a date outside the calendar's range
        return {"problem": str(exc)}
    s = cfg.session
    try:
        refused = preopen.night_refusals(cfg, day, h, [])  # the event calendar is checked at arming, not here
    except (TypeError, ValueError):
        refused = []
    return {"day": day.isoformat(), "open": f"{h.open:%H:%M}", "close": f"{h.close:%H:%M}",
            "entry_start": f"{s.entry_start:%H:%M}", "no_new_entries": f"{s.no_new_entries:%H:%M}",
            "flatten": f"{s.flatten:%H:%M}", "refused": refused}


def _last_night(path: Path, env: str) -> tuple[dict | None, dict]:
    conn = read_only(path)
    paper = {"nights": 0, "trades": 0}
    if conn is None:
        return None, paper
    try:
        day = eventlog.latest_recorder_day(conn)
        started = [(at, d) for at, k, d in eventlog.recorder_events(conn) if k == "started"]
        paper["nights"] = len({datetime.fromisoformat(at).date() for at, d in started if "trading night" in d})
        paper["trades"] = conn.execute("SELECT COUNT(*) FROM trades WHERE env = ? AND simulated = 0",
                                       (env,)).fetchone()[0]
        if day is None:
            return None, paper
        start = at_et(day, time(0))
        rows, contracts, types = eventlog.quote_counts(conn, start, start + timedelta(days=1))
        that_day = [d for at, d in started if datetime.fromisoformat(at).date() == day]
        kind = ("paper trading night" if any("trading night" in d for d in that_day) else
                "shadow night" if any("shadow" in d for d in that_day) else "recorded only")
        return {"day": day.isoformat(), "quotes": rows, "contracts": contracts,
                "real_time": types.get(1, 0), "delayed": types.get(3, 0) + types.get(4, 0), "kind": kind}, paper
    finally:
        conn.close()


def _bench_state(spec: bench.Spec) -> dict:
    out: dict = {"candidates": [c.name for c in spec.candidates], "recorded_log": str(spec.recorded_log)}
    conn = read_only(spec.recorded_log)
    if conn is not None:
        try:
            n, first, last = conn.execute("SELECT COUNT(DISTINCT expiry), MIN(expiry), MAX(expiry) FROM contracts"
                                          ).fetchone()
            out["nights"] = {"count": n, "first": first, "last": last}
        finally:
            conn.close()
    sets = _assignments(spec)
    out["split"] = {name: sum(1 for v in sets.values() if v == name) for name in ("development", "evaluation")}
    ledger = read_only(spec.ledger)
    if ledger is not None:
        try:
            out["trials"] = ledger.execute("SELECT COUNT(*) FROM runs WHERE night_set = 'evaluation'").fetchone()[0]
        finally:
            ledger.close()
    return out


# --- the bench, night by night ---

_KEPT = re.compile(r"^(?P<day>\d{4}-\d{2}-\d{2})-maxloss(?P<max>[0-9.]+)-[0-9a-f]+\.db$")


def _kept_nights(folder: Path) -> dict[date, Path]:
    """The newest kept replay of each night in a candidate's folder (never a partial one)."""
    out: dict[date, Path] = {}
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*.db"), key=lambda p: p.stat().st_mtime):
        match = _KEPT.match(path.name)
        if match:
            out[date.fromisoformat(match["day"])] = path
    return out


def _assignments(spec: bench.Spec) -> dict[date, str]:
    conn = read_only(spec.ledger)
    if conn is None:
        return {}
    try:
        return {date.fromisoformat(n): s for n, s in conn.execute(
            "SELECT night, night_set FROM assignments ORDER BY id")}
    finally:
        conn.close()


def bench_results(s: Settings) -> dict:
    """Every candidate's kept nights, each night set as its own curve from the starting balance, as the bench
    counts them (`core/bench.night_result`): P&L at the far side, less commissions and the AI bill."""
    spec, problem = _spec(s)
    if spec is None:
        return {"problem": problem, "candidates": []}
    sets = _assignments(spec)
    research = config.load(spec.config_path, spec.env).config
    floor = research.gate.trading_capital_floor_usd
    tags = _tags(s, spec, research)
    out = []
    for c in spec.candidates:
        kept = _kept_nights(spec.runs / f"{c.name}-{c.sha256[:12]}")
        curves = {}
        for night_set in ("development", "evaluation"):
            days = sorted(d for d in kept if sets.get(d) == night_set)
            if not days:
                continue
            result = bench.Result(c, spec.starting_balance)
            balance = spec.starting_balance
            nights, stopped = [], ""
            for day in days:
                if balance < floor:  # where the bench stopped it, as a live night would not start
                    stopped = f"below your floor of {_num(floor):.2f} from {day}"
                    break
                conn = read_only(kept[day])
                try:
                    max_loss = Decimal(_KEPT.match(kept[day].name)["max"])
                    n = bench.night_result(conn, day, spec.env, night_set, spec.commission, max_loss, balance, result)
                finally:
                    conn.close()
                result.nights.append(n)
                balance = n.balance_after
                nights.append({"day": day.isoformat(), "trades": n.trades, "gross": _num(n.gross),
                               "commissions": _num(n.commissions), "ai": _num(n.agent_cost), "net": _num(n.net),
                               "balance": _num(n.balance_after), "final": n.final_state})
            totals = {k: (_num(v) if isinstance(v, Decimal) else v) for k, v in result.totals().items()}
            stats = {k: (_num(v) if isinstance(v, Decimal) else v) for k, v in bench.risk_stats(result).items()}
            split = {kind: [[g, n, t, _num(v)] for g, n, t, v in rows]
                     for kind, rows in bench.breakdown(result, tags).items()} if tags else {}
            curves[night_set] = {"nights": nights, "totals": totals, "stopped": stopped, "stats": stats,
                                 "breakdown": split}
        out.append({"name": c.name, "rule": c.rule_data.get("name"), "agent": c.profile is not None,
                    "sells": list(c.bench_structures), "curves": curves})
    return {"starting_balance": _num(spec.starting_balance), "candidates": out, "sets": len(sets)}


def _tags(s: Settings, spec: bench.Spec, cfg) -> dict:
    """Each night's weekday, market events and SPY range (core/bench.night_tags), or {} without the data."""
    from core import events
    conn = read_only(spec.recorded_log)
    if conn is None:
        return {}
    try:
        calendar = events.load(events.resolve(cfg.events.calendar, s.root))
        days = [datetime.strptime(e, "%Y%m%d").date() for (e,) in conn.execute("SELECT DISTINCT expiry FROM contracts")]
        return bench.night_tags(conn, days, SYMBOL, calendar)
    except config.ConfigError:
        return {}
    finally:
        conn.close()


# --- the nights ---

def nights(s: Settings) -> dict:
    """Every trading day from the first night held to the last: where its data is, which set it is in, and each
    candidate's result."""
    imported: set[date] = set()
    recorded: set[date] = set()
    spec, _ = _spec(s)
    if spec is not None:
        conn = read_only(spec.recorded_log)
        if conn is not None:
            try:
                imported = {datetime.strptime(e, "%Y%m%d").date() for (e,) in
                            conn.execute("SELECT DISTINCT expiry FROM contracts")}
            finally:
                conn.close()
    try:
        cfg = config.load(s.config_path, s.env).config
        conn = read_only(cfg.eventlog)
    except config.ConfigError:
        conn = None
    if conn is not None:
        try:
            recorded = {datetime.fromisoformat(at).date() for at, k, _ in eventlog.recorder_events(conn)
                        if k == "contracts"}
        finally:
            conn.close()
    held = imported | recorded
    sets = _assignments(spec) if spec else {}
    results = bench_results(s)
    by_day: dict[str, dict] = {}
    for c in results["candidates"]:
        for curve in c["curves"].values():
            for n in curve["nights"]:
                by_day.setdefault(n["day"], {})[c["name"]] = {"net": n["net"], "trades": n["trades"]}
    if not held:
        return {"days": [], "candidates": [c["name"] for c in results["candidates"]]}
    hours = Xnys()
    days, day = [], min(held)
    while day <= max(held):
        if day.weekday() < 5:
            open_ = hours.hours(day) is not None
            days.append({"day": day.isoformat(), "open": open_,
                         "sources": [n for n, d in (("imported", imported), ("recorded", recorded)) if day in d],
                         "set": sets.get(day), "results": by_day.get(day.isoformat(), {})})
        day += timedelta(days=1)
    return {"days": days, "candidates": [c["name"] for c in results["candidates"]]}


def night_detail(s: Settings, day: date, candidate: str | None = None) -> dict:
    """One night: SPY minute by minute through the session, and what a bench candidate did on it."""
    spec, _ = _spec(s)
    sources = []
    if spec is not None:
        sources.append(("imported", spec.recorded_log))
    try:
        sources.append(("recorded", config.load(s.config_path, s.env).config.eventlog))
    except config.ConfigError:
        pass
    out: dict = {"day": day.isoformat(), "spy": [], "trades": [], "rejected": [], "notes": []}
    for name, path in sources:
        conn = read_only(path)
        if conn is None:
            continue
        try:
            night = load_night(conn, day, SYMBOL)
        except ReplayError:
            conn.close()
            continue
        try:
            out.update(source=name, delayed=night.delayed, quotes=night.quote_rows, options=len(night.contracts),
                       spy=_minutes(conn, night.underlying_con_id, day))
        finally:
            conn.close()
        break
    hours = Xnys().hours(day)
    if hours is not None:
        out["close"] = f"{hours.close:%H:%M}"
    if candidate and spec is not None:
        match = next((c for c in spec.candidates if c.name == candidate), None)
        kept = _kept_nights(spec.runs / f"{match.name}-{match.sha256[:12]}") if match else {}
        if day in kept:
            out.update(_replayed(kept[day], day, spec.env))
    return out


def _minutes(conn: sqlite3.Connection, con_id: int, day: date) -> list[list]:
    """[HH:MM, mid] for each minute of the regular session: the last usable quote received in it."""
    lo, hi = eventlog.micros(at_et(day, time(9, 30))), eventlog.micros(at_et(day, time(16, 0)))
    last: dict[str, float] = {}
    for received, bid, ask in conn.execute(
            "SELECT received_us, bid, ask FROM quotes WHERE con_id = ? AND received_us >= ? AND received_us <= ?"
            " ORDER BY received_us", (con_id, lo, hi)):
        if bid is None or ask is None or bid <= 0 or ask < bid:
            continue
        minute = datetime.fromtimestamp(received / 1e6, ET).strftime("%H:%M")
        last[minute] = round((bid + ask) / 2, 3)
    return [[m, v] for m, v in sorted(last.items())]


def _menu_rows(conn, day: date, logged: list) -> list[dict]:
    """The rule menu's night (DECISION_2026-11-03_rule-menu.md), in time order: each setup offered, each offer nobody
    was asked about, and each answer of the AI picking from the menu (what it picked or why it passed, or why the
    answer was not used). Empty on a night without the menu."""
    rows = [{"at": at[11:19], "kind": "offered", "setup": d.split(":", 1)[0], "what": d.split(":", 1)[1].strip()}
            for at, k, d in logged if k == "setup_offered"]
    rows += [{"at": at[11:19], "kind": "not_asked", "setup": None, "what": d.split(": ", 1)[1] if ": " in d else d}
             for at, k, d in logged if k == "no_decision" and d.startswith("setup offered but not asked")]
    for at, status, response, detail in conn.execute(
            "SELECT decided_at, status, response, detail FROM agent_calls WHERE session_date = ? AND source = 'agent'"
            " AND bundle_version = ? ORDER BY id", (day.isoformat(), MENU_BUNDLE_VERSION)):
        try:
            answer = json.loads(response) if response else {}
        except ValueError:
            answer = {}
        answer = answer if isinstance(answer, dict) else {}
        pick = answer.get("pick") if isinstance(answer.get("pick"), dict) else {}
        if status != "ok":
            kind, setup, what = "unusable", pick.get("setup"), f"{status}: {(detail or '')[:200]}"
        elif answer.get("action") == "pick":
            kind, setup, what = "picked", pick.get("setup"), str(answer.get("rationale", ""))[:300]
        else:
            kind, setup, what = "passed", None, str(answer.get("rationale", ""))[:300]
        rows.append({"at": at[11:19], "kind": kind, "setup": setup, "what": what,
                     "size_view": pick.get("size_view")})
    order = {"offered": 0, "not_asked": 1, "picked": 2, "passed": 2, "unusable": 2}
    return sorted(rows, key=lambda r: (r["at"], order[r["kind"]]))


def _replayed(path: Path, day: date, env: str) -> dict:
    conn = read_only(path)
    try:
        trades = [{"opened": o[11:16], "closed": c[11:16], "structure": st, "legs": legs, "quantity": q,
                   "entry": e, "exit": x, "reason": r, "pnl": float(p)} for o, c, st, legs, q, e, x, r, p in conn.execute(
            "SELECT opened_at, closed_at, structure, legs, quantity, entry_price, exit_price, exit_reason, pnl_usd"
            " FROM trades WHERE session_date = ? ORDER BY id", (day.isoformat(),))]
        logged = eventlog.events_for(conn, day, env)
        rejected = [{"at": at[11:16], "why": d} for at, k, d in logged if k == "entry_rejected"]
        notes = [d for _, k, d in logged if k in ("refused", "band", "limits")]
        plans = [{"at": at[11:16], "what": d} for at, k, d in logged if k in ("pending", "ask")]  # plans, asks
        final = [d for _, k, d in logged if k == "final_state"]
        return {"trades": trades, "rejected": rejected, "notes": notes, "plans": plans,
                "menu": _menu_rows(conn, day, logged), "final": final[-1] if final else ""}
    finally:
        conn.close()


# --- actions ---

@dataclass(frozen=True)
class Action:
    id: str
    label: str
    help: str
    needs: str = ""  # "day" or "folder": the one value the page may send
    long: bool = False
    detached: bool = False  # runs in its own window, outside the one-job queue (the recorder)


ACTIONS = (
    Action("update", "Get the latest version", "git pull: the newest code from GitHub"),
    Action("check", "Check the config and the fund", "arm.py --check: every setting, the bot's fund, tonight's limits"),
    Action("last_night", "Last recorded night", "record.py --summary: what the recorder saved"),
    Action("study_night", "Study one recorded night", "night_study.py --day: spreads, costs, SPY's range", "day"),
    Action("study_imported", "Study every imported night", "night_study.py --all on databento.db", long=True),
    Action("check_download", "Check a Databento download", "check_databento.py: days, columns, flags", "folder"),
    Action("bench_split", "Bench: the split", "bench.py --split: development and sealed nights"),
    Action("bench_development", "Bench: run the development nights",
           "bench.py --set development: every strategy on every development night", long=True),
    Action("record_now", "Record tonight", "record.py in its own window: waits for your record_from time, records "
           "until the close; closing the Lab does not stop it", detached=True),
    Action("record_auto_on", "Record every weeknight automatically",
           "Windows Task Scheduler starts the recorder at 9 pm Brisbane, Monday to Friday"),
    Action("record_auto_off", "Stop recording every weeknight", "removes that scheduled task"),
    Action("record_auto_status", "Is weeknight recording on?", "shows the scheduled task and when it runs next"),
)
_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_FOLDER = re.compile(r"^[A-Za-z0-9_-]{0,40}$")


class Refused(ValueError):
    pass


def command(s: Settings, action_id: str, value: str = "") -> list[str]:
    """The exact command an action runs, built only from the settings and one checked value."""
    action = next((a for a in ACTIONS if a.id == action_id), None)
    if action is None:
        raise Refused(f"no action {action_id!r}")
    py, env, spec = sys.executable, s.env, str(s.spec_path)
    if action.needs == "day":
        if not _DAY.match(value or ""):
            raise Refused("give the night's New York date as YYYY-MM-DD")
        date.fromisoformat(value)
    if action.needs == "folder" and not _FOLDER.match(value or ""):
        raise Refused("a folder name is letters, digits, - and _ only")
    if action_id == "update":
        return ["git", "pull"]
    if action_id == "record_now":  # read-only: the recorder checks the login is the paper account and never orders
        if _windows():
            return ["cmd", "/c", str(Path(s.root) / "Record.cmd"), env]
        return [py, "record.py", "--env", env]
    if action_id.startswith("record_auto_"):
        if not _windows():
            raise Refused("weeknight recording uses Windows Task Scheduler: this computer is not Windows")
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "tools/record_task.ps1",
                "-Do", action_id.removeprefix("record_auto_"), "-Environment", env]
    if action_id == "check":
        return [py, "arm.py", "--env", env, "--check"]
    if action_id == "last_night":
        return [py, "record.py", "--env", env, "--summary"]
    if action_id in ("bench_split", "bench_development"):
        return [py, "bench.py", "--spec", spec] + (["--split"] if action_id == "bench_split" else
                                                   ["--set", "development"])
    commission = str(config.load(s.config_path, env).config.gate.commission_per_contract)
    if action_id == "study_night":
        return [py, "tools/night_study.py", "--env", env, "--day", value, "--commission", commission]
    spec_now, problem = _spec(s)
    if spec_now is None:
        raise Refused(problem)
    if action_id == "study_imported":
        return [py, "tools/night_study.py", "--env", env, "--all", "--commission", commission, "--log",
                str(spec_now.recorded_log), "--max-quote-age", "90"]
    folder = spec_now.recorded_log.parent / value if value else spec_now.recorded_log.parent
    return [py, "tools/check_databento.py"] + [str(folder / part) for part in ("definitions", "options", "spy")]


def _windows() -> bool:
    return os.name == "nt"


# --- recording (owner, 2 November: one click to record) ---

LIVE_SECONDS = 180  # a quote this recent means a recorder is running now
_TERMINAL = ("stopped", "failed", "stop_failed")


def _gateway(gw: config.Gateway) -> dict:
    """Whether IB Gateway answers on its port. Only a gateway on this computer is tried (nothing goes out)."""
    out = {"port": gw.port, "answering": None}
    if gw.host not in ("127.0.0.1", "localhost", "::1"):
        return out
    try:
        with socket.create_connection((gw.host, gw.port), timeout=0.3):
            out["answering"] = True
    except OSError:
        out["answering"] = False
    return out


def recording(s: Settings, now: datetime | None = None, launched: bool = False) -> dict:
    """Tonight's recording, from the event log (read-only): not started, waiting for the owner's start time,
    recording, finished, stopped with a problem, or gone quiet; and `busy`, why a second recorder must not start."""
    now = (now or datetime.now(ET)).astimezone(ET)
    try:
        cfg = config.load_for_recording(s.config_path, s.env).config
    except config.ConfigError as exc:
        return {"state": "no_config", "text": f"The config is not ready for recording: {exc}", "busy": None,
                "launched": launched}
    out = {"record_from": f"{cfg.data.record_from:%H:%M}", "gateway": _gateway(cfg.gateway), "launched": launched,
           "busy": None}
    events: list = []
    last_quote = None
    conn = read_only(cfg.eventlog)
    if conn is not None:
        try:
            events = eventlog.recorder_events_on(conn, now.date())
            last_quote = conn.execute("SELECT MAX(received_us) FROM quotes WHERE received_us >= ?",
                                      (eventlog.micros(at_et(now.date(), time(0))),)).fetchone()[0]
        except sqlite3.Error as exc:
            return {**out, "state": "problem", "text": f"Cannot read the event log: {exc}"}
        finally:
            conn.close()
    starts = [i for i, (_, kind, _) in enumerate(events) if kind == "started"]
    if not starts:
        out.update(state="starting" if launched else "idle",
                   text="Started from the Lab: connecting to IB Gateway (see the recorder's window)." if launched
                   else "No recording tonight yet.")
        return out
    began = datetime.fromisoformat(events[starts[-1]][0])
    since = events[starts[-1]:]
    end = next(((at, kind, detail) for at, kind, detail in since if kind in _TERMINAL), None)
    quote_age = None if last_quote is None else (now - datetime.fromtimestamp(last_quote / 1e6, ET)).total_seconds()
    if end is not None and end[1] == "stopped":
        out.update(state="done", text=f"Finished at {end[0][11:16]} New York (started {began:%H:%M}).")
    elif end is not None:
        out.update(state="problem", text=f"Stopped at {end[0][11:16]} New York with a problem: {end[2]}")
    elif quote_age is not None and quote_age <= LIVE_SECONDS:
        out.update(state="recording", text=f"Recording: the last quote came at "
                   f"{datetime.fromtimestamp(last_quote / 1e6, ET):%H:%M:%S} New York.")
        out["busy"] = "a recorder is recording now: IBKR would refuse a second one"
    elif now < at_et(now.date(), cfg.data.record_from):
        out.update(state="waiting", text=f"Started at {began:%H:%M} New York; waiting for your {out['record_from']} "
                   "start. If its window is still open, do not start another.")
    else:
        quiet = int((now - max(began, datetime.fromtimestamp(last_quote / 1e6, ET) if last_quote else began))
                    .total_seconds() // 60)
        out.update(state="silent", text=f"Started at {began:%H:%M} New York, but nothing for {quiet} minutes: its "
                   "window may have been closed, or IB Gateway disconnected.")
    return out


class Recorder:
    """The recorder started from the Lab, in its own window, so it keeps going when the Lab is closed; one at a
    time. It is the read-only recorder: it checks the login is the paper account and cannot send an order."""

    def __init__(self, root: Path, popen=subprocess.Popen):
        self.root, self._popen = root, popen
        self.process = None

    def alive(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def start(self, cmd: list[str], busy: str | None) -> None:
        if self.alive():
            raise Refused("the recorder started from the Lab is still running: see its window")
        if busy:
            raise Refused(busy)
        kwargs: dict = {"cwd": self.root, "stdin": subprocess.DEVNULL}
        if _windows():
            kwargs["creationflags"] = subprocess.CREATE_NEW_CONSOLE  # its own window, which outlives the Lab
        else:
            kwargs.update(start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.process = self._popen(cmd, **kwargs)


@dataclass
class Job:
    action: str
    command: list[str]
    started: str
    lines: list[str] = field(default_factory=list)
    exit_code: int | None = None
    process: subprocess.Popen | None = None


class Jobs:
    """One action at a time; its output is kept line by line for the page to show as it comes."""

    def __init__(self, root: Path):
        self.root = root
        self.current: Job | None = None
        self._lock = threading.Lock()

    def start(self, action: str, cmd: list[str]) -> Job:
        with self._lock:
            if self.current is not None and self.current.exit_code is None:
                raise Refused(f"{self.current.action} is still running: wait for it, or stop it")
            env = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
            process = subprocess.Popen(cmd, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       stdin=subprocess.DEVNULL, env=env, text=True, encoding="utf-8",
                                       errors="replace")
            job = Job(action, cmd, datetime.now(ET).strftime("%H:%M:%S"), process=process)
            self.current = job
        threading.Thread(target=self._read, args=(job,), daemon=True).start()
        return job

    def _read(self, job: Job) -> None:
        for line in job.process.stdout:
            job.lines.append(line.rstrip("\n"))
        job.exit_code = job.process.wait()

    def stop(self) -> None:
        job = self.current
        if job is not None and job.exit_code is None and job.process is not None:
            job.process.terminate()

    def status(self, since: int = 0) -> dict:
        job = self.current
        if job is None:
            return {"running": False, "action": None, "lines": [], "next": 0}
        return {"running": job.exit_code is None, "action": job.action, "started": job.started,
                "command": " ".join(Path(c).name if n == 0 else c for n, c in enumerate(job.command)),
                "exit_code": job.exit_code, "lines": job.lines[since:], "next": len(job.lines)}
